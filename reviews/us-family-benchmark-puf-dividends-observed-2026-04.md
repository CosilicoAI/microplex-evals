# US Family Benchmark: PUF Dividends Observed-Start (2026-04-04)

## Scope

Run the same PUF-backed dividend family benchmark as the uniform-start pass, but
with `reweight_initial_weight_mode = "observed"` to isolate initialization
effects.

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
- Reweight initial mode:
  - `observed`

## Why this benchmark

- The uniform-start dividend pass showed good pre-reweight fit and catastrophic
  post-reweight fit.
- This A/B isolates whether the blow-up is mostly caused by the initialization
  mode.

## Commands

```bash
./scripts/run_us_family_benchmark --config benchmarks/us/imputation/family-benchmark-puf-dividends-observed-2026-04.toml
```

## Artifacts

- `artifacts/us/imputation/family-benchmark-puf-dividends-observed-2026-04/plan.json`
- `artifacts/us/imputation/family-benchmark-puf-dividends-observed-2026-04/results.json`
- `artifacts/us/imputation/family-benchmark-puf-dividends-observed-2026-04/summary.md`

## Result

- Positive-family rows:
  - `171,572`
- Pre-reweight mean component total relative error:
  - `forest_share`: `0.0276`
  - `qrf`: `0.0431`
  - `grouped_share`: `0.0672`
- Post-reweight mean component total relative error:
  - `forest_share`: `0.0276`
  - `qrf`: `0.0431`
  - `grouped_share`: `0.0672`
- Reweight diagnostics:
  - all methods converged in `1` iteration
  - observed-start IPF was effectively a no-op on the configured `age_bucket` +
    `is_male` surface

## Read

- The earlier dividend catastrophe was not a general family-imputation failure.
- It was caused by the uniform-start reweight contract.
- With observed-start weights, the dividend family looks well-behaved and the
  pre/post metrics are identical, which is exactly what the IPF diagnostics say.
- Current conclusion:
  - the family benchmark should not use only one reweight-initialization mode
  - uniform-start and observed-start answer different questions
  - cross-family method selection should separate:
    - record realism
    - observed-start downstream stability
    - uniform-start recoverability
