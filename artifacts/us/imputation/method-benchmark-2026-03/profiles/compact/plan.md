# us-method-benchmark-2026-03-compact

Which cleanly reimplemented conditional synthesis methods best preserve holdout coverage and support across a wider, more production-like US microdata surface on the stacked CPS/SIPP/PSID benchmark?

## Scale Profile

- Name: compact
- Description: Faster development pass with narrower width and lower row caps.

## Core predictors

age, is_male

## Survey-specific predictors

- cps: state_fips
- sipp: race, hispanic, education, marital_status, wave, month
- psid: state_fips, marital_status, year

## Methods

Default: bootstrap_independent, qrf, zi_qrf, zi_qdnn

Optional: qdnn, gbdt, zi_gbdt, zi_qrf_gbdt_head, maf, zi_maf

Planned clean reimplementations: zi_catboost, zi_lightgbm, target-coupled zi_qrf, signed-support flow baseline, PE-native proxy bridge

## Survey inventory

### cps

- Rows: 20000
- Predictors: age, is_male, state_fips
- Target columns: dividend_income, interest_income, self_employment_income, wage_income
- PRDC columns: wage_income, self_employment_income, interest_income, dividend_income
- Complete PRDC rows: 20000

### sipp

- Rows: 40000
- Predictors: age, is_male, race, hispanic, education, marital_status, wave, month
- Target columns: job1_income, job1_income_change, total_income
- PRDC columns: total_income, job1_income
- Complete PRDC rows: 20523

### psid

- Rows: 9207
- Predictors: age, is_male, state_fips, marital_status, year
- Target columns: interest_income, taxable_income, total_family_income, wage_income
- PRDC columns: wage_income, total_family_income, taxable_income, interest_income
- Complete PRDC rows: 9207

