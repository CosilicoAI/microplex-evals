# US Family Portfolio 2026-04

## Scope

Turn the three separate family-benchmark artifacts into one explicit
cross-family decision layer.

- Repo: `/Users/maxghenis/CosilicoAI/microplex-evals`
- Config: `/Users/maxghenis/CosilicoAI/microplex-evals/benchmarks/us/imputation/family-portfolio-2026-04.toml`
- Sources:
  - `social_security`
  - `dividends`
  - `interest`
- Incumbent method: `qrf`

## Contract

The portfolio does not rerun the family benchmarks. It consumes their saved
`results.json` artifacts and applies a cross-family rule:

1. Record realism screen
2. Support realism screen
3. Observed-start excess-over-oracle screen
4. Uniform-start excess-over-oracle screen

Rules:

- equal family weight
- incumbent comparison against `qrf`
- shortlist threshold:
  - beat incumbent in at least `2` families
- downstream candidates must clear both:
  - record realism
  - support realism
- downstream promotion requires at least `2` admissible families
- admissibility thresholds:
  - oracle post-target error `<= 1.0`
  - mean abs relative weight change `>= 0.01`

Current source artifacts come from repeated family benchmarks with:

- `10` split seeds each
- median family metrics at the portfolio boundary

## Artifacts

- `/Users/maxghenis/CosilicoAI/microplex-evals/artifacts/us/imputation/family-portfolio-2026-04/plan.json`
- `/Users/maxghenis/CosilicoAI/microplex-evals/artifacts/us/imputation/family-portfolio-2026-04/plan.md`
- `/Users/maxghenis/CosilicoAI/microplex-evals/artifacts/us/imputation/family-portfolio-2026-04/results.json`
- `/Users/maxghenis/CosilicoAI/microplex-evals/artifacts/us/imputation/family-portfolio-2026-04/summary.md`

## Result

Shortlists:

- record realism screen:
  - `forest_share`
  - `sparse_forest_share`
  - `support_gated_forest_share`
- support realism screen:
  - none
- observed-start runtime shortlist:
  - none
- uniform-start runtime shortlist:
  - none

Cross-family winners by axis:

- Record realism:
  - `social_security`: `forest_share`
  - `dividends`: `qrf_support_masked_forest_share`
  - `interest`: `sparse_forest_share`
- Support realism:
  - `social_security`: `qrf_support_masked_forest_share`
  - `dividends`: `qrf_support_masked_forest_share`
  - `interest`: `qrf_support_masked_forest_share`
- Observed-start excess-over-oracle:
  - `social_security`: `forest_share`
  - `dividends`: `qrf_support_masked_forest_share`
  - `interest`: `forest_share`
- Uniform-start excess-over-oracle:
  - admissible only for `social_security`
  - `dividends` and `interest` are excluded because oracle post-target error is
    above the admissibility threshold

Portfolio median-score rankings:

- Record realism:
  - `sparse_forest_share`: median `0.0291`, worst `0.1243`
  - `support_gated_forest_share`: median `0.0303`, worst `0.1462`
  - `forest_share`: median `0.0316`, worst `0.0824`
  - `qrf`: median `0.0712`, worst `0.1400`
  - `qrf_support_masked_forest_share`: median `0.1669`, worst `0.1689`
  - `grouped_share`: median `0.1961`, worst `0.5411`
- Support realism:
  - `qrf_support_masked_forest_share`: median `0.0576`, worst `1.7243`
  - `qrf`: median `0.0576`, worst `2.4688`
  - `sparse_forest_share`: median `0.4839`, worst `2.7758`
  - `support_gated_forest_share`: median `0.5019`, worst `2.8013`
  - `forest_share`: median `1.2202`, worst `14.5221`
  - `grouped_share`: median `3.2015`, worst `30.8402`
- Observed-start excess-over-oracle:
  - `forest_share`: median `0.0006`, worst `0.0128`
  - `sparse_forest_share`: median `0.0112`, worst `0.0447`
  - `support_gated_forest_share`: median `0.0115`, worst `0.0407`
  - `qrf`: median `0.0230`, worst `0.0278`
  - `qrf_support_masked_forest_share`: median `0.0331`, worst `0.1170`
  - `grouped_share`: median `0.0354`, worst `0.4855`

## Read

- The portfolio rule is now screening a more serious field than the earlier
  three-method story.
- Under repeated-split evidence:
  - `forest_share`, `sparse_forest_share`, and `support_gated_forest_share`
    all clear the record-realism screen against `qrf`
  - no challenger clears the support-realism screen
  - `qrf_support_masked_forest_share` is the strongest support-aware
    challenger, but it only beats incumbent `qrf` in one family under the
    current strict better-than-incumbent rule
  - uniform-start is still not promotion-usable because only one family is
    admissible
- So the honest current recommendation is still:
  - no challenger deserves a runtime shortlist slot yet
  - `qrf` remains the incumbent because the benchmark now explicitly refuses to
    trade away support realism for aggregate wins
  - `sparse_forest_share` is the most credible next challenger, because it now
    clears record realism and gets materially closer to `qrf` on support

## Next step

Use the current portfolio artifact as the decision layer. The next upgrade
should be either:

- another support-aware challenger evaluated against the same repeated-split
  portfolio rule, with `sparse_forest_share` as the current best template, or
- a deliberate review of whether the support screen should keep the current
  strict incumbent-win rule rather than a softer regret-based rule
