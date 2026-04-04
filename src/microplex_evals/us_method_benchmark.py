"""Clean US method-benchmark scaffold for imputation-method evaluation."""

from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import math
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter
from typing import Any, Protocol

import numpy as np
import pandas as pd
from sklearn.ensemble import (
    HistGradientBoostingClassifier,
    HistGradientBoostingRegressor,
    RandomForestClassifier,
)

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover
    import tomli as tomllib


DEFAULT_CONFIG = "benchmarks/us/imputation/method-benchmark-2026-03.toml"


@dataclass(frozen=True)
class MethodBenchmarkConfig:
    path: Path
    repo_root: Path
    benchmark_id: str
    question: str
    dataset_path: Path
    artifact_root: Path
    review_doc: Path
    surveys: list[str]
    shared_cols: list[str]
    survey_predictor_cols: dict[str, list[str]]
    survey_target_cols: dict[str, list[str]]
    survey_prdc_cols: dict[str, list[str]]
    target_cols: list[str]
    categorical_cols: set[str]
    nonnegative_cols: set[str]
    exclude_cols: set[str]
    binary_cols: set[str]
    feature_groups: dict[str, list[str]]
    min_observed_rows_per_column: int
    min_prdc_observed_share: float
    min_prdc_complete_rows: int
    max_prdc_rows: int
    max_rows_per_survey: int
    max_rows_by_survey: dict[str, int]
    holdout_frac: float
    n_generate_multiplier: int
    prdc_k: int
    seed: int
    default_methods: list[str]
    optional_methods: list[str]
    planned_methods: list[str]
    method_params: dict[str, dict[str, Any]]
    assumptions: list[str]
    open_questions: list[str]
    scale_profiles: dict[str, MethodBenchmarkScaleProfile]
    default_scale_profiles: list[str]
    scale_profile_name: str | None = None
    scale_profile_description: str | None = None


@dataclass(frozen=True)
class MethodBenchmarkScaleProfile:
    name: str
    description: str
    max_rows_per_survey: int | None
    max_rows_by_survey: dict[str, int]
    max_extra_predictors_by_survey: dict[str, int]
    max_targets_by_survey: dict[str, int]
    max_prdc_target_cols_by_survey: dict[str, int]
    n_generate_multiplier: int | None
    max_prdc_rows: int | None


@dataclass(frozen=True)
class ColumnSupportMetric:
    column: str
    mode: str
    support_recall: float | None
    zero_rate_abs_error: float | None
    nonnegative_violation_rate: float | None


class ConditionalMethod(Protocol):
    name: str

    def fit(
        self,
        train_df: pd.DataFrame,
        shared_cols: list[str],
        target_cols: list[str],
    ) -> ConditionalMethod: ...

    def generate(
        self,
        conditions: pd.DataFrame,
        seed: int = 42,
    ) -> pd.DataFrame: ...


def _find_repo_root(config_path: Path) -> Path:
    for candidate in [config_path.parent, *config_path.parents]:
        if (candidate / "pyproject.toml").exists():
            return candidate
    raise FileNotFoundError(f"Could not locate repo root for {config_path}")


def _load_toml(path: Path) -> dict[str, Any]:
    with path.open("rb") as handle:
        return tomllib.load(handle)


def _resolve_repo_relative(repo_root: Path, value: str) -> Path:
    path = Path(value)
    if path.is_absolute():
        return path
    return (repo_root / path).resolve()


def _now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _dedupe(items: list[str]) -> list[str]:
    return list(dict.fromkeys(items))


def _parse_scale_profiles(payload: dict[str, Any]) -> dict[str, MethodBenchmarkScaleProfile]:
    profiles = {}
    for name, profile_payload in payload.get("size_profiles", {}).items():
        profiles[name] = MethodBenchmarkScaleProfile(
            name=name,
            description=str(profile_payload.get("description", "")).strip(),
            max_rows_per_survey=(
                int(profile_payload["max_rows_per_survey"])
                if "max_rows_per_survey" in profile_payload
                else None
            ),
            max_rows_by_survey={
                str(key): int(value)
                for key, value in profile_payload.get("max_rows_by_survey", {}).items()
            },
            max_extra_predictors_by_survey={
                str(key): int(value)
                for key, value in profile_payload.get("max_extra_predictors_by_survey", {}).items()
            },
            max_targets_by_survey={
                str(key): int(value)
                for key, value in profile_payload.get("max_targets_by_survey", {}).items()
            },
            max_prdc_target_cols_by_survey={
                str(key): int(value)
                for key, value in profile_payload.get("max_prdc_target_cols_by_survey", {}).items()
            },
            n_generate_multiplier=(
                int(profile_payload["n_generate_multiplier"])
                if "n_generate_multiplier" in profile_payload
                else None
            ),
            max_prdc_rows=(
                int(profile_payload["max_prdc_rows"])
                if "max_prdc_rows" in profile_payload
                else None
            ),
        )
    return profiles


def load_config(config_path: str | Path = DEFAULT_CONFIG) -> MethodBenchmarkConfig:
    config_path = Path(config_path).resolve()
    payload = _load_toml(config_path)
    repo_root = _find_repo_root(config_path)
    source_selection = payload["source_selection"]
    survey_target_cols = {
        survey: list(
            payload.get("targets_by_survey", {}).get(
                survey, source_selection.get("target_cols", [])
            )
        )
        for survey in source_selection["surveys"]
    }
    survey_predictor_cols = {
        survey: list(payload.get("predictors_by_survey", {}).get(survey, []))
        for survey in source_selection["surveys"]
    }
    survey_prdc_cols = {
        survey: list(
            payload.get("prdc_cols_by_survey", {}).get(
                survey,
                _dedupe(
                    list(source_selection.get("shared_cols", []))
                    + list(payload.get("predictors_by_survey", {}).get(survey, []))
                    + list(survey_target_cols[survey])
                ),
            )
        )
        for survey in source_selection["surveys"]
    }
    methods = payload["methods"]
    scale_profiles = _parse_scale_profiles(payload)
    return MethodBenchmarkConfig(
        path=config_path,
        repo_root=repo_root,
        benchmark_id=payload["benchmark_id"],
        question=payload["question"],
        dataset_path=_resolve_repo_relative(repo_root, payload["dataset_path"]),
        artifact_root=_resolve_repo_relative(repo_root, payload["artifact_root"]),
        review_doc=_resolve_repo_relative(repo_root, payload["review_doc"]),
        surveys=list(source_selection["surveys"]),
        shared_cols=list(source_selection["shared_cols"]),
        survey_predictor_cols=survey_predictor_cols,
        survey_target_cols=survey_target_cols,
        survey_prdc_cols=survey_prdc_cols,
        target_cols=_dedupe(
            [col for cols in survey_target_cols.values() for col in cols]
        ),
        categorical_cols=set(source_selection.get("categorical_cols", [])),
        nonnegative_cols=set(source_selection.get("nonnegative_cols", [])),
        exclude_cols=set(source_selection.get("exclude_cols", [])),
        binary_cols=set(source_selection.get("binary_cols", [])),
        feature_groups={key: list(value) for key, value in payload["feature_groups"].items()},
        min_observed_rows_per_column=int(source_selection["min_observed_rows_per_column"]),
        min_prdc_observed_share=float(source_selection["min_prdc_observed_share"]),
        min_prdc_complete_rows=int(source_selection.get("min_prdc_complete_rows", 500)),
        max_prdc_rows=int(source_selection.get("max_prdc_rows", 5000)),
        max_rows_per_survey=int(source_selection["max_rows_per_survey"]),
        max_rows_by_survey={
            str(key): int(value)
            for key, value in payload.get("max_rows_by_survey", {}).items()
        },
        holdout_frac=float(source_selection["holdout_frac"]),
        n_generate_multiplier=int(source_selection["n_generate_multiplier"]),
        prdc_k=int(source_selection["prdc_k"]),
        seed=int(source_selection["seed"]),
        default_methods=list(methods.get("default", [])),
        optional_methods=list(methods.get("optional", [])),
        planned_methods=list(methods.get("planned", [])),
        method_params={key: dict(value) for key, value in payload.get("method_params", {}).items()},
        assumptions=list(payload.get("assumptions", [])),
        open_questions=list(payload.get("open_questions", [])),
        scale_profiles=scale_profiles,
        default_scale_profiles=[
            str(name) for name in payload.get("default_scale_profiles", [])
            if str(name) in scale_profiles
        ],
    )


def predictor_cols_for_survey(
    config: MethodBenchmarkConfig,
    survey_name: str,
) -> list[str]:
    return _dedupe(config.shared_cols + config.survey_predictor_cols.get(survey_name, []))


def _limit_ordered(items: list[str], limit: int | None) -> list[str]:
    if limit is None:
        return list(items)
    return list(items[: max(0, limit)])


def apply_scale_profile(
    config: MethodBenchmarkConfig,
    profile_name: str,
) -> MethodBenchmarkConfig:
    profile = config.scale_profiles.get(profile_name)
    if profile is None:
        available = ", ".join(sorted(config.scale_profiles)) or "none"
        raise KeyError(f"Unknown scale profile '{profile_name}'. Available profiles: {available}")

    survey_predictor_cols = {}
    survey_target_cols = {}
    survey_prdc_cols = {}
    for survey_name in config.surveys:
        limited_predictors = _limit_ordered(
            config.survey_predictor_cols.get(survey_name, []),
            profile.max_extra_predictors_by_survey.get(survey_name),
        )
        limited_targets = _limit_ordered(
            config.survey_target_cols.get(survey_name, []),
            profile.max_targets_by_survey.get(survey_name),
        )
        selected_predictors = predictor_cols_for_survey(
            replace(config, survey_predictor_cols={survey_name: limited_predictors}),
            survey_name,
        )
        predictor_set = set(selected_predictors)
        limited_prdc_targets = _limit_ordered(
            [
                col
                for col in config.survey_prdc_cols.get(survey_name, [])
                if col in limited_targets and col not in predictor_set
            ],
            profile.max_prdc_target_cols_by_survey.get(survey_name),
        )
        survey_predictor_cols[survey_name] = limited_predictors
        survey_target_cols[survey_name] = limited_targets
        survey_prdc_cols[survey_name] = _dedupe(
            [col for col in config.survey_prdc_cols.get(survey_name, []) if col in predictor_set]
            + limited_prdc_targets
        )

    return replace(
        config,
        benchmark_id=f"{config.benchmark_id}-{profile_name}",
        artifact_root=config.artifact_root / "profiles" / profile_name,
        survey_predictor_cols=survey_predictor_cols,
        survey_target_cols=survey_target_cols,
        survey_prdc_cols=survey_prdc_cols,
        target_cols=_dedupe([col for cols in survey_target_cols.values() for col in cols]),
        max_rows_per_survey=profile.max_rows_per_survey or config.max_rows_per_survey,
        max_rows_by_survey={**config.max_rows_by_survey, **profile.max_rows_by_survey},
        n_generate_multiplier=profile.n_generate_multiplier or config.n_generate_multiplier,
        max_prdc_rows=profile.max_prdc_rows or config.max_prdc_rows,
        scale_profile_name=profile.name,
        scale_profile_description=profile.description or None,
    )


def prdc_cols_for_survey(
    config: MethodBenchmarkConfig,
    survey_name: str,
) -> list[str]:
    return _dedupe(config.survey_prdc_cols.get(survey_name, []))


def select_prdc_cols(
    frame: pd.DataFrame,
    config: MethodBenchmarkConfig,
    survey_name: str,
) -> list[str]:
    predictor_cols = predictor_cols_for_survey(config, survey_name)
    candidate_cols = [col for col in prdc_cols_for_survey(config, survey_name) if col in frame.columns]
    predictor_set = set(predictor_cols)
    current = [col for col in predictor_cols if col in candidate_cols]
    eligible_targets = [
        col
        for col in candidate_cols
        if col not in predictor_set and frame[col].notna().mean() >= config.min_prdc_observed_share
    ]
    eligible_targets.sort(key=lambda col: frame[col].notna().mean(), reverse=True)

    for col in eligible_targets:
        proposed = current + [col]
        if int(frame[proposed].dropna().shape[0]) >= config.min_prdc_complete_rows:
            current.append(col)
    return current


def _to_builtin(value: Any) -> Any:
    if isinstance(value, dict):
        return {key: _to_builtin(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_to_builtin(item) for item in value]
    if isinstance(value, tuple):
        return [_to_builtin(item) for item in value]
    if isinstance(value, np.generic):
        return value.item()
    return value


def _numeric_columns(frame: pd.DataFrame) -> list[str]:
    return [col for col in frame.columns if pd.api.types.is_numeric_dtype(frame[col])]


def _sample_prdc_frame(frame: pd.DataFrame, max_rows: int, seed: int) -> pd.DataFrame:
    if len(frame) <= max_rows:
        return frame
    rng = np.random.RandomState(seed)
    sample_idx = rng.choice(len(frame), size=max_rows, replace=False)
    return frame.iloc[sample_idx].reset_index(drop=True)


def load_survey_frames(
    config: MethodBenchmarkConfig,
    max_rows_per_survey: int | None = None,
) -> dict[str, pd.DataFrame]:
    all_predictor_cols = {
        col
        for survey_name in config.surveys
        for col in predictor_cols_for_survey(config, survey_name)
    }
    columns = sorted(
        ({"_survey", *all_predictor_cols, *config.target_cols})
        - (config.exclude_cols - {"_survey"})
    )
    stacked = pd.read_parquet(config.dataset_path, columns=columns)
    stacked = stacked[stacked["_survey"].isin(config.surveys)].copy()

    survey_frames: dict[str, pd.DataFrame] = {}
    rng = np.random.RandomState(config.seed)

    for survey in config.surveys:
        sub = stacked[stacked["_survey"] == survey].drop(columns=["_survey"]).copy()
        predictor_cols = predictor_cols_for_survey(config, survey)
        keep_cols = list(predictor_cols)
        for col in config.survey_target_cols.get(survey, []):
            if col not in sub.columns:
                continue
            observed = int(sub[col].notna().sum())
            if observed >= config.min_observed_rows_per_column:
                keep_cols.append(col)
        keep_cols = [col for col in dict.fromkeys(keep_cols) if col in sub.columns]
        sub = sub[keep_cols].dropna(subset=predictor_cols).reset_index(drop=True)
        sample_limit = (
            max_rows_per_survey
            or config.max_rows_by_survey.get(survey, config.max_rows_per_survey)
        )
        if len(sub) > sample_limit:
            sample_idx = rng.choice(len(sub), size=sample_limit, replace=False)
            sub = sub.iloc[sample_idx].reset_index(drop=True)
        survey_frames[survey] = sub

    return survey_frames


def build_plan(
    config: MethodBenchmarkConfig,
    max_rows_per_survey: int | None = None,
) -> dict[str, Any]:
    survey_frames = load_survey_frames(config, max_rows_per_survey=max_rows_per_survey)
    survey_summaries = []
    for survey_name, frame in survey_frames.items():
        predictor_cols = predictor_cols_for_survey(config, survey_name)
        prdc_cols = select_prdc_cols(frame, config, survey_name)
        observed_targets = {
            col: int(frame[col].notna().sum())
            for col in config.survey_target_cols.get(survey_name, [])
            if col in frame.columns
        }
        available_cols = set(predictor_cols) | set(observed_targets)
        group_counts = {}
        for group_name, group_cols in config.feature_groups.items():
            group_counts[group_name] = sum(
                1 for col in group_cols if col in available_cols
            )
        survey_summaries.append(
            {
                "survey": survey_name,
                "n_rows": len(frame),
                "predictor_cols": predictor_cols,
                "target_cols": sorted(observed_targets),
                "prdc_cols": prdc_cols,
                "prdc_complete_rows": int(frame[prdc_cols].dropna().shape[0]) if prdc_cols else 0,
                "observed_target_rows": observed_targets,
                "feature_group_column_counts": group_counts,
            }
        )

    return {
        "benchmark_id": config.benchmark_id,
        "question": config.question,
        "scale_profile_name": config.scale_profile_name,
        "scale_profile_description": config.scale_profile_description,
        "dataset_path": str(config.dataset_path),
        "artifact_root": str(config.artifact_root),
        "review_doc": str(config.review_doc),
        "shared_cols": list(config.shared_cols),
        "survey_predictor_cols": config.survey_predictor_cols,
        "survey_prdc_cols": config.survey_prdc_cols,
        "configured_target_cols": {key: list(value) for key, value in config.survey_target_cols.items()},
        "default_methods": list(config.default_methods),
        "optional_methods": list(config.optional_methods),
        "planned_methods": list(config.planned_methods),
        "feature_groups": config.feature_groups,
        "surveys": survey_summaries,
        "holdout_frac": config.holdout_frac,
        "n_generate_multiplier": config.n_generate_multiplier,
        "prdc_k": config.prdc_k,
        "min_prdc_complete_rows": config.min_prdc_complete_rows,
        "max_prdc_rows": config.max_prdc_rows,
        "seed": config.seed,
        "assumptions": list(config.assumptions),
        "open_questions": list(config.open_questions),
        "available_scale_profiles": sorted(config.scale_profiles),
        "generated_at": _now_iso(),
    }


def write_plan_artifacts(plan: dict[str, Any], config: MethodBenchmarkConfig) -> tuple[Path, Path]:
    config.artifact_root.mkdir(parents=True, exist_ok=True)
    plan_json = config.artifact_root / "plan.json"
    plan_md = config.artifact_root / "plan.md"
    plan_json.write_text(json.dumps(_to_builtin(plan), indent=2) + "\n")

    lines = [
        f"# {config.benchmark_id}",
        "",
        config.question,
        "",
    ]
    if plan.get("scale_profile_name"):
        lines.extend(
            [
                "## Scale Profile",
                "",
                f"- Name: {plan['scale_profile_name']}",
                f"- Description: {plan.get('scale_profile_description') or 'None'}",
                "",
            ]
        )
    lines.extend(
        [
        "## Core predictors",
        "",
        ", ".join(plan["shared_cols"]) or "None",
        "",
        "## Survey-specific predictors",
        "",
        ]
    )
    for survey_name, cols in plan["survey_predictor_cols"].items():
        lines.extend(
            [
                f"- {survey_name}: {', '.join(cols) if cols else 'None'}",
            ]
        )
    lines.extend(
        [
            "",
        "## Methods",
        "",
        f"Default: {', '.join(plan['default_methods']) or 'None'}",
        "",
        f"Optional: {', '.join(plan['optional_methods']) or 'None'}",
        "",
        f"Planned clean reimplementations: {', '.join(plan['planned_methods']) or 'None'}",
        "",
        "## Survey inventory",
        "",
        ]
    )
    for survey in plan["surveys"]:
        lines.extend(
            [
                f"### {survey['survey']}",
                "",
                f"- Rows: {survey['n_rows']}",
                f"- Predictors: {', '.join(survey['predictor_cols']) or 'None'}",
                f"- Target columns: {', '.join(survey['target_cols']) or 'None'}",
                f"- PRDC columns: {', '.join(survey['prdc_cols']) or 'None'}",
                f"- Complete PRDC rows: {survey['prdc_complete_rows']}",
                "",
            ]
        )
    plan_md.write_text("\n".join(lines) + "\n")
    return plan_json, plan_md


def write_scale_plan_artifacts(
    config: MethodBenchmarkConfig,
    payload: dict[str, Any],
) -> tuple[Path, Path]:
    config.artifact_root.mkdir(parents=True, exist_ok=True)
    plan_json = config.artifact_root / "scale_plan.json"
    plan_md = config.artifact_root / "scale_plan.md"
    plan_json.write_text(json.dumps(_to_builtin(payload), indent=2) + "\n")

    lines = [
        f"# {config.benchmark_id} scale plan",
        "",
        config.question,
        "",
    ]
    for profile in payload["profiles"]:
        lines.extend(
            [
                f"## {profile['scale_profile_name']}",
                "",
            ]
        )
        if profile.get("scale_profile_description"):
            lines.extend([profile["scale_profile_description"], ""])
        for survey in profile["surveys"]:
            lines.extend(
                [
                    f"- {survey['survey']}: {survey['n_rows']} rows, "
                    f"{len(survey['predictor_cols'])} predictors, "
                    f"{len(survey['target_cols'])} targets, "
                    f"{len(survey['prdc_cols'])} PRDC columns",
                ]
            )
        lines.append("")
    plan_md.write_text("\n".join(lines) + "\n")
    return plan_json, plan_md


def build_scale_plan(
    config: MethodBenchmarkConfig,
    profiles: list[str],
    *,
    max_rows_per_survey: int | None = None,
) -> dict[str, Any]:
    payload = {
        "benchmark_id": config.benchmark_id,
        "question": config.question,
        "config_path": str(config.path.relative_to(config.repo_root)),
        "artifact_root": str(config.artifact_root.relative_to(config.repo_root)),
        "generated_at": _now_iso(),
        "profiles": [],
    }
    for profile_name in profiles:
        profile_config = apply_scale_profile(config, profile_name)
        plan = build_plan(profile_config, max_rows_per_survey=max_rows_per_survey)
        write_plan_artifacts(plan, profile_config)
        payload["profiles"].append(plan)
        payload["generated_at"] = _now_iso()
        write_scale_plan_artifacts(config, payload)
    return payload


def _repeat_holdout_conditions(
    holdout: pd.DataFrame,
    shared_cols: list[str],
    multiplier: int,
    seed: int,
) -> pd.DataFrame:
    base = holdout[shared_cols].dropna().reset_index(drop=True)
    if base.empty:
        return base
    repeated = pd.concat([base] * max(1, multiplier), ignore_index=True)
    rng = np.random.RandomState(seed)
    permutation = rng.permutation(len(repeated))
    return repeated.iloc[permutation].reset_index(drop=True)


class BootstrapIndependentMethod:
    name = "Bootstrap-Independent"

    def __init__(self) -> None:
        self._shared_cols: list[str] = []
        self._target_cols: list[str] = []
        self._condition_pool: pd.DataFrame | None = None
        self._observed_values: dict[str, np.ndarray] = {}

    def fit(
        self,
        train_df: pd.DataFrame,
        shared_cols: list[str],
        target_cols: list[str],
    ) -> BootstrapIndependentMethod:
        self._shared_cols = list(shared_cols)
        self._target_cols = list(target_cols)
        self._condition_pool = train_df[shared_cols].dropna().reset_index(drop=True)
        self._observed_values = {
            col: train_df[col].dropna().to_numpy()
            for col in target_cols
            if col in train_df.columns and train_df[col].notna().any()
        }
        return self

    def generate(self, conditions: pd.DataFrame, seed: int = 42) -> pd.DataFrame:
        rng = np.random.RandomState(seed)
        synthetic = conditions.copy().reset_index(drop=True)
        for col in self._target_cols:
            observed = self._observed_values.get(col)
            if observed is None or len(observed) == 0:
                synthetic[col] = np.nan
                continue
            sample_idx = rng.choice(len(observed), size=len(synthetic), replace=True)
            synthetic[col] = observed[sample_idx]
        return synthetic


class ColumnwiseQRFMethod:
    def __init__(
        self,
        *,
        name: str,
        n_estimators: int = 100,
        zero_inflated: bool = False,
        zero_threshold: float = 0.05,
        zero_head_model: str = "rf",
        zero_head_n_estimators: int = 50,
        zero_head_max_iter: int = 150,
        zero_head_learning_rate: float = 0.05,
        zero_head_max_depth: int | None = 6,
        zero_head_max_leaf_nodes: int = 31,
        zero_head_min_samples_leaf: int = 40,
        zero_head_l2_regularization: float = 0.0,
        quantiles: list[float] | None = None,
        nonnegative_cols: set[str] | None = None,
    ) -> None:
        self.name = name
        self.n_estimators = n_estimators
        self.zero_inflated = zero_inflated
        self.zero_threshold = zero_threshold
        self.zero_head_model = zero_head_model
        self.zero_head_n_estimators = zero_head_n_estimators
        self.zero_head_max_iter = zero_head_max_iter
        self.zero_head_learning_rate = zero_head_learning_rate
        self.zero_head_max_depth = zero_head_max_depth
        self.zero_head_max_leaf_nodes = zero_head_max_leaf_nodes
        self.zero_head_min_samples_leaf = zero_head_min_samples_leaf
        self.zero_head_l2_regularization = zero_head_l2_regularization
        self.quantiles = quantiles or [0.05, 0.1, 0.25, 0.5, 0.75, 0.9, 0.95]
        self.nonnegative_cols = nonnegative_cols or set()
        self._shared_cols: list[str] = []
        self._target_cols: list[str] = []
        self._models: dict[str, Any] = {}
        self._zero_models: dict[str, Any] = {}

    def _build_zero_model(self) -> Any:
        if self.zero_head_model == "rf":
            return RandomForestClassifier(
                n_estimators=self.zero_head_n_estimators,
                random_state=42,
                n_jobs=-1,
            )
        if self.zero_head_model == "gbdt":
            return HistGradientBoostingClassifier(
                max_iter=self.zero_head_max_iter,
                learning_rate=self.zero_head_learning_rate,
                max_depth=self.zero_head_max_depth,
                max_leaf_nodes=self.zero_head_max_leaf_nodes,
                min_samples_leaf=self.zero_head_min_samples_leaf,
                l2_regularization=self.zero_head_l2_regularization,
                random_state=42,
            )
        raise KeyError(f"Unknown zero_head_model '{self.zero_head_model}'")

    def fit(
        self,
        train_df: pd.DataFrame,
        shared_cols: list[str],
        target_cols: list[str],
    ) -> ColumnwiseQRFMethod:
        if importlib.util.find_spec("quantile_forest") is None:
            raise ImportError("quantile-forest is required for QRF benchmark methods")
        from quantile_forest import RandomForestQuantileRegressor

        self._shared_cols = list(shared_cols)
        self._target_cols = list(target_cols)
        self._models = {}
        self._zero_models = {}

        for col in target_cols:
            subset = train_df[shared_cols + [col]].dropna()
            if len(subset) < 25:
                continue
            x_values = subset[shared_cols].to_numpy(dtype=float)
            y_values = subset[col].to_numpy(dtype=float)

            if (
                self.zero_inflated
                and col in self.nonnegative_cols
                and (y_values == 0).mean() >= self.zero_threshold
                and (y_values == 0).sum() >= 10
                and (y_values > 0).sum() >= 10
            ):
                zero_model = self._build_zero_model()
                zero_model.fit(x_values, (y_values > 0).astype(int))
                self._zero_models[col] = zero_model
                x_values = x_values[y_values > 0]
                y_values = y_values[y_values > 0]

            model = RandomForestQuantileRegressor(
                n_estimators=self.n_estimators,
                random_state=42,
                n_jobs=-1,
            )
            model.fit(x_values, y_values)
            self._models[col] = model

        return self

    def generate(self, conditions: pd.DataFrame, seed: int = 42) -> pd.DataFrame:
        rng = np.random.RandomState(seed)
        synthetic = conditions.copy().reset_index(drop=True)
        x_values = conditions[self._shared_cols].to_numpy(dtype=float)

        for col in self._target_cols:
            model = self._models.get(col)
            if model is None:
                synthetic[col] = np.nan
                continue

            values = np.zeros(len(synthetic), dtype=float)
            target_rows = np.ones(len(synthetic), dtype=bool)

            if col in self._zero_models:
                zero_model = self._zero_models[col]
                probabilities = zero_model.predict_proba(x_values)
                positive_probs = probabilities[:, 1] if probabilities.shape[1] > 1 else np.zeros(len(synthetic))
                target_rows = rng.random(len(synthetic)) < positive_probs
                values[:] = 0.0

            if target_rows.any():
                predictions = model.predict(x_values[target_rows], quantiles=self.quantiles)
                quantile_choices = rng.choice(len(self.quantiles), size=target_rows.sum())
                draws = predictions[np.arange(target_rows.sum()), quantile_choices]
                if col in self.nonnegative_cols:
                    draws = np.maximum(draws, 0.0)
                values[target_rows] = draws

            synthetic[col] = values

        return synthetic


class ColumnwiseQDNNMethod:
    def __init__(
        self,
        *,
        name: str,
        hidden_dim: int = 64,
        n_hidden: int = 2,
        epochs: int = 40,
        batch_size: int = 256,
        learning_rate: float = 1e-3,
        zero_inflated: bool = False,
        zero_threshold: float = 0.05,
        quantiles: list[float] | None = None,
        nonnegative_cols: set[str] | None = None,
    ) -> None:
        self.name = name
        self.hidden_dim = hidden_dim
        self.n_hidden = n_hidden
        self.epochs = epochs
        self.batch_size = batch_size
        self.learning_rate = learning_rate
        self.zero_inflated = zero_inflated
        self.zero_threshold = zero_threshold
        self.quantiles = quantiles or [0.05, 0.1, 0.25, 0.5, 0.75, 0.9, 0.95]
        self.nonnegative_cols = nonnegative_cols or set()
        self._shared_cols: list[str] = []
        self._target_cols: list[str] = []
        self._models: dict[str, Any] = {}
        self._zero_models: dict[str, Any] = {}
        self._transforms: dict[str, dict[str, float | bool]] = {}

    def fit(
        self,
        train_df: pd.DataFrame,
        shared_cols: list[str],
        target_cols: list[str],
    ) -> ColumnwiseQDNNMethod:
        import torch
        import torch.nn as nn

        self._shared_cols = list(shared_cols)
        self._target_cols = list(target_cols)
        self._models = {}
        self._zero_models = {}
        self._transforms = {}

        for col in target_cols:
            subset = train_df[shared_cols + [col]].dropna()
            if len(subset) < 25:
                continue
            x_values = subset[shared_cols].to_numpy(dtype=float)
            y_values = subset[col].to_numpy(dtype=float)

            if (
                self.zero_inflated
                and col in self.nonnegative_cols
                and (y_values == 0).mean() >= self.zero_threshold
                and (y_values == 0).sum() >= 10
                and (y_values > 0).sum() >= 10
            ):
                zero_model = RandomForestClassifier(
                    n_estimators=50,
                    random_state=42,
                    n_jobs=-1,
                )
                zero_model.fit(x_values, (y_values > 0).astype(int))
                self._zero_models[col] = zero_model
                x_values = x_values[y_values > 0]
                y_values = y_values[y_values > 0]

            use_log = col in self.nonnegative_cols and (y_values > 0).all()
            transformed = np.log1p(y_values) if use_log else y_values.copy()
            y_mean = float(transformed.mean())
            y_std = float(max(transformed.std(), 1e-6))
            y_norm = (transformed - y_mean) / y_std
            self._transforms[col] = {
                "use_log": use_log,
                "mean": y_mean,
                "std": y_std,
            }

            layers: list[Any] = [nn.Linear(x_values.shape[1], self.hidden_dim), nn.ReLU()]
            for _ in range(self.n_hidden - 1):
                layers.extend([nn.Linear(self.hidden_dim, self.hidden_dim), nn.ReLU()])
            layers.append(nn.Linear(self.hidden_dim, len(self.quantiles)))
            model = nn.Sequential(*layers)

            quantiles_tensor = torch.tensor(self.quantiles, dtype=torch.float32)
            x_tensor = torch.tensor(x_values, dtype=torch.float32)
            y_tensor = torch.tensor(y_norm, dtype=torch.float32).unsqueeze(1)

            optimizer = torch.optim.Adam(model.parameters(), lr=self.learning_rate)
            dataset = torch.utils.data.TensorDataset(x_tensor, y_tensor)
            generator = torch.Generator()
            generator.manual_seed(42)
            loader = torch.utils.data.DataLoader(
                dataset,
                batch_size=min(self.batch_size, len(dataset)),
                shuffle=True,
                generator=generator,
            )

            model.train()
            for _ in range(self.epochs):
                for batch_x, batch_y in loader:
                    optimizer.zero_grad()
                    pred = model(batch_x)
                    errors = batch_y - pred
                    loss = torch.max(
                        quantiles_tensor * errors,
                        (quantiles_tensor - 1.0) * errors,
                    ).mean()
                    loss.backward()
                    optimizer.step()

            model.eval()
            self._models[col] = model

        return self

    def generate(self, conditions: pd.DataFrame, seed: int = 42) -> pd.DataFrame:
        import torch

        rng = np.random.RandomState(seed)
        synthetic = conditions.copy().reset_index(drop=True)
        x_values = conditions[self._shared_cols].to_numpy(dtype=float)
        x_tensor = torch.tensor(x_values, dtype=torch.float32)

        for col in self._target_cols:
            model = self._models.get(col)
            if model is None:
                synthetic[col] = np.nan
                continue

            values = np.zeros(len(synthetic), dtype=float)
            target_rows = np.ones(len(synthetic), dtype=bool)
            if col in self._zero_models:
                zero_model = self._zero_models[col]
                probabilities = zero_model.predict_proba(x_values)
                positive_probs = probabilities[:, 1] if probabilities.shape[1] > 1 else np.zeros(len(synthetic))
                target_rows = rng.random(len(synthetic)) < positive_probs
                values[:] = 0.0

            if target_rows.any():
                with torch.no_grad():
                    predictions = model(x_tensor[target_rows]).numpy()
                quantile_choices = rng.choice(len(self.quantiles), size=target_rows.sum())
                draws = predictions[np.arange(target_rows.sum()), quantile_choices]
                stats = self._transforms[col]
                draws = draws * float(stats["std"]) + float(stats["mean"])
                if bool(stats["use_log"]):
                    draws = np.expm1(np.clip(draws, -20.0, 15.0))
                draws = np.nan_to_num(draws, nan=0.0, posinf=0.0, neginf=0.0)
                if col in self.nonnegative_cols:
                    draws = np.maximum(draws, 0.0)
                values[target_rows] = draws

            synthetic[col] = values

        return synthetic


class ColumnwiseGBDTMethod:
    def __init__(
        self,
        *,
        name: str,
        max_iter: int = 200,
        learning_rate: float = 0.05,
        max_depth: int | None = 6,
        max_leaf_nodes: int = 31,
        min_samples_leaf: int = 40,
        l2_regularization: float = 0.0,
        zero_inflated: bool = False,
        zero_threshold: float = 0.05,
        quantiles: list[float] | None = None,
        nonnegative_cols: set[str] | None = None,
    ) -> None:
        self.name = name
        self.max_iter = max_iter
        self.learning_rate = learning_rate
        self.max_depth = max_depth
        self.max_leaf_nodes = max_leaf_nodes
        self.min_samples_leaf = min_samples_leaf
        self.l2_regularization = l2_regularization
        self.zero_inflated = zero_inflated
        self.zero_threshold = zero_threshold
        self.quantiles = quantiles or [0.05, 0.1, 0.25, 0.5, 0.75, 0.9, 0.95]
        self.nonnegative_cols = nonnegative_cols or set()
        self._shared_cols: list[str] = []
        self._target_cols: list[str] = []
        self._models: dict[str, list[HistGradientBoostingRegressor]] = {}
        self._zero_models: dict[str, HistGradientBoostingClassifier] = {}

    def _build_regressor(self, quantile: float) -> HistGradientBoostingRegressor:
        return HistGradientBoostingRegressor(
            loss="quantile",
            quantile=quantile,
            max_iter=self.max_iter,
            learning_rate=self.learning_rate,
            max_depth=self.max_depth,
            max_leaf_nodes=self.max_leaf_nodes,
            min_samples_leaf=self.min_samples_leaf,
            l2_regularization=self.l2_regularization,
            random_state=42,
        )

    def fit(
        self,
        train_df: pd.DataFrame,
        shared_cols: list[str],
        target_cols: list[str],
    ) -> ColumnwiseGBDTMethod:
        self._shared_cols = list(shared_cols)
        self._target_cols = list(target_cols)
        self._models = {}
        self._zero_models = {}

        for col in target_cols:
            subset = train_df[shared_cols + [col]].dropna()
            if len(subset) < 25:
                continue
            x_values = subset[shared_cols].to_numpy(dtype=float)
            y_values = subset[col].to_numpy(dtype=float)

            if (
                self.zero_inflated
                and col in self.nonnegative_cols
                and (y_values == 0).mean() >= self.zero_threshold
                and (y_values == 0).sum() >= 10
                and (y_values > 0).sum() >= 10
            ):
                zero_model = HistGradientBoostingClassifier(
                    max_iter=min(self.max_iter, 200),
                    learning_rate=self.learning_rate,
                    max_depth=self.max_depth,
                    max_leaf_nodes=self.max_leaf_nodes,
                    min_samples_leaf=self.min_samples_leaf,
                    l2_regularization=self.l2_regularization,
                    random_state=42,
                )
                zero_model.fit(x_values, (y_values > 0).astype(int))
                self._zero_models[col] = zero_model
                x_values = x_values[y_values > 0]
                y_values = y_values[y_values > 0]

            if len(y_values) < 25:
                continue

            models = []
            for quantile in self.quantiles:
                model = self._build_regressor(quantile)
                model.fit(x_values, y_values)
                models.append(model)
            self._models[col] = models

        return self

    def generate(self, conditions: pd.DataFrame, seed: int = 42) -> pd.DataFrame:
        rng = np.random.RandomState(seed)
        synthetic = conditions.copy().reset_index(drop=True)
        x_values = conditions[self._shared_cols].to_numpy(dtype=float)

        for col in self._target_cols:
            models = self._models.get(col)
            if not models:
                synthetic[col] = np.nan
                continue

            values = np.zeros(len(synthetic), dtype=float)
            target_rows = np.ones(len(synthetic), dtype=bool)
            if col in self._zero_models:
                zero_model = self._zero_models[col]
                probabilities = zero_model.predict_proba(x_values)
                positive_probs = (
                    probabilities[:, 1]
                    if probabilities.shape[1] > 1
                    else np.zeros(len(synthetic))
                )
                target_rows = rng.random(len(synthetic)) < positive_probs
                values[:] = 0.0

            if target_rows.any():
                target_x = x_values[target_rows]
                prediction_matrix = np.column_stack(
                    [model.predict(target_x) for model in models]
                )
                quantile_choices = rng.choice(len(models), size=target_rows.sum())
                draws = prediction_matrix[
                    np.arange(target_rows.sum()),
                    quantile_choices,
                ]
                if col in self.nonnegative_cols:
                    draws = np.maximum(draws, 0.0)
                values[target_rows] = draws

            synthetic[col] = values

        return synthetic


class StackedMAFMethod:
    def __init__(
        self,
        *,
        name: str,
        n_layers: int = 6,
        hidden_dim: int = 64,
        epochs: int = 40,
        batch_size: int = 256,
        learning_rate: float = 1e-3,
        zero_inflated: bool = True,
    ) -> None:
        self.name = name
        self.n_layers = n_layers
        self.hidden_dim = hidden_dim
        self.epochs = epochs
        self.batch_size = batch_size
        self.learning_rate = learning_rate
        self.zero_inflated = zero_inflated
        self._shared_cols: list[str] = []
        self._target_cols: list[str] = []
        self._model: Any | None = None

    def fit(
        self,
        train_df: pd.DataFrame,
        shared_cols: list[str],
        target_cols: list[str],
    ) -> StackedMAFMethod:
        from microplex.synthesizer import Synthesizer

        self._shared_cols = list(shared_cols)
        self._target_cols = list(target_cols)
        model = Synthesizer(
            target_vars=target_cols,
            condition_vars=shared_cols,
            n_layers=self.n_layers,
            hidden_dim=self.hidden_dim,
            zero_inflated=self.zero_inflated,
            log_transform=False,
        )
        model.fit(
            train_df[shared_cols + target_cols].copy(),
            weight_col=None,
            epochs=self.epochs,
            batch_size=self.batch_size,
            learning_rate=self.learning_rate,
            verbose=False,
        )
        self._model = model
        return self

    def generate(self, conditions: pd.DataFrame, seed: int = 42) -> pd.DataFrame:
        if self._model is None:
            raise RuntimeError("MAF benchmark method must be fitted before generation")
        return self._model.generate(conditions.reset_index(drop=True), seed=seed)


def build_method(
    method_name: str,
    config: MethodBenchmarkConfig,
) -> ConditionalMethod:
    params = dict(config.method_params.get(method_name, {}))

    if method_name == "bootstrap_independent":
        return BootstrapIndependentMethod()
    if method_name == "qrf":
        return ColumnwiseQRFMethod(
            name="QRF",
            zero_inflated=False,
            nonnegative_cols=config.nonnegative_cols,
            **params,
        )
    if method_name == "zi_qrf":
        return ColumnwiseQRFMethod(
            name="ZI-QRF",
            zero_inflated=True,
            nonnegative_cols=config.nonnegative_cols,
            **params,
        )
    if method_name == "zi_qrf_gbdt_head":
        return ColumnwiseQRFMethod(
            name="ZI-QRF (GBDT Head)",
            zero_inflated=True,
            zero_head_model="gbdt",
            nonnegative_cols=config.nonnegative_cols,
            **params,
        )
    if method_name == "qdnn":
        return ColumnwiseQDNNMethod(
            name="QDNN",
            zero_inflated=False,
            nonnegative_cols=config.nonnegative_cols,
            **params,
        )
    if method_name == "zi_qdnn":
        return ColumnwiseQDNNMethod(
            name="ZI-QDNN",
            zero_inflated=True,
            nonnegative_cols=config.nonnegative_cols,
            **params,
        )
    if method_name == "gbdt":
        return ColumnwiseGBDTMethod(
            name="GBDT",
            zero_inflated=False,
            nonnegative_cols=config.nonnegative_cols,
            **params,
        )
    if method_name == "zi_gbdt":
        return ColumnwiseGBDTMethod(
            name="ZI-GBDT",
            zero_inflated=True,
            nonnegative_cols=config.nonnegative_cols,
            **params,
        )
    if method_name == "maf":
        return StackedMAFMethod(name="MAF", zero_inflated=False, **params)
    if method_name == "zi_maf":
        return StackedMAFMethod(name="ZI-MAF", zero_inflated=True, **params)
    raise KeyError(f"Unknown benchmark method '{method_name}'")


def split_surveys(
    survey_frames: dict[str, pd.DataFrame],
    config: MethodBenchmarkConfig,
    holdout_frac: float,
    seed: int,
) -> tuple[dict[str, pd.DataFrame], dict[str, pd.DataFrame], dict[str, Any]]:
    rng = np.random.RandomState(seed)
    trains: dict[str, pd.DataFrame] = {}
    holdouts: dict[str, pd.DataFrame] = {}
    manifest = {"seed": seed, "surveys": []}

    for survey_name, frame in survey_frames.items():
        predictor_cols = predictor_cols_for_survey(config, survey_name)
        n_rows = len(frame)
        n_holdout = max(1, int(n_rows * holdout_frac))
        permutation = rng.permutation(n_rows)
        holdout_idx = permutation[:n_holdout]
        train_idx = permutation[n_holdout:]
        train = frame.iloc[train_idx].reset_index(drop=True)
        holdout = frame.iloc[holdout_idx].reset_index(drop=True)
        trains[survey_name] = train
        holdouts[survey_name] = holdout
        manifest["surveys"].append(
            {
                "survey": survey_name,
                "n_rows": n_rows,
                "n_train": len(train),
                "n_holdout": len(holdout),
                "predictor_cols": predictor_cols,
                "target_cols": [
                    col
                    for col in config.survey_target_cols.get(survey_name, [])
                    if col in frame.columns
                ],
                "prdc_cols": [
                    col
                    for col in prdc_cols_for_survey(config, survey_name)
                    if col in frame.columns
                ],
                "train_indices": train_idx.tolist(),
                "holdout_indices": holdout_idx.tolist(),
            }
        )

    return trains, holdouts, manifest


def _infer_column_mode(
    holdout_series: pd.Series,
    synthetic_series: pd.Series,
    config: MethodBenchmarkConfig,
    column: str,
) -> str:
    observed = pd.concat([holdout_series.dropna(), synthetic_series.dropna()], ignore_index=True)
    if column in config.binary_cols:
        return "binary"
    if column in config.categorical_cols:
        return "categorical"
    unique_values = pd.unique(observed)
    if len(unique_values) <= 2 and set(np.round(unique_values.astype(float), 8)).issubset({0.0, 1.0}):
        return "binary"
    if len(unique_values) <= 20 and np.allclose(unique_values, np.round(unique_values), atol=1e-8):
        return "discrete"
    return "continuous"


def compute_column_support(
    holdout_series: pd.Series,
    synthetic_series: pd.Series,
    column: str,
    config: MethodBenchmarkConfig,
) -> ColumnSupportMetric:
    holdout_clean = holdout_series.dropna()
    synthetic_clean = synthetic_series.dropna()
    if holdout_clean.empty or synthetic_clean.empty:
        return ColumnSupportMetric(
            column=column,
            mode="missing",
            support_recall=None,
            zero_rate_abs_error=None,
            nonnegative_violation_rate=None,
        )

    mode = _infer_column_mode(holdout_clean, synthetic_clean, config, column)
    if mode in {"binary", "categorical", "discrete"}:
        holdout_values = set(_to_builtin(value) for value in holdout_clean.unique())
        synthetic_values = set(_to_builtin(value) for value in synthetic_clean.unique())
        support_recall = len(holdout_values & synthetic_values) / len(holdout_values)
    else:
        synth_min = float(synthetic_clean.min())
        synth_max = float(synthetic_clean.max())
        holdout_values = holdout_clean.to_numpy(dtype=float)
        support_recall = float(((holdout_values >= synth_min) & (holdout_values <= synth_max)).mean())

    zero_rate_abs_error = None
    if column in config.nonnegative_cols:
        zero_rate_abs_error = abs(
            float((holdout_clean == 0).mean()) - float((synthetic_clean == 0).mean())
        )

    nonnegative_violation_rate = None
    if column in config.nonnegative_cols:
        nonnegative_violation_rate = float((synthetic_clean < 0).mean())

    return ColumnSupportMetric(
        column=column,
        mode=mode,
        support_recall=support_recall,
        zero_rate_abs_error=zero_rate_abs_error,
        nonnegative_violation_rate=nonnegative_violation_rate,
    )


def _mean_or_none(values: list[float | None]) -> float | None:
    filtered = [value for value in values if value is not None]
    if not filtered:
        return None
    return float(np.mean(filtered))


def _prdc_scalar(prdc: Any, metric: str) -> float:
    if isinstance(prdc, dict):
        return float(prdc[metric])
    return float(getattr(prdc, metric))


def _safe_prdc_k(n_real: int, n_synth: int, desired_k: int) -> int:
    # The canonical prdc implementation computes k+1 neighbors on each sample
    # set, so both sides need at least k+2 complete rows.
    return max(0, min(desired_k, n_real - 2, n_synth - 2))


def summarize_support_groups(
    holdout: pd.DataFrame,
    synthetic: pd.DataFrame,
    config: MethodBenchmarkConfig,
    target_cols: list[str],
) -> tuple[list[dict[str, Any]], list[ColumnSupportMetric]]:
    column_metrics = []
    common_cols = [col for col in target_cols if col in holdout.columns and col in synthetic.columns]
    for col in common_cols:
        column_metrics.append(compute_column_support(holdout[col], synthetic[col], col, config))

    metrics_by_column = {metric.column: metric for metric in column_metrics}
    group_rows = []
    for group_name, group_cols in config.feature_groups.items():
        group_metrics = [metrics_by_column[col] for col in group_cols if col in metrics_by_column]
        if not group_metrics:
            continue
        group_rows.append(
            {
                "group": group_name,
                "n_columns": len(group_metrics),
                "support_recall_mean": _mean_or_none([metric.support_recall for metric in group_metrics]),
                "zero_rate_abs_error_mean": _mean_or_none([metric.zero_rate_abs_error for metric in group_metrics]),
                "nonnegative_violation_rate_mean": _mean_or_none(
                    [metric.nonnegative_violation_rate for metric in group_metrics]
                ),
            }
        )

    return group_rows, column_metrics


def evaluate_method(
    method_key: str,
    trains: dict[str, pd.DataFrame],
    holdouts: dict[str, pd.DataFrame],
    config: MethodBenchmarkConfig,
) -> dict[str, Any]:
    from microplex.eval import compute_prdc

    survey_rows = []
    group_rows = []
    total_generated = 0
    total_train_rows = 0
    total_targets_fit = 0
    generation_seconds_total = 0.0
    fit_seconds_total = 0.0
    scoring_seconds_total = 0.0
    for survey_index, survey_name in enumerate(config.surveys):
        train_df = trains[survey_name]
        holdout = holdouts[survey_name]
        predictor_cols = predictor_cols_for_survey(config, survey_name)
        target_cols = [
            col
            for col in config.survey_target_cols.get(survey_name, [])
            if col in train_df.columns and train_df[col].notna().any()
        ]
        method = build_method(method_key, config)

        fit_started = perf_counter()
        method.fit(train_df, predictor_cols, target_cols)
        fit_seconds = perf_counter() - fit_started
        fit_seconds_total += fit_seconds
        total_train_rows += len(train_df)
        total_targets_fit += len(target_cols)

        conditions = _repeat_holdout_conditions(
            holdout,
            predictor_cols,
            config.n_generate_multiplier,
            config.seed + survey_index,
        )
        generate_started = perf_counter()
        synthetic = method.generate(conditions, seed=config.seed + survey_index)
        generation_seconds = perf_counter() - generate_started
        generation_seconds_total += generation_seconds
        total_generated += len(synthetic)

        score_started = perf_counter()
        prdc_cols = [
            col
            for col in select_prdc_cols(holdout, config, survey_name)
            if col in synthetic.columns
        ]

        holdout_prdc_available = holdout[prdc_cols].dropna() if prdc_cols else holdout.iloc[0:0]
        synthetic_prdc_available = synthetic[prdc_cols].dropna() if prdc_cols else synthetic.iloc[0:0]
        holdout_prdc = _sample_prdc_frame(
            holdout_prdc_available,
            config.max_prdc_rows,
            config.seed + survey_index,
        )
        synthetic_prdc = _sample_prdc_frame(
            synthetic_prdc_available,
            config.max_prdc_rows,
            config.seed + 10_000 + survey_index,
        )
        effective_k = _safe_prdc_k(len(holdout_prdc), len(synthetic_prdc), config.prdc_k)
        if prdc_cols and effective_k >= 1:
            prdc = compute_prdc(
                holdout_prdc.to_numpy(dtype=float),
                synthetic_prdc.to_numpy(dtype=float),
                k=effective_k,
            )
        else:
            prdc = {"precision": 0.0, "recall": 0.0, "density": 0.0, "coverage": 0.0}

        support_groups, column_metrics = summarize_support_groups(
            holdout,
            synthetic,
            config,
            target_cols,
        )
        overall_support_recall = _mean_or_none([metric.support_recall for metric in column_metrics])
        overall_zero_error = _mean_or_none([metric.zero_rate_abs_error for metric in column_metrics])
        overall_nonnegative_violation = _mean_or_none(
            [metric.nonnegative_violation_rate for metric in column_metrics]
        )
        scoring_seconds = perf_counter() - score_started
        scoring_seconds_total += scoring_seconds

        survey_rows.append(
            {
                "scale_profile_name": config.scale_profile_name,
                "method_key": method_key,
                "method_name": method.name,
                "survey": survey_name,
                "n_predictor_cols": len(predictor_cols),
                "n_target_cols": len(target_cols),
                "n_planned_prdc_cols": len(prdc_cols_for_survey(config, survey_name)),
                "coverage": _prdc_scalar(prdc, "coverage"),
                "precision": _prdc_scalar(prdc, "precision"),
                "density": _prdc_scalar(prdc, "density"),
                "recall": _prdc_scalar(prdc, "recall"),
                "n_holdout_rows": len(holdout),
                "n_synthetic_rows": len(synthetic),
                "n_prdc_cols": len(prdc_cols),
                "n_holdout_prdc_rows_available": len(holdout_prdc_available),
                "n_synthetic_prdc_rows_available": len(synthetic_prdc_available),
                "n_holdout_prdc_rows": len(holdout_prdc),
                "n_synthetic_prdc_rows": len(synthetic_prdc),
                "fit_seconds": fit_seconds,
                "generation_seconds": generation_seconds,
                "scoring_seconds": scoring_seconds,
                "survey_runtime_seconds": fit_seconds + generation_seconds + scoring_seconds,
                "generated_rows_per_second": (
                    float(len(synthetic) / generation_seconds) if generation_seconds > 0 else None
                ),
                "support_recall_mean": overall_support_recall,
                "zero_rate_abs_error_mean": overall_zero_error,
                "nonnegative_violation_rate_mean": overall_nonnegative_violation,
                "column_support": [_to_builtin(metric.__dict__) for metric in column_metrics],
            }
        )

        for group_row in support_groups:
            group_rows.append(
                {
                    "method_key": method_key,
                    "method_name": method.name,
                    "survey": survey_name,
                    **group_row,
                }
            )

    mean_coverage = float(np.mean([row["coverage"] for row in survey_rows])) if survey_rows else 0.0
    mean_support = _mean_or_none([row["support_recall_mean"] for row in survey_rows])
    return {
        "scale_profile_name": config.scale_profile_name,
        "method_key": method_key,
        "method_name": survey_rows[0]["method_name"] if survey_rows else method_key,
        "train_rows": total_train_rows,
        "holdout_rows_total": int(sum(len(frame) for frame in holdouts.values())),
        "n_targets_fit": total_targets_fit,
        "n_generate": total_generated,
        "fit_seconds": fit_seconds_total,
        "generation_seconds_total": generation_seconds_total,
        "scoring_seconds_total": scoring_seconds_total,
        "runtime_seconds_total": fit_seconds_total + generation_seconds_total + scoring_seconds_total,
        "surveys": survey_rows,
        "support_groups": group_rows,
        "mean_coverage": mean_coverage,
        "mean_support_recall": mean_support,
    }


def write_results_artifacts(config: MethodBenchmarkConfig, payload: dict[str, Any]) -> tuple[Path, Path, Path]:
    config.artifact_root.mkdir(parents=True, exist_ok=True)
    results_json = config.artifact_root / "results.json"
    survey_csv = config.artifact_root / "survey_results.csv"
    support_csv = config.artifact_root / "support_group_results.csv"
    runtime_csv = config.artifact_root / "method_runtime.csv"
    summary_md = config.artifact_root / "summary.md"

    results_json.write_text(json.dumps(_to_builtin(payload), indent=2) + "\n")

    survey_rows = []
    support_rows = []
    runtime_rows = []
    for result in payload["methods"]:
        runtime_rows.append(
            {
                key: result.get(key)
                for key in [
                    "scale_profile_name",
                    "method_key",
                    "method_name",
                    "train_rows",
                    "holdout_rows_total",
                    "n_targets_fit",
                    "n_generate",
                    "fit_seconds",
                    "generation_seconds_total",
                    "scoring_seconds_total",
                    "runtime_seconds_total",
                    "wall_clock_seconds",
                    "mean_coverage",
                    "mean_support_recall",
                    "error",
                ]
            }
        )
        for survey in result["surveys"]:
            survey_rows.append(
                {
                    key: survey[key]
                    for key in [
                        "scale_profile_name",
                        "method_key",
                        "method_name",
                        "survey",
                        "n_predictor_cols",
                        "n_target_cols",
                        "n_planned_prdc_cols",
                        "coverage",
                        "precision",
                        "density",
                        "recall",
                        "n_holdout_rows",
                        "n_synthetic_rows",
                        "n_prdc_cols",
                        "n_holdout_prdc_rows_available",
                        "n_synthetic_prdc_rows_available",
                        "n_holdout_prdc_rows",
                        "n_synthetic_prdc_rows",
                        "fit_seconds",
                        "generation_seconds",
                        "scoring_seconds",
                        "survey_runtime_seconds",
                        "generated_rows_per_second",
                        "support_recall_mean",
                        "zero_rate_abs_error_mean",
                        "nonnegative_violation_rate_mean",
                    ]
                }
            )
        support_rows.extend(result["support_groups"])

    with survey_csv.open("w", newline="") as handle:
        fieldnames = list(survey_rows[0].keys()) if survey_rows else [
            "scale_profile_name",
            "method_key",
            "method_name",
            "survey",
            "n_predictor_cols",
            "n_target_cols",
            "n_planned_prdc_cols",
            "coverage",
            "precision",
            "density",
            "recall",
            "n_holdout_rows",
            "n_synthetic_rows",
            "n_prdc_cols",
            "n_holdout_prdc_rows_available",
            "n_synthetic_prdc_rows_available",
            "n_holdout_prdc_rows",
            "n_synthetic_prdc_rows",
            "fit_seconds",
            "generation_seconds",
            "scoring_seconds",
            "survey_runtime_seconds",
            "generated_rows_per_second",
            "support_recall_mean",
            "zero_rate_abs_error_mean",
            "nonnegative_violation_rate_mean",
        ]
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(survey_rows)

    with support_csv.open("w", newline="") as handle:
        fieldnames = list(support_rows[0].keys()) if support_rows else [
            "method_key",
            "method_name",
            "survey",
            "group",
            "n_columns",
            "support_recall_mean",
            "zero_rate_abs_error_mean",
            "nonnegative_violation_rate_mean",
        ]
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(support_rows)

    with runtime_csv.open("w", newline="") as handle:
        fieldnames = list(runtime_rows[0].keys()) if runtime_rows else [
            "scale_profile_name",
            "method_key",
            "method_name",
            "train_rows",
            "holdout_rows_total",
            "n_targets_fit",
            "n_generate",
            "fit_seconds",
            "generation_seconds_total",
            "scoring_seconds_total",
            "runtime_seconds_total",
            "wall_clock_seconds",
            "mean_coverage",
            "mean_support_recall",
            "error",
        ]
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(runtime_rows)

    ranked = sorted(
        payload["methods"],
        key=lambda row: (
            -(row["mean_coverage"]),
            -(row["mean_support_recall"] if row["mean_support_recall"] is not None else -math.inf),
        ),
    )
    successful = [result for result in ranked if not result.get("error")]
    reference_result = successful[0] if successful else None
    unique_predictors = sorted(
        {
            col
            for survey_name in config.surveys
            for col in predictor_cols_for_survey(config, survey_name)
        }
    )
    unique_targets = sorted(
        {
            col
            for survey_name in config.surveys
            for col in config.survey_target_cols.get(survey_name, [])
        }
    )
    lines = [
        f"# {config.benchmark_id} summary",
        "",
        config.question,
        "",
    ]
    if config.scale_profile_name:
        lines.extend(
            [
                "## Scale Profile",
                "",
                f"- Name: {config.scale_profile_name}",
                f"- Description: {config.scale_profile_description or 'None'}",
                "",
            ]
        )
    lines.extend(
        [
        "## Scale",
        "",
        f"- Unique predictor columns: {len(unique_predictors)}",
        f"- Unique target columns: {len(unique_targets)}",
        ]
    )
    if reference_result is not None:
        lines.extend(
            [
                f"- Train rows total: {reference_result['train_rows']}",
                f"- Holdout rows total: {reference_result['holdout_rows_total']}",
                f"- Generated rows per method: {reference_result['n_generate']}",
            ]
        )
    lines.extend(
        [
            "",
            "## Survey surfaces",
            "",
        ]
    )
    survey_rows_by_name = {}
    if reference_result is not None:
        survey_rows_by_name = {
            survey_row["survey"]: survey_row for survey_row in reference_result["surveys"]
        }
    for survey_name in config.surveys:
        survey_row = survey_rows_by_name.get(survey_name)
        predictor_count = (
            survey_row["n_predictor_cols"]
            if survey_row is not None
            else len(predictor_cols_for_survey(config, survey_name))
        )
        target_count = (
            survey_row["n_target_cols"]
            if survey_row is not None
            else len(config.survey_target_cols.get(survey_name, []))
        )
        prdc_count = (
            survey_row["n_prdc_cols"]
            if survey_row is not None
            else len(prdc_cols_for_survey(config, survey_name))
        )
        lines.append(
            f"- {survey_name}: {predictor_count} predictors, {target_count} targets, {prdc_count} PRDC columns"
        )
    lines.extend(
        [
            "",
        "## Ranking",
        "",
        ]
    )
    for result in ranked:
        if result.get("error"):
            lines.append(f"- {result['method_name']}: error={result['error']}")
            continue
        support_text = "n/a" if result["mean_support_recall"] is None else f"{result['mean_support_recall']:.3f}"
        lines.append(
            f"- {result['method_name']}: mean coverage={result['mean_coverage']:.3f}, "
            f"mean support recall={support_text}, "
            f"wall clock={result.get('wall_clock_seconds', 0.0):.2f}s"
        )
    summary_md.write_text("\n".join(lines) + "\n")
    return results_json, survey_csv, summary_md


def _selected_methods(
    config: MethodBenchmarkConfig,
    methods: list[str] | None,
    include_optional: bool,
) -> list[str]:
    selected_methods = list(methods or config.default_methods)
    if include_optional:
        selected_methods.extend(name for name in config.optional_methods if name not in selected_methods)
    return selected_methods


def _run_single_benchmark_config(
    config: MethodBenchmarkConfig,
    *,
    methods: list[str] | None = None,
    include_optional: bool = False,
    max_rows_per_survey: int | None = None,
) -> dict[str, Any]:
    survey_frames = load_survey_frames(config, max_rows_per_survey=max_rows_per_survey)
    trains, holdouts, split_manifest = split_surveys(
        survey_frames,
        config=config,
        holdout_frac=config.holdout_frac,
        seed=config.seed,
    )
    split_path = config.artifact_root / "split_manifest.json"
    config.artifact_root.mkdir(parents=True, exist_ok=True)
    split_path.write_text(json.dumps(_to_builtin(split_manifest), indent=2) + "\n")

    selected_methods = _selected_methods(config, methods, include_optional)

    payload = {
        "benchmark_id": config.benchmark_id,
        "question": config.question,
        "scale_profile_name": config.scale_profile_name,
        "scale_profile_description": config.scale_profile_description,
        "config_path": str(config.path.relative_to(config.repo_root)),
        "dataset_path": str(config.dataset_path),
        "generated_at": _now_iso(),
        "methods": [],
        "selected_methods": selected_methods,
        "planned_methods": config.planned_methods,
        "artifact_root": str(config.artifact_root.relative_to(config.repo_root)),
        "split_manifest_path": str(split_path.relative_to(config.repo_root)),
    }
    for method_name in selected_methods:
        started = datetime.now(timezone.utc)
        wall_clock_started = perf_counter()
        try:
            result = evaluate_method(method_name, trains, holdouts, config)
            result["started_at"] = started.replace(microsecond=0).isoformat()
            result["finished_at"] = _now_iso()
            result["wall_clock_seconds"] = perf_counter() - wall_clock_started
            payload["methods"].append(result)
        except Exception as exc:
            payload["methods"].append(
                {
                    "method_key": method_name,
                    "method_name": build_method(method_name, config).name,
                    "error": str(exc),
                    "started_at": started.replace(microsecond=0).isoformat(),
                    "finished_at": _now_iso(),
                    "wall_clock_seconds": perf_counter() - wall_clock_started,
                    "surveys": [],
                    "support_groups": [],
                    "mean_coverage": 0.0,
                    "mean_support_recall": None,
                }
            )
        payload["generated_at"] = _now_iso()
        write_results_artifacts(config, payload)
    return payload


def write_scale_profile_artifacts(
    config: MethodBenchmarkConfig,
    payload: dict[str, Any],
) -> tuple[Path, Path, Path]:
    config.artifact_root.mkdir(parents=True, exist_ok=True)
    results_json = config.artifact_root / "scale_profiles.json"
    runtime_csv = config.artifact_root / "scale_profile_runtime.csv"
    summary_md = config.artifact_root / "scale_profile_summary.md"

    results_json.write_text(json.dumps(_to_builtin(payload), indent=2) + "\n")

    runtime_rows = []
    for profile in payload["profiles"]:
        for method in profile["methods"]:
            runtime_rows.append(
                {
                    "scale_profile_name": profile["scale_profile_name"],
                    "scale_profile_description": profile["scale_profile_description"],
                    "method_key": method.get("method_key"),
                    "method_name": method.get("method_name"),
                    "train_rows": method.get("train_rows"),
                    "holdout_rows_total": method.get("holdout_rows_total"),
                    "n_targets_fit": method.get("n_targets_fit"),
                    "n_generate": method.get("n_generate"),
                    "fit_seconds": method.get("fit_seconds"),
                    "generation_seconds_total": method.get("generation_seconds_total"),
                    "scoring_seconds_total": method.get("scoring_seconds_total"),
                    "runtime_seconds_total": method.get("runtime_seconds_total"),
                    "wall_clock_seconds": method.get("wall_clock_seconds"),
                    "mean_coverage": method.get("mean_coverage"),
                    "mean_support_recall": method.get("mean_support_recall"),
                    "error": method.get("error"),
                }
            )

    with runtime_csv.open("w", newline="") as handle:
        fieldnames = list(runtime_rows[0].keys()) if runtime_rows else [
            "scale_profile_name",
            "scale_profile_description",
            "method_key",
            "method_name",
            "train_rows",
            "holdout_rows_total",
            "n_targets_fit",
            "n_generate",
            "fit_seconds",
            "generation_seconds_total",
            "scoring_seconds_total",
            "runtime_seconds_total",
            "wall_clock_seconds",
            "mean_coverage",
            "mean_support_recall",
            "error",
        ]
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(runtime_rows)

    lines = [
        f"# {config.benchmark_id} scale profile summary",
        "",
        payload["question"],
        "",
    ]
    for profile in payload["profiles"]:
        lines.extend(
            [
                f"## {profile['scale_profile_name']}",
                "",
            ]
        )
        if profile.get("scale_profile_description"):
            lines.extend([profile["scale_profile_description"], ""])
        lines.extend(
            [
                f"- Train rows total: {profile['train_rows_total']}",
                f"- Holdout rows total: {profile['holdout_rows_total']}",
                f"- Generated rows per method: {profile['generated_rows_per_method']}",
                f"- Unique predictor columns: {profile['unique_predictor_columns']}",
                f"- Unique target columns: {profile['unique_target_columns']}",
                "",
            ]
        )
        ranked = sorted(
            profile["methods"],
            key=lambda row: (
                -(row.get("mean_coverage") or 0.0),
                -(row.get("mean_support_recall") if row.get("mean_support_recall") is not None else -math.inf),
            ),
        )
        for method in ranked:
            if method.get("error"):
                lines.append(f"- {method['method_name']}: error={method['error']}")
            else:
                support_text = (
                    "n/a"
                    if method.get("mean_support_recall") is None
                    else f"{method['mean_support_recall']:.3f}"
                )
                lines.append(
                    f"- {method['method_name']}: mean coverage={method['mean_coverage']:.3f}, "
                    f"mean support recall={support_text}, "
                    f"wall clock={method.get('wall_clock_seconds', 0.0):.2f}s"
                )
        lines.append("")

    summary_md.write_text("\n".join(lines) + "\n")
    return results_json, runtime_csv, summary_md


def run_profile_sweep(
    config_path: str | Path = DEFAULT_CONFIG,
    *,
    methods: list[str] | None = None,
    include_optional: bool = False,
    profiles: list[str],
    max_rows_per_survey: int | None = None,
) -> dict[str, Any]:
    base_config = load_config(config_path)
    selected_methods = _selected_methods(base_config, methods, include_optional)
    payload = {
        "benchmark_id": base_config.benchmark_id,
        "question": base_config.question,
        "config_path": str(base_config.path.relative_to(base_config.repo_root)),
        "dataset_path": str(base_config.dataset_path),
        "artifact_root": str(base_config.artifact_root.relative_to(base_config.repo_root)),
        "review_doc": str(base_config.review_doc.relative_to(base_config.repo_root)),
        "generated_at": _now_iso(),
        "selected_methods": selected_methods,
        "profiles": [],
    }

    for profile_name in profiles:
        profile_config = apply_scale_profile(base_config, profile_name)
        profile_payload = _run_single_benchmark_config(
            profile_config,
            methods=selected_methods,
            include_optional=False,
            max_rows_per_survey=max_rows_per_survey,
        )
        successful = [result for result in profile_payload["methods"] if not result.get("error")]
        reference_result = successful[0] if successful else None
        payload["profiles"].append(
            {
                "scale_profile_name": profile_name,
                "scale_profile_description": profile_config.scale_profile_description,
                "artifact_root": str(profile_config.artifact_root.relative_to(profile_config.repo_root)),
                "benchmark_id": profile_config.benchmark_id,
                "methods": profile_payload["methods"],
                "train_rows_total": reference_result["train_rows"] if reference_result else 0,
                "holdout_rows_total": reference_result["holdout_rows_total"] if reference_result else 0,
                "generated_rows_per_method": reference_result["n_generate"] if reference_result else 0,
                "unique_predictor_columns": len(
                    {
                        col
                        for survey_name in profile_config.surveys
                        for col in predictor_cols_for_survey(profile_config, survey_name)
                    }
                ),
                "unique_target_columns": len(
                    {
                        col
                        for survey_name in profile_config.surveys
                        for col in profile_config.survey_target_cols.get(survey_name, [])
                    }
                ),
            }
        )
        payload["generated_at"] = _now_iso()
        write_scale_profile_artifacts(base_config, payload)
    return payload


def run_benchmark(
    config_path: str | Path = DEFAULT_CONFIG,
    *,
    methods: list[str] | None = None,
    include_optional: bool = False,
    max_rows_per_survey: int | None = None,
    profiles: list[str] | None = None,
) -> dict[str, Any]:
    if profiles:
        return run_profile_sweep(
            config_path,
            methods=methods,
            include_optional=include_optional,
            profiles=profiles,
            max_rows_per_survey=max_rows_per_survey,
        )
    config = load_config(config_path)
    return _run_single_benchmark_config(
        config,
        methods=methods,
        include_optional=include_optional,
        max_rows_per_survey=max_rows_per_survey,
    )


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="US method benchmark")
    subparsers = parser.add_subparsers(dest="command", required=True)

    plan_parser = subparsers.add_parser("plan", help="write plan artifacts only")
    plan_parser.add_argument("--config", default=DEFAULT_CONFIG)
    plan_parser.add_argument("--max-rows-per-survey", type=int, default=None)
    plan_parser.add_argument("--profiles", nargs="+", default=None)

    run_parser = subparsers.add_parser("run", help="run configured methods")
    run_parser.add_argument("--config", default=DEFAULT_CONFIG)
    run_parser.add_argument("--methods", nargs="+", default=None)
    run_parser.add_argument("--include-optional", action="store_true")
    run_parser.add_argument("--max-rows-per-survey", type=int, default=None)
    run_parser.add_argument("--profiles", nargs="+", default=None)

    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.command == "plan":
        config = load_config(args.config)
        if args.profiles:
            build_scale_plan(
                config,
                args.profiles,
                max_rows_per_survey=args.max_rows_per_survey,
            )
        else:
            plan = build_plan(config, max_rows_per_survey=args.max_rows_per_survey)
            write_plan_artifacts(plan, config)
        return 0
    if args.command == "run":
        run_benchmark(
            args.config,
            methods=args.methods,
            include_optional=args.include_optional,
            max_rows_per_survey=args.max_rows_per_survey,
            profiles=args.profiles,
        )
        return 0
    raise ValueError(f"Unknown command {args.command}")


def main_plan() -> int:
    return main(["plan"])


def main_run() -> int:
    return main(["run"])


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
