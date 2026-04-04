# us-family-benchmark-puf-interest-2026-04

Which decomposable-family imputers best preserve record realism and post-reweight aggregate fidelity on the PUF-backed taxable-vs-tax-exempt interest split?

## Source

- Source: puf
- Year: 2024
- Train fraction: 0.8
- Target fraction: 0.1
- Repeat count: 10
- Repeat seed step: 1
- Seed: 42
- Reweight starts: uniform, observed

## Families

### interest

PUF-backed two-way interest split using taxable and tax-exempt components.

- Positive rows: 212848
- Total column: interest_family_income
- Components: taxable_interest_income, tax_exempt_interest_income
- QRF conditions: age, is_male, interest_family_income
