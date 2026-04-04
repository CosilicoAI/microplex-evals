# us-family-benchmark-2026-04

Which family-imputation methods best preserve decomposable-family record realism and post-reweight aggregate fidelity on source-backed US holdouts?

Reweight starts: uniform, observed

## Family Results

### social_security

#### uniform

Pre-reweight mean component total relative error ranking:

- qrf: 0.023907
- forest_share: 0.083820
- grouped_share: 0.201143

Pre-target mean component total relative error ranking:

- grouped_share: 0.999509
- forest_share: 0.999541
- qrf: 0.999571

Post-reweight mean component total relative error ranking:

- forest_share: 0.078080
- qrf: 0.080958
- grouped_share: 0.098958

Oracle pre-target mean component total relative error:

- oracle: 0.999534

Oracle post-reweight mean component total relative error:

- oracle: 0.098696

Oracle post-reweight mean component total error lift:

- oracle: -0.900839

Weight-movement summary:

- mean abs relative weight change: 2332.477076
- share rows changed >1%: 1.000000

Post-reweight mean component total error lift ranking:

- forest_share: -0.921460
- qrf: -0.918614
- grouped_share: -0.900551

Post-reweight mean component total error excess-over-oracle ranking:

- forest_share: -0.020615
- qrf: -0.017738
- grouped_share: 0.000262

#### observed

Pre-reweight mean component total relative error ranking:

- qrf: 0.023907
- forest_share: 0.083820
- grouped_share: 0.201143

Pre-target mean component total relative error ranking:

- qrf: 0.055194
- forest_share: 0.102616
- grouped_share: 0.186489

Post-reweight mean component total relative error ranking:

- qrf: 0.070139
- forest_share: 0.090781
- grouped_share: 0.121649

Oracle pre-target mean component total relative error:

- oracle: 0.034285

Oracle post-reweight mean component total relative error:

- oracle: 0.059768

Oracle post-reweight mean component total error lift:

- oracle: 0.025483

Weight-movement summary:

- mean abs relative weight change: 0.065243
- share rows changed >1%: 1.000000

Post-reweight mean component total error lift ranking:

- grouped_share: -0.064840
- forest_share: -0.011835
- qrf: 0.014944

Post-reweight mean component total error excess-over-oracle ranking:

- qrf: 0.010371
- forest_share: 0.031012
- grouped_share: 0.061881
