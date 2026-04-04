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
  - pre-reweight realism:
    - `qrf`: `0.0239`
    - `forest_share`: `0.0838`
    - `grouped_share`: `0.2011`
  - oracle:
    - pre-target: `0.9995`
    - post-target: `0.0987`
    - lift: `-0.9008`
  - excess-over-oracle:
    - `forest_share`: `-0.0206`
    - `qrf`: `-0.0177`
    - `grouped_share`: `0.0003`
- Observed start:
  - pre-reweight realism:
    - `qrf`: `0.0239`
    - `forest_share`: `0.0838`
    - `grouped_share`: `0.2011`
  - oracle:
    - pre-target: `0.0343`
    - post-target: `0.0598`
    - lift: `0.0255`
  - excess-over-oracle:
    - `qrf`: `0.0104`
    - `forest_share`: `0.0310`
    - `grouped_share`: `0.0619`

## Read

- The eval-repo scaffold is working.
- The revised contract is more informative than the original one:
  - `uniform` is a true recoverability test
  - `observed` is a stability test with nontrivial but much smaller weight movement
- On the current Social Security family:
  - `qrf` is best on pre-reweight realism
  - `forest_share` is best on uniform-start excess-over-oracle
  - `qrf` is best on observed-start excess-over-oracle

## Next step

Compare the same benchmark-v2.1 contract across at least two more families before promoting any method on the basis of Social Security alone.
