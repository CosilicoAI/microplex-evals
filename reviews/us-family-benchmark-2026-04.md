# US Family Benchmark 2026-04

## Scope

First eval-repo scaffold for decomposable-family benchmarks.

- Repo: `/Users/maxghenis/CosilicoAI/microplex-evals`
- Config: `/Users/maxghenis/CosilicoAI/microplex-evals/benchmarks/us/imputation/family-benchmark-2026-04.toml`
- Runtime math delegated to sibling `microplex-us`
- Initial family: `social_security`

## Contract

The benchmark now separates three things:

1. Record realism before reweighting
2. Same-target downstream burden before vs after reweighting
3. Surface adequacy via an oracle reweight of the true eval rows

The current downstream pass uses:

- split: `train / eval / target`
- repeated triplets: `10`
- reweight starts:
  - `uniform`
  - `observed`
- reweight targets: `age_bucket`, `sex`
- method: `ipf`

For each start mode the benchmark now reports:

- pre-reweight realism on `eval`
- pre-target error
- post-target error
- oracle pre-target error
- oracle post-target error
- post-target lift
- excess-over-oracle

## Result

Artifacts:

- `/Users/maxghenis/CosilicoAI/microplex-evals/artifacts/us/imputation/family-benchmark-2026-04/results.json`
- `/Users/maxghenis/CosilicoAI/microplex-evals/artifacts/us/imputation/family-benchmark-2026-04/summary.md`

For `social_security`:

- Uniform start:
  - pre-reweight realism median:
    - `forest_share`: `0.0824`
    - `qrf`: `0.1400`
    - `grouped_share`: `0.1961`
  - oracle:
    - pre-target: `0.9996`
    - post-target: `0.1130`
    - lift: `-0.8866`
  - excess-over-oracle:
    - `forest_share`: `-0.0219`
    - `qrf`: `-0.0159`
    - `grouped_share`: `0.0326`
- Observed start:
  - pre-reweight realism median:
    - `forest_share`: `0.0824`
    - `qrf`: `0.1400`
    - `grouped_share`: `0.1961`
  - oracle:
    - pre-target: `0.1273`
    - post-target: `0.1249`
    - lift: `0.0001`
  - excess-over-oracle:
    - `forest_share`: `-0.0258`
    - `grouped_share`: `0.0175`
    - `qrf`: `0.0278`

## Read

- The eval-repo scaffold is working.
- Repeated triplets changed the single-split story materially:
  - `forest_share` now wins pre-reweight realism by median
  - `forest_share` also wins excess-over-oracle by median under both starts
- On the current Social Security family:
  - `uniform` is still a recoverability test
  - `observed` is still a stability test with much smaller weight movement
  - but `qrf` no longer dominates once split variance is included

## Next step

Use this repeated-split Social Security artifact only as one family in the broader
portfolio. Do not promote a method on Social Security alone.
