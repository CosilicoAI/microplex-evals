# us-family-benchmark-puf-interest-2026-04

Which decomposable-family imputers best preserve record realism and post-reweight aggregate fidelity on the PUF-backed taxable-vs-tax-exempt interest split?

Reweight starts: uniform, observed

## Family Results

### interest

#### uniform

Repeated triplets: 10 (split seeds: 42..51)

Pre-reweight mean component total relative error ranking:

- sparse_forest_share: median=0.008926, worst=0.057114, wins=1/10
- support_gated_forest_share: median=0.009957, worst=0.062218, wins=4/10
- forest_share: median=0.010218, worst=0.055355, wins=5/10
- qrf: median=0.071192, worst=0.132569, wins=0/10
- qrf_support_masked_forest_share: median=0.166874, worst=0.203884, wins=0/10
- grouped_share: median=0.541087, worst=0.564302, wins=0/10

Pre-target mean component total relative error ranking:

- forest_share: median=0.896358, worst=0.903448, wins=10/10
- support_gated_forest_share: median=0.896380, worst=0.903463, wins=0/10
- sparse_forest_share: median=0.896533, worst=0.903643, wins=0/10
- qrf: median=0.897948, worst=0.905805, wins=0/10
- qrf_support_masked_forest_share: median=0.898824, worst=0.905844, wins=0/10
- grouped_share: median=0.909668, worst=0.918950, wins=0/10

Post-reweight mean component total relative error ranking:

- grouped_share: median=9.885288, worst=10.360376, wins=10/10
- qrf_support_masked_forest_share: median=11.453654, worst=12.048063, wins=0/10
- qrf: median=11.558708, worst=12.159747, wins=0/10
- sparse_forest_share: median=11.761857, worst=12.379907, wins=0/10
- support_gated_forest_share: median=11.788240, worst=12.422600, wins=0/10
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
- qrf_support_masked_forest_share: median=10.557294, worst=11.156238, wins=0/10
- qrf: median=10.660779, worst=11.268615, wins=0/10
- sparse_forest_share: median=10.867792, worst=11.490525, wins=0/10
- support_gated_forest_share: median=10.894430, worst=11.533635, wins=0/10
- forest_share: median=10.898642, worst=11.537749, wins=0/10

Post-reweight mean component total error excess-over-oracle ranking:

- grouped_share: median=-1.570215, worst=-1.426316, wins=10/10
- qrf_support_masked_forest_share: median=-0.181081, worst=-0.014122, wins=0/10
- qrf: median=-0.076057, worst=-0.022839, wins=0/10
- sparse_forest_share: median=0.152829, worst=0.303938, wins=0/10
- support_gated_forest_share: median=0.173766, worst=0.323507, wins=0/10
- forest_share: median=0.176909, worst=0.326412, wins=0/10

#### observed

Repeated triplets: 10 (split seeds: 42..51)

Pre-reweight mean component total relative error ranking:

- sparse_forest_share: median=0.008926, worst=0.057114, wins=1/10
- support_gated_forest_share: median=0.009957, worst=0.062218, wins=4/10
- forest_share: median=0.010218, worst=0.055355, wins=5/10
- qrf: median=0.071192, worst=0.132569, wins=0/10
- qrf_support_masked_forest_share: median=0.166874, worst=0.203884, wins=0/10
- grouped_share: median=0.541087, worst=0.564302, wins=0/10

Pre-target mean component total relative error ranking:

- sparse_forest_share: median=0.048758, worst=0.070200, wins=0/10
- support_gated_forest_share: median=0.049140, worst=0.075049, wins=0/10
- forest_share: median=0.049591, worst=0.071888, wins=6/10
- qrf: median=0.078910, worst=0.149240, wins=4/10
- qrf_support_masked_forest_share: median=0.173246, worst=0.218369, wins=0/10
- grouped_share: median=0.542307, worst=0.571469, wins=0/10

Post-reweight mean component total relative error ranking:

- forest_share: median=0.047144, worst=0.081113, wins=6/10
- sparse_forest_share: median=0.048432, worst=0.081613, wins=0/10
- support_gated_forest_share: median=0.050238, worst=0.083076, wins=0/10
- qrf: median=0.076935, worst=0.149436, wins=4/10
- qrf_support_masked_forest_share: median=0.170866, worst=0.219559, wins=0/10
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

- grouped_share: median=-0.002229, worst=0.020535, wins=4/10
- qrf_support_masked_forest_share: median=-0.001624, worst=0.004057, wins=1/10
- qrf: median=-0.000642, worst=0.000765, wins=3/10
- forest_share: median=0.000145, worst=0.012584, wins=1/10
- sparse_forest_share: median=0.000150, worst=0.011413, wins=1/10
- support_gated_forest_share: median=0.000152, worst=0.008027, wins=0/10

Post-reweight mean component total error excess-over-oracle ranking:

- forest_share: median=0.000603, worst=0.038123, wins=6/10
- sparse_forest_share: median=0.000987, worst=0.040590, wins=0/10
- support_gated_forest_share: median=0.001234, worst=0.044323, wins=0/10
- qrf: median=0.023020, worst=0.127680, wins=4/10
- qrf_support_masked_forest_share: median=0.116951, worst=0.197804, wins=0/10
- grouped_share: median=0.485511, worst=0.547103, wins=0/10
