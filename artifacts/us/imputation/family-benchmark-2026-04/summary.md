# us-family-benchmark-2026-04

Which family-imputation methods best preserve decomposable-family record realism and post-reweight aggregate fidelity on source-backed US holdouts?

Reweight starts: uniform, observed

## Family Results

### social_security

#### uniform

Repeated triplets: 10 (split seeds: 42..51)

Pre-reweight mean component total relative error ranking:

- forest_share: median=0.082369, worst=0.239544, wins=4/10
- sparse_forest_share: median=0.124270, worst=0.202035, wins=2/10
- qrf: median=0.140044, worst=0.262091, wins=1/10
- support_gated_forest_share: median=0.146202, worst=0.192219, wins=2/10
- qrf_support_masked_forest_share: median=0.168853, worst=0.241949, wins=0/10
- grouped_share: median=0.196090, worst=0.380906, wins=1/10

Pre-target mean component total relative error ranking:

- grouped_share: median=0.999533, worst=0.999576, wins=10/10
- forest_share: median=0.999562, worst=0.999604, wins=0/10
- support_gated_forest_share: median=0.999606, worst=0.999644, wins=0/10
- qrf: median=0.999608, worst=0.999648, wins=0/10
- sparse_forest_share: median=0.999620, worst=0.999662, wins=0/10
- qrf_support_masked_forest_share: median=0.999622, worst=0.999663, wins=0/10

Post-reweight mean component total relative error ranking:

- forest_share: median=0.088405, worst=0.197735, wins=6/10
- qrf: median=0.107379, worst=0.170906, wins=0/10
- sparse_forest_share: median=0.126580, worst=0.206327, wins=0/10
- support_gated_forest_share: median=0.133249, worst=0.252398, wins=1/10
- qrf_support_masked_forest_share: median=0.135349, worst=0.205785, wins=2/10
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

- forest_share: median=-0.911193, worst=-0.801743, wins=6/10
- qrf: median=-0.892177, worst=-0.828742, wins=0/10
- sparse_forest_share: median=-0.873024, worst=-0.793335, wins=0/10
- support_gated_forest_share: median=-0.866369, worst=-0.747246, wins=1/10
- qrf_support_masked_forest_share: median=-0.864269, worst=-0.793878, wins=2/10
- grouped_share: median=-0.857380, worst=-0.721172, wins=1/10

Post-reweight mean component total error excess-over-oracle ranking:

- forest_share: median=-0.021948, worst=0.035493, wins=6/10
- qrf: median=-0.015925, worst=0.087544, wins=0/10
- support_gated_forest_share: median=-0.001431, worst=0.145843, wins=1/10
- qrf_support_masked_forest_share: median=0.018176, worst=0.136921, wins=2/10
- sparse_forest_share: median=0.023293, worst=0.092132, wins=0/10
- grouped_share: median=0.032646, worst=0.092823, wins=1/10

#### observed

Repeated triplets: 10 (split seeds: 42..51)

Pre-reweight mean component total relative error ranking:

- forest_share: median=0.082369, worst=0.239544, wins=4/10
- sparse_forest_share: median=0.124270, worst=0.202035, wins=2/10
- qrf: median=0.140044, worst=0.262091, wins=1/10
- support_gated_forest_share: median=0.146202, worst=0.192219, wins=2/10
- qrf_support_masked_forest_share: median=0.168853, worst=0.241949, wins=0/10
- grouped_share: median=0.196090, worst=0.380906, wins=1/10

Pre-target mean component total relative error ranking:

- forest_share: median=0.103355, worst=0.212037, wins=6/10
- qrf: median=0.117830, worst=0.267881, wins=0/10
- qrf_support_masked_forest_share: median=0.132836, worst=0.309888, wins=1/10
- grouped_share: median=0.134916, worst=0.332607, wins=1/10
- sparse_forest_share: median=0.149818, worst=0.239676, wins=1/10
- support_gated_forest_share: median=0.169200, worst=0.267123, wins=1/10

Post-reweight mean component total relative error ranking:

- forest_share: median=0.100938, worst=0.175081, wins=5/10
- qrf: median=0.121537, worst=0.262801, wins=3/10
- grouped_share: median=0.132705, worst=0.277603, wins=1/10
- qrf_support_masked_forest_share: median=0.143942, worst=0.305233, wins=0/10
- sparse_forest_share: median=0.144587, worst=0.234241, wins=1/10
- support_gated_forest_share: median=0.145985, worst=0.289620, wins=0/10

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

- qrf: median=-0.005534, worst=0.024365, wins=3/10
- forest_share: median=-0.003226, worst=0.020712, wins=0/10
- grouped_share: median=-0.002211, worst=0.055310, wins=4/10
- qrf_support_masked_forest_share: median=0.003060, worst=0.043331, wins=0/10
- sparse_forest_share: median=0.011420, worst=0.040142, wins=1/10
- support_gated_forest_share: median=0.012126, worst=0.042528, wins=2/10

Post-reweight mean component total error excess-over-oracle ranking:

- forest_share: median=-0.025813, worst=0.031012, wins=5/10
- grouped_share: median=0.017462, worst=0.100309, wins=1/10
- qrf: median=0.027801, worst=0.115307, wins=3/10
- qrf_support_masked_forest_share: median=0.033065, worst=0.157739, wins=0/10
- support_gated_forest_share: median=0.040744, worst=0.165185, wins=0/10
- sparse_forest_share: median=0.044704, worst=0.103170, wins=1/10
