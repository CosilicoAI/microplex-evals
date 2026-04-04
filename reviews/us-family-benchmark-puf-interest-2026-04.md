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
- Split:
  - `train / eval / target`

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
    - `forest_share`: `0.0010`
    - `qrf`: `0.0753`
    - `grouped_share`: `0.5429`
  - oracle:
    - pre-target: `0.9058`
    - post-target: `11.2277`
    - lift: `10.3219`
  - post-reweight mean component total relative error:
    - `grouped_share`: `9.7131`
    - `qrf`: `11.2048`
    - `forest_share`: `11.5541`
  - excess-over-oracle:
    - `grouped_share`: `-1.5145`
    - `qrf`: `-0.0228`
    - `forest_share`: `0.3264`
- Observed start:
  - pre-reweight mean component total relative error:
    - `forest_share`: `0.0010`
    - `qrf`: `0.0753`
    - `grouped_share`: `0.5429`
  - oracle:
    - pre-target: `0.0615`
    - post-target: `0.0566`
    - lift: `-0.0049`
  - post-reweight mean component total relative error:
    - `forest_share`: `0.0563`
    - `qrf`: `0.0810`
    - `grouped_share`: `0.5107`
  - excess-over-oracle:
    - `forest_share`: `-0.0003`
    - `qrf`: `0.0244`
    - `grouped_share`: `0.4541`

## Read

- The third family reinforces the same contract split we already saw on
  dividends.
- On a structurally simple, source-backed PUF interest family:
  - `uniform` remains a severely surface-limited cold-start scenario
  - `observed` is a meaningful stability test rather than a trivial no-op
- The interest result is especially useful because:
  - `forest_share` is clearly best on pre-reweight realism
  - `forest_share` is essentially at oracle on observed-start excess-over-oracle
  - the uniform-start scenario still shows the surface dominating the result
- Current conclusion:
  - the current family benchmark is now clearly measuring three different
    things:
    - record realism
    - observed-start downstream stability
    - uniform-start recoverability
  - those should not be collapsed into one headline method score
  - this family reinforces the need to rank methods by excess-over-oracle, not by raw post-reweight error alone
