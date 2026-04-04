# US Family Benchmark: PUF Interest Sampled Screen (2026-04-04)

## Scope

Run a cheap observed-start directional screen on the PUF-backed interest family
before paying for the full repeated rerun.

## Contract

- Source: `puf`
- Year: `2024`
- Family: `interest`
- Total:
  - `interest_family_income`
- Components:
  - `taxable_interest_income`
  - `tax_exempt_interest_income`
- Reweight start:
  - `observed`
- Split:
  - `train / eval / target`
- Repeated triplets:
  - `1`
- Positive-family sample:
  - `2,000` rows from `212,848`

## Why this screen

- The Social Security directional win for `qrf_augmented_sparse_forest_share`
  needed a fast PUF cross-check before any full rerun.
- Interest is a simpler two-component family than Social Security, so it is a
  useful second gate after dividends.

## Commands

```bash
uv run pytest -q tests/test_us_family_benchmark.py
./scripts/plan_us_family_benchmark --config benchmarks/us/imputation/family-benchmark-puf-interest-sampled-2026-04.toml
./scripts/run_us_family_benchmark --config benchmarks/us/imputation/family-benchmark-puf-interest-sampled-2026-04.toml
```

## Artifacts

- `artifacts/us/imputation/family-benchmark-puf-interest-sampled-2026-04/plan.json`
- `artifacts/us/imputation/family-benchmark-puf-interest-sampled-2026-04/results.json`
- `artifacts/us/imputation/family-benchmark-puf-interest-sampled-2026-04/summary.md`

## Result

- Oracle:
  - pre-target: `0.6299`
  - post-target: `0.3908`
  - lift: `-0.2391`
- Key methods:
  - `qrf`:
    - pre-reweight total: `0.2115`
    - pre-reweight support: `0.1313`
    - observed excess-over-oracle: `-0.1034`
  - `qrf_augmented_sparse_forest_share`:
    - pre-reweight total: `0.0069`
    - pre-reweight support: `0.9702`
    - observed excess-over-oracle: `0.0090`
  - `sparse_forest_share`:
    - pre-reweight total: `0.0066`
    - pre-reweight support: `0.8698`
    - observed excess-over-oracle: `0.0087`
  - `support_gated_forest_share`:
    - pre-reweight total: `0.0026`
    - pre-reweight support: `0.4968`
    - observed excess-over-oracle: `0.0051`

## Read

- The sampled interest gate also rejects the new challenger.
- `qrf_augmented_sparse_forest_share` stays close to the sparse-forest family
  on aggregate realism and downstream excess, but it is still much worse than
  `qrf` on both support and observed-start excess-over-oracle.
- The best sampled aggregate challenger here is actually
  `support_gated_forest_share`, but even that still loses to `qrf` on the
  downstream/support tradeoff that matters for promotion.

## Decision

Use this as a second negative gate:
- do not spend for the full repeated interest rerun on
  `qrf_augmented_sparse_forest_share`
- keep the next model iteration focused on support-aware aggregate challengers,
  not on promoting the current one
