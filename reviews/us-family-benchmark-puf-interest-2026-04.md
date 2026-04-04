# US Family Benchmark: PUF Interest (2026-04-04)

## Scope

Add a third decomposable-family benchmark in `microplex-evals` so the family
imputation bakeoff is not judged only on CPS-backed Social Security and the
PUF-backed dividend split.

## Contract

- Source: `puf`
- Year: `2024`
- Family: `interest`
- Total:
  - `interest_family_income`
  - synthesized in the eval harness from component columns
- Components:
  - `taxable_interest_income`
  - `tax_exempt_interest_income`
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
- The PUF dividend split gave a useful second family but also highlighted that
  the downstream reweight contract behaves very differently under `uniform` and
  `observed` starts.
- The interest split is source-backed and structurally simpler than pension
  subtypes, so it is a good third check before redesigning the contract.

## Commands

```bash
uv run pytest -q tests/test_us_family_benchmark.py
uv run ruff check src/microplex_evals/us_family_benchmark.py tests/test_us_family_benchmark.py
./scripts/plan_us_family_benchmark --config benchmarks/us/imputation/family-benchmark-puf-interest-2026-04.toml
./scripts/run_us_family_benchmark --config benchmarks/us/imputation/family-benchmark-puf-interest-2026-04.toml
```

## Artifacts

- `artifacts/us/imputation/family-benchmark-puf-interest-2026-04/plan.json`
- `artifacts/us/imputation/family-benchmark-puf-interest-2026-04/results.json`
- `artifacts/us/imputation/family-benchmark-puf-interest-2026-04/summary.md`

## Result

- Positive-family rows:
  - `212,848`
- Uniform start:
  - pre-reweight mean component total relative error:
    - `forest_share`: `0.0203`
    - `qrf`: `0.0496`
    - `grouped_share`: `0.5244`
  - post-reweight mean component total relative error:
    - `grouped_share`: `10.6355`
    - `qrf`: `12.6071`
    - `forest_share`: `12.8645`
- Observed start:
  - pre-reweight mean component total relative error:
    - `forest_share`: `0.0203`
    - `qrf`: `0.0496`
    - `grouped_share`: `0.5244`
  - post-reweight mean component total relative error:
    - identical to pre-reweight for all methods

## Read

- The third family reinforces the same contract split we already saw on
  dividends.
- On a structurally simple, source-backed PUF interest family:
  - `observed` start is stable and effectively a no-op on the configured
    demographic reweight surface
  - `uniform` start catastrophically distorts the family for all methods
- The interest result is even stronger than dividends because:
  - the pre-reweight ranking is very sharp
  - the post-uniform reweight ranking both explodes and partially reverses
- Current conclusion:
  - the current family benchmark is now clearly measuring three different
    things:
    - record realism
    - observed-start downstream stability
    - uniform-start recoverability
  - those should not be collapsed into one headline method score
  - this is now a credible point for a conceptual contract review before more
    family-specific benchmark proliferation
