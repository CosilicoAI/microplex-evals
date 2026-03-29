# US ZI Head Benchmark

This document is the review handoff for the dedicated zero-head benchmark.

## Question

Which zero head best models `zero` versus `positive` support for the widened US
nonnegative target surface when `QRF` is held fixed as the positive-part
reference?

## Boundary

- This is a head-only benchmark in `microplex-evals`.
- It is narrower than the full method benchmark.
- Its job is to prune zero-head candidates before paying the cost of full
  method-combination runs.

## Contract

- Config:
  - `benchmarks/us/imputation/zi-head-benchmark-2026-03.toml`
- Runner:
  - `src/microplex_evals/us_zi_head_benchmark.py`
- Scripts:
  - `scripts/plan_us_zi_head_benchmark`
  - `scripts/run_us_zi_head_benchmark`
- Artifact root:
  - `artifacts/us/imputation/zi-head-benchmark-2026-03/`

## Scope

- Uses the survey-specific widened benchmark contract as the predictor source.
- Restricts targets to the current nonnegative subset.
- Drops negative-valued anomalies rather than folding them into the zero class.
- Compares isolated zero heads using probability-quality metrics:
  - log loss
  - Brier score
  - calibration / ECE
  - zero-rate absolute error

## Initial candidates

- `prior_head`
- `rf_head`
- `logistic_head`
- `gbdt_head`
- `mlp_head`

## Current note

## Current run notes

- Current widened task inventory:
  - `10` eligible survey-target tasks
  - `cps`: `3` targets
  - `sipp`: `3` targets
  - `psid`: `4` targets
- Current isolated head ranking:
  - `gbdt_head`: mean log loss `0.3229`, mean Brier `0.1024`, mean ECE `0.0247`, zero-rate abs error `0.0064`, wall clock `40.88s`
  - `rf_head`: mean log loss `0.3384`, mean Brier `0.1057`, mean ECE `0.0468`, zero-rate abs error `0.0104`, wall clock `2.27s`
  - `mlp_head`: mean log loss `0.3693`, mean Brier `0.1183`, mean ECE `0.0214`, zero-rate abs error `0.0147`, wall clock `28.09s`
  - `logistic_head`: mean log loss `0.4195`, mean Brier `0.1358`, mean ECE `0.0543`, zero-rate abs error `0.0142`, wall clock `0.13s`
  - `prior_head`: mean log loss `0.5010`, mean Brier `0.1638`, mean ECE `0.0160`, zero-rate abs error `0.0160`, wall clock `0.05s`

## Transfer check

The winning isolated head was then checked in the full widened benchmark with
the positive-part model held fixed as `QRF`.

- `zi_qrf`: coverage `0.6628`, wall clock `15.46s`
- `zi_qrf_gbdt_head`: coverage `0.6583`, wall clock `37.94s`

Per-survey comparison:

- `cps`: `zi_qrf` `0.4502` vs `zi_qrf_gbdt_head` `0.4454`
- `sipp`: `zi_qrf` `0.8646` vs `zi_qrf_gbdt_head` `0.8668`
- `psid`: `zi_qrf` `0.6735` vs `zi_qrf_gbdt_head` `0.6627`

## Current conclusion

This benchmark answered the methodological question directly:

- yes, the `ZI` head can be benchmarked independently
- no, the best isolated head does not automatically produce the best full method

`gbdt_head` is the best isolated zero head on probability-quality metrics, but
its full `QRF` transfer check does not beat the existing `ZI-QRF` baseline and
comes with a large runtime penalty. So the current production-facing benchmark
recommendation remains:

- keep `ZI-QRF` as the full-method leader
- use the zero-head benchmark as a pruning tool, not as the final winner rule
- do not prioritize a deep-net zero head next; `mlp_head` did not beat
  `gbdt_head` or `rf_head` strongly enough to justify a full transfer check
