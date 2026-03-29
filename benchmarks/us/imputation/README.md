# US imputation benchmarks

This directory holds durable benchmark definitions for US imputation evaluation work.

Current benchmark:

- `imputation-benchmark-2026-03.toml`
- `method-benchmark-2026-03.toml`

That config defines:

- the benchmark question
- headline and diagnostic evaluation surfaces
- synced source artifacts
- experiment-matrix axes
- mission priorities and open questions that the paper should preserve

The config is intentionally small. It is a benchmark contract, not a workflow engine.

The method benchmark is the clean rewrite of the older QRF / ZI-QDNN / MAF
comparison experiment. The copied legacy implementation was intentionally
deleted from this repo, and the rewrite scores each survey on synthetic draws
conditioned on that survey's own holdout shared variables.
