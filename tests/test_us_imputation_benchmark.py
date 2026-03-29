from __future__ import annotations

import json
from pathlib import Path

from microplex_evals.us_imputation_benchmark import (
    build_paper_assets,
    sync_saved_results,
)


def _write_summary(path: Path, *, backend: str, n500_mare: float, n2000_mare: float) -> None:
    path.write_text(
        json.dumps(
            {
                "n500": {
                    "candidate_mare": n500_mare,
                    "baseline_mare": 0.73,
                    "mare_delta": n500_mare - 0.73,
                    "candidate_composite_parity_loss": n500_mare,
                    "baseline_composite_parity_loss": 0.77,
                    "composite_delta": n500_mare - 0.77,
                    "calibration": {
                        "converged": False,
                        "n_loaded_targets": 102,
                        "n_supported_targets": 40,
                        "weight_collapse_suspected": False,
                        "feasibility_filter": {
                            "constraint_drop_share": 0.6,
                            "n_constraints_dropped_total": 62,
                        },
                    },
                    "synthesis_metadata": {
                        "backend": backend,
                        "condition_vars": ["age", "state_fips"],
                    },
                },
                "n2000": {
                    "candidate_mare": n2000_mare,
                    "baseline_mare": 0.73,
                    "mare_delta": n2000_mare - 0.73,
                    "candidate_composite_parity_loss": n2000_mare,
                    "baseline_composite_parity_loss": 0.77,
                    "composite_delta": n2000_mare - 0.77,
                    "calibration": {
                        "converged": False,
                        "n_loaded_targets": 102,
                        "n_supported_targets": 99,
                        "weight_collapse_suspected": False,
                        "feasibility_filter": {
                            "constraint_drop_share": 0.03,
                            "n_constraints_dropped_total": 3,
                        },
                    },
                    "synthesis_metadata": {
                        "backend": backend,
                        "condition_vars": ["age", "state_fips"],
                    },
                },
            },
            indent=2,
        )
        + "\n"
    )


def test_sync_and_build_assets(tmp_path: Path) -> None:
    repo_root = tmp_path
    (repo_root / "pyproject.toml").write_text("[project]\nname='tmp'\nversion='0.0.0'\n")
    (repo_root / "benchmarks/us/imputation").mkdir(parents=True)
    (repo_root / "papers/imputation-benchmark-2026-03/generated/figures").mkdir(
        parents=True
    )
    (repo_root / "artifacts/us/imputation/imputation-benchmark-2026-03/raw").mkdir(
        parents=True
    )
    source_dir = repo_root / "upstream"
    source_dir.mkdir()

    bootstrap_path = source_dir / "bootstrap.json"
    synth_path = source_dir / "synth.json"
    _write_summary(bootstrap_path, backend="bootstrap", n500_mare=0.94, n2000_mare=0.81)
    _write_summary(synth_path, backend="synthesizer", n500_mare=0.89, n2000_mare=0.69)

    config_path = repo_root / "benchmarks/us/imputation/imputation-benchmark-2026-03.toml"
    config_path.write_text(
        """
benchmark_id = "test-benchmark"
question = "Test question"
artifact_root = "artifacts/us/imputation/imputation-benchmark-2026-03"
paper_dir = "papers/imputation-benchmark-2026-03"
headline_metric = "enhanced_cps_native_loss_delta"
headline_surface = "pe_native_broad"
diagnostic_surface = "state_programs_core"
mission_priorities = ["Mission"]
assumptions = ["Assumption"]
open_questions = ["Question"]

[experiment_matrix]
method_families = ["bootstrap", "synthesizer"]
n_synthetic = [500, 2000]
source_mix = ["cps", "puf"]
evaluation_surfaces = ["pe_native_broad", "state_programs_core"]
ranking_metrics = ["enhanced_cps_native_loss_delta"]

[[sources]]
id = "bootstrap"
label = "Bootstrap"
role = "diagnostic"
source_type = "summary_json"
benchmark_surface = "state_programs_core"
headline_eligible = false
method_family = "bootstrap"
source_mix = "cps+puf"
source_path = "upstream/bootstrap.json"
notes = "note"

[[sources]]
id = "synth"
label = "Synth"
role = "diagnostic"
source_type = "summary_json"
benchmark_surface = "state_programs_core"
headline_eligible = false
method_family = "synthesizer"
source_mix = "cps+puf"
source_path = "upstream/synth.json"
notes = "note"
""".strip()
        + "\n"
    )

    sync_manifest = sync_saved_results(config_path)
    assert sync_manifest.exists()

    summary = build_paper_assets(config_path)
    assert summary["best_diagnostic_run"]["method_family"] == "synthesizer"

    derived_dir = repo_root / "artifacts/us/imputation/imputation-benchmark-2026-03/derived"
    assert (derived_dir / "run_summary.csv").exists()
    assert (derived_dir / "benchmark_summary.json").exists()
    assert (
        repo_root
        / "papers/imputation-benchmark-2026-03/generated/figures/support-vs-mare.svg"
    ).exists()
    recommendations = (
        repo_root / "papers/imputation-benchmark-2026-03/generated/recommendations.md"
    ).read_text()
    assert "workflow-seeding diagnosis" in recommendations
