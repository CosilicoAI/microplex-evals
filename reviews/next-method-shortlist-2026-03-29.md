# Next Method Shortlist

This note records the next method candidates worth testing against the current
`ZI-QRF` leader on the widened US benchmark.

## Current reference point

The current widened benchmark leader is `ZI-QRF`, with the strongest evidence
captured in:

- `reviews/maf-vs-zi-qrf-2026-03-29.md`
- `artifacts/us/imputation/method-benchmark-2026-03/summary.md`

The key observation from the widened contract is that the winning method needs
to handle both:

- heavy zero mass on some nonnegative targets
- mixed tabular predictors across surveys

## Shortlist

### 1. ZI-GBDT

- Status: tested on the widened contract
- Why:
  - cheapest boosted hurdle challenger with no new heavyweight dependency
  - tests whether a boosted tree family can beat `ZI-QRF` before adding
    `CatBoost` or `LightGBM`
- Implementation:
  - `sklearn` histogram gradient boosting classifier for the zero head
  - quantile histogram gradient boosting regressors for positive draws
- Current result:
  - `zi_gbdt`: mean coverage `0.509`, wall clock `170.54s`
  - `zi_qrf`: mean coverage `0.663`, wall clock `14.58s`
  - Conclusion: the sklearn boosted hurdle baseline is not competitive with
    `ZI-QRF` on the widened contract
  - Isolated-head follow-up:
    - `gbdt_head` beat `rf_head` on the dedicated zero-head benchmark
    - but `zi_qrf_gbdt_head` still lost to `zi_qrf` in the full transfer check
  - Updated conclusion:
    - isolated head quality is useful for pruning
    - it is not enough to replace a full combo benchmark

### 2. ZI-CatBoost

- Status: planned
- Why:
  - strongest likely next tree-based challenger once dependency cost is justified
  - especially plausible for mixed categorical/tabular survey surfaces like SIPP
- Risk:
  - adds a significant external dependency and more packaging/integration work

### 3. ZI-LightGBM

- Status: planned
- Why:
  - another strong boosted hurdle candidate with potentially better fit/runtime
    tradeoffs than forests
- Risk:
  - same dependency and integration cost issue as CatBoost

### 4. Target-coupled ZI-QRF

- Status: planned
- Why:
  - the current `ZI-QRF` is strong on marginals, but it still treats targets too
    independently
  - a copula or residual-coupling layer may improve PRDC-style geometry without
    abandoning the QRF backbone

### 5. Signed-support flow baseline

- Status: planned
- Why:
  - still the highest-upside nonlinear family if redesigned correctly
- Risk:
  - current `MAF` evidence is bad enough that this should not be the next thing
    we bet on

### 6. Deep-net zero head

- Status: tested as `mlp_head` in the isolated zero-head benchmark
- Why:
  - probes whether a small neural classifier can improve zero/positive
    probability quality on the widened nonnegative target surface
- Current result:
  - `mlp_head`: mean log loss `0.3693`, wall clock `28.09s`
  - `gbdt_head`: mean log loss `0.3229`, wall clock `40.88s`
  - `rf_head`: mean log loss `0.3384`, wall clock `2.27s`
  - Conclusion: not strong enough to justify a full transfer check yet

## Recommendation

The correct next order is:

1. zero-head ablation with `QRF` fixed
2. target-coupled `ZI-QRF`
3. `ZI-CatBoost` or `ZI-LightGBM` only if a stronger boosted implementation is
   still worth the dependency cost after the failed sklearn and transfer checks
4. redesigned signed-support flow

That order keeps the benchmark pragmatic. The cheap boosted hurdle baseline has
already lost badly enough that the next highest-value step is a dedicated
zero-head benchmark with `QRF` fixed, not another full generic method race.
That head benchmark has now been run, and the transfer check showed that the
best isolated head still did not beat the existing `ZI-QRF` combination.
