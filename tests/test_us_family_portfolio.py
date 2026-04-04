from __future__ import annotations

import json
from pathlib import Path

from microplex_evals.us_family_portfolio import build_plan, load_config, run_portfolio


def _write_results(
    path: Path,
    *,
    benchmark_id: str,
    family_id: str,
    observed_scores: dict[str, float],
    uniform_scores: dict[str, float],
    pre_scores: dict[str, float],
    support_scores: dict[str, float],
    observed_oracle: float,
    uniform_oracle: float,
    observed_movement: float,
    uniform_movement: float,
) -> None:
    methods = {}
    for method_name, pre_score in pre_scores.items():
        methods[method_name] = {
            "mean_component_total_relative_error": pre_score,
            "mean_component_support_relative_error": support_scores[method_name],
        }
    payload = {
        "benchmark_id": benchmark_id,
        "families": [
            {
                "family_id": family_id,
                "methods": methods,
                "reweight_mode_results": {
                    "observed": {
                        "methods": {
                            method_name: {
                                "post_reweight_mean_component_total_error_excess_over_oracle": score,
                            }
                            for method_name, score in observed_scores.items()
                        },
                        "oracle_post_reweight_mean_component_total_relative_error": observed_oracle,
                        "mean_abs_relative_weight_change": observed_movement,
                    },
                    "uniform": {
                        "methods": {
                            method_name: {
                                "post_reweight_mean_component_total_error_excess_over_oracle": score,
                            }
                            for method_name, score in uniform_scores.items()
                        },
                        "oracle_post_reweight_mean_component_total_relative_error": uniform_oracle,
                        "mean_abs_relative_weight_change": uniform_movement,
                    },
                },
            }
        ],
    }
    path.write_text(json.dumps(payload))


def _write_test_repo(tmp_path: Path) -> tuple[Path, Path]:
    repo_root = tmp_path / "repo"
    repo_root.mkdir()
    (repo_root / "pyproject.toml").write_text("[project]\nname='tmp'\nversion='0.0.0'\n")
    artifacts = repo_root / "artifacts"
    artifacts.mkdir()
    _write_results(
        artifacts / "ss.json",
        benchmark_id="ss-benchmark",
        family_id="social_security",
        pre_scores={"qrf": 0.02, "forest_share": 0.08, "grouped_share": 0.2},
        support_scores={"qrf": 0.01, "forest_share": 0.20, "grouped_share": 0.60},
        observed_scores={"qrf": 0.01, "forest_share": 0.03, "grouped_share": 0.06},
        uniform_scores={"qrf": -0.01, "forest_share": -0.02, "grouped_share": 0.0},
        observed_oracle=0.05,
        uniform_oracle=0.09,
        observed_movement=0.06,
        uniform_movement=2.0,
    )
    _write_results(
        artifacts / "dividends.json",
        benchmark_id="dividend-benchmark",
        family_id="dividends",
        pre_scores={"qrf": 0.06, "forest_share": 0.02, "grouped_share": 0.07},
        support_scores={"qrf": 0.02, "forest_share": 0.15, "grouped_share": 0.50},
        observed_scores={"qrf": 0.03, "forest_share": 0.01, "grouped_share": 0.04},
        uniform_scores={"qrf": 0.18, "forest_share": 0.15, "grouped_share": 1.2},
        observed_oracle=0.04,
        uniform_oracle=9.9,
        observed_movement=0.04,
        uniform_movement=250.0,
    )
    _write_results(
        artifacts / "interest.json",
        benchmark_id="interest-benchmark",
        family_id="interest",
        pre_scores={"qrf": 0.08, "forest_share": 0.001, "grouped_share": 0.54},
        support_scores={"qrf": 0.03, "forest_share": 0.10, "grouped_share": 0.70},
        observed_scores={"qrf": 0.02, "forest_share": 0.0, "grouped_share": 0.45},
        uniform_scores={"qrf": -0.02, "forest_share": 0.32, "grouped_share": -1.5},
        observed_oracle=0.05,
        uniform_oracle=11.2,
        observed_movement=0.02,
        uniform_movement=324.0,
    )
    config_path = repo_root / "portfolio.toml"
    config_path.write_text(
        "\n".join(
            [
                'benchmark_id = "toy-family-portfolio"',
                'question = "toy family portfolio"',
                'artifact_root = "artifacts/portfolio"',
                'review_doc = "reviews/portfolio.md"',
                'default_sources = ["social_security", "dividends", "interest"]',
                'incumbent_method = "qrf"',
                "min_family_wins = 2",
                "min_admissible_families = 2",
                'assumptions = ["toy"]',
                'open_questions = ["toy"]',
                "",
                "[admissibility]",
                "max_oracle_post_reweight_mean_component_total_relative_error = 1.0",
                "min_mean_abs_relative_weight_change = 0.01",
                "",
                "[sources.social_security]",
                'results_path = "artifacts/ss.json"',
                "",
                "[sources.dividends]",
                'results_path = "artifacts/dividends.json"',
                "",
                "[sources.interest]",
                'results_path = "artifacts/interest.json"',
            ]
        )
        + "\n"
    )
    return repo_root, config_path


def test_load_config_and_plan(tmp_path: Path):
    _, config_path = _write_test_repo(tmp_path)
    config = load_config(config_path)
    assert config.incumbent_method == "qrf"
    assert config.min_family_wins == 2
    plan = build_plan(config)
    assert plan["benchmark_id"] == "toy-family-portfolio"
    assert len(plan["sources"]) == 3


def test_run_portfolio_writes_shortlists_and_summaries(tmp_path: Path):
    repo_root, config_path = _write_test_repo(tmp_path)
    payload = run_portfolio(config_path)
    assert payload["shortlists"]["record_realism_screen"] == ["forest_share"]
    assert payload["shortlists"]["support_realism_screen"] == []
    assert payload["shortlists"]["observed_start_runtime_shortlist"] == []
    assert payload["shortlists"]["uniform_start_runtime_shortlist"] == []

    support_axis = next(
        axis for axis in payload["axes"] if axis["axis_id"] == "support_realism"
    )
    assert support_axis["method_summaries"][0]["method"] == "qrf"

    observed_axis = next(
        axis
        for axis in payload["axes"]
        if axis["axis_id"] == "observed_start_excess_over_oracle"
    )
    assert observed_axis["decision_usable"] is True
    uniform_axis = next(
        axis
        for axis in payload["axes"]
        if axis["axis_id"] == "uniform_start_excess_over_oracle"
    )
    assert uniform_axis["decision_usable"] is False
    assert uniform_axis["included_family_ids"] == ["social_security"]

    results_path = repo_root / "artifacts" / "portfolio" / "results.json"
    summary_path = repo_root / "artifacts" / "portfolio" / "summary.md"
    assert results_path.exists()
    assert summary_path.exists()
    saved = json.loads(results_path.read_text())
    assert saved["benchmark_id"] == "toy-family-portfolio"
    summary_text = summary_path.read_text()
    assert "Support realism screen: none" in summary_text
    assert "Observed-start runtime shortlist: none" in summary_text
    assert "Uniform-start runtime shortlist: none" in summary_text
    assert "Decision usable: False" in summary_text
