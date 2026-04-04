from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from microplex_evals.us_family_benchmark import (
    build_plan,
    load_config,
    load_source_frame,
    run_benchmark,
)


def _toy_family_frame() -> pd.DataFrame:
    rows: list[dict[str, float | str]] = []
    for _ in range(12):
        rows.append(
            {
                "age_bucket": "under_18",
                "age": 12.0,
                "sex": "female",
                "weight": 1.0,
                "social_security": 100.0,
                "social_security_retirement": 0.0,
                "social_security_disability": 0.0,
                "social_security_survivors": 0.0,
                "social_security_dependents": 100.0,
            }
        )
        rows.append(
            {
                "age_bucket": "45_to_61",
                "age": 45.0,
                "sex": "male",
                "weight": 1.0,
                "social_security": 100.0,
                "social_security_retirement": 0.0,
                "social_security_disability": 100.0,
                "social_security_survivors": 0.0,
                "social_security_dependents": 0.0,
            }
        )
        rows.append(
            {
                "age_bucket": "62_to_74",
                "age": 70.0,
                "sex": "female",
                "weight": 1.0,
                "social_security": 100.0,
                "social_security_retirement": 100.0,
                "social_security_disability": 0.0,
                "social_security_survivors": 0.0,
                "social_security_dependents": 0.0,
            }
        )
    return pd.DataFrame(rows)


def _write_test_repo(tmp_path: Path) -> tuple[Path, Path]:
    repo_root = tmp_path / "repo"
    repo_root.mkdir()
    (repo_root / "pyproject.toml").write_text("[project]\nname='tmp'\nversion='0.0.0'\n")
    config_path = repo_root / "family.toml"
    config_path.write_text(
        "\n".join(
            [
                'benchmark_id = "toy-family-benchmark"',
                'question = "toy family benchmark"',
                'artifact_root = "artifacts/toy-family"',
                'review_doc = "reviews/toy-family.md"',
                'default_families = ["social_security"]',
                'assumptions = ["toy"]',
                'open_questions = ["toy"]',
                "",
                "[source]",
                'name = "cps_asec"',
                "year = 2023",
                "",
                "[benchmark]",
                "train_frac = 0.75",
                "target_frac = 0.1",
                "repeat_count = 3",
                "repeat_seed_step = 2",
                "seed = 7",
                "qrf_n_estimators = 20",
                "forest_n_estimators = 40",
                "forest_min_samples_leaf = 2",
                'reweight_method = "ipf"',
                'reweight_initial_weight_mode = "uniform"',
                'reweight_initial_weight_modes = ["uniform", "observed"]',
                "",
                "[families.social_security]",
                'description = "toy social security family"',
                'total_column = "social_security"',
                'component_columns = ["social_security_retirement", "social_security_disability", "social_security_survivors", "social_security_dependents"]',
                'grouped_feature_sets = [["age_bucket"]]',
                'qrf_condition_vars = ["age", "sex", "social_security"]',
                'implicit_component_column = "social_security_dependents"',
                'group_eval_columns = ["age_bucket"]',
                'reweight_feature_sets = [["age_bucket"], ["sex"]]',
            ]
        )
        + "\n"
    )
    return repo_root, config_path


def test_load_config_and_plan(tmp_path: Path):
    _, config_path = _write_test_repo(tmp_path)
    config = load_config(config_path)
    assert config.benchmark_id == "toy-family-benchmark"
    assert config.target_frac == 0.1
    assert config.repeat_count == 3
    assert config.repeat_seed_step == 2
    assert config.reweight_initial_weight_modes == ("uniform", "observed")
    plan = build_plan(config, frame_loader=lambda _config: _toy_family_frame())
    assert plan["default_families"] == ["social_security"]
    assert plan["target_frac"] == 0.1
    assert plan["repeat_count"] == 3
    assert plan["repeat_seed_step"] == 2
    assert plan["reweight_initial_weight_modes"] == ["uniform", "observed"]
    assert plan["families"][0]["source_positive_rows"] == len(_toy_family_frame())
    assert plan["families"][0]["benchmark_positive_rows"] == len(_toy_family_frame())


def test_run_benchmark_writes_artifacts(tmp_path: Path):
    repo_root, config_path = _write_test_repo(tmp_path)
    payload = run_benchmark(
        config_path,
        frame_loader=lambda _config: _toy_family_frame(),
    )
    assert payload["selected_families"] == ["social_security"]
    assert payload["reweight_initial_weight_modes"] == ["uniform", "observed"]
    family_result = payload["families"][0]
    assert family_result["family_id"] == "social_security"
    assert family_result["source_positive_row_count"] == len(_toy_family_frame())
    assert family_result["benchmark_positive_row_count"] == len(_toy_family_frame())
    assert "forest_share" in family_result["methods"]
    assert "sparse_forest_share" in family_result["methods"]
    assert "support_gated_forest_share" in family_result["methods"]
    assert "qrf_support_masked_forest_share" in family_result["methods"]
    assert "qrf_augmented_sparse_forest_share" in family_result["methods"]
    assert "qrf" in family_result["methods"]
    assert sorted(family_result["reweight_mode_results"]) == ["observed", "uniform"]
    assert family_result["reweight_mode_results"]["uniform"]["repeat_count"] == 3
    assert family_result["reweight_mode_results"]["uniform"]["split_seeds"] == [7, 9, 11]
    assert (
        family_result["reweight_mode_results"]["uniform"][
            "oracle_pre_target_mean_component_total_relative_error"
        ]
        is not None
    )
    assert (
        family_result["reweight_mode_results"]["uniform"][
            "oracle_post_reweight_mean_component_total_relative_error"
        ]
        is not None
    )
    results_path = repo_root / "artifacts" / "toy-family" / "results.json"
    summary_path = repo_root / "artifacts" / "toy-family" / "summary.md"
    assert results_path.exists()
    assert summary_path.exists()
    saved = json.loads(results_path.read_text())
    assert saved["benchmark_id"] == "toy-family-benchmark"
    assert saved["families"][0]["family_id"] == "social_security"
    summary_text = summary_path.read_text()
    assert "#### uniform" in summary_text
    assert "#### observed" in summary_text
    assert "Repeated triplets: 3 (split seeds: 7, 9, 11)" in summary_text
    assert "Pre-reweight mean component total relative error ranking" in summary_text
    assert "Pre-target mean component total relative error ranking" in summary_text
    assert "Post-reweight mean component total relative error ranking" in summary_text
    assert "Oracle pre-target mean component total relative error" in summary_text
    assert "Oracle post-reweight mean component total relative error" in summary_text
    assert "Oracle post-reweight mean component total error lift" in summary_text
    assert "Weight-movement summary" in summary_text
    assert "Post-reweight mean component total error lift ranking" in summary_text
    assert "Post-reweight mean component total error excess-over-oracle ranking" in summary_text
    assert "Positive rows used: 36 of 36" in summary_text


def test_run_benchmark_supports_positive_row_sampling(tmp_path: Path):
    repo_root, config_path = _write_test_repo(tmp_path)
    config_text = config_path.read_text()
    config_text = config_text.replace("seed = 7\n", "seed = 7\nmax_positive_rows = 9\npositive_row_sample_seed = 13\n")
    config_path.write_text(config_text)

    config = load_config(config_path)
    assert config.max_positive_rows == 9
    assert config.positive_row_sample_seed == 13

    plan = build_plan(config, frame_loader=lambda _config: _toy_family_frame())
    assert plan["max_positive_rows"] == 9
    assert plan["positive_row_sample_seed"] == 13
    assert plan["families"][0]["source_positive_rows"] == 36
    assert plan["families"][0]["benchmark_positive_rows"] == 9

    payload = run_benchmark(
        config_path,
        frame_loader=lambda _config: _toy_family_frame(),
    )
    family_result = payload["families"][0]
    assert family_result["source_positive_row_count"] == 36
    assert family_result["benchmark_positive_row_count"] == 9
    assert family_result["row_count"] == 9
    summary_text = (repo_root / "artifacts" / "toy-family" / "summary.md").read_text()
    assert "Positive rows used: 9 of 36" in summary_text


def test_load_source_frame_supports_puf_source(tmp_path: Path, monkeypatch):
    _, config_path = _write_test_repo(tmp_path)
    config_text = config_path.read_text()
    config_path.write_text(config_text.replace('name = "cps_asec"', 'name = "puf"'))

    fake_frame = pd.DataFrame(
        {
            "age": [12.0, 70.0],
            "is_male": [0.0, 1.0],
            "weight": [1.0, 2.0],
            "social_security": [100.0, 200.0],
            "social_security_retirement": [0.0, 200.0],
            "social_security_disability": [0.0, 0.0],
            "social_security_survivors": [0.0, 0.0],
            "social_security_dependents": [100.0, 0.0],
        }
    )

    monkeypatch.setattr(
        "microplex_evals.us_family_benchmark.load_puf",
        lambda target_year, expand_persons=True: fake_frame.copy(),
    )

    config = load_config(config_path)
    frame = load_source_frame(config)
    assert "age_bucket" in frame.columns
    assert frame["age_bucket"].astype("string").tolist() == ["under_18", "62_to_74"]


def test_load_source_frame_materializes_missing_total_from_components(
    tmp_path: Path, monkeypatch
):
    _, config_path = _write_test_repo(tmp_path)
    config_text = config_path.read_text()
    config_text = config_text.replace('name = "cps_asec"', 'name = "puf"')
    config_text = config_text.replace('total_column = "social_security"', 'total_column = "interest_family_income"')
    config_text = config_text.replace(
        'component_columns = ["social_security_retirement", "social_security_disability", "social_security_survivors", "social_security_dependents"]',
        'component_columns = ["taxable_interest_income", "tax_exempt_interest_income"]',
    )
    config_text = config_text.replace(
        'qrf_condition_vars = ["age", "sex", "social_security"]',
        'qrf_condition_vars = ["age", "is_male", "interest_family_income"]',
    )
    config_text = config_text.replace(
        'implicit_component_column = "social_security_dependents"',
        'implicit_component_column = "tax_exempt_interest_income"',
    )
    config_path.write_text(config_text)

    fake_frame = pd.DataFrame(
        {
            "age": [40.0, 70.0],
            "is_male": [0.0, 1.0],
            "weight": [1.0, 2.0],
            "taxable_interest_income": [25.0, 80.0],
            "tax_exempt_interest_income": [5.0, 20.0],
        }
    )

    monkeypatch.setattr(
        "microplex_evals.us_family_benchmark.load_puf",
        lambda target_year, expand_persons=True: fake_frame.copy(),
    )

    config = load_config(config_path)
    frame = load_source_frame(config)
    assert "interest_family_income" in frame.columns
    assert frame["interest_family_income"].tolist() == [30.0, 100.0]
