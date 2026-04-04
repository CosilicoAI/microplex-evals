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
    - `forest_share`: `0.0276`
    - `qrf`: `0.0431`
    - `grouped_share`: `0.0672`
  - post-reweight mean component total relative error:
    - `forest_share`: `10.3310`
    - `qrf`: `10.5327`
    - `grouped_share`: `11.4146`
- Observed start:
  - pre-reweight mean component total relative error:
    - `forest_share`: `0.0276`
    - `qrf`: `0.0431`
    - `grouped_share`: `0.0672`
  - post-reweight mean component total relative error:
    - identical to pre-reweight for all methods
  - IPF converged in `1` iteration from observed weights, so the configured
    reweight surface was effectively already satisfied

## Read

- This benchmark now answers both of the questions that had previously been
  split across two configs.
- The uniform-start pass still shows the same blow-up:
  - good pre-reweight fit
  - catastrophic post-reweight fit
- The observed-start pass shows that the family itself is well-behaved when the
  downstream weights already satisfy the demographic reweight surface.
- Current conclusion:
  - the family benchmark is now doing useful cross-family work
  - the current uniform-to-demographics post-reweight contract is not portable
    across families
  - observed-start stability and uniform-start recoverability should be treated
    as separate benchmark questions
  - do not select a general family-imputation winner from Social Security alone
    or from the dividend family under one reweight start alone
  - the next benchmark revision should make the post-reweight surface more
    family-appropriate instead of assuming one generic surface works everywhere

## Decision rule

Use this benchmark as a cross-family screening signal only. No method should be
treated as a generally better family imputer unless it performs credibly on
both the CPS-backed Social Security family and the PUF-backed dividend family,
and unless its ranking is stable across both observed-start and uniform-start
post-reweight views.
