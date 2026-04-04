# us-method-benchmark-2026-03-wide summary

Which cleanly reimplemented conditional synthesis methods best preserve holdout coverage and support across a wider, more production-like US microdata surface on the stacked CPS/SIPP/PSID benchmark?

## Scale Profile

- Name: wide
- Description: Current widened medium-scale run with the full configured width.

## Scale

- Unique predictor columns: 17
- Unique target columns: 14
- Train rows total: 127366
- Holdout rows total: 31841
- Generated rows per method: 95523

## Survey surfaces

- cps: 3 predictors, 6 targets, 6 PRDC columns
- sipp: 13 predictors, 5 targets, 3 PRDC columns
- psid: 7 predictors, 7 targets, 7 PRDC columns

## Ranking

- ZI-QRF: mean coverage=0.663, mean support recall=1.000, wall clock=14.54s
- QRF: mean coverage=0.656, mean support recall=1.000, wall clock=15.87s
- MAF: mean coverage=0.086, mean support recall=0.755, wall clock=45.18s
- ZI-QDNN: mean coverage=0.079, mean support recall=0.997, wall clock=21.50s
