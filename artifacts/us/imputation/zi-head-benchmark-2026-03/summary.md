# us-zi-head-benchmark-2026-03 summary

Which zero-inflation head best models zero vs positive support for the widened US nonnegative target surface when QRF is held fixed as the positive-part reference?

## Ranking

- GBDT Head: mean log loss=0.3229, mean Brier=0.1024, mean ECE=0.0247, zero-rate abs error=0.0064, wall clock=40.88s
- RF Head: mean log loss=0.3384, mean Brier=0.1057, mean ECE=0.0468, zero-rate abs error=0.0104, wall clock=2.27s
- MLP Head: mean log loss=0.3693, mean Brier=0.1183, mean ECE=0.0214, zero-rate abs error=0.0147, wall clock=28.09s
- Logistic Head: mean log loss=0.4195, mean Brier=0.1358, mean ECE=0.0543, zero-rate abs error=0.0142, wall clock=0.13s
- Prior-Rate Head: mean log loss=0.5010, mean Brier=0.1638, mean ECE=0.0160, zero-rate abs error=0.0160, wall clock=0.05s
