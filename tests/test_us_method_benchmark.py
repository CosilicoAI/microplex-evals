from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from microplex_evals.us_method_benchmark import (
    BootstrapIndependentMethod,
    ColumnSupportMetric,
    _safe_prdc_k,
    build_method,
    build_plan,
    compute_column_support,
    load_config,
    load_survey_frames,
    run_benchmark,
)


def _write_test_repo(tmp_path: Path) -> tuple[Path, Path]:
    repo_root = tmp_path / "repo"
    repo_root.mkdir()
    (repo_root / "pyproject.toml").write_text("[project]\nname='tmp'\nversion='0.0.0'\n")
    data_path = repo_root / "stacked.parquet"
    frame = pd.DataFrame(
        {
            "_survey": ["cps", "cps", "cps", "sipp", "sipp", "sipp", "psid", "psid", "psid"],
            "age": [30, 40, 50, 32, 42, 52, 34, 44, 54],
            "is_male": [0, 1, 0, 1, 0, 1, 0, 1, 0],
            "job1_income": [10.0, 0.0, 20.0, 11.0, 0.0, 19.0, 12.0, 0.0, 18.0],
            "interest_income": [1.0, 0.0, 3.0, None, None, None, 2.0, 0.0, 1.0],
        }
    )
    frame.to_parquet(data_path)

    config_path = repo_root / "method.toml"
    config_path.write_text(
        "\n".join(
            [
                'benchmark_id = "toy-method-benchmark"',
                'question = "toy"',
                'dataset_path = "stacked.parquet"',
                'artifact_root = "artifacts/toy"',
                'review_doc = "reviews/toy.md"',
                "",
                "[source_selection]",
                'surveys = ["cps", "sipp", "psid"]',
                'shared_cols = ["age", "is_male"]',
                'nonnegative_cols = ["job1_income", "interest_income"]',
                'exclude_cols = ["_survey"]',
                'binary_cols = ["is_male"]',
                "min_observed_rows_per_column = 1",
                "min_prdc_observed_share = 0.5",
                "max_rows_per_survey = 100",
                "holdout_frac = 0.34",
                "n_generate_multiplier = 2",
                "prdc_k = 1",
                "seed = 7",
                "",
                "[methods]",
                'default = ["bootstrap_independent"]',
                "optional = []",
                "planned = []",
                "",
                'assumptions = ["toy"]',
                'open_questions = ["toy"]',
                "",
                "[predictors_by_survey]",
                "cps = []",
                "sipp = []",
                "psid = []",
                "",
                "[targets_by_survey]",
                'cps = ["job1_income", "interest_income"]',
                'sipp = ["job1_income"]',
                'psid = ["job1_income", "interest_income"]',
                "",
                "[feature_groups]",
                'income = ["job1_income", "interest_income"]',
            ]
        )
        + "\n"
    )
    return repo_root, config_path


def test_load_config_and_plan(tmp_path: Path):
    _, config_path = _write_test_repo(tmp_path)
    config = load_config(config_path)
    assert config.benchmark_id == "toy-method-benchmark"
    plan = build_plan(config)
    assert plan["shared_cols"] == ["age", "is_male"]
    assert len(plan["surveys"]) == 3


def test_load_survey_frames_filters_targets(tmp_path: Path):
    _, config_path = _write_test_repo(tmp_path)
    config = load_config(config_path)
    frames = load_survey_frames(config)
    assert set(frames) == {"cps", "sipp", "psid"}
    assert "job1_income" in frames["cps"].columns


def test_compute_column_support_for_binary_and_nonnegative(tmp_path: Path):
    _, config_path = _write_test_repo(tmp_path)
    config = load_config(config_path)
    metric = compute_column_support(
        pd.Series([0, 1, 0, 1]),
        pd.Series([0, 1, 1, 1]),
        "is_male",
        config,
    )
    assert isinstance(metric, ColumnSupportMetric)
    assert metric.mode == "binary"
    assert metric.support_recall == 1.0

    income_metric = compute_column_support(
        pd.Series([0.0, 1.0, 3.0]),
        pd.Series([0.0, 2.0, 4.0]),
        "interest_income",
        config,
    )
    assert income_metric.nonnegative_violation_rate == 0.0


def test_bootstrap_method_smoke():
    train_df = pd.DataFrame(
        {
            "age": [30, 40, 50],
            "is_male": [0, 1, 0],
            "job1_income": [10.0, 20.0, 30.0],
        }
    )
    method = BootstrapIndependentMethod().fit(train_df, ["age", "is_male"], ["job1_income"])
    conditions = train_df[["age", "is_male"]].iloc[:2]
    synthetic = method.generate(conditions, seed=3)
    assert list(synthetic.columns) == ["age", "is_male", "job1_income"]
    assert len(synthetic) == 2


def test_zi_gbdt_method_smoke(tmp_path: Path):
    _, config_path = _write_test_repo(tmp_path)
    config = load_config(config_path)
    method = build_method("zi_gbdt", config)
    train_df = pd.DataFrame(
        {
            "age": [20 + (i % 30) for i in range(80)],
            "is_male": [i % 2 for i in range(80)],
            "job1_income": [
                0.0 if i % 5 == 0 else float(10 + (i % 7) * 3 + (i % 2) * 2)
                for i in range(80)
            ],
        }
    )
    method.fit(train_df, ["age", "is_male"], ["job1_income"])
    conditions = train_df[["age", "is_male"]].iloc[:10]
    synthetic = method.generate(conditions, seed=5)
    assert list(synthetic.columns) == ["age", "is_male", "job1_income"]
    assert len(synthetic) == 10
    assert synthetic["job1_income"].notna().all()


def test_build_zi_qrf_gbdt_head(tmp_path: Path):
    _, config_path = _write_test_repo(tmp_path)
    config = load_config(config_path)
    method = build_method("zi_qrf_gbdt_head", config)
    assert method.name == "ZI-QRF (GBDT Head)"


def test_safe_prdc_k_respects_prdc_sample_requirement():
    assert _safe_prdc_k(100, 100, 5) == 5
    assert _safe_prdc_k(100, 3, 5) == 1
    assert _safe_prdc_k(100, 2, 5) == 0


def test_run_benchmark_bootstrap_only(tmp_path: Path):
    repo_root, config_path = _write_test_repo(tmp_path)
    (repo_root / "artifacts").mkdir(exist_ok=True)
    payload = run_benchmark(config_path, methods=["bootstrap_independent"])
    assert payload["selected_methods"] == ["bootstrap_independent"]
    assert "error" not in payload["methods"][0]
    assert len(payload["methods"][0]["surveys"]) == 3
    assert payload["methods"][0]["fit_seconds"] >= 0.0
    assert payload["methods"][0]["generation_seconds_total"] >= 0.0
    assert payload["methods"][0]["scoring_seconds_total"] >= 0.0
    assert payload["methods"][0]["wall_clock_seconds"] >= 0.0
    assert payload["methods"][0]["surveys"][0]["generation_seconds"] >= 0.0
    assert payload["methods"][0]["surveys"][0]["scoring_seconds"] >= 0.0
    results_path = repo_root / "artifacts" / "toy" / "results.json"
    runtime_path = repo_root / "artifacts" / "toy" / "method_runtime.csv"
    summary_path = repo_root / "artifacts" / "toy" / "summary.md"
    assert results_path.exists()
    assert runtime_path.exists()
    assert summary_path.exists()
    saved = json.loads(results_path.read_text())
    assert saved["benchmark_id"] == "toy-method-benchmark"
    assert "error" not in saved["methods"][0]
    summary_text = summary_path.read_text()
    assert "Unique predictor columns" in summary_text
    assert "Bootstrap-Independent" in summary_text
