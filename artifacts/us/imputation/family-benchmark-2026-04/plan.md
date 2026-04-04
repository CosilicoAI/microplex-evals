# us-family-benchmark-2026-04

Which family-imputation methods best preserve decomposable-family record realism and post-reweight aggregate fidelity on source-backed US holdouts?

## Source

- Source: cps_asec
- Year: 2023
- Train fraction: 0.8
- Target fraction: 0.1
- Repeat count: 10
- Repeat seed step: 1
- Seed: 42
- Reweight starts: uniform, observed

## Families

### social_security

Source-backed four-way Social Security split using CPS reason-code labels.

- Positive rows: 24238
- Total column: social_security
- Components: social_security_retirement, social_security_disability, social_security_survivors, social_security_dependents
- QRF conditions: age, sex, social_security
