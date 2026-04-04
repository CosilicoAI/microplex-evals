# US Method Benchmark Scale Sweep (2026-03-29)

## Scope

Extend the clean US method benchmark so the same mission-shaped contract can run
across multiple size tiers rather than splitting runtime stress into a separate
benchmark family.

## Implementation

- Added named size profiles to `benchmarks/us/imputation/method-benchmark-2026-03.toml`:
  - `compact`
  - `wide`
  - `maxrows`
- Added profile application and sweep support to `src/microplex_evals/us_method_benchmark.py`:
  - profile-specific row caps
  - profile-specific width caps
  - profile-specific generation scale
  - aggregate `scale_profile_runtime.csv`
  - aggregate `scale_profile_summary.md`
- Added test coverage in `tests/test_us_method_benchmark.py`.

## Commands run

```bash
uv run --extra dev python -m pytest -q tests/test_us_method_benchmark.py
uv run --extra dev ruff check src tests
./scripts/plan_us_method_benchmark --profiles compact wide maxrows
./scripts/run_us_method_benchmark --profiles compact wide maxrows --methods maf qrf zi_qrf
```

## Scale inventory

- `compact`
  - train rows: `55,366`
  - holdout rows: `13,841`
  - generated rows per method: `41,523`
  - unique predictors: `10`
  - unique targets: `9`
- `wide`
  - train rows: `127,366`
  - holdout rows: `31,841`
  - generated rows per method: `95,523`
  - unique predictors: `17`
  - unique targets: `14`
- `maxrows`
  - train rows: `274,579`
  - holdout rows: `68,644`
  - generated rows per method: `343,220`
  - unique predictors: `17`
  - unique targets: `14`

## Key findings

1. `ZI-QRF` remained the best method at every scale tier.
   - `compact`: coverage `0.578`, wall clock `3.93s`
   - `wide`: coverage `0.663`, wall clock `14.54s`
   - `maxrows`: coverage `0.659`, wall clock `32.08s`

2. `QRF` remained very close to `ZI-QRF`, but slightly worse on coverage at the
   wider tiers and slightly slower.
   - `compact`: coverage `0.579`, wall clock `4.21s`
   - `wide`: coverage `0.656`, wall clock `15.87s`
   - `maxrows`: coverage `0.654`, wall clock `35.22s`

3. `ZI-QDNN` was not competitive at any scale tier.
   - `compact`: coverage `0.188`, wall clock `6.03s`
   - `wide`: coverage `0.079`, wall clock `21.50s`
   - `maxrows`: coverage `0.100`, wall clock `47.91s`
   - it stayed worse than both forest methods on every profile while also being
     slower than `ZI-QRF` and `QRF`

4. `MAF` remained both slower and much worse at every scale tier.
   - `compact`: coverage `0.086`, wall clock `14.81s`
   - `wide`: coverage `0.086`, wall clock `45.18s`
   - `maxrows`: coverage `0.079`, wall clock `60.43s`

5. The forest family is not yet at an obvious runtime cliff on the current
   stacked-survey source.
   - moving from `wide` to `maxrows` increased `ZI-QRF` wall clock from
     `14.54s` to `32.08s`
   - moving from `wide` to `maxrows` increased `QRF` wall clock from
     `15.87s` to `35.22s`

6. The current source has a width ceiling.
   - the benchmark can now sweep width and row count on one contract
   - but the stacked survey parquet only has `38` total columns, and the
     `maxrows` SIPP slice only yields `189,751` usable rows once the full
     predictor surface is enforced

## Recommendation

- Keep scale evaluation inside the main mission-shaped benchmark.
- Use the new profile sweep as the default way to discuss operational scaling on
  the current stacked survey source.
- Do not treat this as the final million-row answer.
  The next step for true mission-scale evidence is a pipeline-derived donor
  surface with more variables and more rows than the current stacked survey
  benchmark can expose.
