# MAF vs ZI-QRF Switch Note

This note captures the current evidence relevant to whether Microplex should
keep using MAF or switch to ZI-QRF on the widened US method benchmark.

## Benchmark basis

- Contract:
  - `benchmarks/us/imputation/method-benchmark-2026-03.toml`
- Runner:
  - `src/microplex_evals/us_method_benchmark.py`
- Artifacts:
  - `artifacts/us/imputation/method-benchmark-2026-03/results.json`
  - `artifacts/us/imputation/method-benchmark-2026-03/survey_results.csv`
  - `artifacts/us/imputation/method-benchmark-2026-03/method_runtime.csv`

This is the widened survey-specific benchmark contract, not the earlier tiny
shared-condition rewrite:

- `17` unique predictor columns overall
- `14` unique target columns overall
- `127,366` pooled train rows
- `31,841` holdout rows
- `95,523` generated rows per method

## Focused comparison result

Methods run on the same widened contract:

- `bootstrap_independent`
- `maf`
- `zi_maf`
- `qrf`
- `zi_qrf`

Headline outcome:

- `zi_qrf`: mean coverage `0.663`, mean support recall `1.000`, wall clock `14.46s`
- `qrf`: mean coverage `0.656`, mean support recall `1.000`, wall clock `15.88s`
- `bootstrap_independent`: mean coverage `0.411`, mean support recall `1.000`, wall clock `3.21s`
- `maf`: mean coverage `0.112`, mean support recall `0.754`, wall clock `53.69s`
- `zi_maf`: mean coverage `0.071`, mean support recall `0.930`, wall clock `49.13s`

## Per-survey evidence

- CPS:
  - `zi_qrf`: coverage `0.450`
  - `maf`: coverage `0.307`
  - `zi_maf`: coverage `0.208`
- SIPP:
  - `zi_qrf`: coverage `0.865`
  - `maf`: coverage `0.000`
  - `zi_maf`: coverage `0.004`
- PSID:
  - `zi_qrf`: coverage `0.674`
  - `maf`: coverage `0.029`
  - `zi_maf`: coverage `0.001`

The SIPP and PSID slices are decisive. Under the widened contract, the MAF
family is not merely a bit worse than ZI-QRF; it is failing to preserve the
target-surface geometry well enough to remain competitive.

## Runtime evidence

- `zi_qrf` is about `3.7x` faster than `maf` on wall clock (`14.46s` vs `53.69s`)
- `zi_qrf` is about `3.4x` faster than `zi_maf` on wall clock (`14.46s` vs `49.13s`)
- The runtime gap is mostly fit time, not generation or scoring

So the current widened benchmark does not show a quality-versus-speed tradeoff
favoring MAF. It shows ZI-QRF as both materially better and materially faster.

## Recommendation

If the decision is whether the current Microplex MAF default still has support
from the widened evaluation evidence, the answer is no.

The current evidence supports switching the benchmark-facing default from MAF to
ZI-QRF, with `qrf` as a close simpler fallback. On this benchmark, ZI-QRF is:

- much higher coverage
- much stronger on the hard SIPP slice
- much stronger on PSID
- materially faster than the MAF family

## Caveat

This is still benchmark evidence, not the final PE-native production decision
metric. A final production switch should still be checked against downstream
mission metrics once the PE-native benchmark is frozen. But if another agent is
asking whether the current widened eval evidence favors MAF, it does not.
