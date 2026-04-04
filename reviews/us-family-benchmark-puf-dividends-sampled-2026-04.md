# US Family Benchmark: PUF Dividends Sampled Screen (2026-04-04)

## Scope

Run a cheap observed-start directional screen on the PUF-backed dividend family
before paying for the full repeated rerun.

## Contract

- Source: `puf`
- Year: `2024`
- Family: `dividends`
- Total:
  - `dividend_income`
- Components:
  - `qualified_dividend_income`
  - `non_qualified_dividend_income`
- Reweight start:
  - `observed`
- Split:
  - `train / eval / target`
- Repeated triplets:
  - `1`
- Positive-family sample:
  - `2,000` rows from `171,572`

## Why this screen

- The new `qrf_augmented_sparse_forest_share` challenger had a real Social
  Security directional win, but that was not enough to justify an expensive PUF
  rerun on its own.
- A sampled observed-start screen is the cheapest honest gate because
  `uniform` remains mostly a surface-adequacy story on the current PUF families.

## Commands

```bash
uv run pytest -q tests/test_us_family_benchmark.py
./scripts/plan_us_family_benchmark --config benchmarks/us/imputation/family-benchmark-puf-dividends-sampled-2026-04.toml
./scripts/run_us_family_benchmark --config benchmarks/us/imputation/family-benchmark-puf-dividends-sampled-2026-04.toml
```

## Artifacts

- `artifacts/us/imputation/family-benchmark-puf-dividends-sampled-2026-04/plan.json`
- `artifacts/us/imputation/family-benchmark-puf-dividends-sampled-2026-04/results.json`
- `artifacts/us/imputation/family-benchmark-puf-dividends-sampled-2026-04/summary.md`

## Result

- Oracle:
  - pre-target: `0.2412`
  - post-target: `1.1583`
  - lift: `0.9171`
- Key methods:
  - `qrf`:
    - pre-reweight total: `0.0756`
    - pre-reweight support: `0.0472`
    - observed excess-over-oracle: `-0.2961`
  - `qrf_augmented_sparse_forest_share`:
    - pre-reweight total: `0.0288`
    - pre-reweight support: `0.3403`
    - observed excess-over-oracle: `0.0858`
  - `sparse_forest_share`:
    - pre-reweight total: `0.0288`
    - pre-reweight support: `0.3403`
    - observed excess-over-oracle: `0.0858`
  - `support_gated_forest_share`:
    - pre-reweight total: `0.0283`
    - pre-reweight support: `0.2214`
    - observed excess-over-oracle: `0.0853`

## Read

- The sampled dividend gate rejects the new challenger.
- `qrf_augmented_sparse_forest_share` preserves the forest-style aggregate
  realism, but it does not materially improve downstream behavior over
  `sparse_forest_share` and it remains far behind `qrf` on both support and
  observed-start excess-over-oracle.
- This is strong enough to say the new method does not deserve a full repeated
  dividend rerun yet.

## Decision

Use this as a negative gate:
- do not spend for the full repeated dividend rerun on
  `qrf_augmented_sparse_forest_share`
- keep `qrf` as the relevant PUF-family incumbent for now
