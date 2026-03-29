# us-zi-head-benchmark-2026-03

Which zero-inflation head best models zero vs positive support for the widened US nonnegative target surface when QRF is held fixed as the positive-part reference?

## Heads

Default: prior_head, rf_head, logistic_head, gbdt_head

Optional: None

## Eligible tasks

### cps

- Predictors: age, is_male, state_fips
- Eligible targets: 3

- wage_income: eligible; train=40000, holdout=10000, train_pos=19374, holdout_pos=4748
- interest_income: eligible; train=40000, holdout=10000, train_pos=17970, holdout_pos=4453
- dividend_income: eligible; train=40000, holdout=10000, train_pos=4375, holdout_pos=1103

### sipp

- Predictors: age, is_male, race, hispanic, education, marital_status, wave, month, total_income_lag1, job1_income_lag1, job1_occ_lag1, job_gain, job_loss
- Eligible targets: 3

- job1_income: eligible; train=78732, holdout=19717, train_pos=72739, holdout_pos=18166
- job2_income: eligible; train=6688, holdout=1700, train_pos=5585, holdout_pos=1398
- job3_income: eligible; train=598, holdout=150, train_pos=453, holdout_pos=129

### psid

- Predictors: age, is_male, state_fips, marital_status, year, interview_number, food_stamps
- Eligible targets: 4

- wage_income: eligible; train=7366, holdout=1841, train_pos=5330, holdout_pos=1321
- interest_income: eligible; train=7366, holdout=1841, train_pos=2546, holdout_pos=664
- dividend_income: eligible; train=7366, holdout=1841, train_pos=843, holdout_pos=202
- social_security: eligible; train=7366, holdout=1841, train_pos=1497, holdout_pos=377

