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

For `social_security`, the current repeated-split field now includes six
methods:

- `grouped_share`
- `forest_share`
- `support_gated_forest_share`
- `qrf_support_masked_forest_share`
- `sparse_forest_share`
- `qrf`

Uniform start:

- pre-reweight realism median:
  - `forest_share`: `0.0824`
  - `sparse_forest_share`: `0.1243`
  - `qrf`: `0.1400`
  - `support_gated_forest_share`: `0.1462`
  - `qrf_support_masked_forest_share`: `0.1689`
  - `grouped_share`: `0.1961`
- oracle:
  - pre-target: `0.9996`
  - post-target: `0.1130`
  - lift: `-0.8866`
- excess-over-oracle:
  - `forest_share`: `-0.0219`
  - `qrf`: `-0.0159`
  - `support_gated_forest_share`: `-0.0014`
  - `qrf_support_masked_forest_share`: `0.0182`
  - `sparse_forest_share`: `0.0233`
  - `grouped_share`: `0.0326`

Observed start:

- pre-reweight realism median:
  - `forest_share`: `0.0824`
  - `sparse_forest_share`: `0.1243`
  - `qrf`: `0.1400`
  - `support_gated_forest_share`: `0.1462`
  - `qrf_support_masked_forest_share`: `0.1689`
  - `grouped_share`: `0.1961`
- oracle:
  - pre-target: `0.1273`
  - post-target: `0.1249`
  - lift: `0.0001`
- excess-over-oracle:
  - `forest_share`: `-0.0258`
  - `grouped_share`: `0.0175`
  - `qrf`: `0.0278`
  - `qrf_support_masked_forest_share`: `0.0331`
  - `support_gated_forest_share`: `0.0407`
  - `sparse_forest_share`: `0.0447`

## Read

- The benchmark contract is working on the current five-challenger field.
- `forest_share` still owns the aggregate story on Social Security:
  - best pre-reweight realism
  - best observed-start excess-over-oracle
  - best uniform-start excess-over-oracle
- The support-aware challengers did not beat it on this family:
  - `sparse_forest_share` materially improved support without taking the family
    win
  - `qrf_support_masked_forest_share` improved support more aggressively but
    lost too much aggregate quality
- On the current Social Security family:
  - `uniform` remains a recoverability regime
  - `observed` remains a stability regime with modest weight movement
  - `qrf` is still a strong support baseline, but no longer the family winner
    on the benchmark headline axes

## Next step

Use this repeated-split Social Security artifact only as one family in the broader
portfolio. Do not promote a method on Social Security alone.
