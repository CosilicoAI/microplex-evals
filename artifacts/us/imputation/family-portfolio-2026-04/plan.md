# us-family-portfolio-2026-04

Which family-imputation methods are strong enough across families to shortlist for runtime under the benchmark-v2.1 contract?

## Decision Rule

- Incumbent method: qrf
- Min family wins: 2
- Min admissible families: 2
- Max oracle post error for admissibility: 1.0
- Min mean abs relative weight change for admissibility: 0.01

## Source Benchmarks

### social_security

- Source benchmark: us-family-benchmark-2026-04
- Results path: artifacts/us/imputation/family-benchmark-2026-04/results.json
- Reweight starts: uniform, observed

### dividends

- Source benchmark: us-family-benchmark-puf-dividends-2026-04
- Results path: artifacts/us/imputation/family-benchmark-puf-dividends-2026-04/results.json
- Reweight starts: uniform, observed

### interest

- Source benchmark: us-family-benchmark-puf-interest-2026-04
- Results path: artifacts/us/imputation/family-benchmark-puf-interest-2026-04/results.json
- Reweight starts: uniform, observed
