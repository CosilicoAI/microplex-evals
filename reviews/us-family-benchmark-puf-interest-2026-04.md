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
- Repeated triplets:
  - `10`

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
- Current method field:
  - `grouped_share`
  - `forest_share`
  - `support_gated_forest_share`
  - `qrf_support_masked_forest_share`
  - `sparse_forest_share`
  - `qrf`

Uniform start:

- pre-reweight median:
  - `sparse_forest_share`: `0.0089`
  - `support_gated_forest_share`: `0.0100`
  - `forest_share`: `0.0102`
  - `qrf`: `0.0712`
  - `qrf_support_masked_forest_share`: `0.1669`
  - `grouped_share`: `0.5411`
- oracle:
  - pre-target: `0.8976`
  - post-target: `11.6301`
  - lift: `10.7348`
- post-reweight median:
  - `grouped_share`: `9.8853`
  - `qrf_support_masked_forest_share`: `11.4537`
  - `qrf`: `11.5587`
  - `sparse_forest_share`: `11.7619`
  - `support_gated_forest_share`: `11.7882`
  - `forest_share`: `11.7924`
- excess-over-oracle:
  - `grouped_share`: `-1.5702`
  - `qrf_support_masked_forest_share`: `-0.1811`
  - `qrf`: `-0.0761`
  - `sparse_forest_share`: `0.1528`
  - `support_gated_forest_share`: `0.1738`
  - `forest_share`: `0.1769`

Observed start:

- pre-reweight median:
  - `sparse_forest_share`: `0.0089`
  - `support_gated_forest_share`: `0.0100`
  - `forest_share`: `0.0102`
  - `qrf`: `0.0712`
  - `qrf_support_masked_forest_share`: `0.1669`
  - `grouped_share`: `0.5411`
- oracle:
  - pre-target: `0.0459`
  - post-target: `0.0482`
  - lift: `-0.0004`
- post-reweight median:
  - `forest_share`: `0.0471`
  - `sparse_forest_share`: `0.0484`
  - `support_gated_forest_share`: `0.0502`
  - `qrf`: `0.0769`
  - `qrf_support_masked_forest_share`: `0.1709`
  - `grouped_share`: `0.5363`
- excess-over-oracle:
  - `forest_share`: `0.0006`
  - `sparse_forest_share`: `0.0010`
  - `support_gated_forest_share`: `0.0012`
  - `qrf`: `0.0230`
  - `qrf_support_masked_forest_share`: `0.1170`
  - `grouped_share`: `0.4855`

## Read

- Repeated triplets still reinforce the same regime split:
  - `uniform` remains severely surface-limited
  - `observed` remains a meaningful stability regime
- The new challengers changed the realism frontier but not the downstream read:
  - `sparse_forest_share` is now the best interest-family realism method by
    median
  - `forest_share` still has the best observed-start excess-over-oracle
  - `qrf_support_masked_forest_share` improves support sharply but is too
    costly on the aggregate/downstream axes
- This family still reinforces the benchmark design choice:
  - rank downstream by excess-over-oracle, not raw post-reweight error
  - treat uniform-start here as a surface diagnostic, not a promotion axis
