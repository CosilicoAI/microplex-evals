# us-family-benchmark-puf-dividends-2026-04

Which decomposable-family imputers best preserve record realism and post-reweight aggregate fidelity on the PUF-backed qualified-vs-non-qualified dividend split?

Reweight starts: uniform, observed

## Family Results

### dividends

#### uniform

Repeated triplets: 10 (split seeds: 42..51)

Pre-reweight mean component total relative error ranking:

- qrf_support_masked_forest_share: median=0.014859, worst=0.037637, wins=7/10
- sparse_forest_share: median=0.029113, worst=0.053011, wins=1/10
- support_gated_forest_share: median=0.030326, worst=0.053169, wins=0/10
- forest_share: median=0.031551, worst=0.054842, wins=0/10
- qrf: median=0.039178, worst=0.077510, wins=2/10
- grouped_share: median=0.064295, worst=0.098595, wins=0/10

Pre-target mean component total relative error ranking:

- grouped_share: median=0.882120, worst=0.895315, wins=10/10
- qrf: median=0.889406, worst=0.900711, wins=0/10
- forest_share: median=0.890439, worst=0.901495, wins=0/10
- support_gated_forest_share: median=0.890459, worst=0.901497, wins=0/10
- sparse_forest_share: median=0.891007, worst=0.901850, wins=0/10
- qrf_support_masked_forest_share: median=0.891051, worst=0.903255, wins=0/10

Post-reweight mean component total relative error ranking:

- qrf_support_masked_forest_share: median=9.841915, worst=10.440759, wins=6/10
- qrf: median=9.942398, worst=10.406335, wins=3/10
- sparse_forest_share: median=9.944187, worst=10.596780, wins=1/10
- support_gated_forest_share: median=10.007107, worst=10.616114, wins=0/10
- forest_share: median=10.009181, worst=10.618989, wins=0/10
- grouped_share: median=10.958901, worst=11.414937, wins=0/10

Oracle pre-target mean component total relative error:

- oracle: 0.890531

Oracle post-reweight mean component total relative error:

- oracle: 9.803153

Oracle post-reweight mean component total error lift:

- oracle: 8.914962

Weight-movement summary:

- mean abs relative weight change: 254.893511
- share rows changed >1%: 1.000000

Post-reweight mean component total error lift ranking:

- qrf_support_masked_forest_share: median=8.953641, worst=9.555177, wins=6/10
- qrf: median=9.052993, worst=9.519978, wins=3/10
- sparse_forest_share: median=9.055345, worst=9.712760, wins=1/10
- support_gated_forest_share: median=9.120486, worst=9.732288, wins=0/10
- forest_share: median=9.122581, worst=9.735189, wins=0/10
- grouped_share: median=10.081106, worst=10.541100, wins=0/10

Post-reweight mean component total error excess-over-oracle ranking:

- qrf_support_masked_forest_share: median=-0.095912, worst=0.237412, wins=6/10
- sparse_forest_share: median=0.036250, worst=0.393432, wins=1/10
- qrf: median=0.067925, worst=0.352933, wins=3/10
- support_gated_forest_share: median=0.089778, worst=0.412767, wins=0/10
- forest_share: median=0.090580, worst=0.415641, wins=0/10
- grouped_share: median=1.021519, worst=1.191543, wins=0/10

#### observed

Repeated triplets: 10 (split seeds: 42..51)

Pre-reweight mean component total relative error ranking:

- qrf_support_masked_forest_share: median=0.014859, worst=0.037637, wins=7/10
- sparse_forest_share: median=0.029113, worst=0.053011, wins=1/10
- support_gated_forest_share: median=0.030326, worst=0.053169, wins=0/10
- forest_share: median=0.031551, worst=0.054842, wins=0/10
- qrf: median=0.039178, worst=0.077510, wins=2/10
- grouped_share: median=0.064295, worst=0.098595, wins=0/10

Pre-target mean component total relative error ranking:

- sparse_forest_share: median=0.025760, worst=0.057841, wins=2/10
- support_gated_forest_share: median=0.026536, worst=0.059457, wins=0/10
- forest_share: median=0.027343, worst=0.060243, wins=1/10
- qrf_support_masked_forest_share: median=0.027408, worst=0.059601, wins=5/10
- qrf: median=0.038214, worst=0.064729, wins=2/10
- grouped_share: median=0.062790, worst=0.084656, wins=0/10

Post-reweight mean component total relative error ranking:

- qrf_support_masked_forest_share: median=0.032133, worst=0.044432, wins=6/10
- sparse_forest_share: median=0.033741, worst=0.059811, wins=3/10
- support_gated_forest_share: median=0.034437, worst=0.061465, wins=0/10
- forest_share: median=0.035422, worst=0.062240, wins=1/10
- qrf: median=0.039358, worst=0.075727, wins=0/10
- grouped_share: median=0.064061, worst=0.089948, wins=0/10

Oracle pre-target mean component total relative error:

- oracle: 0.022885

Oracle post-reweight mean component total relative error:

- oracle: 0.029298

Oracle post-reweight mean component total error lift:

- oracle: 0.002008

Weight-movement summary:

- mean abs relative weight change: 0.032795
- share rows changed >1%: 0.794352

Post-reweight mean component total error lift ranking:

- grouped_share: median=-0.000435, worst=0.014933, wins=3/10
- qrf_support_masked_forest_share: median=-0.000365, worst=0.023760, wins=5/10
- sparse_forest_share: median=0.001825, worst=0.031927, wins=0/10
- support_gated_forest_share: median=0.001841, worst=0.031955, wins=0/10
- forest_share: median=0.001853, worst=0.031966, wins=2/10
- qrf: median=0.002394, worst=0.014888, wins=0/10

Post-reweight mean component total error excess-over-oracle ranking:

- qrf_support_masked_forest_share: median=-0.003380, worst=0.019590, wins=6/10
- qrf: median=0.005937, worst=0.048375, wins=0/10
- sparse_forest_share: median=0.011190, worst=0.036740, wins=3/10
- support_gated_forest_share: median=0.011472, worst=0.037112, wins=0/10
- forest_share: median=0.012824, worst=0.038549, wins=1/10
- grouped_share: median=0.035352, worst=0.064101, wins=0/10
