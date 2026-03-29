"""Thin ingestion and paper-asset helpers for the US imputation benchmark."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
import shutil
import subprocess
from dataclasses import dataclass
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from typing import Any

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover
    import tomli as tomllib


DEFAULT_CONFIG = "benchmarks/us/imputation/imputation-benchmark-2026-03.toml"


@dataclass(frozen=True)
class BenchmarkConfig:
    path: Path
    repo_root: Path
    benchmark_id: str
    question: str
    artifact_root: Path
    paper_dir: Path
    headline_metric: str
    headline_surface: str
    diagnostic_surface: str
    mission_priorities: list[str]
    assumptions: list[str]
    open_questions: list[str]
    experiment_matrix: dict[str, Any]
    sources: list[dict[str, Any]]


def _find_repo_root(config_path: Path) -> Path:
    for candidate in [config_path.parent, *config_path.parents]:
        if (candidate / "pyproject.toml").exists():
            return candidate
    raise FileNotFoundError(f"Could not locate repo root for {config_path}")


def _now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _load_toml(path: Path) -> dict[str, Any]:
    with path.open("rb") as handle:
        return tomllib.load(handle)


def _resolve_repo_relative(repo_root: Path, value: str) -> Path:
    path = Path(value)
    if path.is_absolute():
        return path
    return (repo_root / path).resolve()


def load_config(config_path: str | Path = DEFAULT_CONFIG) -> BenchmarkConfig:
    config_path = Path(config_path).resolve()
    payload = _load_toml(config_path)
    repo_root = _find_repo_root(config_path)
    return BenchmarkConfig(
        path=config_path,
        repo_root=repo_root,
        benchmark_id=payload["benchmark_id"],
        question=payload["question"],
        artifact_root=_resolve_repo_relative(repo_root, payload["artifact_root"]),
        paper_dir=_resolve_repo_relative(repo_root, payload["paper_dir"]),
        headline_metric=payload["headline_metric"],
        headline_surface=payload["headline_surface"],
        diagnostic_surface=payload["diagnostic_surface"],
        mission_priorities=list(payload.get("mission_priorities", [])),
        assumptions=list(payload.get("assumptions", [])),
        open_questions=list(payload.get("open_questions", [])),
        experiment_matrix=dict(payload.get("experiment_matrix", {})),
        sources=list(payload.get("sources", [])),
    )


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sync_saved_results(config_path: str | Path = DEFAULT_CONFIG) -> Path:
    config = load_config(config_path)
    raw_dir = config.artifact_root / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    sync_manifest_path = config.artifact_root / "sync_manifest.json"

    manifest_sources: list[dict[str, Any]] = []
    for source in config.sources:
        source_path = _resolve_repo_relative(config.repo_root, source["source_path"])
        if not source_path.exists():
            raise FileNotFoundError(f"Missing configured source artifact: {source_path}")
        suffix = source_path.suffix or ".json"
        copied_name = f"{source['id']}{suffix}"
        copied_path = raw_dir / copied_name
        shutil.copy2(source_path, copied_path)
        manifest_sources.append(
            {
                **source,
                "source_path": str(source_path),
                "copied_path": str(copied_path.relative_to(config.repo_root)),
                "sha256": _sha256(copied_path),
            }
        )

    manifest = {
        "benchmark_id": config.benchmark_id,
        "generated_at": _now_iso(),
        "config_path": str(config.path.relative_to(config.repo_root)),
        "sources": manifest_sources,
    }
    sync_manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
    return sync_manifest_path


def _parse_n_synthetic(run_key: str) -> int | None:
    match = re.search(r"(\d+)", run_key)
    if match is None:
        return None
    return int(match.group(1))


def _safe_div(numerator: float | int | None, denominator: float | int | None) -> float | None:
    if numerator is None or denominator in (None, 0):
        return None
    return float(numerator) / float(denominator)


def _format_float(value: float | None, digits: int = 4) -> str:
    if value is None:
        return "n/a"
    return f"{value:.{digits}f}"


def _format_pct(value: float | None, digits: int = 1) -> str:
    if value is None:
        return "n/a"
    return f"{value * 100:.{digits}f}%"


def _load_sync_manifest(config: BenchmarkConfig) -> dict[str, Any]:
    path = config.artifact_root / "sync_manifest.json"
    if not path.exists():
        sync_saved_results(config.path)
    return json.loads(path.read_text())


def _build_rows(config: BenchmarkConfig, sync_manifest: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for source in sync_manifest["sources"]:
        copied_path = config.repo_root / source["copied_path"]
        payload = json.loads(copied_path.read_text())
        for run_key, run_payload in payload.items():
            if not isinstance(run_payload, dict):
                continue
            calibration = run_payload.get("calibration", {})
            feasibility = calibration.get("feasibility_filter", {})
            synthesis_metadata = run_payload.get("synthesis_metadata", {})
            n_loaded_targets = calibration.get("n_loaded_targets")
            n_supported_targets = calibration.get("n_supported_targets")
            row = {
                "source_id": source["id"],
                "label": source["label"],
                "role": source["role"],
                "benchmark_surface": source["benchmark_surface"],
                "headline_eligible": bool(source.get("headline_eligible", False)),
                "method_family": source.get("method_family")
                or synthesis_metadata.get("backend")
                or "unknown",
                "source_mix": source.get("source_mix", "n/a"),
                "run_key": run_key,
                "n_synthetic": _parse_n_synthetic(run_key),
                "candidate_mare": run_payload.get("candidate_mare"),
                "baseline_mare": run_payload.get("baseline_mare"),
                "mare_delta": run_payload.get("mare_delta"),
                "candidate_composite_parity_loss": run_payload.get(
                    "candidate_composite_parity_loss"
                ),
                "baseline_composite_parity_loss": run_payload.get(
                    "baseline_composite_parity_loss"
                ),
                "composite_delta": run_payload.get("composite_delta"),
                "headline_metric": run_payload.get(config.headline_metric),
                "n_loaded_targets": n_loaded_targets,
                "n_supported_targets": n_supported_targets,
                "support_share": _safe_div(n_supported_targets, n_loaded_targets),
                "constraint_drop_share": feasibility.get("constraint_drop_share"),
                "dropped_constraints": feasibility.get("n_constraints_dropped_total"),
                "converged": calibration.get("converged"),
                "weight_collapse_suspected": calibration.get(
                    "weight_collapse_suspected"
                ),
                "condition_vars": list(synthesis_metadata.get("condition_vars", [])),
                "notes": source.get("notes", ""),
                "source_path": source["source_path"],
                "copied_path": source["copied_path"],
            }
            rows.append(row)
    rows.sort(
        key=lambda row: (
            row["benchmark_surface"],
            row["n_synthetic"] or 0,
            row["method_family"],
        )
    )
    return rows


def _select_best_diagnostic_row(rows: list[dict[str, Any]]) -> dict[str, Any] | None:
    diagnostic_rows = [row for row in rows if row["benchmark_surface"]]
    if not diagnostic_rows:
        return None
    return min(
        diagnostic_rows,
        key=lambda row: (
            row["candidate_composite_parity_loss"]
            if row["candidate_composite_parity_loss"] is not None
            else math.inf,
            row["candidate_mare"] if row["candidate_mare"] is not None else math.inf,
            -float(row["support_share"] or 0.0),
        ),
    )


def _select_best_headline_row(
    rows: list[dict[str, Any]], headline_surface: str
) -> dict[str, Any] | None:
    headline_rows = [
        row
        for row in rows
        if row["headline_eligible"] and row["benchmark_surface"] == headline_surface
    ]
    if not headline_rows:
        return None
    return min(
        headline_rows,
        key=lambda row: row["headline_metric"] if row["headline_metric"] is not None else math.inf,
    )


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n")


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("")
        return
    fieldnames = [
        "source_id",
        "label",
        "role",
        "benchmark_surface",
        "headline_eligible",
        "method_family",
        "source_mix",
        "run_key",
        "n_synthetic",
        "candidate_mare",
        "baseline_mare",
        "mare_delta",
        "candidate_composite_parity_loss",
        "baseline_composite_parity_loss",
        "composite_delta",
        "headline_metric",
        "n_loaded_targets",
        "n_supported_targets",
        "support_share",
        "constraint_drop_share",
        "dropped_constraints",
        "converged",
        "weight_collapse_suspected",
        "condition_vars",
        "notes",
        "source_path",
        "copied_path",
    ]
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {
                    **row,
                    "condition_vars": "|".join(row["condition_vars"]),
                }
            )


def _build_current_status_md(
    summary: dict[str, Any], config: BenchmarkConfig
) -> str:
    best_headline = summary.get("best_headline_run")
    best_diagnostic = summary.get("best_diagnostic_run")
    lines = []
    lines.append(
        "The current synced evidence does not yet include a headline-ready "
        f"`{config.headline_surface}` bundle with `{config.headline_metric}`."
    )
    lines.append(
        "This paper workspace therefore renders from diagnostic evidence while "
        "preserving the intended mission framing."
    )
    if best_diagnostic is not None:
        lines.append("")
        lines.append(
            f"The strongest current diagnostic run is `{best_diagnostic['method_family']}` "
            f"at `n={best_diagnostic['n_synthetic']}`: candidate composite "
            f"`{_format_float(best_diagnostic['candidate_composite_parity_loss'])}` versus "
            f"baseline `{_format_float(best_diagnostic['baseline_composite_parity_loss'])}`, "
            f"candidate MARE `{_format_float(best_diagnostic['candidate_mare'])}` versus "
            f"baseline `{_format_float(best_diagnostic['baseline_mare'])}`, and support "
            f"`{best_diagnostic['n_supported_targets']}/{best_diagnostic['n_loaded_targets']}` "
            f"(`{_format_pct(best_diagnostic['support_share'])}`)."
        )
    if best_headline is not None:
        lines.append("")
        lines.append(
            f"The current best headline row is `{best_headline['method_family']}` "
            f"with `{config.headline_metric}={_format_float(best_headline['headline_metric'])}`."
        )
    return "\n".join(lines) + "\n"


def _build_source_evidence_md(sync_manifest: dict[str, Any]) -> str:
    header = "| Source | Role | Surface | Repo-local copy | Upstream source |\n| --- | --- | --- | --- | --- |\n"
    rows = []
    for source in sync_manifest["sources"]:
        rows.append(
            "| "
            + " | ".join(
                [
                    source["label"],
                    source["role"],
                    source["benchmark_surface"],
                    f"`{source['copied_path']}`",
                    f"`{source['source_path']}`",
                ]
            )
            + " |"
        )
    return header + "\n".join(rows) + "\n"


def _build_method_comparison_md(rows: list[dict[str, Any]]) -> str:
    header = (
        "| Method | n_synthetic | Candidate MARE | Baseline MARE | Candidate composite | "
        "Baseline composite | Supported targets | Feasibility drops |\n"
        "| --- | --- | --- | --- | --- | --- | --- | --- |\n"
    )
    body = []
    for row in rows:
        body.append(
            "| "
            + " | ".join(
                [
                    row["method_family"],
                    str(row["n_synthetic"] or "n/a"),
                    _format_float(row["candidate_mare"]),
                    _format_float(row["baseline_mare"]),
                    _format_float(row["candidate_composite_parity_loss"]),
                    _format_float(row["baseline_composite_parity_loss"]),
                    f"{row['n_supported_targets']}/{row['n_loaded_targets']} ({_format_pct(row['support_share'])})",
                    f"{row['dropped_constraints']} ({_format_pct(row['constraint_drop_share'])})",
                ]
            )
            + " |"
        )
    return header + "\n".join(body) + "\n"


def _build_experiment_matrix_md(config: BenchmarkConfig) -> str:
    matrix = config.experiment_matrix
    header = "| Axis | Planned values |\n| --- | --- |\n"
    rows = []
    for key in [
        "method_families",
        "n_synthetic",
        "source_mix",
        "evaluation_surfaces",
        "ranking_metrics",
    ]:
        values = matrix.get(key, [])
        joined = ", ".join(str(value) for value in values)
        rows.append(f"| `{key}` | {joined} |")
    return header + "\n".join(rows) + "\n"


def _build_open_questions_md(config: BenchmarkConfig) -> str:
    return "\n".join(f"- {question}" for question in config.open_questions) + "\n"


def _build_recommendations_md(
    rows: list[dict[str, Any]], summary: dict[str, Any], config: BenchmarkConfig
) -> str:
    best_diagnostic = summary.get("best_diagnostic_run")
    low_support_rows = [
        row for row in rows if row["support_share"] is not None and row["support_share"] < 0.8
    ]
    lines = []
    lines.append(
        "The current evidence base should be treated as workflow-seeding diagnosis, not as a final headline benchmark."
    )
    lines.append(
        f"No synced row currently supports the intended `{config.headline_surface}` mission surface with "
        f"`{config.headline_metric}`, so the paper should avoid a broad \"beats baseline\" claim."
    )
    if best_diagnostic is not None:
        lines.append(
            f"The best current diagnostic candidate is `{best_diagnostic['method_family']}` at "
            f"`n={best_diagnostic['n_synthetic']}`. It improves composite parity loss to "
            f"`{_format_float(best_diagnostic['candidate_composite_parity_loss'])}` against a baseline "
            f"`{_format_float(best_diagnostic['baseline_composite_parity_loss'])}` and improves MARE to "
            f"`{_format_float(best_diagnostic['candidate_mare'])}` against "
            f"`{_format_float(best_diagnostic['baseline_mare'])}` while supporting "
            f"`{best_diagnostic['n_supported_targets']}/{best_diagnostic['n_loaded_targets']}` targets."
        )
    if low_support_rows:
        examples = ", ".join(
            f"{row['method_family']} n={row['n_synthetic']} ({_format_pct(row['support_share'])} support)"
            for row in low_support_rows
        )
        lines.append(
            "Coverage and support need to remain first-class outcomes. Low-support rows are currently: "
            + examples
            + "."
        )
    lines.append(
        "The next paper-grade refresh should prioritize saved broad bundles with explicit PE-native scores, "
        "a stated convergence/feasibility credibility bar, and common-target comparison discipline."
    )
    lines.append(
        "State-program slices should remain in the paper as diagnosis for microdata support coverage and "
        "calibration feasibility, not as a substitute for mission-level evidence."
    )
    return "\n\n".join(lines) + "\n"


def _color_for_method(method_family: str) -> str:
    if method_family == "bootstrap":
        return "#1f77b4"
    if method_family == "synthesizer":
        return "#d62728"
    return "#555555"


def _write_support_vs_mare_svg(rows: list[dict[str, Any]], output_path: Path) -> None:
    width = 760
    height = 420
    left = 72
    right = 24
    top = 24
    bottom = 56
    plot_width = width - left - right
    plot_height = height - top - bottom

    xs = [row["support_share"] for row in rows if row["support_share"] is not None]
    ys = [row["candidate_mare"] for row in rows if row["candidate_mare"] is not None]
    baseline_values = [row["baseline_mare"] for row in rows if row["baseline_mare"] is not None]
    if not xs or not ys:
        output_path.write_text("<svg xmlns='http://www.w3.org/2000/svg'></svg>\n")
        return
    min_x = min(0.0, min(xs) - 0.05)
    max_x = max(1.0, max(xs) + 0.02)
    min_y = min(min(ys), *(baseline_values or ys)) - 0.05
    max_y = max(max(ys), *(baseline_values or ys)) + 0.05

    def scale_x(value: float) -> float:
        return left + ((value - min_x) / (max_x - min_x)) * plot_width

    def scale_y(value: float) -> float:
        return top + plot_height - ((value - min_y) / (max_y - min_y)) * plot_height

    svg = [
        f"<svg xmlns='http://www.w3.org/2000/svg' width='{width}' height='{height}' viewBox='0 0 {width} {height}'>",
        "<style>text{font-family:Arial,sans-serif;font-size:12px;fill:#222} .axis{stroke:#444;stroke-width:1.2} .grid{stroke:#ddd;stroke-width:1} .label{font-size:11px}</style>",
        f"<rect x='0' y='0' width='{width}' height='{height}' fill='white'/>",
    ]

    for step in range(6):
        y_value = min_y + ((max_y - min_y) / 5) * step
        y = scale_y(y_value)
        svg.append(f"<line class='grid' x1='{left}' y1='{y:.2f}' x2='{width - right}' y2='{y:.2f}'/>")
        svg.append(f"<text x='{left - 10}' y='{y + 4:.2f}' text-anchor='end'>{escape(_format_float(y_value, 2))}</text>")

    for step in range(6):
        x_value = min_x + ((max_x - min_x) / 5) * step
        x = scale_x(x_value)
        svg.append(f"<line class='grid' x1='{x:.2f}' y1='{top}' x2='{x:.2f}' y2='{top + plot_height}'/>")
        svg.append(f"<text x='{x:.2f}' y='{height - 20}' text-anchor='middle'>{escape(_format_pct(x_value, 0))}</text>")

    svg.append(f"<line class='axis' x1='{left}' y1='{top + plot_height}' x2='{width - right}' y2='{top + plot_height}'/>")
    svg.append(f"<line class='axis' x1='{left}' y1='{top}' x2='{left}' y2='{top + plot_height}'/>")
    svg.append(f"<text x='{left + plot_width / 2:.2f}' y='{height - 4}' text-anchor='middle'>Supported target share</text>")
    svg.append(f"<text x='18' y='{top + plot_height / 2:.2f}' transform='rotate(-90 18 {top + plot_height / 2:.2f})' text-anchor='middle'>Candidate MARE</text>")

    if baseline_values:
        baseline = baseline_values[0]
        y = scale_y(baseline)
        svg.append(
            f"<line x1='{left}' y1='{y:.2f}' x2='{width - right}' y2='{y:.2f}' stroke='#666' stroke-dasharray='6 4'/>"
        )
        svg.append(
            f"<text x='{width - right - 4}' y='{y - 6:.2f}' text-anchor='end' class='label'>Baseline MARE {escape(_format_float(baseline))}</text>"
        )

    for row in rows:
        if row["support_share"] is None or row["candidate_mare"] is None:
            continue
        x = scale_x(row["support_share"])
        y = scale_y(row["candidate_mare"])
        color = _color_for_method(row["method_family"])
        label = f"{row['method_family']} n={row['n_synthetic']}"
        svg.append(f"<circle cx='{x:.2f}' cy='{y:.2f}' r='6' fill='{color}' opacity='0.9'/>")
        svg.append(f"<text x='{x + 10:.2f}' y='{y - 8:.2f}' class='label'>{escape(label)}</text>")

    svg.append("</svg>")
    output_path.write_text("\n".join(svg) + "\n")


def _write_composite_delta_svg(rows: list[dict[str, Any]], output_path: Path) -> None:
    width = 760
    height = 420
    left = 72
    right = 24
    top = 24
    bottom = 72
    plot_width = width - left - right
    plot_height = height - top - bottom
    deltas = [row["composite_delta"] for row in rows if row["composite_delta"] is not None]
    if not deltas:
        output_path.write_text("<svg xmlns='http://www.w3.org/2000/svg'></svg>\n")
        return

    min_y = min(min(deltas), 0.0) - 0.05
    max_y = max(max(deltas), 0.0) + 0.05

    def scale_y(value: float) -> float:
        return top + plot_height - ((value - min_y) / (max_y - min_y)) * plot_height

    zero_y = scale_y(0.0)
    bar_width = plot_width / max(len(rows), 1) * 0.55
    gap = plot_width / max(len(rows), 1)

    svg = [
        f"<svg xmlns='http://www.w3.org/2000/svg' width='{width}' height='{height}' viewBox='0 0 {width} {height}'>",
        "<style>text{font-family:Arial,sans-serif;font-size:12px;fill:#222} .axis{stroke:#444;stroke-width:1.2} .grid{stroke:#ddd;stroke-width:1} .label{font-size:11px}</style>",
        f"<rect x='0' y='0' width='{width}' height='{height}' fill='white'/>",
    ]

    for step in range(5):
        y_value = min_y + ((max_y - min_y) / 4) * step
        y = scale_y(y_value)
        svg.append(f"<line class='grid' x1='{left}' y1='{y:.2f}' x2='{width - right}' y2='{y:.2f}'/>")
        svg.append(f"<text x='{left - 10}' y='{y + 4:.2f}' text-anchor='end'>{escape(_format_float(y_value, 2))}</text>")

    svg.append(f"<line class='axis' x1='{left}' y1='{zero_y:.2f}' x2='{width - right}' y2='{zero_y:.2f}'/>")
    svg.append(f"<line class='axis' x1='{left}' y1='{top}' x2='{left}' y2='{top + plot_height}'/>")
    svg.append(f"<text x='18' y='{top + plot_height / 2:.2f}' transform='rotate(-90 18 {top + plot_height / 2:.2f})' text-anchor='middle'>Candidate - baseline composite loss</text>")

    for index, row in enumerate(rows):
        delta = row["composite_delta"]
        if delta is None:
            continue
        x = left + gap * (index + 0.5)
        y = scale_y(delta)
        height_px = abs(zero_y - y)
        color = _color_for_method(row["method_family"])
        rect_y = min(y, zero_y)
        svg.append(
            f"<rect x='{x - bar_width / 2:.2f}' y='{rect_y:.2f}' width='{bar_width:.2f}' height='{height_px:.2f}' fill='{color}' opacity='0.88'/>"
        )
        label = f"{row['method_family']}\\nn={row['n_synthetic']}"
        for offset, text in enumerate(label.split("\\n")):
            svg.append(
                f"<text x='{x:.2f}' y='{height - 34 + offset * 12}' text-anchor='middle' class='label'>{escape(text)}</text>"
            )

    svg.append("</svg>")
    output_path.write_text("\n".join(svg) + "\n")


def build_paper_assets(config_path: str | Path = DEFAULT_CONFIG) -> dict[str, Any]:
    config = load_config(config_path)
    sync_manifest = _load_sync_manifest(config)
    rows = _build_rows(config, sync_manifest)
    best_headline = _select_best_headline_row(rows, config.headline_surface)
    best_diagnostic = _select_best_diagnostic_row(rows)

    summary = {
        "benchmark_id": config.benchmark_id,
        "question": config.question,
        "generated_at": _now_iso(),
        "headline_metric": config.headline_metric,
        "headline_surface": config.headline_surface,
        "best_headline_run": best_headline,
        "best_diagnostic_run": best_diagnostic,
        "rows": rows,
    }

    derived_dir = config.artifact_root / "derived"
    generated_dir = config.paper_dir / "generated"
    figures_dir = generated_dir / "figures"
    derived_dir.mkdir(parents=True, exist_ok=True)
    figures_dir.mkdir(parents=True, exist_ok=True)

    _write_json(derived_dir / "benchmark_summary.json", summary)
    _write_json(derived_dir / "run_summary.json", rows)
    _write_csv(derived_dir / "run_summary.csv", rows)

    (generated_dir / "current-status.md").write_text(
        _build_current_status_md(summary, config)
    )
    (generated_dir / "source-evidence.md").write_text(
        _build_source_evidence_md(sync_manifest)
    )
    (generated_dir / "method-comparison.md").write_text(
        _build_method_comparison_md(rows)
    )
    (generated_dir / "recommendations.md").write_text(
        _build_recommendations_md(rows, summary, config)
    )
    (generated_dir / "experiment-matrix.md").write_text(
        _build_experiment_matrix_md(config)
    )
    (generated_dir / "open-questions.md").write_text(
        _build_open_questions_md(config)
    )

    _write_support_vs_mare_svg(rows, figures_dir / "support-vs-mare.svg")
    _write_composite_delta_svg(rows, figures_dir / "composite-delta.svg")

    return summary


def render_paper(config_path: str | Path = DEFAULT_CONFIG) -> Path:
    config = load_config(config_path)
    sync_saved_results(config.path)
    build_paper_assets(config.path)
    paper_path = config.paper_dir / "index.qmd"
    subprocess.run(
        ["quarto", "render", str(paper_path)],
        cwd=config.repo_root,
        check=True,
    )
    return config.paper_dir / "rendered" / "index.html"


def _parser(description: str) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    return parser


def main_sync(argv: list[str] | None = None) -> None:
    args = _parser("Sync configured US imputation artifacts into repo-local evidence.").parse_args(argv)
    path = sync_saved_results(args.config)
    print(path)


def main_build(argv: list[str] | None = None) -> None:
    args = _parser("Build derived CSV/JSON tables and paper assets for the US imputation paper.").parse_args(argv)
    summary = build_paper_assets(args.config)
    print(json.dumps(summary["best_diagnostic_run"], indent=2))


def main_render(argv: list[str] | None = None) -> None:
    args = _parser("Sync evidence, build paper assets, and render the US imputation paper.").parse_args(argv)
    output_path = render_paper(args.config)
    print(output_path)


if __name__ == "__main__":  # pragma: no cover
    main_render()

