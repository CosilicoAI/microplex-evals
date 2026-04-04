# us-family-benchmark-puf-dividends-2026-04

Which decomposable-family imputers best preserve record realism and post-reweight aggregate fidelity on the PUF-backed qualified-vs-non-qualified dividend split?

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

### dividends

PUF-backed two-way dividend split using qualified and non-qualified components.

- Positive rows: 171572
- Total column: dividend_income
- Components: qualified_dividend_income, non_qualified_dividend_income
- QRF conditions: age, is_male, dividend_income
