"""US family-imputation benchmark scaffold."""

from __future__ import annotations

import argparse
import json
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd
from microplex_us.data_sources.cps import load_cps_asec
from microplex_us.data_sources.family_imputation_benchmark import (
    DecomposableFamilyBenchmarkSpec,
    FamilyImputationBenchmarkResult,
    benchmark_decomposable_family_imputers,
)
from microplex_us.data_sources.puf import (
    SOCIAL_SECURITY_SHARE_AGE_BINS,
    SOCIAL_SECURITY_SHARE_AGE_LABELS,
    load_puf,
)

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover
    import tomli as tomllib


DEFAULT_CONFIG = "benchmarks/us/imputation/family-benchmark-2026-04.toml"


@dataclass(frozen=True)
class FamilyBenchmarkFamilyConfig:
    family_id: str
    description: str
    total_column: str
    component_columns: tuple[str, ...]
    grouped_feature_sets: tuple[tuple[str, ...], ...]
    qrf_condition_vars: tuple[str, ...]
    implicit_component_column: str | None = None
    group_eval_columns: tuple[str, ...] = ()
    reweight_feature_sets: tuple[tuple[str, ...], ...] = ()


@dataclass(frozen=True)
class FamilyBenchmarkConfig:
    path: Path
    repo_root: Path
    benchmark_id: str
    question: str
    source_name: str
    source_year: int
    artifact_root: Path
    review_doc: Path
    assumptions: list[str]
    open_questions: list[str]
    default_families: list[str]
    families: dict[str, FamilyBenchmarkFamilyConfig]
    train_frac: float
    target_frac: float
    repeat_count: int
    repeat_seed_step: int
    seed: int
    max_positive_rows: int | None
    positive_row_sample_seed: int | None
    qrf_n_estimators: int
    forest_n_estimators: int
    forest_min_samples_leaf: int
    reweight_method: str
    reweight_initial_weight_mode: str
    reweight_initial_weight_modes: tuple[str, ...]


FrameLoader = Callable[[FamilyBenchmarkConfig], pd.DataFrame]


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


def _materialize_missing_family_totals(
    frame: pd.DataFrame,
    *,
    families: dict[str, FamilyBenchmarkFamilyConfig],
) -> pd.DataFrame:
    result = frame.copy()
    for family in families.values():
        if family.total_column in result.columns:
            continue
        missing_components = [
            column for column in family.component_columns if column not in result.columns
        ]
        if missing_components:
            continue
        total = pd.Series(0.0, index=result.index, dtype=float)
        for column in family.component_columns:
            total = total.add(
                pd.to_numeric(result[column], errors="coerce").fillna(0.0),
                fill_value=0.0,
            )
        result[family.total_column] = total.astype(float)
    return result


def load_config(config_path: str | Path = DEFAULT_CONFIG) -> FamilyBenchmarkConfig:
    config_path = Path(config_path).resolve()
    payload = _load_toml(config_path)
    repo_root = _find_repo_root(config_path)
    benchmark_payload = payload["benchmark"]
    families_payload = payload["families"]
    families: dict[str, FamilyBenchmarkFamilyConfig] = {}
    for family_id, family_payload in families_payload.items():
        families[family_id] = FamilyBenchmarkFamilyConfig(
            family_id=family_id,
            description=str(family_payload.get("description", "")).strip(),
            total_column=str(family_payload["total_column"]),
            component_columns=tuple(str(value) for value in family_payload["component_columns"]),
            grouped_feature_sets=tuple(
                tuple(str(value) for value in feature_set)
                for feature_set in family_payload.get("grouped_feature_sets", [])
            ),
            qrf_condition_vars=tuple(str(value) for value in family_payload["qrf_condition_vars"]),
            implicit_component_column=family_payload.get("implicit_component_column"),
            group_eval_columns=tuple(str(value) for value in family_payload.get("group_eval_columns", [])),
            reweight_feature_sets=tuple(
                tuple(str(value) for value in feature_set)
                for feature_set in family_payload.get("reweight_feature_sets", [])
            ),
        )
    reweight_initial_weight_mode = str(
        benchmark_payload.get("reweight_initial_weight_mode", "uniform")
    )
    reweight_initial_weight_modes = tuple(
        str(value)
        for value in benchmark_payload.get(
            "reweight_initial_weight_modes",
            [reweight_initial_weight_mode],
        )
    )
    return FamilyBenchmarkConfig(
        path=config_path,
        repo_root=repo_root,
        benchmark_id=str(payload["benchmark_id"]),
        question=str(payload["question"]),
        source_name=str(payload["source"]["name"]),
        source_year=int(payload["source"]["year"]),
        artifact_root=_resolve_repo_relative(repo_root, payload["artifact_root"]),
        review_doc=_resolve_repo_relative(repo_root, payload["review_doc"]),
        assumptions=list(payload.get("assumptions", [])),
        open_questions=list(payload.get("open_questions", [])),
        default_families=list(payload.get("default_families", list(families))),
        families=families,
        train_frac=float(benchmark_payload.get("train_frac", 0.8)),
        target_frac=float(benchmark_payload.get("target_frac", 0.1)),
        repeat_count=int(benchmark_payload.get("repeat_count", 1)),
        repeat_seed_step=int(benchmark_payload.get("repeat_seed_step", 1)),
        seed=int(benchmark_payload.get("seed", 42)),
        max_positive_rows=(
            None
            if benchmark_payload.get("max_positive_rows") is None
            else int(benchmark_payload["max_positive_rows"])
        ),
        positive_row_sample_seed=(
            None
            if benchmark_payload.get("positive_row_sample_seed") is None
            else int(benchmark_payload["positive_row_sample_seed"])
        ),
        qrf_n_estimators=int(benchmark_payload.get("qrf_n_estimators", 100)),
        forest_n_estimators=int(benchmark_payload.get("forest_n_estimators", 200)),
        forest_min_samples_leaf=int(benchmark_payload.get("forest_min_samples_leaf", 5)),
        reweight_method=str(benchmark_payload.get("reweight_method", "ipf")),
        reweight_initial_weight_mode=reweight_initial_weight_mode,
        reweight_initial_weight_modes=reweight_initial_weight_modes,
    )


def load_source_frame(
    config: FamilyBenchmarkConfig,
    *,
    frame_loader: FrameLoader | None = None,
) -> pd.DataFrame:
    if frame_loader is not None:
        frame = frame_loader(config).copy()
    elif config.source_name == "cps_asec":
        dataset = load_cps_asec(config.source_year)
        frame = dataset.persons.to_pandas().copy()
    elif config.source_name == "puf":
        frame = load_puf(target_year=config.source_year, expand_persons=True).copy()
    else:
        raise ValueError(f"Unsupported source {config.source_name}")

    frame = _materialize_missing_family_totals(frame, families=config.families)

    if "age_bucket" not in frame.columns and any(
        "age_bucket" in family.grouped_feature_sets[0]
        or "age_bucket" in family.group_eval_columns
        or any("age_bucket" in feature_set for feature_set in family.reweight_feature_sets)
        for family in config.families.values()
        if family.grouped_feature_sets or family.group_eval_columns or family.reweight_feature_sets
    ):
        frame["age_bucket"] = pd.cut(
            pd.to_numeric(frame["age"], errors="coerce"),
            bins=SOCIAL_SECURITY_SHARE_AGE_BINS,
            labels=SOCIAL_SECURITY_SHARE_AGE_LABELS,
            right=False,
            include_lowest=True,
        )
    return frame


def _select_family_benchmark_frame(
    frame: pd.DataFrame,
    *,
    family: FamilyBenchmarkFamilyConfig,
    config: FamilyBenchmarkConfig,
) -> tuple[pd.DataFrame, int]:
    positive_total = pd.to_numeric(
        frame[family.total_column],
        errors="coerce",
    ).fillna(0.0)
    positive_frame = frame.loc[positive_total > 0.0].copy()
    source_positive_row_count = int(len(positive_frame))
    max_positive_rows = config.max_positive_rows
    if max_positive_rows is not None and source_positive_row_count > max_positive_rows:
        sample_seed = (
            config.positive_row_sample_seed
            if config.positive_row_sample_seed is not None
            else config.seed
        )
        positive_frame = positive_frame.sample(
            n=max_positive_rows,
            random_state=sample_seed,
        )
    return positive_frame.reset_index(drop=True), source_positive_row_count


def build_plan(
    config: FamilyBenchmarkConfig,
    *,
    frame_loader: FrameLoader | None = None,
) -> dict[str, Any]:
    frame = load_source_frame(config, frame_loader=frame_loader)
    family_summaries = []
    for family_id in config.default_families:
        family = config.families[family_id]
        family_frame, source_positive_row_count = _select_family_benchmark_frame(
            frame,
            family=family,
            config=config,
        )
        family_summaries.append(
            {
                "family_id": family.family_id,
                "description": family.description,
                "total_column": family.total_column,
                "component_columns": list(family.component_columns),
                "source_positive_rows": source_positive_row_count,
                "benchmark_positive_rows": int(len(family_frame)),
                "grouped_feature_sets": [list(values) for values in family.grouped_feature_sets],
                "qrf_condition_vars": list(family.qrf_condition_vars),
                "reweight_feature_sets": [list(values) for values in family.reweight_feature_sets],
            }
        )
    return {
        "benchmark_id": config.benchmark_id,
        "question": config.question,
        "source_name": config.source_name,
        "source_year": config.source_year,
        "artifact_root": str(config.artifact_root),
        "review_doc": str(config.review_doc),
        "train_frac": config.train_frac,
        "target_frac": config.target_frac,
        "repeat_count": config.repeat_count,
        "repeat_seed_step": config.repeat_seed_step,
        "seed": config.seed,
        "max_positive_rows": config.max_positive_rows,
        "positive_row_sample_seed": config.positive_row_sample_seed,
        "default_families": list(config.default_families),
        "reweight_initial_weight_modes": list(config.reweight_initial_weight_modes),
        "families": family_summaries,
        "assumptions": list(config.assumptions),
        "open_questions": list(config.open_questions),
        "generated_at": _now_iso(),
    }


def write_plan_artifacts(plan: dict[str, Any], config: FamilyBenchmarkConfig) -> tuple[Path, Path]:
    config.artifact_root.mkdir(parents=True, exist_ok=True)
    plan_json = config.artifact_root / "plan.json"
    plan_md = config.artifact_root / "plan.md"
    plan_json.write_text(json.dumps(plan, indent=2) + "\n")
    lines = [
        f"# {config.benchmark_id}",
        "",
        config.question,
        "",
        "## Source",
        "",
        f"- Source: {config.source_name}",
        f"- Year: {config.source_year}",
        f"- Train fraction: {config.train_frac}",
        f"- Target fraction: {config.target_frac}",
        f"- Repeat count: {config.repeat_count}",
        f"- Repeat seed step: {config.repeat_seed_step}",
        f"- Seed: {config.seed}",
        f"- Max positive rows: {config.max_positive_rows if config.max_positive_rows is not None else 'full'}",
        f"- Positive row sample seed: {config.positive_row_sample_seed if config.positive_row_sample_seed is not None else config.seed}",
        f"- Reweight starts: {', '.join(plan['reweight_initial_weight_modes'])}",
        "",
        "## Families",
        "",
    ]
    for family in plan["families"]:
        lines.extend(
            [
                f"### {family['family_id']}",
                "",
                family["description"] or "No description.",
                "",
                f"- Source positive rows: {family['source_positive_rows']}",
                f"- Benchmark positive rows: {family['benchmark_positive_rows']}",
                f"- Total column: {family['total_column']}",
                f"- Components: {', '.join(family['component_columns'])}",
                f"- QRF conditions: {', '.join(family['qrf_condition_vars'])}",
                "",
            ]
        )
    plan_md.write_text("\n".join(lines).rstrip() + "\n")
    return plan_json, plan_md


def _family_spec(
    config: FamilyBenchmarkConfig,
    family: FamilyBenchmarkFamilyConfig,
    *,
    reweight_initial_weight_mode: str,
) -> DecomposableFamilyBenchmarkSpec:
    return DecomposableFamilyBenchmarkSpec(
        total_column=family.total_column,
        component_columns=family.component_columns,
        grouped_feature_sets=family.grouped_feature_sets,
        qrf_condition_vars=family.qrf_condition_vars,
        implicit_component_column=family.implicit_component_column,
        group_eval_columns=family.group_eval_columns,
        qrf_n_estimators=config.qrf_n_estimators,
        forest_n_estimators=config.forest_n_estimators,
        forest_min_samples_leaf=config.forest_min_samples_leaf,
        reweight_feature_sets=family.reweight_feature_sets,
        reweight_method=config.reweight_method,
        reweight_initial_weight_mode=reweight_initial_weight_mode,
    )


def _repeat_metric_win_counts(
    repeat_summaries: list[dict[str, Any]],
    *,
    metric_key: str,
) -> dict[str, int]:
    wins: dict[str, int] = {}
    for repeat_summary in repeat_summaries:
        scored = [
            (method_name, metrics.get(metric_key))
            for method_name, metrics in repeat_summary.get("methods", {}).items()
            if metrics.get(metric_key) is not None
        ]
        if not scored:
            continue
        best_score = min(score for _, score in scored)
        for method_name, score in scored:
            if abs(score - best_score) <= 1e-12:
                wins[method_name] = wins.get(method_name, 0) + 1
    return wins


def _augment_ranking_with_repeat_stats(
    ranking: list[dict[str, Any]],
    *,
    methods: dict[str, Any],
    metric_key: str,
    repeat_summaries: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    win_counts = _repeat_metric_win_counts(repeat_summaries, metric_key=metric_key)
    result = []
    for item in ranking:
        method_name = item["method"]
        repeat_metric_summary = (
            methods.get(method_name, {})
            .get("repeat_metric_summary", {})
            .get(metric_key)
        )
        result.append(
            {
                **item,
                "worst": None
                if repeat_metric_summary is None
                else repeat_metric_summary.get("worst"),
                "repeat_win_count": int(win_counts.get(method_name, 0)),
            }
        )
    return result


def _split_seed_summary(split_seeds: list[int]) -> str:
    if not split_seeds:
        return "none"
    if len(split_seeds) <= 3:
        return ", ".join(str(seed) for seed in split_seeds)
    return f"{split_seeds[0]}..{split_seeds[-1]}"


def _benchmark_summary(
    result: FamilyImputationBenchmarkResult,
) -> dict[str, Any]:
    summary = result.to_dict()
    summary["repeat_count"] = result.repeat_count
    summary["split_seeds"] = list(result.split_seeds)
    repeat_summaries = list(summary.get("repeat_summaries", []))
    pre_reweight_ranking = sorted(
        (
            (method_name, method_payload.get("mean_component_total_relative_error"))
            for method_name, method_payload in summary["methods"].items()
        ),
        key=lambda item: float("inf") if item[1] is None else item[1],
    )
    summary["pre_reweight_total_error_ranking"] = [
        {"method": method, "mean_component_total_relative_error": score}
        for method, score in pre_reweight_ranking
    ]
    summary["pre_reweight_total_error_ranking"] = _augment_ranking_with_repeat_stats(
        summary["pre_reweight_total_error_ranking"],
        methods=summary["methods"],
        metric_key="mean_component_total_relative_error",
        repeat_summaries=repeat_summaries,
    )
    pre_target_ranking = sorted(
        (
            (
                method_name,
                method_payload.get("pre_target_mean_component_total_relative_error"),
            )
            for method_name, method_payload in summary["methods"].items()
        ),
        key=lambda item: float("inf") if item[1] is None else item[1],
    )
    summary["pre_target_total_error_ranking"] = [
        {"method": method, "mean_component_total_relative_error": score}
        for method, score in pre_target_ranking
    ]
    summary["pre_target_total_error_ranking"] = _augment_ranking_with_repeat_stats(
        summary["pre_target_total_error_ranking"],
        methods=summary["methods"],
        metric_key="pre_target_mean_component_total_relative_error",
        repeat_summaries=repeat_summaries,
    )
    post_reweight_ranking = sorted(
        (
            (method_name, method_payload.get("post_reweight_mean_component_total_relative_error"))
            for method_name, method_payload in summary["methods"].items()
        ),
        key=lambda item: float("inf") if item[1] is None else item[1],
    )
    summary["post_reweight_total_error_ranking"] = [
        {"method": method, "mean_component_total_relative_error": score}
        for method, score in post_reweight_ranking
    ]
    summary["post_reweight_total_error_ranking"] = _augment_ranking_with_repeat_stats(
        summary["post_reweight_total_error_ranking"],
        methods=summary["methods"],
        metric_key="post_reweight_mean_component_total_relative_error",
        repeat_summaries=repeat_summaries,
    )
    lift_ranking = sorted(
        (
            (
                method_name,
                method_payload.get("post_reweight_mean_component_total_error_lift"),
            )
            for method_name, method_payload in summary["methods"].items()
        ),
        key=lambda item: float("inf") if item[1] is None else item[1],
    )
    summary["post_reweight_total_error_lift_ranking"] = [
        {"method": method, "mean_component_total_error_lift": score}
        for method, score in lift_ranking
    ]
    summary["post_reweight_total_error_lift_ranking"] = _augment_ranking_with_repeat_stats(
        summary["post_reweight_total_error_lift_ranking"],
        methods=summary["methods"],
        metric_key="post_reweight_mean_component_total_error_lift",
        repeat_summaries=repeat_summaries,
    )
    excess_over_oracle_ranking = sorted(
        (
            (
                method_name,
                method_payload.get(
                    "post_reweight_mean_component_total_error_excess_over_oracle"
                ),
            )
            for method_name, method_payload in summary["methods"].items()
        ),
        key=lambda item: float("inf") if item[1] is None else item[1],
    )
    summary["post_reweight_excess_over_oracle_ranking"] = [
        {"method": method, "mean_component_total_error_excess_over_oracle": score}
        for method, score in excess_over_oracle_ranking
    ]
    summary["post_reweight_excess_over_oracle_ranking"] = _augment_ranking_with_repeat_stats(
        summary["post_reweight_excess_over_oracle_ranking"],
        methods=summary["methods"],
        metric_key="post_reweight_mean_component_total_error_excess_over_oracle",
        repeat_summaries=repeat_summaries,
    )
    oracle_pre_scores = [
        method_payload.get("oracle_pre_target_mean_component_total_relative_error")
        for method_payload in summary["methods"].values()
        if method_payload.get("oracle_pre_target_mean_component_total_relative_error")
        is not None
    ]
    if oracle_pre_scores:
        summary["oracle_pre_target_mean_component_total_relative_error"] = oracle_pre_scores[0]
    oracle_scores = [
        method_payload.get("oracle_post_reweight_mean_component_total_relative_error")
        for method_payload in summary["methods"].values()
        if method_payload.get("oracle_post_reweight_mean_component_total_relative_error")
        is not None
    ]
    if oracle_scores:
        summary["oracle_post_reweight_mean_component_total_relative_error"] = oracle_scores[0]
    oracle_lift_scores = [
        method_payload.get("oracle_post_reweight_mean_component_total_error_lift")
        for method_payload in summary["methods"].values()
        if method_payload.get("oracle_post_reweight_mean_component_total_error_lift")
        is not None
    ]
    if oracle_lift_scores:
        summary["oracle_post_reweight_mean_component_total_error_lift"] = oracle_lift_scores[0]
    movement_summaries = [
        method_payload.get("reweighting_summary")
        for method_payload in summary["methods"].values()
        if method_payload.get("reweighting_summary") is not None
    ]
    if movement_summaries:
        summary["mean_abs_relative_weight_change"] = movement_summaries[0].get(
            "mean_abs_relative_weight_change"
        )
        summary["share_rows_changed_gt_1pct"] = movement_summaries[0].get(
            "share_rows_changed_gt_1pct"
        )
    return summary


def write_benchmark_artifacts(
    payload: dict[str, Any],
    config: FamilyBenchmarkConfig,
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
        f"Reweight starts: {', '.join(payload.get('reweight_initial_weight_modes', [])) or config.reweight_initial_weight_mode}",
        "",
        "## Family Results",
        "",
    ]
    for family in payload["families"]:
        lines.append(f"### {family['family_id']}")
        lines.append("")
        mode_payloads = family.get("reweight_mode_results")
        if mode_payloads is None:
            mode_payloads = {
                family.get("reweight_initial_weight_mode", config.reweight_initial_weight_mode): family
            }
        for reweight_mode, mode_payload in mode_payloads.items():
            lines.append(f"#### {reweight_mode}")
            lines.append("")
            repeat_count = int(mode_payload.get("repeat_count", 1))
            split_seeds = mode_payload.get("split_seeds", [])
            if repeat_count > 1:
                lines.append(
                    f"Repeated triplets: {repeat_count} (split seeds: {_split_seed_summary(split_seeds)})"
                )
            else:
                lines.append("Repeated triplets: 1")
            source_positive_row_count = family.get("source_positive_row_count")
            benchmark_positive_row_count = family.get("benchmark_positive_row_count")
            if benchmark_positive_row_count is not None:
                if source_positive_row_count is not None:
                    lines.append(
                        f"Positive rows used: {benchmark_positive_row_count} of {source_positive_row_count}"
                    )
                else:
                    lines.append(f"Positive rows used: {benchmark_positive_row_count}")
            lines.append("")
            methods = mode_payload.get("methods", {})
            pre_ranking = mode_payload.get("pre_reweight_total_error_ranking")
            if pre_ranking is None:
                pre_ranking = [
                    {
                        "method": method,
                        "mean_component_total_relative_error": metrics.get(
                            "mean_component_total_relative_error"
                        ),
                    }
                    for method, metrics in methods.items()
                ]
                pre_ranking.sort(
                    key=lambda item: (
                        float("inf")
                        if item["mean_component_total_relative_error"] is None
                        else item["mean_component_total_relative_error"]
                    )
                )
            if pre_ranking:
                lines.append("Pre-reweight mean component total relative error ranking:")
                lines.append("")
                for item in pre_ranking:
                    score = item["mean_component_total_relative_error"]
                    worst = item.get("worst")
                    repeat_win_count = item.get("repeat_win_count")
                    if repeat_count > 1 and worst is not None:
                        lines.append(
                            f"- {item['method']}: median={score:.6f}, worst={worst:.6f}, wins={repeat_win_count}/{repeat_count}"
                        )
                    else:
                        lines.append(f"- {item['method']}: {score:.6f}")
                lines.append("")
            pre_target_ranking = mode_payload.get("pre_target_total_error_ranking")
            if pre_target_ranking:
                lines.append("Pre-target mean component total relative error ranking:")
                lines.append("")
                for item in pre_target_ranking:
                    score = item["mean_component_total_relative_error"]
                    worst = item.get("worst")
                    repeat_win_count = item.get("repeat_win_count")
                    if repeat_count > 1 and worst is not None:
                        lines.append(
                            f"- {item['method']}: median={score:.6f}, worst={worst:.6f}, wins={repeat_win_count}/{repeat_count}"
                        )
                    else:
                        lines.append(f"- {item['method']}: {score:.6f}")
                lines.append("")
            ranking = mode_payload.get("post_reweight_total_error_ranking")
            if ranking is None:
                ranking = [
                    {
                        "method": method,
                        "mean_component_total_relative_error": metrics.get(
                            "post_reweight_mean_component_total_relative_error"
                        ),
                    }
                    for method, metrics in methods.items()
                ]
                ranking.sort(
                    key=lambda item: (
                        float("inf")
                        if item["mean_component_total_relative_error"] is None
                        else item["mean_component_total_relative_error"]
                    )
                )
            if ranking:
                lines.append("Post-reweight mean component total relative error ranking:")
                lines.append("")
                for item in ranking:
                    score = item["mean_component_total_relative_error"]
                    worst = item.get("worst")
                    repeat_win_count = item.get("repeat_win_count")
                    if repeat_count > 1 and worst is not None:
                        lines.append(
                            f"- {item['method']}: median={score:.6f}, worst={worst:.6f}, wins={repeat_win_count}/{repeat_count}"
                        )
                    else:
                        lines.append(f"- {item['method']}: {score:.6f}")
                lines.append("")
            oracle_pre_score = mode_payload.get(
                "oracle_pre_target_mean_component_total_relative_error"
            )
            if oracle_pre_score is not None:
                lines.append("Oracle pre-target mean component total relative error:")
                lines.append("")
                lines.append(f"- oracle: {oracle_pre_score:.6f}")
                lines.append("")
            oracle_score = mode_payload.get(
                "oracle_post_reweight_mean_component_total_relative_error"
            )
            if oracle_score is not None:
                lines.append(
                    "Oracle post-reweight mean component total relative error:"
                )
                lines.append("")
                lines.append(f"- oracle: {oracle_score:.6f}")
                lines.append("")
            oracle_lift_score = mode_payload.get(
                "oracle_post_reweight_mean_component_total_error_lift"
            )
            if oracle_lift_score is not None:
                lines.append("Oracle post-reweight mean component total error lift:")
                lines.append("")
                lines.append(f"- oracle: {oracle_lift_score:.6f}")
                lines.append("")
            movement = mode_payload.get("mean_abs_relative_weight_change")
            if movement is not None:
                lines.append("Weight-movement summary:")
                lines.append("")
                lines.append(
                    f"- mean abs relative weight change: {movement:.6f}"
                )
                lines.append(
                    f"- share rows changed >1%: {mode_payload['share_rows_changed_gt_1pct']:.6f}"
                )
                lines.append("")
            lift_ranking = mode_payload.get(
                "post_reweight_total_error_lift_ranking"
            )
            if lift_ranking:
                lines.append("Post-reweight mean component total error lift ranking:")
                lines.append("")
                for item in lift_ranking:
                    score = item["mean_component_total_error_lift"]
                    worst = item.get("worst")
                    repeat_win_count = item.get("repeat_win_count")
                    if repeat_count > 1 and worst is not None:
                        lines.append(
                            f"- {item['method']}: median={score:.6f}, worst={worst:.6f}, wins={repeat_win_count}/{repeat_count}"
                        )
                    else:
                        lines.append(f"- {item['method']}: {score:.6f}")
                lines.append("")
            excess_ranking = mode_payload.get(
                "post_reweight_excess_over_oracle_ranking"
            )
            if excess_ranking:
                lines.append("Post-reweight mean component total error excess-over-oracle ranking:")
                lines.append("")
                for item in excess_ranking:
                    score = item["mean_component_total_error_excess_over_oracle"]
                    worst = item.get("worst")
                    repeat_win_count = item.get("repeat_win_count")
                    if repeat_count > 1 and worst is not None:
                        lines.append(
                            f"- {item['method']}: median={score:.6f}, worst={worst:.6f}, wins={repeat_win_count}/{repeat_count}"
                        )
                    else:
                        lines.append(f"- {item['method']}: {score:.6f}")
                lines.append("")
    summary_path.write_text("\n".join(lines).rstrip() + "\n")
    return results_path, summary_path


def run_benchmark(
    config_path: str | Path = DEFAULT_CONFIG,
    *,
    families: list[str] | None = None,
    frame_loader: FrameLoader | None = None,
) -> dict[str, Any]:
    config = load_config(config_path)
    frame = load_source_frame(config, frame_loader=frame_loader)
    selected_families = families or config.default_families
    family_payloads = []
    for family_id in selected_families:
        family = config.families[family_id]
        family_frame, source_positive_row_count = _select_family_benchmark_frame(
            frame,
            family=family,
            config=config,
        )
        mode_results: dict[str, dict[str, Any]] = {}
        for reweight_mode in config.reweight_initial_weight_modes:
            result = benchmark_decomposable_family_imputers(
                family_frame,
                spec=_family_spec(
                    config,
                    family,
                    reweight_initial_weight_mode=reweight_mode,
                ),
                train_frac=config.train_frac,
                target_frac=config.target_frac,
                random_seed=config.seed,
                repeat_count=config.repeat_count,
                repeat_seed_step=config.repeat_seed_step,
            )
            mode_payload = _benchmark_summary(result)
            mode_payload["reweight_initial_weight_mode"] = reweight_mode
            mode_results[reweight_mode] = mode_payload
        primary_mode = config.reweight_initial_weight_modes[0]
        family_payload = {
            **mode_results[primary_mode],
            "family_id": family_id,
            "source_positive_row_count": source_positive_row_count,
            "benchmark_positive_row_count": int(len(family_frame)),
            "reweight_mode_results": mode_results,
        }
        family_payloads.append(family_payload)
    payload = {
        "benchmark_id": config.benchmark_id,
        "question": config.question,
        "source_name": config.source_name,
        "source_year": config.source_year,
        "selected_families": selected_families,
        "reweight_initial_weight_modes": list(config.reweight_initial_weight_modes),
        "families": family_payloads,
        "generated_at": _now_iso(),
    }
    write_benchmark_artifacts(payload, config)
    return payload


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="US family benchmark")
    subparsers = parser.add_subparsers(dest="command", required=True)

    plan_parser = subparsers.add_parser("plan", help="write plan artifacts only")
    plan_parser.add_argument("--config", default=DEFAULT_CONFIG)

    run_parser = subparsers.add_parser("run", help="run configured families")
    run_parser.add_argument("--config", default=DEFAULT_CONFIG)
    run_parser.add_argument("--families", nargs="+", default=None)

    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.command == "plan":
        config = load_config(args.config)
        plan = build_plan(config)
        write_plan_artifacts(plan, config)
        return 0
    if args.command == "run":
        run_benchmark(args.config, families=args.families)
        return 0
    raise ValueError(f"Unknown command {args.command}")


def main_plan() -> int:
    return main(["plan"])


def main_run() -> int:
    return main(["run"])


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
