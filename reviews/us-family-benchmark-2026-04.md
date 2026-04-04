# US Family Benchmark 2026-04

## Scope

First eval-repo scaffold for decomposable-family benchmarks.

- Repo: `/Users/maxghenis/CosilicoAI/microplex-evals`
- Config: `/Users/maxghenis/CosilicoAI/microplex-evals/benchmarks/us/imputation/family-benchmark-2026-04.toml`
- Runtime math delegated to sibling `microplex-us`
- Initial family: `social_security`

## Contract

The benchmark separates two questions:

1. Record realism before reweighting
2. Aggregate fidelity after a simple post-imputation reweight

The current post-reweight pass uses:

- initial weights: `uniform`
- reweight targets: `age_bucket`, `sex`
- method: `ipf`

## First result

Artifacts:

- `/Users/maxghenis/CosilicoAI/microplex-evals/artifacts/us/imputation/family-benchmark-2026-04/results.json`
- `/Users/maxghenis/CosilicoAI/microplex-evals/artifacts/us/imputation/family-benchmark-2026-04/summary.md`

For `social_security`, post-reweight mean component total relative error ranked:

1. `forest_share`: `0.071138`
2. `qrf`: `0.170600`
3. `grouped_share`: `0.197244`

## Read

- The eval-repo scaffold is working.
- `forest_share` is the best aggregate method on the current SS contract.
- `qrf` remains the likely support-realism baseline to beat.

## Next step

Add at least one more decomposable family before drawing broader conclusions from the family benchmark line.
