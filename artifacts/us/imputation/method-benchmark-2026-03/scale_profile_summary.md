# us-method-benchmark-2026-03 scale profile summary

Which cleanly reimplemented conditional synthesis methods best preserve holdout coverage and support across a wider, more production-like US microdata surface on the stacked CPS/SIPP/PSID benchmark?

## compact

Faster development pass with narrower width and lower row caps.

- Train rows total: 55366
- Holdout rows total: 13841
- Generated rows per method: 41523
- Unique predictor columns: 10
- Unique target columns: 9

- QRF: mean coverage=0.579, mean support recall=1.000, wall clock=4.21s
- ZI-QRF: mean coverage=0.578, mean support recall=1.000, wall clock=3.93s
- ZI-QDNN: mean coverage=0.188, mean support recall=0.989, wall clock=6.03s
- MAF: mean coverage=0.086, mean support recall=0.642, wall clock=14.81s

## wide

Current widened medium-scale run with the full configured width.

- Train rows total: 127366
- Holdout rows total: 31841
- Generated rows per method: 95523
- Unique predictor columns: 17
- Unique target columns: 14

- ZI-QRF: mean coverage=0.663, mean support recall=1.000, wall clock=14.54s
- QRF: mean coverage=0.656, mean support recall=1.000, wall clock=15.87s
- MAF: mean coverage=0.086, mean support recall=0.755, wall clock=45.18s
- ZI-QDNN: mean coverage=0.079, mean support recall=0.997, wall clock=21.50s

## maxrows

Full available survey rows on the same wide surface with a heavier generation load.

- Train rows total: 274579
- Holdout rows total: 68644
- Generated rows per method: 343220
- Unique predictor columns: 17
- Unique target columns: 14

- ZI-QRF: mean coverage=0.659, mean support recall=1.000, wall clock=32.08s
- QRF: mean coverage=0.654, mean support recall=1.000, wall clock=35.22s
- ZI-QDNN: mean coverage=0.100, mean support recall=0.996, wall clock=47.91s
- MAF: mean coverage=0.079, mean support recall=0.760, wall clock=60.43s

