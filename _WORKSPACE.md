# _WORKSPACE.md

This file is the durable local context for `microplex-evals`.

## Repo role

`microplex-evals` is the separate workspace for Microplex evaluation, benchmark curation, artifact analysis, and papers.

Sibling repos:

- [`/Users/maxghenis/CosilicoAI/microplex`](/Users/maxghenis/CosilicoAI/microplex)
- [`/Users/maxghenis/CosilicoAI/microplex-us`](/Users/maxghenis/CosilicoAI/microplex-us)
- [`/Users/maxghenis/CosilicoAI/microplex-uk`](/Users/maxghenis/CosilicoAI/microplex-uk)

## Current architectural boundary

This repo should own:

- benchmark orchestration and experiment matrices
- evaluation-only scripts
- Quarto papers and generated review-facing tables
- repo-local copies of machine-readable evidence used by those papers
- review handoff docs for evaluation work

This repo should not own yet:

- core runtime synthesis or calibration code used by production paths
- country adapter runtime code
- speculative package splitting for generic imputation libraries
- shared benchmark semantics that should live in `microplex`

## Current first paper scope

- Paper: refreshed US imputation-method benchmark
- Paper workspace: `papers/imputation-benchmark-2026-03/`
- Current benchmark config: `benchmarks/us/imputation/imputation-benchmark-2026-03.toml`
- Headline intended mission metric:
  - `enhanced_cps_native_loss_delta` on the broad `pe_native_broad` surface
- Current seeded evidence:
  - synced March 29, 2026 US diagnostic artifacts on `state_programs_core`

## Assumptions

1. The first scaffold should be immediately usable even before a fully frozen broad US paper bundle exists.
2. Current saved `state_programs_core` artifacts are acceptable as seeded diagnostic evidence for the paper workspace, but not as the final headline benchmark.
3. `microplex-uk` needs a documented boundary in `README.md`, but UK-specific evaluation workflows do not need to be wired in yet.
4. Rendered HTML should live in-repo for lightweight review handoff.
5. The old copied method-comparison benchmark should not be preserved in-tree here; git history is the preservation layer, and the active repo should only carry the clean rewrite.
6. The clean method benchmark should score each survey on synthetic draws conditioned on that survey's own holdout shared variables, not on one pooled synthetic sample.
7. The current method benchmark still treats several mostly-nonnegative income targets as in-scope even though the stacked source data contains some negative values for those targets; strict nonnegativity-sensitive baselines should be interpreted with that caveat until the target contract is tightened.
8. The widened method benchmark contract should use survey-specific predictor, target, and PRDC surfaces with materially larger row caps than the initial small rewrite smoke runs.
9. Runtime breakdowns written to `artifacts/us/imputation/method-benchmark-2026-03/method_runtime.csv` are part of the benchmark handoff, not an optional side report.
10. The next high-signal method experiment should benchmark zero heads with `QRF` fixed on the nonnegative target surface before paying more dependency cost for heavier boosted libraries.
11. The isolated zero-head benchmark is a pruning tool, not a final selection rule; the first transfer check already showed `gbdt_head` beating `rf_head` in isolation while `zi_qrf_gbdt_head` still lost to `zi_qrf` as a full method.
12. The clean method benchmark should support named scale profiles on the same mission-shaped contract, so row-count and width stress stay in the main evaluation loop rather than splitting into a separate benchmark family.
13. On the current stacked survey source, the usable max-row SIPP slice is capped well below raw source rows once the full predictor surface is enforced; row-scale claims should use post-dropna usable rows, not raw file counts.
14. Decomposable-family imputation screening belongs in `microplex-evals` even when the underlying runtime helpers live in `microplex-us`; this repo owns the benchmark contract and artifactized comparison.
15. Family benchmarks may need to report multiple downstream reweight starts side by side when those starts answer meaningfully different questions, rather than cloning whole configs for each start mode.
16. If a third source-backed family reproduces the same observed-start vs uniform-start split, benchmark-contract redesign should take priority over adding more family configs.

## Known open questions

1. What publishability bar should apply to unconverged-but-better runs?
2. What maximum feasibility-drop rate is acceptable for headline claims?
3. When the broad refreshed US benchmark is frozen, should the paper headline only fully converged `pe_native_broad` results and treat state-program slices purely as diagnosis?
4. How should PE-local validation outputs be summarized once the paper expands beyond the current diagnostic seed?
5. Which clean adapters should be prioritized next after the rewrite scaffold, especially around signed-support variables and the QDNN family?
6. Should the SIPP PRDC surface be redesigned so it uses more than the two shared demographic columns under the current missingness pattern?
7. Should support recall remain a headline metric for this benchmark once almost every method saturates near `1.0` on the widened contract?
8. Should `zi_qdnn` remain in the default comparison set while it is both slower and materially worse on coverage than the QRF family?
9. Is a heavier boosted tree library still worth testing after the `zi_gbdt` baseline lost badly to `zi_qrf`, or should effort shift directly to zero-head ablations and target-coupled `zi_qrf` work?
10. Given that `gbdt_head` won the isolated head benchmark but lost the full transfer check, what head properties actually transfer to full-method gains on the widened mission surface?
11. How quickly does the current forest-per-target design become operationally unacceptable as the benchmark moves from `~275k` train rows toward million-row mission surfaces?
12. Which family-specific reweight surfaces are worth benchmarking once a generic demographic IPF surface clearly behaves differently across families and start modes?
13. After Social Security, dividends, and interest, what should the benchmark headline be: separate axes, a Pareto view, or family-specific contracts rather than one pooled score?

## High-signal files

- `benchmarks/us/imputation/imputation-benchmark-2026-03.toml`
- `benchmarks/us/imputation/method-benchmark-2026-03.toml`
- `benchmarks/us/imputation/family-benchmark-2026-04.toml`
- `src/microplex_evals/us_imputation_benchmark.py`
- `src/microplex_evals/us_method_benchmark.py`
- `src/microplex_evals/us_family_benchmark.py`
- `papers/imputation-benchmark-2026-03/index.qmd`
- `artifacts/us/imputation/imputation-benchmark-2026-03/`
- `artifacts/us/imputation/method-benchmark-2026-03/`
- `artifacts/us/imputation/family-benchmark-2026-04/`

## Working rule

If a new helper starts looking like shared benchmark/runtime semantics instead of thin evaluation orchestration, stop and move that abstraction upstream into `microplex` or the country repo.
