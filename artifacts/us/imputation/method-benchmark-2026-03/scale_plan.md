# us-method-benchmark-2026-03 scale plan

Which cleanly reimplemented conditional synthesis methods best preserve holdout coverage and support across a wider, more production-like US microdata surface on the stacked CPS/SIPP/PSID benchmark?

## compact

Faster development pass with narrower width and lower row caps.

- cps: 20000 rows, 3 predictors, 4 targets, 4 PRDC columns
- sipp: 40000 rows, 8 predictors, 3 targets, 2 PRDC columns
- psid: 9207 rows, 5 predictors, 4 targets, 4 PRDC columns

## wide

Current widened medium-scale run with the full configured width.

- cps: 50000 rows, 3 predictors, 6 targets, 6 PRDC columns
- sipp: 100000 rows, 13 predictors, 5 targets, 3 PRDC columns
- psid: 9207 rows, 7 predictors, 7 targets, 7 PRDC columns

## maxrows

Full available survey rows on the same wide surface with a heavier generation load.

- cps: 144265 rows, 3 predictors, 6 targets, 6 PRDC columns
- sipp: 189751 rows, 13 predictors, 5 targets, 3 PRDC columns
- psid: 9207 rows, 7 predictors, 7 targets, 7 PRDC columns

