"""US zero-head benchmark with QRF held fixed as the positive-part reference."""

from __future__ import annotations

import argparse
import csv
import json
import math
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter
from typing import Any, Protocol

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    log_loss,
    roc_auc_score,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover
    import tomli as tomllib

from microplex_evals import us_method_benchmark as method_benchmark

DEFAULT_CONFIG = "benchmarks/us/imputation/zi-head-benchmark-2026-03.toml"


@dataclass(frozen=True)
class ZeroHeadBenchmarkConfig:
    path: Path
    repo_root: Path
    benchmark_id: str
    question: str
    method_config_path: Path
    artifact_root: Path
    review_doc: Path
    default_heads: list[str]
    optional_heads: list[str]
    head_params: dict[str, dict[str, Any]]
    min_train_rows_per_task: int
    min_holdout_rows_per_task: int
    min_positive_train_count: int
    min_zero_train_count: int
    min_positive_holdout_count: int
    min_zero_holdout_count: int
    calibration_bins: int
    seed: int
    assumptions: list[str]
    open_questions: list[str]
    method_config: Any
    target_cols_by_survey: dict[str, list[str]]


class ZeroHead(Protocol):
    name: str

    def fit(self, x_values: np.ndarray, y_values: np.ndarray) -> ZeroHead: ...

    def predict_positive_proba(self, x_values: np.ndarray) -> np.ndarray: ...


def _load_toml(path: Path) -> dict[str, Any]:
    with path.open("rb") as handle:
        return tomllib.load(handle)


def load_config(config_path: str | Path = DEFAULT_CONFIG) -> ZeroHeadBenchmarkConfig:
    config_path = Path(config_path).resolve()
    payload = _load_toml(config_path)
    repo_root = method_benchmark._find_repo_root(config_path)
    method_config_path = method_benchmark._resolve_repo_relative(
        repo_root,
        payload["method_benchmark_config"],
    )
    method_config = method_benchmark.load_config(method_config_path)

    configured_targets_by_survey = payload.get("targets_by_survey", {})
    target_cols_by_survey = {}
    for survey_name in method_config.surveys:
        configured = configured_targets_by_survey.get(survey_name)
        if configured is None:
            configured = [
                col
                for col in method_config.survey_target_cols.get(survey_name, [])
                if col in method_config.nonnegative_cols
            ]
        target_cols_by_survey[survey_name] = list(configured)

    source_selection = payload["source_selection"]
    heads = payload["heads"]
    return ZeroHeadBenchmarkConfig(
        path=config_path,
        repo_root=repo_root,
        benchmark_id=payload["benchmark_id"],
        question=payload["question"],
        method_config_path=method_config_path,
        artifact_root=method_benchmark._resolve_repo_relative(
            repo_root,
            payload["artifact_root"],
        ),
        review_doc=method_benchmark._resolve_repo_relative(
            repo_root,
            payload["review_doc"],
        ),
        default_heads=list(heads.get("default", [])),
        optional_heads=list(heads.get("optional", [])),
        head_params={key: dict(value) for key, value in payload.get("head_params", {}).items()},
        min_train_rows_per_task=int(source_selection["min_train_rows_per_task"]),
        min_holdout_rows_per_task=int(source_selection["min_holdout_rows_per_task"]),
        min_positive_train_count=int(source_selection["min_positive_train_count"]),
        min_zero_train_count=int(source_selection["min_zero_train_count"]),
        min_positive_holdout_count=int(source_selection["min_positive_holdout_count"]),
        min_zero_holdout_count=int(source_selection["min_zero_holdout_count"]),
        calibration_bins=int(source_selection.get("calibration_bins", 10)),
        seed=int(source_selection.get("seed", method_config.seed)),
        assumptions=list(payload.get("assumptions", [])),
        open_questions=list(payload.get("open_questions", [])),
        method_config=method_config,
        target_cols_by_survey=target_cols_by_survey,
    )


class PriorRateHead:
    name = "Prior-Rate Head"

    def __init__(self) -> None:
        self._positive_rate = 0.5

    def fit(self, x_values: np.ndarray, y_values: np.ndarray) -> PriorRateHead:
        del x_values
        self._positive_rate = float(np.mean(y_values))
        return self

    def predict_positive_proba(self, x_values: np.ndarray) -> np.ndarray:
        return np.full(len(x_values), self._positive_rate, dtype=float)


class RandomForestZeroHead:
    name = "RF Head"

    def __init__(self, *, n_estimators: int = 100, min_samples_leaf: int = 1) -> None:
        self.model = RandomForestClassifier(
            n_estimators=n_estimators,
            min_samples_leaf=min_samples_leaf,
            n_jobs=-1,
            random_state=42,
        )

    def fit(self, x_values: np.ndarray, y_values: np.ndarray) -> RandomForestZeroHead:
        self.model.fit(x_values, y_values)
        return self

    def predict_positive_proba(self, x_values: np.ndarray) -> np.ndarray:
        probabilities = self.model.predict_proba(x_values)
        if probabilities.shape[1] == 1:
            return np.zeros(len(x_values), dtype=float)
        return probabilities[:, 1]


class LogisticZeroHead:
    name = "Logistic Head"

    def __init__(self, *, c: float = 1.0, max_iter: int = 1000) -> None:
        self.model = Pipeline(
            steps=[
                ("scaler", StandardScaler()),
                (
                    "logit",
                    LogisticRegression(
                        C=c,
                        max_iter=max_iter,
                        solver="lbfgs",
                    ),
                ),
            ]
        )

    def fit(self, x_values: np.ndarray, y_values: np.ndarray) -> LogisticZeroHead:
        self.model.fit(x_values, y_values)
        return self

    def predict_positive_proba(self, x_values: np.ndarray) -> np.ndarray:
        probabilities = self.model.predict_proba(x_values)
        if probabilities.shape[1] == 1:
            return np.zeros(len(x_values), dtype=float)
        return probabilities[:, 1]


class GBDTZeroHead:
    name = "GBDT Head"

    def __init__(
        self,
        *,
        max_iter: int = 150,
        learning_rate: float = 0.05,
        max_depth: int | None = 6,
        max_leaf_nodes: int = 31,
        min_samples_leaf: int = 40,
        l2_regularization: float = 0.0,
    ) -> None:
        self.model = HistGradientBoostingClassifier(
            max_iter=max_iter,
            learning_rate=learning_rate,
            max_depth=max_depth,
            max_leaf_nodes=max_leaf_nodes,
            min_samples_leaf=min_samples_leaf,
            l2_regularization=l2_regularization,
            random_state=42,
        )

    def fit(self, x_values: np.ndarray, y_values: np.ndarray) -> GBDTZeroHead:
        self.model.fit(x_values, y_values)
        return self

    def predict_positive_proba(self, x_values: np.ndarray) -> np.ndarray:
        probabilities = self.model.predict_proba(x_values)
        if probabilities.shape[1] == 1:
            return np.zeros(len(x_values), dtype=float)
        return probabilities[:, 1]


class MLPZeroHead:
    name = "MLP Head"

    def __init__(
        self,
        *,
        hidden_dim: int = 64,
        n_hidden: int = 2,
        epochs: int = 40,
        batch_size: int = 512,
        learning_rate: float = 1e-3,
    ) -> None:
        self.hidden_dim = hidden_dim
        self.n_hidden = n_hidden
        self.epochs = epochs
        self.batch_size = batch_size
        self.learning_rate = learning_rate
        self._model: Any | None = None
        self._x_mean: np.ndarray | None = None
        self._x_std: np.ndarray | None = None

    def fit(self, x_values: np.ndarray, y_values: np.ndarray) -> MLPZeroHead:
        import torch
        import torch.nn as nn

        x_mean = x_values.mean(axis=0)
        x_std = np.maximum(x_values.std(axis=0), 1e-6)
        x_norm = (x_values - x_mean) / x_std

        layers: list[Any] = [nn.Linear(x_norm.shape[1], self.hidden_dim), nn.ReLU()]
        for _ in range(self.n_hidden - 1):
            layers.extend([nn.Linear(self.hidden_dim, self.hidden_dim), nn.ReLU()])
        layers.append(nn.Linear(self.hidden_dim, 1))
        model = nn.Sequential(*layers)

        x_tensor = torch.tensor(x_norm, dtype=torch.float32)
        y_tensor = torch.tensor(y_values, dtype=torch.float32).unsqueeze(1)
        dataset = torch.utils.data.TensorDataset(x_tensor, y_tensor)
        generator = torch.Generator()
        generator.manual_seed(42)
        loader = torch.utils.data.DataLoader(
            dataset,
            batch_size=min(self.batch_size, len(dataset)),
            shuffle=True,
            generator=generator,
        )

        optimizer = torch.optim.Adam(model.parameters(), lr=self.learning_rate)
        loss_fn = nn.BCEWithLogitsLoss()

        model.train()
        for _ in range(self.epochs):
            for batch_x, batch_y in loader:
                optimizer.zero_grad()
                logits = model(batch_x)
                loss = loss_fn(logits, batch_y)
                loss.backward()
                optimizer.step()

        model.eval()
        self._model = model
        self._x_mean = x_mean
        self._x_std = x_std
        return self

    def predict_positive_proba(self, x_values: np.ndarray) -> np.ndarray:
        import torch

        if self._model is None or self._x_mean is None or self._x_std is None:
            raise RuntimeError("MLP head must be fitted before prediction")
        x_norm = (x_values - self._x_mean) / self._x_std
        x_tensor = torch.tensor(x_norm, dtype=torch.float32)
        with torch.no_grad():
            logits = self._model(x_tensor).squeeze(1)
            probs = torch.sigmoid(logits).cpu().numpy()
        return probs.astype(float)


def build_head(head_name: str, config: ZeroHeadBenchmarkConfig) -> ZeroHead:
    params = dict(config.head_params.get(head_name, {}))
    if head_name == "prior_head":
        return PriorRateHead()
    if head_name == "rf_head":
        return RandomForestZeroHead(**params)
    if head_name == "logistic_head":
        return LogisticZeroHead(**params)
    if head_name == "gbdt_head":
        return GBDTZeroHead(**params)
    if head_name == "mlp_head":
        return MLPZeroHead(**params)
    raise KeyError(f"Unknown zero head '{head_name}'")


def _clip_probs(values: np.ndarray) -> np.ndarray:
    return np.clip(values, 1e-6, 1.0 - 1e-6)


def _ece(y_true: np.ndarray, p_positive: np.ndarray, n_bins: int) -> float:
    if len(y_true) == 0:
        return 0.0
    bins = np.linspace(0.0, 1.0, n_bins + 1)
    total = 0.0
    for start, end in zip(bins[:-1], bins[1:]):
        if end == 1.0:
            mask = (p_positive >= start) & (p_positive <= end)
        else:
            mask = (p_positive >= start) & (p_positive < end)
        if not np.any(mask):
            continue
        observed = float(np.mean(y_true[mask]))
        predicted = float(np.mean(p_positive[mask]))
        total += float(np.mean(mask)) * abs(observed - predicted)
    return total


def _weighted_mean(rows: list[dict[str, Any]], metric: str, weight_key: str) -> float | None:
    weighted_sum = 0.0
    total_weight = 0.0
    for row in rows:
        value = row.get(metric)
        weight = row.get(weight_key, 0)
        if value is None or weight in (None, 0):
            continue
        weighted_sum += float(value) * float(weight)
        total_weight += float(weight)
    if total_weight == 0:
        return None
    return weighted_sum / total_weight


def _prepare_target_frame(
    frame: pd.DataFrame,
    predictor_cols: list[str],
    target_col: str,
) -> tuple[pd.DataFrame, int]:
    subset = frame[predictor_cols + [target_col]].dropna().copy()
    negative_rows_dropped = int((subset[target_col] < 0).sum())
    if negative_rows_dropped:
        subset = subset[subset[target_col] >= 0].copy()
    return subset.reset_index(drop=True), negative_rows_dropped


def _task_reason(
    train_df: pd.DataFrame,
    holdout_df: pd.DataFrame,
    config: ZeroHeadBenchmarkConfig,
) -> str | None:
    train_positive = int((train_df.iloc[:, -1] > 0).sum())
    train_zero = int((train_df.iloc[:, -1] == 0).sum())
    holdout_positive = int((holdout_df.iloc[:, -1] > 0).sum())
    holdout_zero = int((holdout_df.iloc[:, -1] == 0).sum())
    if len(train_df) < config.min_train_rows_per_task:
        return "train_rows_below_threshold"
    if len(holdout_df) < config.min_holdout_rows_per_task:
        return "holdout_rows_below_threshold"
    if train_positive < config.min_positive_train_count:
        return "train_positive_below_threshold"
    if train_zero < config.min_zero_train_count:
        return "train_zero_below_threshold"
    if holdout_positive < config.min_positive_holdout_count:
        return "holdout_positive_below_threshold"
    if holdout_zero < config.min_zero_holdout_count:
        return "holdout_zero_below_threshold"
    return None


def build_plan(
    config: ZeroHeadBenchmarkConfig,
    max_rows_per_survey: int | None = None,
) -> dict[str, Any]:
    survey_frames = method_benchmark.load_survey_frames(
        config.method_config,
        max_rows_per_survey=max_rows_per_survey,
    )
    trains, holdouts, _ = method_benchmark.split_surveys(
        survey_frames,
        config=config.method_config,
        holdout_frac=config.method_config.holdout_frac,
        seed=config.seed,
    )
    survey_summaries = []
    task_rows = []
    for survey_name in config.method_config.surveys:
        predictor_cols = method_benchmark.predictor_cols_for_survey(
            config.method_config,
            survey_name,
        )
        target_summaries = []
        for target_col in config.target_cols_by_survey.get(survey_name, []):
            if target_col not in trains[survey_name].columns or target_col not in holdouts[survey_name].columns:
                continue
            train_target, train_neg_dropped = _prepare_target_frame(
                trains[survey_name],
                predictor_cols,
                target_col,
            )
            holdout_target, holdout_neg_dropped = _prepare_target_frame(
                holdouts[survey_name],
                predictor_cols,
                target_col,
            )
            reason = _task_reason(train_target, holdout_target, config)
            train_positive = int((train_target[target_col] > 0).sum())
            train_zero = int((train_target[target_col] == 0).sum())
            holdout_positive = int((holdout_target[target_col] > 0).sum())
            holdout_zero = int((holdout_target[target_col] == 0).sum())
            target_summary = {
                "target": target_col,
                "eligible": reason is None,
                "reason": reason,
                "n_predictor_cols": len(predictor_cols),
                "n_train_rows": len(train_target),
                "n_holdout_rows": len(holdout_target),
                "n_negative_train_rows_dropped": train_neg_dropped,
                "n_negative_holdout_rows_dropped": holdout_neg_dropped,
                "n_train_positive": train_positive,
                "n_train_zero": train_zero,
                "n_holdout_positive": holdout_positive,
                "n_holdout_zero": holdout_zero,
            }
            target_summaries.append(target_summary)
            task_rows.append(
                {
                    "survey": survey_name,
                    **target_summary,
                }
            )
        survey_summaries.append(
            {
                "survey": survey_name,
                "predictor_cols": predictor_cols,
                "n_predictor_cols": len(predictor_cols),
                "targets": target_summaries,
                "n_eligible_targets": sum(1 for row in target_summaries if row["eligible"]),
            }
        )
    return {
        "benchmark_id": config.benchmark_id,
        "question": config.question,
        "method_benchmark_config": str(config.method_config_path),
        "artifact_root": str(config.artifact_root),
        "review_doc": str(config.review_doc),
        "default_heads": list(config.default_heads),
        "optional_heads": list(config.optional_heads),
        "surveys": survey_summaries,
        "tasks": task_rows,
        "assumptions": list(config.assumptions),
        "open_questions": list(config.open_questions),
        "generated_at": method_benchmark._now_iso(),
    }


def write_plan_artifacts(
    plan: dict[str, Any],
    config: ZeroHeadBenchmarkConfig,
) -> tuple[Path, Path]:
    config.artifact_root.mkdir(parents=True, exist_ok=True)
    plan_json = config.artifact_root / "plan.json"
    plan_md = config.artifact_root / "plan.md"
    plan_json.write_text(
        json.dumps(method_benchmark._to_builtin(plan), indent=2) + "\n"
    )

    lines = [
        f"# {config.benchmark_id}",
        "",
        config.question,
        "",
        "## Heads",
        "",
        f"Default: {', '.join(plan['default_heads']) or 'None'}",
        "",
        f"Optional: {', '.join(plan['optional_heads']) or 'None'}",
        "",
        "## Eligible tasks",
        "",
    ]
    for survey in plan["surveys"]:
        lines.extend(
            [
                f"### {survey['survey']}",
                "",
                f"- Predictors: {', '.join(survey['predictor_cols']) or 'None'}",
                f"- Eligible targets: {survey['n_eligible_targets']}",
                "",
            ]
        )
        for target in survey["targets"]:
            status = "eligible" if target["eligible"] else f"skipped ({target['reason']})"
            lines.append(
                f"- {target['target']}: {status}; "
                f"train={target['n_train_rows']}, holdout={target['n_holdout_rows']}, "
                f"train_pos={target['n_train_positive']}, holdout_pos={target['n_holdout_positive']}"
            )
        lines.append("")

    plan_md.write_text("\n".join(lines) + "\n")
    return plan_json, plan_md


def evaluate_head(
    head_key: str,
    trains: dict[str, pd.DataFrame],
    holdouts: dict[str, pd.DataFrame],
    config: ZeroHeadBenchmarkConfig,
) -> dict[str, Any]:
    task_rows = []
    fit_seconds_total = 0.0
    score_seconds_total = 0.0
    for survey_name in config.method_config.surveys:
        predictor_cols = method_benchmark.predictor_cols_for_survey(
            config.method_config,
            survey_name,
        )
        for target_col in config.target_cols_by_survey.get(survey_name, []):
            if target_col not in trains[survey_name].columns or target_col not in holdouts[survey_name].columns:
                continue
            train_target, train_neg_dropped = _prepare_target_frame(
                trains[survey_name],
                predictor_cols,
                target_col,
            )
            holdout_target, holdout_neg_dropped = _prepare_target_frame(
                holdouts[survey_name],
                predictor_cols,
                target_col,
            )
            reason = _task_reason(train_target, holdout_target, config)
            if reason is not None:
                continue

            x_train = train_target[predictor_cols].to_numpy(dtype=float)
            y_train = (train_target[target_col].to_numpy(dtype=float) > 0).astype(int)
            x_holdout = holdout_target[predictor_cols].to_numpy(dtype=float)
            y_holdout = (holdout_target[target_col].to_numpy(dtype=float) > 0).astype(int)

            head = build_head(head_key, config)
            fit_started = perf_counter()
            head.fit(x_train, y_train)
            fit_seconds = perf_counter() - fit_started
            fit_seconds_total += fit_seconds

            score_started = perf_counter()
            p_positive = _clip_probs(head.predict_positive_proba(x_holdout))
            task_log_loss = float(log_loss(y_holdout, p_positive, labels=[0, 1]))
            task_brier = float(brier_score_loss(y_holdout, p_positive))
            task_auc = (
                float(roc_auc_score(y_holdout, p_positive))
                if len(np.unique(y_holdout)) == 2
                else None
            )
            task_ap = (
                float(average_precision_score(y_holdout, p_positive))
                if len(np.unique(y_holdout)) == 2
                else None
            )
            task_ece = _ece(y_holdout, p_positive, config.calibration_bins)
            positive_rate_holdout = float(np.mean(y_holdout))
            positive_rate_pred_mean = float(np.mean(p_positive))
            zero_rate_abs_error = abs((1.0 - positive_rate_holdout) - (1.0 - positive_rate_pred_mean))
            score_seconds = perf_counter() - score_started
            score_seconds_total += score_seconds

            task_rows.append(
                {
                    "head_key": head_key,
                    "head_name": head.name,
                    "survey": survey_name,
                    "target": target_col,
                    "n_predictor_cols": len(predictor_cols),
                    "n_train_rows": len(train_target),
                    "n_holdout_rows": len(holdout_target),
                    "n_negative_train_rows_dropped": train_neg_dropped,
                    "n_negative_holdout_rows_dropped": holdout_neg_dropped,
                    "n_train_positive": int(y_train.sum()),
                    "n_train_zero": int((1 - y_train).sum()),
                    "n_holdout_positive": int(y_holdout.sum()),
                    "n_holdout_zero": int((1 - y_holdout).sum()),
                    "positive_rate_holdout": positive_rate_holdout,
                    "positive_rate_pred_mean": positive_rate_pred_mean,
                    "log_loss": task_log_loss,
                    "brier_score": task_brier,
                    "roc_auc": task_auc,
                    "average_precision": task_ap,
                    "ece": task_ece,
                    "zero_rate_abs_error": float(zero_rate_abs_error),
                    "fit_seconds": fit_seconds,
                    "score_seconds": score_seconds,
                }
            )

    survey_rows = []
    for survey_name in config.method_config.surveys:
        survey_tasks = [row for row in task_rows if row["survey"] == survey_name]
        if not survey_tasks:
            continue
        survey_rows.append(
            {
                "head_key": head_key,
                "head_name": survey_tasks[0]["head_name"],
                "survey": survey_name,
                "n_targets": len(survey_tasks),
                "mean_log_loss": float(np.mean([row["log_loss"] for row in survey_tasks])),
                "weighted_log_loss": _weighted_mean(survey_tasks, "log_loss", "n_holdout_rows"),
                "mean_brier_score": float(np.mean([row["brier_score"] for row in survey_tasks])),
                "weighted_brier_score": _weighted_mean(survey_tasks, "brier_score", "n_holdout_rows"),
                "mean_ece": float(np.mean([row["ece"] for row in survey_tasks])),
                "mean_zero_rate_abs_error": float(
                    np.mean([row["zero_rate_abs_error"] for row in survey_tasks])
                ),
            }
        )

    return {
        "head_key": head_key,
        "head_name": task_rows[0]["head_name"] if task_rows else head_key,
        "n_tasks": len(task_rows),
        "n_holdout_rows_total": int(sum(row["n_holdout_rows"] for row in task_rows)),
        "fit_seconds_total": fit_seconds_total,
        "score_seconds_total": score_seconds_total,
        "runtime_seconds_total": fit_seconds_total + score_seconds_total,
        "task_results": task_rows,
        "survey_results": survey_rows,
        "mean_log_loss": float(np.mean([row["log_loss"] for row in task_rows])) if task_rows else math.inf,
        "weighted_log_loss": _weighted_mean(task_rows, "log_loss", "n_holdout_rows"),
        "mean_brier_score": float(np.mean([row["brier_score"] for row in task_rows])) if task_rows else math.inf,
        "weighted_brier_score": _weighted_mean(task_rows, "brier_score", "n_holdout_rows"),
        "mean_ece": float(np.mean([row["ece"] for row in task_rows])) if task_rows else math.inf,
        "mean_zero_rate_abs_error": (
            float(np.mean([row["zero_rate_abs_error"] for row in task_rows]))
            if task_rows
            else math.inf
        ),
    }


def write_results_artifacts(
    config: ZeroHeadBenchmarkConfig,
    payload: dict[str, Any],
) -> tuple[Path, Path, Path]:
    config.artifact_root.mkdir(parents=True, exist_ok=True)
    results_json = config.artifact_root / "results.json"
    task_csv = config.artifact_root / "target_results.csv"
    survey_csv = config.artifact_root / "survey_results.csv"
    runtime_csv = config.artifact_root / "head_runtime.csv"
    summary_md = config.artifact_root / "summary.md"

    results_json.write_text(
        json.dumps(method_benchmark._to_builtin(payload), indent=2) + "\n"
    )

    task_rows = []
    survey_rows = []
    runtime_rows = []
    for result in payload["heads"]:
        runtime_rows.append(
            {
                key: result.get(key)
                for key in [
                    "head_key",
                    "head_name",
                    "n_tasks",
                    "n_holdout_rows_total",
                    "fit_seconds_total",
                    "score_seconds_total",
                    "runtime_seconds_total",
                    "wall_clock_seconds",
                    "mean_log_loss",
                    "weighted_log_loss",
                    "mean_brier_score",
                    "weighted_brier_score",
                    "mean_ece",
                    "mean_zero_rate_abs_error",
                    "error",
                ]
            }
        )
        task_rows.extend(result["task_results"])
        survey_rows.extend(result["survey_results"])

    with task_csv.open("w", newline="") as handle:
        fieldnames = list(task_rows[0].keys()) if task_rows else [
            "head_key",
            "head_name",
            "survey",
            "target",
            "n_predictor_cols",
            "n_train_rows",
            "n_holdout_rows",
            "n_negative_train_rows_dropped",
            "n_negative_holdout_rows_dropped",
            "n_train_positive",
            "n_train_zero",
            "n_holdout_positive",
            "n_holdout_zero",
            "positive_rate_holdout",
            "positive_rate_pred_mean",
            "log_loss",
            "brier_score",
            "roc_auc",
            "average_precision",
            "ece",
            "zero_rate_abs_error",
            "fit_seconds",
            "score_seconds",
        ]
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(task_rows)

    with survey_csv.open("w", newline="") as handle:
        fieldnames = list(survey_rows[0].keys()) if survey_rows else [
            "head_key",
            "head_name",
            "survey",
            "n_targets",
            "mean_log_loss",
            "weighted_log_loss",
            "mean_brier_score",
            "weighted_brier_score",
            "mean_ece",
            "mean_zero_rate_abs_error",
        ]
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(survey_rows)

    with runtime_csv.open("w", newline="") as handle:
        fieldnames = list(runtime_rows[0].keys()) if runtime_rows else [
            "head_key",
            "head_name",
            "n_tasks",
            "n_holdout_rows_total",
            "fit_seconds_total",
            "score_seconds_total",
            "runtime_seconds_total",
            "wall_clock_seconds",
            "mean_log_loss",
            "weighted_log_loss",
            "mean_brier_score",
            "weighted_brier_score",
            "mean_ece",
            "mean_zero_rate_abs_error",
            "error",
        ]
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(runtime_rows)

    ranked = sorted(
        payload["heads"],
        key=lambda row: (
            row["mean_log_loss"],
            row["mean_brier_score"],
            row["mean_ece"],
        ),
    )
    lines = [
        f"# {config.benchmark_id} summary",
        "",
        config.question,
        "",
        "## Ranking",
        "",
    ]
    for result in ranked:
        if result.get("error"):
            lines.append(f"- {result['head_name']}: error={result['error']}")
            continue
        lines.append(
            f"- {result['head_name']}: "
            f"mean log loss={result['mean_log_loss']:.4f}, "
            f"mean Brier={result['mean_brier_score']:.4f}, "
            f"mean ECE={result['mean_ece']:.4f}, "
            f"zero-rate abs error={result['mean_zero_rate_abs_error']:.4f}, "
            f"wall clock={result.get('wall_clock_seconds', 0.0):.2f}s"
        )
    summary_md.write_text("\n".join(lines) + "\n")
    return results_json, task_csv, summary_md


def run_benchmark(
    config_path: str | Path = DEFAULT_CONFIG,
    *,
    heads: list[str] | None = None,
    include_optional: bool = False,
    max_rows_per_survey: int | None = None,
) -> dict[str, Any]:
    config = load_config(config_path)
    survey_frames = method_benchmark.load_survey_frames(
        config.method_config,
        max_rows_per_survey=max_rows_per_survey,
    )
    trains, holdouts, split_manifest = method_benchmark.split_surveys(
        survey_frames,
        config=config.method_config,
        holdout_frac=config.method_config.holdout_frac,
        seed=config.seed,
    )
    split_path = config.artifact_root / "split_manifest.json"
    config.artifact_root.mkdir(parents=True, exist_ok=True)
    split_path.write_text(
        json.dumps(method_benchmark._to_builtin(split_manifest), indent=2) + "\n"
    )

    selected_heads = list(heads or config.default_heads)
    if include_optional:
        selected_heads.extend(name for name in config.optional_heads if name not in selected_heads)

    payload = {
        "benchmark_id": config.benchmark_id,
        "question": config.question,
        "config_path": str(config.path.relative_to(config.repo_root)),
        "method_benchmark_config": str(config.method_config_path.relative_to(config.repo_root)),
        "artifact_root": str(config.artifact_root.relative_to(config.repo_root)),
        "split_manifest_path": str(split_path.relative_to(config.repo_root)),
        "generated_at": method_benchmark._now_iso(),
        "selected_heads": selected_heads,
        "heads": [],
    }

    for head_name in selected_heads:
        started = datetime.now(timezone.utc)
        wall_clock_started = perf_counter()
        try:
            result = evaluate_head(head_name, trains, holdouts, config)
            result["started_at"] = started.replace(microsecond=0).isoformat()
            result["finished_at"] = method_benchmark._now_iso()
            result["wall_clock_seconds"] = perf_counter() - wall_clock_started
            payload["heads"].append(result)
        except Exception as exc:
            payload["heads"].append(
                {
                    "head_key": head_name,
                    "head_name": build_head(head_name, config).name,
                    "error": str(exc),
                    "started_at": started.replace(microsecond=0).isoformat(),
                    "finished_at": method_benchmark._now_iso(),
                    "wall_clock_seconds": perf_counter() - wall_clock_started,
                    "task_results": [],
                    "survey_results": [],
                    "mean_log_loss": math.inf,
                    "weighted_log_loss": None,
                    "mean_brier_score": math.inf,
                    "weighted_brier_score": None,
                    "mean_ece": math.inf,
                    "mean_zero_rate_abs_error": math.inf,
                }
            )
        payload["generated_at"] = method_benchmark._now_iso()
        write_results_artifacts(config, payload)

    return payload


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="US zero-head benchmark")
    subparsers = parser.add_subparsers(dest="command", required=True)

    plan_parser = subparsers.add_parser("plan", help="write plan artifacts only")
    plan_parser.add_argument("--config", default=DEFAULT_CONFIG)
    plan_parser.add_argument("--max-rows-per-survey", type=int, default=None)

    run_parser = subparsers.add_parser("run", help="run configured zero heads")
    run_parser.add_argument("--config", default=DEFAULT_CONFIG)
    run_parser.add_argument("--heads", nargs="+", default=None)
    run_parser.add_argument("--include-optional", action="store_true")
    run_parser.add_argument("--max-rows-per-survey", type=int, default=None)

    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.command == "plan":
        config = load_config(args.config)
        plan = build_plan(config, max_rows_per_survey=args.max_rows_per_survey)
        write_plan_artifacts(plan, config)
        return 0
    if args.command == "run":
        run_benchmark(
            args.config,
            heads=args.heads,
            include_optional=args.include_optional,
            max_rows_per_survey=args.max_rows_per_survey,
        )
        return 0
    raise ValueError(f"Unknown command {args.command}")


def main_plan() -> int:
    return main(["plan"])


def main_run() -> int:
    return main(["run"])


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
