from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from microplex_evals.us_zi_head_benchmark import build_plan, load_config, run_benchmark


def _write_test_repo(tmp_path: Path) -> tuple[Path, Path]:
    repo_root = tmp_path / "repo"
    repo_root.mkdir()
    (repo_root / "pyproject.toml").write_text("[project]\nname='tmp'\nversion='0.0.0'\n")
    data_path = repo_root / "stacked.parquet"

    rows = []
    for survey_name, base_age in [("cps", 20), ("sipp", 40), ("psid", 60)]:
        for idx in range(24):
            rows.append(
                {
                    "_survey": survey_name,
                    "age": base_age + idx,
                    "is_male": idx % 2,
                    "job1_income": 0.0 if idx % 4 == 0 else float(10 + idx),
                    "interest_income": 0.0 if idx % 5 == 0 else float(2 + (idx % 7)),
                }
            )
    pd.DataFrame(rows).to_parquet(data_path)

    method_config = repo_root / "method.toml"
    method_config.write_text(
        "\n".join(
            [
                'benchmark_id = "toy-method-benchmark"',
                'question = "toy method"',
                'dataset_path = "stacked.parquet"',
                'artifact_root = "artifacts/method"',
                'review_doc = "reviews/method.md"',
                "",
                "[source_selection]",
                'surveys = ["cps", "sipp", "psid"]',
                'shared_cols = ["age", "is_male"]',
                'nonnegative_cols = ["job1_income", "interest_income"]',
                'exclude_cols = ["_survey"]',
                'binary_cols = ["is_male"]',
                "min_observed_rows_per_column = 1",
                "min_prdc_observed_share = 0.5",
                "max_rows_per_survey = 1000",
                "holdout_frac = 0.25",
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
                'psid = ["interest_income"]',
                "",
                "[feature_groups]",
                'income = ["job1_income", "interest_income"]',
            ]
        )
        + "\n"
    )

    zi_head_config = repo_root / "zi_head.toml"
    zi_head_config.write_text(
        "\n".join(
            [
                'benchmark_id = "toy-zi-head-benchmark"',
                'question = "toy zi head"',
                'method_benchmark_config = "method.toml"',
                'artifact_root = "artifacts/zi_head"',
                'review_doc = "reviews/zi_head.md"',
                "",
                "[source_selection]",
                "min_train_rows_per_task = 10",
                "min_holdout_rows_per_task = 4",
                "min_positive_train_count = 3",
                "min_zero_train_count = 3",
                "min_positive_holdout_count = 1",
                "min_zero_holdout_count = 1",
                "calibration_bins = 5",
                "seed = 7",
                "",
                "[heads]",
                'default = ["prior_head", "rf_head"]',
                "optional = []",
                "",
                'assumptions = ["toy"]',
                'open_questions = ["toy"]',
                "",
                "[head_params.rf_head]",
                "n_estimators = 20",
                "min_samples_leaf = 1",
                "",
                "[head_params.mlp_head]",
                "hidden_dim = 16",
                "n_hidden = 1",
                "epochs = 5",
                "batch_size = 32",
                "learning_rate = 0.01",
            ]
        )
        + "\n"
    )
    return repo_root, zi_head_config


def test_load_config_and_plan(tmp_path: Path):
    _, config_path = _write_test_repo(tmp_path)
    config = load_config(config_path)
    assert config.benchmark_id == "toy-zi-head-benchmark"
    plan = build_plan(config)
    assert plan["default_heads"] == ["prior_head", "rf_head"]
    assert len(plan["tasks"]) >= 3


def test_run_zero_head_benchmark(tmp_path: Path):
    repo_root, config_path = _write_test_repo(tmp_path)
    payload = run_benchmark(config_path, heads=["prior_head", "rf_head"])
    assert payload["selected_heads"] == ["prior_head", "rf_head"]
    assert len(payload["heads"]) == 2
    assert "error" not in payload["heads"][0]
    results_path = repo_root / "artifacts" / "zi_head" / "results.json"
    summary_path = repo_root / "artifacts" / "zi_head" / "summary.md"
    task_path = repo_root / "artifacts" / "zi_head" / "target_results.csv"
    assert results_path.exists()
    assert summary_path.exists()
    assert task_path.exists()
    saved = json.loads(results_path.read_text())
    assert saved["benchmark_id"] == "toy-zi-head-benchmark"
    summary_text = summary_path.read_text()
    assert "RF Head" in summary_text
    assert "mean log loss" in summary_text


def test_run_zero_head_benchmark_with_mlp(tmp_path: Path):
    _, config_path = _write_test_repo(tmp_path)
    payload = run_benchmark(config_path, heads=["mlp_head"])
    assert payload["selected_heads"] == ["mlp_head"]
    assert len(payload["heads"]) == 1
    assert "error" not in payload["heads"][0]
    assert payload["heads"][0]["n_tasks"] >= 1
