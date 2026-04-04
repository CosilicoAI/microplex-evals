# US Family Benchmark: PUF Dividends (2026-04-04)

## Scope

Add a second decomposable-family benchmark in `microplex-evals` so the new
family-imputation bakeoff is not judged only on CPS-backed Social Security, and
report both uniform-start and observed-start post-reweight behavior from one
config.

## Contract

- Source: `puf`
- Year: `2024`
- Family: `dividends`
- Total:
  - `dividend_income`
- Components:
  - `qualified_dividend_income`
  - `non_qualified_dividend_income`
- Shared grouped surface:
  - `age_bucket`
- Post-reweight surface:
  - `age_bucket`
  - `is_male`
- Reweight starts:
  - `uniform`
  - `observed`
- Split:
  - `train / eval / target`

## Why this benchmark

- The current family benchmark should not overfit method choice to the Social
  Security example.
- PUF dividend components are source-backed in the local runtime stack.
- A two-component family is a cleaner second check than another four-way family
  with heavy source-side heuristics.

## Commands

```bash
uv run pytest -q tests/test_us_family_benchmark.py
uv run ruff check src/microplex_evals/us_family_benchmark.py tests/test_us_family_benchmark.py
./scripts/plan_us_family_benchmark --config benchmarks/us/imputation/family-benchmark-puf-dividends-2026-04.toml
./scripts/run_us_family_benchmark --config benchmarks/us/imputation/family-benchmark-puf-dividends-2026-04.toml
```

## Artifacts

- `artifacts/us/imputation/family-benchmark-puf-dividends-2026-04/plan.json`
- `artifacts/us/imputation/family-benchmark-puf-dividends-2026-04/results.json`
- `artifacts/us/imputation/family-benchmark-puf-dividends-2026-04/summary.md`

## Result

- Positive-family rows:
  - `171,572`
- Uniform start:
  - pre-reweight mean component total relative error:
    - `forest_share`: `0.0230`
    - `qrf`: `0.0634`
    - `grouped_share`: `0.0685`
  - oracle:
    - pre-target: `0.8897`
    - post-target: `9.9814`
    - lift: `9.0917`
  - post-reweight mean component total relative error:
    - `forest_share`: `10.1393`
    - `qrf`: `10.1613`
    - `grouped_share`: `11.1730`
  - excess-over-oracle:
    - `forest_share`: `0.1579`
    - `qrf`: `0.1798`
    - `grouped_share`: `1.1915`
- Observed start:
  - pre-reweight mean component total relative error:
    - `forest_share`: `0.0230`
    - `qrf`: `0.0634`
    - `grouped_share`: `0.0685`
  - oracle:
    - pre-target: `0.0092`
    - post-target: `0.0409`
    - lift: `0.0317`
  - post-reweight mean component total relative error:
    - `forest_share`: `0.0539`
    - `qrf`: `0.0757`
    - `grouped_share`: `0.0809`
  - excess-over-oracle:
    - `forest_share`: `0.0130`
    - `qrf`: `0.0348`
    - `grouped_share`: `0.0400`

## Read

- This benchmark now answers both of the questions that had previously been
  split across two configs.
- Under the revised same-target contract:
  - `uniform` remains a surface-limited cold-start scenario
  - `observed` is no longer a pure no-op; it produces small but real weight movement and a meaningful excess-over-oracle ranking
- Current conclusion:
  - the family benchmark is now doing useful cross-family work
  - the current uniform-to-demographics post-reweight contract is not portable across families
  - observed-start stability and uniform-start recoverability should be treated as separate benchmark questions
  - `forest_share` is currently best on observed-start excess-over-oracle for dividends
  - the uniform-start scenario is still useful mainly as a surface-adequacy diagnostic

## Decision rule

Use this benchmark as a cross-family screening signal only. No method should be
treated as a generally better family imputer unless it performs credibly on
both the CPS-backed Social Security family and the PUF-backed dividend family,
and unless its ranking is stable across both observed-start and uniform-start
post-reweight views.
