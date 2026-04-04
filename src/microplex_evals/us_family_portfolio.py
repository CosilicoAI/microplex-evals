"""Cross-family portfolio summary for US decomposable-family benchmarks."""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from statistics import median
from typing import Any

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover
    import tomli as tomllib


DEFAULT_CONFIG = "benchmarks/us/imputation/family-portfolio-2026-04.toml"


@dataclass(frozen=True)
class FamilyPortfolioSourceConfig:
    source_id: str
    results_path: Path


@dataclass(frozen=True)
class FamilyPortfolioConfig:
    path: Path
    repo_root: Path
    benchmark_id: str
    question: str
    artifact_root: Path
    review_doc: Path
    assumptions: list[str]
    open_questions: list[str]
    incumbent_method: str
    min_family_wins: int
    min_admissible_families: int
    max_oracle_post_error: float
    min_mean_abs_relative_weight_change: float
    default_sources: list[str]
    sources: dict[str, FamilyPortfolioSourceConfig]


@dataclass(frozen=True)
class AxisSpec:
    axis_id: str
    title: str
    metric_key: str
    reweight_mode: str | None = None
    requires_admissibility: bool = False


AXES = (
    AxisSpec(
        axis_id="record_realism",
        title="Pre-reweight realism",
        metric_key="mean_component_total_relative_error",
    ),
    AxisSpec(
        axis_id="support_realism",
        title="Pre-reweight support realism",
        metric_key="mean_component_support_relative_error",
    ),
    AxisSpec(
        axis_id="observed_start_excess_over_oracle",
        title="Observed-start excess-over-oracle",
        metric_key="post_reweight_mean_component_total_error_excess_over_oracle",
        reweight_mode="observed",
        requires_admissibility=True,
    ),
    AxisSpec(
        axis_id="uniform_start_excess_over_oracle",
        title="Uniform-start excess-over-oracle",
        metric_key="post_reweight_mean_component_total_error_excess_over_oracle",
        reweight_mode="uniform",
        requires_admissibility=True,
    ),
)


def _find_repo_root(config_path: Path) -> Path:
    for candidate in [config_path.parent, *config_path.parents]:
        if (candidate / "pyproject.toml").exists():
            return candidate
    raise FileNotFoundError(f"Could not locate repo root for {config_path}")


def _resolve_repo_relative(repo_root: Path, value: str) -> Path:
    path = Path(value)
    if path.is_absolute():
        return path
    return (repo_root / path).resolve()


def _load_toml(path: Path) -> dict[str, Any]:
    with path.open("rb") as handle:
        return tomllib.load(handle)


def _now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def load_config(config_path: str | Path = DEFAULT_CONFIG) -> FamilyPortfolioConfig:
    config_path = Path(config_path).resolve()
    payload = _load_toml(config_path)
    repo_root = _find_repo_root(config_path)
    sources_payload = payload["sources"]
    sources = {
        source_id: FamilyPortfolioSourceConfig(
            source_id=source_id,
            results_path=_resolve_repo_relative(repo_root, source_payload["results_path"]),
        )
        for source_id, source_payload in sources_payload.items()
    }
    admissibility_payload = payload.get("admissibility", {})
    return FamilyPortfolioConfig(
        path=config_path,
        repo_root=repo_root,
        benchmark_id=str(payload["benchmark_id"]),
        question=str(payload["question"]),
        artifact_root=_resolve_repo_relative(repo_root, payload["artifact_root"]),
        review_doc=_resolve_repo_relative(repo_root, payload["review_doc"]),
        assumptions=list(payload.get("assumptions", [])),
        open_questions=list(payload.get("open_questions", [])),
        incumbent_method=str(payload.get("incumbent_method", "qrf")),
        min_family_wins=int(payload.get("min_family_wins", 2)),
        min_admissible_families=int(payload.get("min_admissible_families", 2)),
        max_oracle_post_error=float(
            admissibility_payload.get(
                "max_oracle_post_reweight_mean_component_total_relative_error",
                1.0,
            )
        ),
        min_mean_abs_relative_weight_change=float(
            admissibility_payload.get("min_mean_abs_relative_weight_change", 0.01)
        ),
        default_sources=list(payload.get("default_sources", list(sources))),
        sources=sources,
    )


def _load_source_payloads(
    config: FamilyPortfolioConfig,
    *,
    sources: list[str] | None = None,
) -> list[dict[str, Any]]:
    selected_sources = sources or config.default_sources
    payloads: list[dict[str, Any]] = []
    for source_id in selected_sources:
        source = config.sources[source_id]
        payload = json.loads(source.results_path.read_text())
        payloads.append(
            {
                "source_id": source_id,
                "results_path": str(source.results_path.relative_to(config.repo_root)),
                "payload": payload,
            }
        )
    return payloads


def build_plan(
    config: FamilyPortfolioConfig,
    *,
    sources: list[str] | None = None,
) -> dict[str, Any]:
    payloads = _load_source_payloads(config, sources=sources)
    family_sources: list[dict[str, Any]] = []
    for source_payload in payloads:
        payload = source_payload["payload"]
        for family in payload["families"]:
            family_sources.append(
                {
                    "source_id": source_payload["source_id"],
                    "results_path": source_payload["results_path"],
                    "benchmark_id": payload["benchmark_id"],
                    "family_id": family["family_id"],
                    "reweight_initial_weight_modes": payload.get(
                        "reweight_initial_weight_modes", []
                    ),
                }
            )
    return {
        "benchmark_id": config.benchmark_id,
        "question": config.question,
        "artifact_root": str(config.artifact_root),
        "review_doc": str(config.review_doc),
        "incumbent_method": config.incumbent_method,
        "min_family_wins": config.min_family_wins,
        "min_admissible_families": config.min_admissible_families,
        "admissibility": {
            "max_oracle_post_reweight_mean_component_total_relative_error": config.max_oracle_post_error,
            "min_mean_abs_relative_weight_change": config.min_mean_abs_relative_weight_change,
        },
        "sources": family_sources,
        "generated_at": _now_iso(),
    }


def write_plan_artifacts(
    plan: dict[str, Any],
    config: FamilyPortfolioConfig,
) -> tuple[Path, Path]:
    config.artifact_root.mkdir(parents=True, exist_ok=True)
    plan_json = config.artifact_root / "plan.json"
    plan_md = config.artifact_root / "plan.md"
    plan_json.write_text(json.dumps(plan, indent=2) + "\n")
    lines = [
        f"# {config.benchmark_id}",
        "",
        config.question,
        "",
        "## Decision Rule",
        "",
        f"- Incumbent method: {config.incumbent_method}",
        f"- Min family wins: {config.min_family_wins}",
        f"- Min admissible families: {config.min_admissible_families}",
        f"- Max oracle post error for admissibility: {config.max_oracle_post_error}",
        f"- Min mean abs relative weight change for admissibility: {config.min_mean_abs_relative_weight_change}",
        "",
        "## Source Benchmarks",
        "",
    ]
    for source in plan["sources"]:
        lines.extend(
            [
                f"### {source['family_id']}",
                "",
                f"- Source benchmark: {source['benchmark_id']}",
                f"- Results path: {source['results_path']}",
                f"- Reweight starts: {', '.join(source['reweight_initial_weight_modes'])}",
                "",
            ]
        )
    plan_md.write_text("\n".join(lines).rstrip() + "\n")
    return plan_json, plan_md


def _axis_admissibility(
    mode_payload: dict[str, Any],
    config: FamilyPortfolioConfig,
) -> tuple[bool, str]:
    oracle_post = mode_payload.get("oracle_post_reweight_mean_component_total_relative_error")
    movement = mode_payload.get("mean_abs_relative_weight_change")
    if oracle_post is None or movement is None:
        return False, "missing oracle or movement"
    if movement < config.min_mean_abs_relative_weight_change:
        return False, "weight movement below threshold"
    if oracle_post > config.max_oracle_post_error:
        return False, "oracle post error above threshold"
    return True, "admissible"


def _sorted_methods(mode_payload: dict[str, Any], metric_key: str) -> list[tuple[str, float]]:
    scored = [
        (method_name, method_payload.get(metric_key))
        for method_name, method_payload in mode_payload["methods"].items()
        if method_payload.get(metric_key) is not None
    ]
    scored.sort(key=lambda item: item[1])
    return scored


def _family_axis_payload(
    family_payload: dict[str, Any],
    axis: AxisSpec,
    config: FamilyPortfolioConfig,
) -> dict[str, Any]:
    if axis.reweight_mode is None:
        mode_payload = family_payload
        admissible = True
        admissibility_reason = "always admissible"
        oracle_post = None
        movement = None
    else:
        mode_payload = family_payload["reweight_mode_results"][axis.reweight_mode]
        admissible, admissibility_reason = _axis_admissibility(mode_payload, config)
        oracle_post = mode_payload.get(
            "oracle_post_reweight_mean_component_total_relative_error"
        )
        movement = mode_payload.get("mean_abs_relative_weight_change")
    scored_methods = _sorted_methods(mode_payload, axis.metric_key)
    winner = scored_methods[0][0] if scored_methods else None
    methods = {method_name: score for method_name, score in scored_methods}
    return {
        "family_id": family_payload["family_id"],
        "reweight_mode": axis.reweight_mode,
        "admissible": admissible,
        "admissibility_reason": admissibility_reason,
        "oracle_post_reweight_mean_component_total_relative_error": oracle_post,
        "mean_abs_relative_weight_change": movement,
        "methods": methods,
        "winner": winner,
    }


def _axis_summary(
    axis: AxisSpec,
    family_axis_payloads: list[dict[str, Any]],
    config: FamilyPortfolioConfig,
) -> dict[str, Any]:
    included_families = [
        family_payload
        for family_payload in family_axis_payloads
        if not axis.requires_admissibility or family_payload["admissible"]
    ]
    all_methods = sorted(
        {
            method_name
            for family_payload in family_axis_payloads
            for method_name in family_payload["methods"]
        }
    )
    method_summaries = []
    for method_name in all_methods:
        family_scores = {
            family_payload["family_id"]: family_payload["methods"][method_name]
            for family_payload in included_families
            if method_name in family_payload["methods"]
        }
        if not family_scores:
            continue
        wins = sum(
            1
            for family_payload in included_families
            if family_payload.get("winner") == method_name
        )
        incumbent_scores = {
            family_payload["family_id"]: family_payload["methods"].get(config.incumbent_method)
            for family_payload in included_families
        }
        better_than_incumbent = sum(
            1
            for family_id, score in family_scores.items()
            if method_name != config.incumbent_method
            and incumbent_scores.get(family_id) is not None
            and score < incumbent_scores[family_id]
        )
        worse_than_incumbent = sum(
            1
            for family_id, score in family_scores.items()
            if method_name != config.incumbent_method
            and incumbent_scores.get(family_id) is not None
            and score > incumbent_scores[family_id]
        )
        scores = list(family_scores.values())
        method_summaries.append(
            {
                "method": method_name,
                "family_scores": family_scores,
                "median_score": float(median(scores)),
                "worst_score": float(max(scores)),
                "win_count": wins,
                "families_count": len(family_scores),
                "better_than_incumbent_count": better_than_incumbent,
                "worse_than_incumbent_count": worse_than_incumbent,
            }
        )
    method_summaries.sort(
        key=lambda item: (
            item["median_score"],
            item["worst_score"],
            -item["win_count"],
        )
    )
    return {
        "axis_id": axis.axis_id,
        "title": axis.title,
        "requires_admissibility": axis.requires_admissibility,
        "decision_usable": (
            len(included_families) >= config.min_admissible_families
            if axis.requires_admissibility
            else True
        ),
        "included_family_ids": [family_payload["family_id"] for family_payload in included_families],
        "family_results": family_axis_payloads,
        "method_summaries": method_summaries,
    }


def _portfolio_shortlists(
    axis_summaries: dict[str, dict[str, Any]],
    config: FamilyPortfolioConfig,
) -> dict[str, list[str]]:
    record_axis = axis_summaries["record_realism"]
    support_axis = axis_summaries["support_realism"]
    observed_axis = axis_summaries["observed_start_excess_over_oracle"]
    uniform_axis = axis_summaries["uniform_start_excess_over_oracle"]

    record_passers = {
        summary["method"]
        for summary in record_axis["method_summaries"]
        if summary["method"] != config.incumbent_method
        and summary["better_than_incumbent_count"] >= config.min_family_wins
    }
    support_passers = {
        summary["method"]
        for summary in support_axis["method_summaries"]
        if summary["method"] != config.incumbent_method
        and summary["better_than_incumbent_count"] >= config.min_family_wins
    }

    observed_shortlist = [
        summary["method"]
        for summary in observed_axis["method_summaries"]
        if summary["method"] in record_passers
        and summary["method"] in support_passers
        and observed_axis["decision_usable"]
        and summary["better_than_incumbent_count"] >= config.min_family_wins
    ]
    uniform_shortlist = [
        summary["method"]
        for summary in uniform_axis["method_summaries"]
        if summary["method"] in record_passers
        and summary["method"] in support_passers
        and uniform_axis["decision_usable"]
        and summary["better_than_incumbent_count"] >= config.min_family_wins
    ]
    return {
        "record_realism_screen": sorted(record_passers),
        "support_realism_screen": sorted(support_passers),
        "observed_start_runtime_shortlist": observed_shortlist,
        "uniform_start_runtime_shortlist": uniform_shortlist,
    }


def write_benchmark_artifacts(
    payload: dict[str, Any],
    config: FamilyPortfolioConfig,
) -> tuple[Path, Path]:
    config.artifact_root.mkdir(parents=True, exist_ok=True)
    results_path = config.artifact_root / "results.json"
    summary_path = config.artifact_root / "summary.md"
    results_path.write_text(json.dumps(payload, indent=2) + "\n")

    lines = [
        f"# {config.benchmark_id}",
        "",
        config.question,
        "",
        "## Decision Rule",
        "",
        f"- Incumbent: `{config.incumbent_method}`",
        f"- Record realism screen: beat incumbent in at least `{config.min_family_wins}` families",
        f"- Support realism screen: beat incumbent in at least `{config.min_family_wins}` families",
        f"- Downstream screen: beat incumbent in at least `{config.min_family_wins}` admissible families",
        f"- Min admissible families for downstream promotion: `{config.min_admissible_families}`",
        f"- Admissibility thresholds: oracle post error `<= {config.max_oracle_post_error:.3f}`, mean abs relative weight change `>= {config.min_mean_abs_relative_weight_change:.3f}`",
        "",
        "## Shortlists",
        "",
        f"- Record realism screen: {', '.join(payload['shortlists']['record_realism_screen']) or 'none'}",
        f"- Support realism screen: {', '.join(payload['shortlists']['support_realism_screen']) or 'none'}",
        f"- Observed-start runtime shortlist: {', '.join(payload['shortlists']['observed_start_runtime_shortlist']) or 'none'}",
        f"- Uniform-start runtime shortlist: {', '.join(payload['shortlists']['uniform_start_runtime_shortlist']) or 'none'}",
        "",
        "## Axis Summaries",
        "",
    ]
    for axis in payload["axes"]:
        lines.append(f"### {axis['title']}")
        lines.append("")
        lines.append(
            f"- Included families: {', '.join(axis['included_family_ids']) or 'none'}"
        )
        if axis["requires_admissibility"]:
            lines.append(f"- Decision usable: {axis['decision_usable']}")
        lines.append("")
        lines.append("Median-score ranking:")
        lines.append("")
        for method_summary in axis["method_summaries"]:
            lines.append(
                "- "
                f"{method_summary['method']}: median={method_summary['median_score']:.6f}, "
                f"worst={method_summary['worst_score']:.6f}, "
                f"wins={method_summary['win_count']}, "
                f"better-than-incumbent={method_summary['better_than_incumbent_count']}"
            )
        lines.append("")
        lines.append("Family diagnostics:")
        lines.append("")
        for family_result in axis["family_results"]:
            oracle_post = family_result[
                "oracle_post_reweight_mean_component_total_relative_error"
            ]
            movement = family_result["mean_abs_relative_weight_change"]
            lines.append(
                "- "
                f"{family_result['family_id']}: admissible={family_result['admissible']} "
                f"({family_result['admissibility_reason']}), "
                f"oracle_post={oracle_post if oracle_post is not None else 'n/a'}, "
                f"mean_abs_relative_weight_change={movement if movement is not None else 'n/a'}, "
                f"winner={family_result['winner']}"
            )
        lines.append("")
    summary_path.write_text("\n".join(lines).rstrip() + "\n")
    return results_path, summary_path


def run_portfolio(
    config_path: str | Path = DEFAULT_CONFIG,
    *,
    sources: list[str] | None = None,
) -> dict[str, Any]:
    config = load_config(config_path)
    source_payloads = _load_source_payloads(config, sources=sources)
    family_payloads = []
    for source_payload in source_payloads:
        for family in source_payload["payload"]["families"]:
            family_payloads.append(
                {
                    "source_id": source_payload["source_id"],
                    "benchmark_id": source_payload["payload"]["benchmark_id"],
                    "family_payload": family,
                }
            )

    axis_summaries: dict[str, dict[str, Any]] = {}
    for axis in AXES:
        family_axis_payloads = [
            _family_axis_payload(entry["family_payload"], axis, config)
            for entry in family_payloads
        ]
        axis_summaries[axis.axis_id] = _axis_summary(
            axis,
            family_axis_payloads,
            config,
        )

    payload = {
        "benchmark_id": config.benchmark_id,
        "question": config.question,
        "incumbent_method": config.incumbent_method,
        "generated_at": _now_iso(),
        "source_benchmarks": [
            {
                "source_id": entry["source_id"],
                "benchmark_id": entry["benchmark_id"],
                "family_id": entry["family_payload"]["family_id"],
            }
            for entry in family_payloads
        ],
        "axes": list(axis_summaries.values()),
        "shortlists": _portfolio_shortlists(axis_summaries, config),
    }
    write_benchmark_artifacts(payload, config)
    return payload


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="US family portfolio benchmark")
    subparsers = parser.add_subparsers(dest="command", required=True)

    plan_parser = subparsers.add_parser("plan", help="write plan artifacts only")
    plan_parser.add_argument("--config", default=DEFAULT_CONFIG)

    run_parser = subparsers.add_parser("run", help="run the portfolio summary")
    run_parser.add_argument("--config", default=DEFAULT_CONFIG)
    run_parser.add_argument("--sources", nargs="+", default=None)

    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.command == "plan":
        config = load_config(args.config)
        plan = build_plan(config, sources=getattr(args, "sources", None))
        write_plan_artifacts(plan, config)
        return 0
    if args.command == "run":
        run_portfolio(args.config, sources=args.sources)
        return 0
    raise ValueError(f"Unknown command {args.command}")


def main_plan() -> int:
    return main(["plan"])


def main_run() -> int:
    return main(["run"])


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
