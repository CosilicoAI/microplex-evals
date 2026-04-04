# us-method-benchmark-2026-03-wide

Which cleanly reimplemented conditional synthesis methods best preserve holdout coverage and support across a wider, more production-like US microdata surface on the stacked CPS/SIPP/PSID benchmark?

## Scale Profile

- Name: wide
- Description: Current widened medium-scale run with the full configured width.

## Core predictors

age, is_male

## Survey-specific predictors

- cps: state_fips
- sipp: race, hispanic, education, marital_status, wave, month, total_income_lag1, job1_income_lag1, job1_occ_lag1, job_gain, job_loss
- psid: state_fips, marital_status, year, interview_number, food_stamps

## Methods

Default: bootstrap_independent, qrf, zi_qrf, zi_qdnn

Optional: qdnn, gbdt, zi_gbdt, zi_qrf_gbdt_head, maf, zi_maf

Planned clean reimplementations: zi_catboost, zi_lightgbm, target-coupled zi_qrf, signed-support flow baseline, PE-native proxy bridge

## Survey inventory

### cps

- Rows: 50000
- Predictors: age, is_male, state_fips
- Target columns: dividend_income, farm_income, interest_income, rental_income, self_employment_income, wage_income
- PRDC columns: wage_income, self_employment_income, interest_income, dividend_income, rental_income, farm_income
- Complete PRDC rows: 50000

### sipp

- Rows: 100000
- Predictors: age, is_male, race, hispanic, education, marital_status, wave, month, total_income_lag1, job1_income_lag1, job1_occ_lag1, job_gain, job_loss
- Target columns: job1_income, job1_income_change, job2_income, job3_income, total_income
- PRDC columns: total_income, job1_income, job1_income_change
- Complete PRDC rows: 98449

### psid

- Rows: 9207
- Predictors: age, is_male, state_fips, marital_status, year, interview_number, food_stamps
- Target columns: dividend_income, interest_income, rental_income, social_security, taxable_income, total_family_income, wage_income
- PRDC columns: wage_income, total_family_income, taxable_income, interest_income, dividend_income, rental_income, social_security
- Complete PRDC rows: 9207

