# us-family-benchmark-2026-04

Which family-imputation methods best preserve decomposable-family record realism and post-reweight aggregate fidelity on source-backed US holdouts?

Reweight starts: uniform, observed

## Family Results

### social_security

#### uniform

Repeated triplets: 10 (split seeds: 42..51)

Pre-reweight mean component total relative error ranking:

- forest_share: median=0.082369, worst=0.239544, wins=7/10
- qrf: median=0.140044, worst=0.262091, wins=2/10
- grouped_share: median=0.196090, worst=0.380906, wins=1/10

Pre-target mean component total relative error ranking:

- grouped_share: median=0.999533, worst=0.999576, wins=10/10
- forest_share: median=0.999562, worst=0.999604, wins=0/10
- qrf: median=0.999608, worst=0.999648, wins=0/10

Post-reweight mean component total relative error ranking:

- forest_share: median=0.088405, worst=0.197735, wins=7/10
- qrf: median=0.107379, worst=0.170906, wins=2/10
- grouped_share: median=0.142179, worst=0.278267, wins=1/10

Oracle pre-target mean component total relative error:

- oracle: 0.999570

Oracle post-reweight mean component total relative error:

- oracle: 0.112989

Oracle post-reweight mean component total error lift:

- oracle: -0.886575

Weight-movement summary:

- mean abs relative weight change: 2338.098676
- share rows changed >1%: 1.000000

Post-reweight mean component total error lift ranking:

- forest_share: median=-0.911193, worst=-0.801743, wins=7/10
- qrf: median=-0.892177, worst=-0.828742, wins=2/10
- grouped_share: median=-0.857380, worst=-0.721172, wins=1/10

Post-reweight mean component total error excess-over-oracle ranking:

- forest_share: median=-0.021948, worst=0.035493, wins=7/10
- qrf: median=-0.015925, worst=0.087544, wins=2/10
- grouped_share: median=0.032646, worst=0.092823, wins=1/10

#### observed

Repeated triplets: 10 (split seeds: 42..51)

Pre-reweight mean component total relative error ranking:

- forest_share: median=0.082369, worst=0.239544, wins=7/10
- qrf: median=0.140044, worst=0.262091, wins=2/10
- grouped_share: median=0.196090, worst=0.380906, wins=1/10

Pre-target mean component total relative error ranking:

- forest_share: median=0.103355, worst=0.212037, wins=7/10
- qrf: median=0.117830, worst=0.267881, wins=2/10
- grouped_share: median=0.134916, worst=0.332607, wins=1/10

Post-reweight mean component total relative error ranking:

- forest_share: median=0.100938, worst=0.175081, wins=6/10
- qrf: median=0.121537, worst=0.262801, wins=3/10
- grouped_share: median=0.132705, worst=0.277603, wins=1/10

Oracle pre-target mean component total relative error:

- oracle: 0.127327

Oracle post-reweight mean component total relative error:

- oracle: 0.124902

Oracle post-reweight mean component total error lift:

- oracle: 0.000087

Weight-movement summary:

- mean abs relative weight change: 0.063858
- share rows changed >1%: 1.000000

Post-reweight mean component total error lift ranking:

- qrf: median=-0.005534, worst=0.024365, wins=5/10
- forest_share: median=-0.003226, worst=0.020712, wins=1/10
- grouped_share: median=-0.002211, worst=0.055310, wins=4/10

Post-reweight mean component total error excess-over-oracle ranking:

- forest_share: median=-0.025813, worst=0.031012, wins=6/10
- grouped_share: median=0.017462, worst=0.100309, wins=1/10
- qrf: median=0.027801, worst=0.115307, wins=3/10
