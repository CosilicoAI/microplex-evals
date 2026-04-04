# us-method-benchmark-2026-03-maxrows summary

Which cleanly reimplemented conditional synthesis methods best preserve holdout coverage and support across a wider, more production-like US microdata surface on the stacked CPS/SIPP/PSID benchmark?

## Scale Profile

- Name: maxrows
- Description: Full available survey rows on the same wide surface with a heavier generation load.

## Scale

- Unique predictor columns: 17
- Unique target columns: 14
- Train rows total: 274579
- Holdout rows total: 68644
- Generated rows per method: 343220

## Survey surfaces

- cps: 3 predictors, 6 targets, 6 PRDC columns
- sipp: 13 predictors, 5 targets, 3 PRDC columns
- psid: 7 predictors, 7 targets, 7 PRDC columns

## Ranking

- ZI-QRF: mean coverage=0.659, mean support recall=1.000, wall clock=32.08s
- QRF: mean coverage=0.654, mean support recall=1.000, wall clock=35.22s
- ZI-QDNN: mean coverage=0.100, mean support recall=0.996, wall clock=47.91s
- MAF: mean coverage=0.079, mean support recall=0.760, wall clock=60.43s
