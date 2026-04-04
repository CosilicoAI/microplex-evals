# us-family-portfolio-2026-04

Which family-imputation methods are strong enough across families to shortlist for runtime under the benchmark-v2.1 contract?

## Decision Rule

- Incumbent: `qrf`
- Record realism screen: beat incumbent in at least `2` families
- Support realism screen: beat incumbent in at least `2` families
- Downstream screen: beat incumbent in at least `2` admissible families
- Min admissible families for downstream promotion: `2`
- Admissibility thresholds: oracle post error `<= 1.000`, mean abs relative weight change `>= 0.010`

## Shortlists

- Record realism screen: forest_share
- Support realism screen: none
- Observed-start runtime shortlist: none
- Uniform-start runtime shortlist: none

## Axis Summaries

### Pre-reweight realism

- Included families: social_security, dividends, interest

Median-score ranking:

- forest_share: median=0.031551, worst=0.082369, wins=3, better-than-incumbent=3
- qrf: median=0.071192, worst=0.140044, wins=0, better-than-incumbent=0
- grouped_share: median=0.196090, worst=0.541087, wins=0, better-than-incumbent=0

Family diagnostics:

- social_security: admissible=True (always admissible), oracle_post=n/a, mean_abs_relative_weight_change=n/a, winner=forest_share
- dividends: admissible=True (always admissible), oracle_post=n/a, mean_abs_relative_weight_change=n/a, winner=forest_share
- interest: admissible=True (always admissible), oracle_post=n/a, mean_abs_relative_weight_change=n/a, winner=forest_share

### Pre-reweight support realism

- Included families: social_security, dividends, interest

Median-score ranking:

- qrf: median=0.057566, worst=2.468785, wins=3, better-than-incumbent=0
- forest_share: median=1.220166, worst=14.522135, wins=0, better-than-incumbent=0
- grouped_share: median=3.201490, worst=30.840190, wins=0, better-than-incumbent=0

Family diagnostics:

- social_security: admissible=True (always admissible), oracle_post=n/a, mean_abs_relative_weight_change=n/a, winner=qrf
- dividends: admissible=True (always admissible), oracle_post=n/a, mean_abs_relative_weight_change=n/a, winner=qrf
- interest: admissible=True (always admissible), oracle_post=n/a, mean_abs_relative_weight_change=n/a, winner=qrf

### Observed-start excess-over-oracle

- Included families: social_security, dividends, interest
- Decision usable: True

Median-score ranking:

- forest_share: median=0.000603, worst=0.012824, wins=2, better-than-incumbent=2
- qrf: median=0.023020, worst=0.027801, wins=1, better-than-incumbent=0
- grouped_share: median=0.035352, worst=0.485511, wins=0, better-than-incumbent=1

Family diagnostics:

- social_security: admissible=True (admissible), oracle_post=0.12490239725765903, mean_abs_relative_weight_change=0.06385795185466461, winner=forest_share
- dividends: admissible=True (admissible), oracle_post=0.029298108794498914, mean_abs_relative_weight_change=0.03279512716386964, winner=qrf
- interest: admissible=True (admissible), oracle_post=0.04815061725445349, mean_abs_relative_weight_change=0.02372435601242143, winner=forest_share

### Uniform-start excess-over-oracle

- Included families: social_security
- Decision usable: False

Median-score ranking:

- forest_share: median=-0.021948, worst=-0.021948, wins=1, better-than-incumbent=1
- qrf: median=-0.015925, worst=-0.015925, wins=0, better-than-incumbent=0
- grouped_share: median=0.032646, worst=0.032646, wins=0, better-than-incumbent=0

Family diagnostics:

- social_security: admissible=True (admissible), oracle_post=0.11298862070157321, mean_abs_relative_weight_change=2338.0986762886596, winner=forest_share
- dividends: admissible=False (oracle post error above threshold), oracle_post=9.803153151368347, mean_abs_relative_weight_change=254.89351089870615, winner=qrf
- interest: admissible=False (oracle post error above threshold), oracle_post=11.630133151928936, mean_abs_relative_weight_change=320.2357908954242, winner=grouped_share
