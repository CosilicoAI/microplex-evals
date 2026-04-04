# US Family Benchmark: PUF Dividends (2026-04-04)

## Scope

Add a second decomposable-family benchmark in `microplex-evals` so the new
family-imputation bakeoff is not judged only on CPS-backed Social Security.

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
- Pre-reweight mean component total relative error:
  - `forest_share`: `0.0276`
  - `qrf`: `0.0431`
  - `grouped_share`: `0.0672`
- Post-reweight mean component total relative error:
  - `forest_share`: `10.3310`
  - `qrf`: `10.5327`
  - `grouped_share`: `11.4146`

## Read

- This is the opposite pattern from the CPS-backed Social Security benchmark.
- On the PUF dividend family, all three methods look reasonable before
  reweighting and all three become terrible after the current uniform-to-
  `age_bucket` + `is_male` IPF pass.
- Current conclusion:
  - the family benchmark is now doing useful cross-family work
  - the current post-reweight contract is not portable across families
  - do not select a general family-imputation winner from Social Security alone
    or from this dividend run alone
  - the next benchmark revision should make the post-reweight surface more
    family-appropriate instead of assuming one generic surface works everywhere

## Decision rule

Use this benchmark as a cross-family screening signal only. No method should be
treated as a generally better family imputer unless it performs credibly on
both the CPS-backed Social Security family and the PUF-backed dividend family.
