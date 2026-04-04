# us-method-benchmark-2026-03-compact summary

Which cleanly reimplemented conditional synthesis methods best preserve holdout coverage and support across a wider, more production-like US microdata surface on the stacked CPS/SIPP/PSID benchmark?

## Scale Profile

- Name: compact
- Description: Faster development pass with narrower width and lower row caps.

## Scale

- Unique predictor columns: 10
- Unique target columns: 9
- Train rows total: 55366
- Holdout rows total: 13841
- Generated rows per method: 41523

## Survey surfaces

- cps: 3 predictors, 4 targets, 4 PRDC columns
- sipp: 8 predictors, 3 targets, 2 PRDC columns
- psid: 5 predictors, 4 targets, 4 PRDC columns

## Ranking

- QRF: mean coverage=0.579, mean support recall=1.000, wall clock=4.21s
- ZI-QRF: mean coverage=0.578, mean support recall=1.000, wall clock=3.93s
- ZI-QDNN: mean coverage=0.188, mean support recall=0.989, wall clock=6.03s
- MAF: mean coverage=0.086, mean support recall=0.642, wall clock=14.81s
