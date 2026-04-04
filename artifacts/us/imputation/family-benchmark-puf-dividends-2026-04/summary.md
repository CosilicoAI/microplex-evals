# us-family-benchmark-puf-dividends-2026-04

Which decomposable-family imputers best preserve record realism and post-reweight aggregate fidelity on the PUF-backed qualified-vs-non-qualified dividend split?

Reweight starts: uniform, observed

## Family Results

### dividends

#### uniform

Repeated triplets: 10 (split seeds: 42..51)

Pre-reweight mean component total relative error ranking:

- forest_share: median=0.031551, worst=0.054842, wins=7/10
- qrf: median=0.039178, worst=0.077510, wins=3/10
- grouped_share: median=0.064295, worst=0.098595, wins=0/10

Pre-target mean component total relative error ranking:

- grouped_share: median=0.882120, worst=0.895315, wins=10/10
- qrf: median=0.889406, worst=0.900711, wins=0/10
- forest_share: median=0.890439, worst=0.901495, wins=0/10

Post-reweight mean component total relative error ranking:

- qrf: median=9.942398, worst=10.406335, wins=5/10
- forest_share: median=10.009181, worst=10.618989, wins=5/10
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

- qrf: median=9.052993, worst=9.519978, wins=5/10
- forest_share: median=9.122581, worst=9.735189, wins=5/10
- grouped_share: median=10.081106, worst=10.541100, wins=0/10

Post-reweight mean component total error excess-over-oracle ranking:

- qrf: median=0.067925, worst=0.352933, wins=5/10
- forest_share: median=0.090580, worst=0.415641, wins=5/10
- grouped_share: median=1.021519, worst=1.191543, wins=0/10

#### observed

Repeated triplets: 10 (split seeds: 42..51)

Pre-reweight mean component total relative error ranking:

- forest_share: median=0.031551, worst=0.054842, wins=7/10
- qrf: median=0.039178, worst=0.077510, wins=3/10
- grouped_share: median=0.064295, worst=0.098595, wins=0/10

Pre-target mean component total relative error ranking:

- forest_share: median=0.027343, worst=0.060243, wins=7/10
- qrf: median=0.038214, worst=0.064729, wins=3/10
- grouped_share: median=0.062790, worst=0.084656, wins=0/10

Post-reweight mean component total relative error ranking:

- forest_share: median=0.035422, worst=0.062240, wins=7/10
- qrf: median=0.039358, worst=0.075727, wins=3/10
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

- grouped_share: median=-0.000435, worst=0.014933, wins=5/10
- forest_share: median=0.001853, worst=0.031966, wins=4/10
- qrf: median=0.002394, worst=0.014888, wins=1/10

Post-reweight mean component total error excess-over-oracle ranking:

- qrf: median=0.005937, worst=0.048375, wins=3/10
- forest_share: median=0.012824, worst=0.038549, wins=7/10
- grouped_share: median=0.035352, worst=0.064101, wins=0/10
