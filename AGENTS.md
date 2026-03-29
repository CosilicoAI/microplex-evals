# AGENTS.md

This repo is the evaluation and paper workspace for Microplex. Keep it thin, reproducible, and explicit.

## Default posture

- Treat this repo as evaluation science and decision support, not a second runtime implementation.
- Prefer plain files, synced artifacts, and focused scripts over framework-heavy orchestration.
- Keep findings first: prioritize claim validity, artifact provenance, benchmark integrity, coverage/support, and missing reproducibility steps.
- If an abstraction would help both US and UK benchmark execution, move it to `microplex` instead of growing a parallel eval-only core here.

## Current architectural intent

- `microplex-evals` owns:
  - frozen benchmark definitions and experiment matrices
  - evaluation-only ingestion and reporting scripts
  - Quarto papers
  - repo-local machine-readable result artifacts
  - review handoff docs for evaluation work
- `microplex` owns:
  - shared target specs, benchmark math, result/suite types, and artifact validation
- Country repos own:
  - runtime synthesis/calibration
  - PolicyEngine execution/materialization
  - raw source adapters and country-specific target providers

## Review checklist

1. Is the claim tied to a saved artifact, not a scratch console result?
2. Does the cited evidence compare candidate and baseline on the same supported cells?
3. Is coverage/support across microdata types treated as a first-class outcome?
4. Are PE-native mission metrics clearly separated from secondary diagnostics like suite MARE or composite parity loss?
5. Did the change accidentally move reusable runtime logic into the eval repo instead of upstreaming it?

## Be careful around

- `benchmarks/us/imputation/imputation-benchmark-2026-03.toml`
  - This is the current benchmark contract. Keep headline and diagnostic surfaces explicit.
- `src/microplex_evals/us_imputation_benchmark.py`
  - Thin ingestion/reporting code only. Do not turn it into a second benchmark engine.
- `papers/imputation-benchmark-2026-03/index.qmd`
  - Narrative claims must stay aligned with the synced artifacts and derived tables.

## Standard commands

- Sync saved evidence: `./scripts/sync_us_imputation_benchmark`
- Build derived tables and figures: `./scripts/build_us_imputation_paper_assets`
- Render the paper: `./scripts/render_us_imputation_paper`
- Tests: `uv run --extra dev python -m pytest -q`
- Ruff: `uv run --extra dev ruff check src tests`

## Review handoff

Use `reviews/PENDING_REVIEW.md` as the durable request for the next evaluation review. Keep long analysis in dated review docs under `reviews/` and only append concise summaries to `_BUILD_LOG.md`.
