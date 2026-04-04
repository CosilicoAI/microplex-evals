# us-family-portfolio-2026-04

Which family-imputation methods are strong enough across families to shortlist for runtime under the benchmark-v2.1 contract?

## Decision Rule

- Incumbent: `qrf`
- Record realism screen: beat incumbent in at least `2` families
- Downstream screen: beat incumbent in at least `2` admissible families
- Min admissible families for downstream promotion: `2`
- Admissibility thresholds: oracle post error `<= 1.000`, mean abs relative weight change `>= 0.010`

## Shortlists

- Record realism screen: forest_share
- Observed-start runtime shortlist: forest_share
- Uniform-start runtime shortlist: none

## Axis Summaries

### Pre-reweight realism

- Included families: social_security, dividends, interest

Median-score ranking:

- forest_share: median=0.023004, worst=0.083820, wins=2, better-than-incumbent=2
- qrf: median=0.063442, worst=0.075298, wins=1, better-than-incumbent=0
- grouped_share: median=0.201143, worst=0.542943, wins=0, better-than-incumbent=0

Family diagnostics:

- social_security: admissible=True (always admissible), oracle_post=n/a, mean_abs_relative_weight_change=n/a, winner=qrf
- dividends: admissible=True (always admissible), oracle_post=n/a, mean_abs_relative_weight_change=n/a, winner=forest_share
- interest: admissible=True (always admissible), oracle_post=n/a, mean_abs_relative_weight_change=n/a, winner=forest_share

### Observed-start excess-over-oracle

- Included families: social_security, dividends, interest
- Decision usable: True

Median-score ranking:

- forest_share: median=0.013008, worst=0.031012, wins=2, better-than-incumbent=2
- qrf: median=0.024374, worst=0.034816, wins=1, better-than-incumbent=0
- grouped_share: median=0.061881, worst=0.454065, wins=0, better-than-incumbent=0

Family diagnostics:

- social_security: admissible=True (admissible), oracle_post=0.05976817684912428, mean_abs_relative_weight_change=0.0652433137200642, winner=qrf
- dividends: admissible=True (admissible), oracle_post=0.04091143512379185, mean_abs_relative_weight_change=0.04312919321445243, winner=forest_share
- interest: admissible=True (admissible), oracle_post=0.056600778612167425, mean_abs_relative_weight_change=0.0251878325303836, winner=forest_share

### Uniform-start excess-over-oracle

- Included families: social_security
- Decision usable: False

Median-score ranking:

- forest_share: median=-0.020615, worst=-0.020615, wins=1, better-than-incumbent=1
- qrf: median=-0.017738, worst=-0.017738, wins=0, better-than-incumbent=0
- grouped_share: median=0.000262, worst=0.000262, wins=0, better-than-incumbent=0

Family diagnostics:

- social_security: admissible=True (admissible), oracle_post=0.0986956201891332, mean_abs_relative_weight_change=2332.4770762886596, winner=forest_share
- dividends: admissible=False (oracle post error above threshold), oracle_post=9.981438385803905, mean_abs_relative_weight_change=253.5477007809768, winner=forest_share
- interest: admissible=False (oracle post error above threshold), oracle_post=11.227659821646178, mean_abs_relative_weight_change=324.2935459926712, winner=grouped_share
