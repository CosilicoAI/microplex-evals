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
- Repeated triplets:
  - `10`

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
- Current method field:
  - `grouped_share`
  - `forest_share`
  - `support_gated_forest_share`
  - `qrf_support_masked_forest_share`
  - `sparse_forest_share`
  - `qrf`

Uniform start:

- pre-reweight median:
  - `qrf_support_masked_forest_share`: `0.0149`
  - `sparse_forest_share`: `0.0291`
  - `support_gated_forest_share`: `0.0303`
  - `forest_share`: `0.0316`
  - `qrf`: `0.0392`
  - `grouped_share`: `0.0643`
- oracle:
  - pre-target: `0.8905`
  - post-target: `9.8032`
  - lift: `8.9150`
- post-reweight median:
  - `qrf_support_masked_forest_share`: `9.8419`
  - `qrf`: `9.9424`
  - `sparse_forest_share`: `9.9442`
  - `support_gated_forest_share`: `10.0071`
  - `forest_share`: `10.0092`
  - `grouped_share`: `10.9589`
- excess-over-oracle:
  - `qrf_support_masked_forest_share`: `-0.0959`
  - `sparse_forest_share`: `0.0363`
  - `qrf`: `0.0679`
  - `support_gated_forest_share`: `0.0898`
  - `forest_share`: `0.0906`
  - `grouped_share`: `1.0215`

Observed start:

- pre-reweight median:
  - `qrf_support_masked_forest_share`: `0.0149`
  - `sparse_forest_share`: `0.0291`
  - `support_gated_forest_share`: `0.0303`
  - `forest_share`: `0.0316`
  - `qrf`: `0.0392`
  - `grouped_share`: `0.0643`
- oracle:
  - pre-target: `0.0229`
  - post-target: `0.0293`
  - lift: `0.0020`
- post-reweight median:
  - `qrf_support_masked_forest_share`: `0.0321`
  - `sparse_forest_share`: `0.0337`
  - `support_gated_forest_share`: `0.0344`
  - `forest_share`: `0.0354`
  - `qrf`: `0.0394`
  - `grouped_share`: `0.0641`
- excess-over-oracle:
  - `qrf_support_masked_forest_share`: `-0.0034`
  - `qrf`: `0.0059`
  - `sparse_forest_share`: `0.0112`
  - `support_gated_forest_share`: `0.0115`
  - `forest_share`: `0.0128`
  - `grouped_share`: `0.0354`

## Read

- Repeated triplets still keep the regime split intact:
  - `uniform` is a surface-limited cold-start scenario
  - `observed` is a valid stability regime with nontrivial weight movement
- The method story changed materially once support-aware challengers were added:
  - `qrf_support_masked_forest_share` is now the clear dividend-family winner
    on both record realism and observed-start excess-over-oracle
  - `sparse_forest_share` is the second-best new challenger and materially
    narrows the gap between plain `forest_share` and `qrf`
  - plain `forest_share` no longer owns this family
- Uniform-start still remains inadmissible for promotion because the oracle is
  still bad

## Decision rule

Use this benchmark inside the portfolio layer, not as a standalone promotion
rule. Repeated splits made the dividend result less one-sided than the earlier
single draw.
