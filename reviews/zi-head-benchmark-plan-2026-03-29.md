# ZI Head Benchmark Plan

This note records the recommended benchmark design for comparing zero-inflation
heads independently of the full positive-part model.

## Goal

Answer a narrower question than the full method benchmark:

> Given that `QRF` is the strongest current positive-part model, which zero head
> best models `P(Y > 0 | X)` for the nonnegative target surface?

## Scope

Use only targets that are intended to be strictly nonnegative under the current
contract:

- `wage_income`
- `job1_income`
- `job2_income`
- `job3_income`
- `interest_income`
- `dividend_income`
- `social_security`

Do not mix signed targets into this head-only benchmark. Those need a separate
signed-support contract.

## Head formulation

For this benchmark, use a binary hurdle head:

- `zero`
- `positive`

Do not use a three-way `negative / zero / positive` head here. That is only
appropriate once the signed targets come back into scope.

## Candidate heads

- `rf_head`
- `logistic_head`
- `gbdt_head`
- later, if justified:
  - `catboost_head`
  - `lightgbm_head`

## Metrics

The head should be judged as a probability model, not just as a classifier.

Primary:

- log loss
- Brier score
- calibration / reliability by target
- zero-rate absolute error on generated samples

Secondary:

- PR-AUC
- subgroup calibration by survey and key predictor slices

## Decision rule

1. Run the head-only benchmark with `QRF` fixed as the positive-part sampler.
2. Keep the top one or two heads.
3. Only then rerun the full widened benchmark with those heads paired with QRF.

This keeps the search cheap while still respecting that the final objective is
the full generated target distribution, not head accuracy in isolation.
