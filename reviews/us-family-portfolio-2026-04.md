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
2. Observed-start excess-over-oracle screen
3. Uniform-start excess-over-oracle screen

Rules:

- equal family weight
- incumbent comparison against `qrf`
- shortlist threshold:
  - beat incumbent in at least `2` families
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
- observed-start runtime shortlist:
  - `forest_share`
- uniform-start runtime shortlist:
  - none

Cross-family winners by axis:

- Record realism:
  - `social_security`: `forest_share`
  - `dividends`: `forest_share`
  - `interest`: `forest_share`
- Observed-start excess-over-oracle:
  - `social_security`: `forest_share`
  - `dividends`: `qrf`
  - `interest`: `forest_share`
- Uniform-start excess-over-oracle:
  - admissible only for `social_security`
  - `dividends` and `interest` are excluded because oracle post-target error is
    above the admissibility threshold

Portfolio median-score rankings:

- Record realism:
  - `forest_share`: median `0.0316`, worst `0.0824`
  - `qrf`: median `0.0712`, worst `0.1400`
  - `grouped_share`: median `0.1961`, worst `0.5411`
- Observed-start excess-over-oracle:
  - `forest_share`: median `0.0006`, worst `0.0128`
  - `qrf`: median `0.0230`, worst `0.0278`
  - `grouped_share`: median `0.0354`, worst `0.4855`

## Read

- This is the first benchmark artifact that makes the promotion rule explicit
  instead of leaving it as a manual read across three summaries.
- Under repeated-split evidence:
  - `forest_share` clears the record-realism screen against `qrf`
  - `forest_share` still clears the observed-start downstream screen against
    `qrf`
  - uniform-start is still not promotion-usable because only one family is
    admissible
- So the honest current recommendation is:
  - `forest_share` deserves an observed-start runtime shortlist slot
  - `qrf` remains the incumbent and the strongest Social Security / support
    realism baseline
  - no method should be promoted on uniform-start yet

## Next step

Use the current portfolio artifact as the decision layer. The next upgrade
should be either:

- a support-realism gate inside the family benchmark contract, or
- a new challenger method evaluated against the same repeated-split portfolio
  rule.
