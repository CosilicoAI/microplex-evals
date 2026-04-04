# us-family-benchmark-puf-interest-2026-04

Which decomposable-family imputers best preserve record realism and post-reweight aggregate fidelity on the PUF-backed taxable-vs-tax-exempt interest split?

Reweight starts: uniform, observed

## Family Results

### interest

#### uniform

Repeated triplets: 10 (split seeds: 42..51)

Pre-reweight mean component total relative error ranking:

- forest_share: median=0.010218, worst=0.055355, wins=10/10
- qrf: median=0.071192, worst=0.132569, wins=0/10
- grouped_share: median=0.541087, worst=0.564302, wins=0/10

Pre-target mean component total relative error ranking:

- forest_share: median=0.896358, worst=0.903448, wins=10/10
- qrf: median=0.897948, worst=0.905805, wins=0/10
- grouped_share: median=0.909668, worst=0.918950, wins=0/10

Post-reweight mean component total relative error ranking:

- grouped_share: median=9.885288, worst=10.360376, wins=10/10
- qrf: median=11.558708, worst=12.159747, wins=0/10
- forest_share: median=11.792427, worst=12.426691, wins=0/10

Oracle pre-target mean component total relative error:

- oracle: 0.897554

Oracle post-reweight mean component total relative error:

- oracle: 11.630133

Oracle post-reweight mean component total error lift:

- oracle: 10.734840

Weight-movement summary:

- mean abs relative weight change: 320.235791
- share rows changed >1%: 1.000000

Post-reweight mean component total error lift ranking:

- grouped_share: median=8.973035, worst=9.452306, wins=10/10
- qrf: median=10.660779, worst=11.268615, wins=0/10
- forest_share: median=10.898642, worst=11.537749, wins=0/10

Post-reweight mean component total error excess-over-oracle ranking:

- grouped_share: median=-1.570215, worst=-1.426316, wins=10/10
- qrf: median=-0.076057, worst=-0.022839, wins=0/10
- forest_share: median=0.176909, worst=0.326412, wins=0/10

#### observed

Repeated triplets: 10 (split seeds: 42..51)

Pre-reweight mean component total relative error ranking:

- forest_share: median=0.010218, worst=0.055355, wins=10/10
- qrf: median=0.071192, worst=0.132569, wins=0/10
- grouped_share: median=0.541087, worst=0.564302, wins=0/10

Pre-target mean component total relative error ranking:

- forest_share: median=0.049591, worst=0.071888, wins=6/10
- qrf: median=0.078910, worst=0.149240, wins=4/10
- grouped_share: median=0.542307, worst=0.571469, wins=0/10

Post-reweight mean component total relative error ranking:

- forest_share: median=0.047144, worst=0.081113, wins=6/10
- qrf: median=0.076935, worst=0.149436, wins=4/10
- grouped_share: median=0.536303, worst=0.569738, wins=0/10

Oracle pre-target mean component total relative error:

- oracle: 0.045895

Oracle post-reweight mean component total relative error:

- oracle: 0.048151

Oracle post-reweight mean component total error lift:

- oracle: -0.000434

Weight-movement summary:

- mean abs relative weight change: 0.023724
- share rows changed >1%: 0.675092

Post-reweight mean component total error lift ranking:

- grouped_share: median=-0.002229, worst=0.020535, wins=5/10
- qrf: median=-0.000642, worst=0.000765, wins=3/10
- forest_share: median=0.000145, worst=0.012584, wins=2/10

Post-reweight mean component total error excess-over-oracle ranking:

- forest_share: median=0.000603, worst=0.038123, wins=6/10
- qrf: median=0.023020, worst=0.127680, wins=4/10
- grouped_share: median=0.485511, worst=0.547103, wins=0/10
