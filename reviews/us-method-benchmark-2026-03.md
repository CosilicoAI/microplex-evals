# US Method Benchmark Rewrite

This document is the review handoff for the clean rewrite of the historical
US method-comparison benchmark.

## Boundary

- This benchmark lives in `microplex-evals`.
- `microplex`, `microplex-us`, and `microplex-uk` should not depend on its
  orchestration or reporting code.
- Git history preserves the deleted copied legacy benchmark; this repo now
  carries only the clean rewrite scaffold.

## Current clean scope

- Benchmark config:
  - `benchmarks/us/imputation/method-benchmark-2026-03.toml`
- Runner:
  - `src/microplex_evals/us_method_benchmark.py`
- Scripts:
  - `scripts/plan_us_method_benchmark`
  - `scripts/run_us_method_benchmark`
- Artifact root:
  - `artifacts/us/imputation/method-benchmark-2026-03/`
  - `artifacts/us/imputation/method-benchmark-2026-03/method_runtime.csv`

## Supported methods now

- `bootstrap_independent`
- `qrf`
- `zi_qrf`
- `zi_qrf_gbdt_head`
- `qdnn`
- `zi_qdnn`
- `gbdt`
- `zi_gbdt`
- `maf`
- `zi_maf`

These are clean adapters implemented in the eval repo itself or built on
current reusable runtime pieces. They do not depend on the deleted copied
benchmark package.

The first challenger added after the widened QRF-vs-MAF decision pass is
`zi_gbdt`: a zero-inflated quantile histogram-gradient-boosting baseline using
`sklearn`, intended as a low-friction boosted hurdle comparison before adding
heavier dependencies like CatBoost or LightGBM.

## Intentional limits

- The active rewrite uses survey-specific predictor, target, and PRDC surfaces
  instead of forcing every survey through the same tiny shared-condition setup.
- PRDC is computed on target-only surfaces for the current contract:
  - `cps`: 6 target columns
  - `sipp`: 3 target columns
  - `psid`: 7 target columns
- Each survey is scored against synthetic draws conditioned on that survey's
  own holdout predictors; the benchmark does not reuse one pooled synthetic
  sample across all surveys.
- Runtime is a first-class output alongside coverage and support diagnostics.
- This is still an evaluation-science benchmark, not the final PE-native mission
  metric. It is closer to the current production pipeline scale, but it is not a
  substitute for a frozen PE-native loss benchmark.

## Commands

```bash
cd /Users/maxghenis/PolicyEngine/microplex-evals
./scripts/plan_us_method_benchmark
./scripts/run_us_method_benchmark --methods bootstrap_independent qrf zi_qrf
```

## Current widened run notes

- Full widened default-method run completed on March 29, 2026.
- Current run scale:
  - `50,000` CPS rows
  - `100,000` SIPP rows
  - `9,207` PSID rows
  - `127,366` pooled train rows after holdout
  - `31,841` holdout rows
  - `95,523` generated rows per method
- Current modeled surfaces:
  - `17` unique predictor columns overall
  - `14` unique target columns overall
  - `cps`: `3` predictors, `6` targets
  - `sipp`: `13` predictors, `5` targets
  - `psid`: `7` predictors, `7` targets
- Current runtime artifact captures method-level wall clock plus fit,
  generation, and scoring breakdowns in:
  - `artifacts/us/imputation/method-benchmark-2026-03/method_runtime.csv`
- Current mean-coverage ranking on the widened contract:
  - `zi_qrf`: coverage `0.663`, support recall `1.000`, wall clock `16.66s`
  - `qrf`: coverage `0.656`, support recall `1.000`, wall clock `20.52s`
  - `bootstrap_independent`: coverage `0.411`, support recall `1.000`, wall clock `2.09s`
  - `zi_qdnn`: coverage `0.077`, support recall `0.997`, wall clock `23.77s`
- The widened SIPP surface is now discriminative:
  - `zi_qrf`: coverage `0.865`
  - `qrf`: coverage `0.864`
  - `bootstrap_independent`: coverage `0.352`
  - `zi_qdnn`: coverage `0.093`
- Zero-head transfer check:
  - `zi_qrf_gbdt_head` was added after the isolated zero-head benchmark to test
    whether the stronger `gbdt_head` transfers when paired with the `QRF`
    positive-part model
  - it did not beat `zi_qrf` overall:
    - `zi_qrf`: coverage `0.663`, wall clock `15.46s`
    - `zi_qrf_gbdt_head`: coverage `0.658`, wall clock `37.94s`
- Important caveats:
  - support recall is saturated near `1.0` for almost every method, so coverage
    is the main discriminative metric in the current contract
  - `zi_qdnn` is now stable, but it remains slow and weak on coverage
  - several configured income-like targets still admit negative values in the
    stacked source data, which is why the MAF family remains optional rather
    than part of the default widened run
