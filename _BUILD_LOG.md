# _BUILD_LOG.md

Append-only notes for agents working in `microplex-evals`.

## 2026-03-29

- Scaffolded `microplex-evals` as a separate git workspace under `/Users/maxghenis/CosilicoAI/microplex-evals`.
- Added the durable coordination files:
  - `AGENTS.md`
  - `_WORKSPACE.md`
  - `_BUILD_LOG.md`
- Added a minimal `uv`-backed local workspace wired to sibling checkouts:
  - `../microplex`
  - `../microplex-us`
- Added the first benchmark config:
  - `benchmarks/us/imputation/imputation-benchmark-2026-03.toml`
- Added thin evaluation entrypoints to:
  - sync saved sibling artifacts into repo-local evidence
  - derive CSV/JSON summaries plus paper-ready tables/figures
  - render the Quarto paper
- Added the first Quarto paper workspace:
  - `papers/imputation-benchmark-2026-03/`
- Current seeded evidence is intentionally diagnostic:
  - March 29, 2026 `state_programs_core` bootstrap and synthesizer reruns from `microplex-us`
  - these support workflow bootstrapping and current recommendations, not a final headline `pe_native_broad` claim
- Open questions left explicit for follow-up:
  - freeze the credibility bar for convergence and feasibility-drop tolerance
  - decide when broad PE-native bundles are mature enough to replace the current diagnostic seed
  - decide how PE-local validation outputs should enter the paper once the benchmark broadens
- Verification completed:
  - `uv run --extra dev python -m pytest -q tests/test_us_imputation_benchmark.py`
  - `uv run --extra dev ruff check src tests`
  - `./scripts/render_us_imputation_paper`
- Rendered paper output now lives at:
  - `papers/imputation-benchmark-2026-03/rendered/index.html`
- Repo-local evidence now includes:
  - synced raw JSON under `artifacts/us/imputation/imputation-benchmark-2026-03/raw/`
  - derived CSV/JSON summaries under `artifacts/us/imputation/imputation-benchmark-2026-03/derived/`

## 2026-03-29 legacy benchmark migration

- Migrated the older method-comparison benchmark stack out of `microplex` into:
  - `legacy/method-comparison-benchmark/`
  - `src/microplex_evals/legacy_method_benchmarks/`
  - `tests/legacy_method_benchmarks/`
- Preserved the historical synthesis and reweighting benchmark entrypoints while repointing them at the new local package path in `microplex-evals`.
- Adapted the migrated legacy eval harness to the current shared `TargetSpec` contract (`measure` / `filters`), so the old benchmark code still runs against current sibling `microplex` + `microplex-us` checkouts.
- Removed the corresponding historical benchmark modules, scripts, tests, paper assets, and `benchmarks/` tree from `microplex`.
- Updated `microplex` docs to point benchmark readers at `microplex-evals` instead of a local in-repo benchmark workspace.
- Removed the stale `microplex/benchmarks` path hack from:
  - `microplex-us/examples/cps_real_data_test.py`
  - `microplex-us/examples/cps_synthesis_demo.py`
- Added a narrow Ruff per-file ignore for the preserved legacy benchmark modules so the historical scientific naming style can stay intact without churn.
- Verification completed:
  - `uv run --extra dev python -m pytest -q tests/legacy_method_benchmarks/test_benchmark.py tests/legacy_method_benchmarks/test_eval_harness.py tests/legacy_method_benchmarks/test_reweighting_benchmark.py`
  - `uv run python legacy/method-comparison-benchmark/scripts/run_benchmark.py --help`
  - `uv run --extra dev ruff check src tests`
  - `uv run python -m py_compile /Users/maxghenis/CosilicoAI/microplex-us/examples/cps_real_data_test.py /Users/maxghenis/CosilicoAI/microplex-us/examples/cps_synthesis_demo.py`
  - `uv run python - <<'PY' ... import microplex; import microplex.eval ... PY`
- Open questions:
  - Should the copied legacy `benchmarks/results/` corpus be slimmed down to only the historically cited artifacts, or kept intact as a full replication snapshot?
  - Should the next step be a fresh rerun of the historical QRF / ZI-QDNN / MAF-family benchmark from its new home in `microplex-evals`?

## 2026-03-29 clean rewrite reset

- Deleted the copied legacy method-benchmark tree from `microplex-evals`:
  - `legacy/`
  - `src/microplex_evals/legacy_method_benchmarks/`
  - `tests/legacy_method_benchmarks/`
- Kept git history as the preservation layer instead of carrying the copied implementation in the active repo.
- Added a clean from-scratch US method benchmark scaffold:
  - `benchmarks/us/imputation/method-benchmark-2026-03.toml`
  - `src/microplex_evals/us_method_benchmark.py`
  - `scripts/plan_us_method_benchmark`
  - `scripts/run_us_method_benchmark`
  - `reviews/us-method-benchmark-2026-03.md`
- The clean runner now evaluates each survey against synthetic draws conditioned on that survey's own holdout shared variables.
- Current clean adapters in scope:
  - `bootstrap_independent`
  - `qrf`
  - `zi_qrf`
  - `qdnn`
  - `zi_qdnn`
  - `maf`
  - `zi_maf`
- Wrote fresh benchmark artifacts under:
  - `artifacts/us/imputation/method-benchmark-2026-03/`
- Verification completed:
  - `uv run --extra dev ruff check src tests`
  - `uv run --extra dev python -m pytest -q tests/test_us_method_benchmark.py`
  - `./scripts/plan_us_method_benchmark`
  - `./scripts/run_us_method_benchmark --methods bootstrap_independent --max-rows-per-survey 500`
  - `./scripts/run_us_method_benchmark --methods bootstrap_independent qrf --max-rows-per-survey 200`
- Open questions:
  - Should the next rewrite pass replace the current simple continuous support-recall proxy with interval or calibration-aware support diagnostics?
  - Which of the clean non-bootstrap methods should be prioritized for first full rerun once their runtime cost is acceptable in this repo?

## 2026-03-29 full clean method-benchmark run

- Ran the full default clean method matrix with:
  - `./scripts/run_us_method_benchmark`
- Hardened the clean benchmark harness before the final rerun:
  - PRDC now uses a safe `k` guard consistent with the upstream `prdc` library's `k+1` neighbor requirement, so degenerate synthetic row counts no longer crash a whole method row.
- Final mean-coverage ranking from `artifacts/us/imputation/method-benchmark-2026-03/results.json`:
  - `zi_qrf`: coverage `0.624`, support recall `0.999`
  - `qrf`: coverage `0.606`, support recall `0.998`
  - `zi_qdnn`: coverage `0.595`, support recall `0.997`
  - `bootstrap_independent`: coverage `0.585`, support recall `1.000`
  - `zi_maf`: coverage `0.550`, support recall `0.999`
  - `qdnn`: coverage `0.453`, support recall `0.984`
  - `maf`: coverage `0.203`, support recall `0.637`
- Observed run caveats:
  - SIPP PRDC was non-discriminative across methods because the current `min_prdc_observed_share = 0.95` contract left SIPP with only the two shared demographic columns in the PRDC surface.
  - Several configured "nonnegative" targets in the stacked source data contain real negative values:
    - `self_employment_income`
    - `rental_income`
    - `farm_income`
    - `total_income`
    - `total_family_income`
    - `taxable_income`
  - The plain `maf` baseline remained unstable on that target surface, including heavy loss of complete synthetic rows for PRDC on PSID.
- Follow-up questions left open:
  - Should the benchmark contract split strictly nonnegative targets from signed income targets instead of mixing them in one default run?
  - Should the SIPP surface use a lower observed-share threshold or a different row-selection rule so it becomes method-discriminative?

## 2026-03-29 runtime instrumentation

- Added explicit runtime capture to the clean method benchmark artifacts:
  - method-level wall clock
  - fit time
  - total generation time
  - total scoring time
  - per-survey generation and scoring time
  - generated rows per second
- Wrote the runtime table to:
  - `artifacts/us/imputation/method-benchmark-2026-03/method_runtime.csv`
- Reran the full default matrix after adding runtime instrumentation.
- Current run scale remains:
  - `5000` rows per survey loaded
  - `12000` pooled training rows after the `20%` holdout split
  - `3000` total holdout rows
  - `9000` generated rows per method
- Full stacked source row counts for the current dataset are much larger:
  - `cps`: `144265`
  - `sipp`: `476744`
  - `psid`: `9207`

## 2026-03-29 widened benchmark contract and saved-run handoff

- Reworked the clean method benchmark around survey-specific predictor, target,
  and PRDC surfaces instead of the earlier tiny shared-condition contract.
- Current widened survey surfaces are:
  - `cps`: `3` predictors, `6` targets, `6` PRDC columns
  - `sipp`: `13` predictors, `5` targets, `3` PRDC columns
  - `psid`: `7` predictors, `7` targets, `7` PRDC columns
- Current widened run scale from `artifacts/us/imputation/method-benchmark-2026-03/plan.json`:
  - `50,000` CPS rows
  - `100,000` SIPP rows
  - `9,207` PSID rows
  - `127,366` train rows after holdout
  - `31,841` holdout rows
  - `95,523` generated rows per method
- Current widened ranking from the saved `results.json` payload:
  - `zi_qrf`: coverage `0.663`, support recall `1.000`, wall clock `16.66s`
  - `qrf`: coverage `0.656`, support recall `1.000`, wall clock `20.52s`
  - `bootstrap_independent`: coverage `0.411`, support recall `1.000`, wall clock `2.09s`
  - `zi_qdnn`: coverage `0.077`, support recall `0.997`, wall clock `23.77s`
- The widened SIPP slice is now strongly method-discriminative:
  - `zi_qrf`: coverage `0.865`
  - `qrf`: coverage `0.864`
  - `bootstrap_independent`: coverage `0.352`
  - `zi_qdnn`: coverage `0.093`
- Refreshed the review handoff and workspace notes to reflect the widened
  contract and the runtime artifact at:
  - `artifacts/us/imputation/method-benchmark-2026-03/method_runtime.csv`
- Refreshed the generated `summary.md` from the saved widened `results.json`
  payload so the artifact summary now matches the completed run.
- Open questions:
  - Should support recall stay in the headline when it is saturated near `1.0`
    across almost all methods on this contract?
  - Should the next benchmark revision drop `zi_qdnn` from the default matrix
    until it clears a stronger coverage bar?

## 2026-03-29 focused MAF vs ZI-QRF comparison

- Ran a focused widened comparison with:
  - `./scripts/run_us_method_benchmark --methods bootstrap_independent maf zi_maf qrf zi_qrf`
- Updated the same artifact root with the focused comparison results:
  - `artifacts/us/imputation/method-benchmark-2026-03/results.json`
  - `artifacts/us/imputation/method-benchmark-2026-03/survey_results.csv`
  - `artifacts/us/imputation/method-benchmark-2026-03/method_runtime.csv`
  - `artifacts/us/imputation/method-benchmark-2026-03/summary.md`
- Focused comparison ranking:
  - `zi_qrf`: coverage `0.663`, support recall `1.000`, wall clock `14.46s`
  - `qrf`: coverage `0.656`, support recall `1.000`, wall clock `15.88s`
  - `bootstrap_independent`: coverage `0.411`, support recall `1.000`, wall clock `3.21s`
  - `maf`: coverage `0.112`, support recall `0.754`, wall clock `53.69s`
  - `zi_maf`: coverage `0.071`, support recall `0.930`, wall clock `49.13s`
- Per-survey evidence against the MAF family on the widened contract:
  - SIPP:
    - `zi_qrf`: coverage `0.865`
    - `maf`: coverage `0.000`
    - `zi_maf`: coverage `0.004`
  - PSID:
    - `zi_qrf`: coverage `0.674`
    - `maf`: coverage `0.029`
    - `zi_maf`: coverage `0.001`
- Runtime evidence also favors `zi_qrf`:
  - about `3.7x` faster than `maf`
  - about `3.4x` faster than `zi_maf`
- Wrote a dedicated review handoff note for agent-to-agent discussion:
  - `reviews/maf-vs-zi-qrf-2026-03-29.md`

## 2026-03-29 boosted hurdle challenger pass

- Added a clean boosted-tree challenger to the benchmark runner:
  - `gbdt`
  - `zi_gbdt`
- Implementation choice was intentionally lightweight:
  - `sklearn` histogram gradient boosting
  - no new heavyweight dependency added to the eval repo
- Ran the widened comparison with:
  - `./scripts/run_us_method_benchmark --methods qrf zi_qrf gbdt zi_gbdt`
- Result:
  - `zi_qrf`: coverage `0.663`, support recall `1.000`, wall clock `14.58s`
  - `qrf`: coverage `0.656`, support recall `1.000`, wall clock `16.68s`
  - `zi_gbdt`: coverage `0.509`, support recall `0.993`, wall clock `170.54s`
  - `gbdt`: coverage `0.485`, support recall `0.992`, wall clock `137.07s`
- Per-survey note:
  - `zi_gbdt` improved slightly over plain `gbdt`, but it still lost clearly to
    `zi_qrf` on every survey slice
  - the runtime penalty was severe, especially on `sipp` and `psid`
- Wrote forward-looking notes:
  - `reviews/next-method-shortlist-2026-03-29.md`
  - `reviews/zi-head-benchmark-plan-2026-03-29.md`
- Current conclusion:
  - a generic boosted hurdle challenger is no longer the highest-value next
    test
  - the next high-signal experiment should isolate the zero head with `QRF`
    fixed, then only revisit heavier boosted libraries if the head-only evidence
    justifies it

## 2026-03-29 isolated zero-head benchmark

- Added a dedicated zero-head benchmark workflow:
  - `benchmarks/us/imputation/zi-head-benchmark-2026-03.toml`
  - `src/microplex_evals/us_zi_head_benchmark.py`
  - `scripts/plan_us_zi_head_benchmark`
  - `scripts/run_us_zi_head_benchmark`
  - `reviews/us-zi-head-benchmark-2026-03.md`
- Scope:
  - restrict to the current nonnegative target surface
  - benchmark `zero` vs `positive` heads independently
  - hold `QRF` fixed as the positive-part reference
- Current widened task inventory:
  - `10` eligible survey-target tasks
  - `cps`: `3`
  - `sipp`: `3`
  - `psid`: `4`
- Ran the default isolated head set with:
  - `./scripts/run_us_zi_head_benchmark`
- Isolated head ranking:
  - `gbdt_head`: mean log loss `0.3229`, mean Brier `0.1024`, mean ECE `0.0247`, zero-rate abs error `0.0064`, wall clock `27.76s`
  - `rf_head`: mean log loss `0.3384`, mean Brier `0.1057`, mean ECE `0.0468`, zero-rate abs error `0.0104`, wall clock `2.11s`
  - `logistic_head`: mean log loss `0.4195`, mean Brier `0.1358`, mean ECE `0.0543`, zero-rate abs error `0.0142`, wall clock `0.17s`
  - `prior_head`: mean log loss `0.5010`, mean Brier `0.1638`, mean ECE `0.0160`, zero-rate abs error `0.0160`, wall clock `0.06s`

## 2026-03-29 zero-head transfer check

- Added a targeted full-method combo:
  - `zi_qrf_gbdt_head`
- Ran the transfer check with:
  - `./scripts/run_us_method_benchmark --methods qrf zi_qrf zi_qrf_gbdt_head`
- Result:
  - `zi_qrf`: coverage `0.6628`, wall clock `15.46s`
  - `zi_qrf_gbdt_head`: coverage `0.6583`, wall clock `37.94s`
  - `qrf`: coverage `0.6562`, wall clock `17.42s`
- Per-survey transfer note:
  - `cps`: `zi_qrf` `0.4502` vs `zi_qrf_gbdt_head` `0.4454`
  - `sipp`: `zi_qrf` `0.8646` vs `zi_qrf_gbdt_head` `0.8668`
  - `psid`: `zi_qrf` `0.6735` vs `zi_qrf_gbdt_head` `0.6627`
- Current conclusion:
  - the isolated zero-head benchmark is useful for pruning
  - the best isolated head does not automatically produce the best full method
  - `ZI-QRF` remains the full-method leader

## 2026-03-29 deep-net zero-head pass

- Added a compact deep-net zero head to the isolated benchmark:
  - `mlp_head`
- Implementation:
  - small Torch MLP classifier
  - binary `zero` vs `positive` head only
  - same widened nonnegative target surface as the existing zero-head benchmark
- Reran:
  - `./scripts/run_us_zi_head_benchmark`
- Result:
  - `gbdt_head`: mean log loss `0.3229`, mean Brier `0.1024`, mean ECE `0.0247`, wall clock `40.88s`
  - `rf_head`: mean log loss `0.3384`, mean Brier `0.1057`, mean ECE `0.0468`, wall clock `2.27s`
  - `mlp_head`: mean log loss `0.3693`, mean Brier `0.1183`, mean ECE `0.0214`, wall clock `28.09s`
- Current conclusion:
  - the deep-net head is not strong enough to beat the current isolated head
    leaders
  - no full `ZI-QRF` transfer check is justified yet

## 2026-03-29 method benchmark scale profiles

- Scope reviewed:
  - fold size stress into the clean method benchmark instead of splitting it
    into a separate benchmark family
- Top findings:
  - added `compact`, `wide`, and `maxrows` profiles to the clean method
    benchmark
  - on the heaviest current profile, `ZI-QRF` stayed strongest and still
    sub-minute: coverage `0.659`, wall clock `33.23s`
  - `QRF` stayed close: coverage `0.654`, wall clock `35.44s`
  - `MAF` remained much worse and slower: coverage `0.091`, wall clock `61.02s`
  - the usable `maxrows` SIPP slice topped out at `189,751` rows once the full
    predictor surface was enforced
- Top next fixes:
  - push the same profile-sweep machinery onto a pipeline-derived donor surface
    with more variables than the current stacked survey parquet exposes
  - measure where forest-per-target training becomes operationally unacceptable
    as row counts move toward the million-row mission scale

## 2026-03-29 `zi_qdnn` scale sweep

- Scope reviewed:
  - place `zi_qdnn` into the same `compact` / `wide` / `maxrows` method sweep
    as `maf`, `qrf`, and `zi_qrf`
- Top findings:
  - `zi_qdnn` was not competitive at any scale tier
  - `compact`: coverage `0.188`, wall clock `6.03s`
  - `wide`: coverage `0.079`, wall clock `21.50s`
  - `maxrows`: coverage `0.100`, wall clock `47.91s`
  - it stayed worse than both forest methods on every profile while also being
    slower than `zi_qrf`
- Top next fixes:
  - remove `zi_qdnn` from any default production-facing comparison set unless a
    closer mission-surface benchmark says otherwise
  - spend effort on mission-surface alignment and wider donor-path scale
    surfaces, not additional QDNN tuning on this benchmark

## 2026-04-03 family benchmark scaffold

- Added a separate decomposable-family benchmark scaffold:
  - `benchmarks/us/imputation/family-benchmark-2026-04.toml`
  - `src/microplex_evals/us_family_benchmark.py`
  - `scripts/plan_us_family_benchmark`
  - `scripts/run_us_family_benchmark`
  - `reviews/us-family-benchmark-2026-04.md`
- The new family benchmark intentionally reuses runtime helpers from
  `microplex-us` instead of copying the benchmark math into `microplex-evals`.
- Current first family in scope:
  - `social_security`
- Wrote durable artifacts under:
  - `artifacts/us/imputation/family-benchmark-2026-04/`
- Current first post-reweight aggregate ranking from `summary.md`:
  - `forest_share`: mean component total relative error `0.071138`
  - `qrf`: `0.170600`
  - `grouped_share`: `0.197244`
- Verification completed:
  - `uv run pytest -q tests/test_us_family_benchmark.py`
  - `uv run ruff check src/microplex_evals/us_family_benchmark.py tests/test_us_family_benchmark.py`
  - `./scripts/plan_us_family_benchmark`
  - `./scripts/run_us_family_benchmark --families social_security`

## 2026-04-04 PUF dividends family benchmark

- Extended `us_family_benchmark.py` to support:
  - `source.name = "puf"`
- Added a second family benchmark config:
  - `benchmarks/us/imputation/family-benchmark-puf-dividends-2026-04.toml`
- Added review handoff:
  - `reviews/us-family-benchmark-puf-dividends-2026-04.md`
- Added a source-dispatch test for the PUF path in:
  - `tests/test_us_family_benchmark.py`
- Current result:
  - `171,572` positive-family rows
  - pre-reweight ranking:
    - `forest_share`: `0.0276`
    - `qrf`: `0.0431`
    - `grouped_share`: `0.0672`
  - post-reweight ranking:
    - `forest_share`: `10.3310`
    - `qrf`: `10.5327`
    - `grouped_share`: `11.4146`
- Current read:
  - the family benchmark is now doing real cross-family work
  - the current uniform-to-demographics post-reweight contract is not portable
    across families
  - Social Security alone is not a safe selector for general family-imputation
    method choice

## 2026-04-04 PUF dividends observed-start A/B

- Added a paired observed-start config:
  - `benchmarks/us/imputation/family-benchmark-puf-dividends-observed-2026-04.toml`
- Added review handoff:
  - `reviews/us-family-benchmark-puf-dividends-observed-2026-04.md`
- Current result:
  - pre-reweight ranking:
    - `forest_share`: `0.0276`
    - `qrf`: `0.0431`
    - `grouped_share`: `0.0672`
  - post-reweight ranking:
    - identical to pre-reweight for all methods
  - IPF converged in `1` iteration from observed weights, so the configured
    reweight surface was effectively already satisfied
- Current read:
  - the dividend blow-up came from the uniform-start contract, not from a
    fundamental family-imputation failure
  - the family benchmark should distinguish:
    - record realism
    - observed-start downstream stability
    - uniform-start recoverability

## 2026-04-04 dividend benchmark multi-mode cleanup

- Generalized `us_family_benchmark.py` so one config can run multiple
  `reweight_initial_weight_modes` side by side and write them into the same
  saved result payload.
- Updated the main dividend benchmark config to report:
  - `uniform`
  - `observed`
- Reran the main dividend benchmark and rewrote:
  - `artifacts/us/imputation/family-benchmark-puf-dividends-2026-04/results.json`
  - `artifacts/us/imputation/family-benchmark-puf-dividends-2026-04/summary.md`
  - `artifacts/us/imputation/family-benchmark-puf-dividends-2026-04/plan.json`
  - `artifacts/us/imputation/family-benchmark-puf-dividends-2026-04/plan.md`
- Current two-mode read from the unified artifact:
  - `uniform` still blows up post-reweight:
    - `forest_share`: `10.3310`
    - `qrf`: `10.5327`
    - `grouped_share`: `11.4146`
  - `observed` remains stable:
    - pre and post are identical for all methods
- Removed the now-redundant standalone observed-start dividend benchmark:
  - `benchmarks/us/imputation/family-benchmark-puf-dividends-observed-2026-04.toml`
  - `reviews/us-family-benchmark-puf-dividends-observed-2026-04.md`
  - `artifacts/us/imputation/family-benchmark-puf-dividends-observed-2026-04/`
- Current read:
  - family benchmarks should distinguish:
    - record realism
    - observed-start downstream stability
    - uniform-start recoverability
  - but they should do so inside one contract when the family definition is the
    same, instead of duplicating configs and artifacts

## 2026-04-04 PUF interest family benchmark

- Added a third decomposable-family benchmark config:
  - `benchmarks/us/imputation/family-benchmark-puf-interest-2026-04.toml`
- Generalized `us_family_benchmark.py` so a family total can be synthesized from
  component columns when the source carries atomic components directly but no
  standalone total column.
- Added focused coverage in:
  - `tests/test_us_family_benchmark.py`
- Wrote durable artifacts under:
  - `artifacts/us/imputation/family-benchmark-puf-interest-2026-04/`
- Current result:
  - `212,848` positive-family rows
  - `uniform` start:
    - pre-reweight ranking:
      - `forest_share`: `0.0203`
      - `qrf`: `0.0496`
      - `grouped_share`: `0.5244`
    - post-reweight ranking:
      - `grouped_share`: `10.6355`
      - `qrf`: `12.6071`
      - `forest_share`: `12.8645`
  - `observed` start:
    - pre and post are identical for all methods
- Current read:
  - the benchmark-contract problem is now reproduced on a third family
  - `record realism`, `observed-start downstream stability`, and
    `uniform-start recoverability` should be treated as distinct benchmark axes
    rather than one pooled headline score

## 2026-04-04 family benchmark v2.1 reruns

- Reran the three current family benchmarks under the revised same-target contract:
  - `social_security`
  - `dividends`
  - `interest`
- The benchmark now reports:
  - pre-reweight realism on `eval`
  - pre-target error
  - post-target error
  - oracle pre-target error
  - oracle post-target error
  - lift
  - excess-over-oracle
  - simple weight-movement statistics
- High-level read across families:
  - `uniform` remains a cold-start / surface-adequacy diagnostic more than a clean method selector on the PUF families
  - `observed` is now a meaningful downstream stability regime on all three families
  - current observed-start excess-over-oracle winners:
    - `social_security`: `qrf`
    - `dividends`: `forest_share`
    - `interest`: `forest_share`
  - current pre-reweight realism winners:
    - `social_security`: `qrf`
    - `dividends`: `forest_share`
    - `interest`: `forest_share`
- Current conclusion:
  - the benchmark-v2.1 contract is informative enough to guide the next method discussion
  - the next step should be a first cross-family readout on:
    - record realism
    - observed-start excess-over-oracle
    - uniform-start excess-over-oracle
  - before adding more families or more modeling variants

## 2026-04-04 family portfolio decision layer

- Added a portfolio-level family benchmark contract:
  - `benchmarks/us/imputation/family-portfolio-2026-04.toml`
- Added a new runner:
  - `src/microplex_evals/us_family_portfolio.py`
  - `scripts/plan_us_family_portfolio`
  - `scripts/run_us_family_portfolio`
- Added focused coverage:
  - `tests/test_us_family_portfolio.py`
- Wrote durable artifacts under:
  - `artifacts/us/imputation/family-portfolio-2026-04/`
- Portfolio rule:
  - incumbent: `qrf`
  - record-realism screen: beat incumbent in at least `2` families
  - downstream screen: beat incumbent in at least `2` admissible families
  - downstream admissibility requires:
    - oracle post-target error `<= 1.0`
    - mean abs relative weight change `>= 0.01`
- Current result:
  - record-realism screen:
    - `forest_share`
  - observed-start runtime shortlist:
    - `forest_share`
  - uniform-start runtime shortlist:
    - none
- Current read:
  - the cross-family decision layer is now explicit and durable instead of a
    manual read across three summaries
  - `forest_share` clears the observed-start shortlist against `qrf`
  - uniform-start remains diagnostic-only because only `social_security` is
    admissible under the current threshold
  - the next meaningful upgrade is repeated family splits, not another
    aggregation rewrite

## 2026-04-04 repeated family triplets and portfolio refresh

- Added repeated-split support to the sibling runtime benchmark engine in
  `microplex-us` and reran the three current family benchmarks with:
  - `repeat_count = 10`
  - split seeds `42..51`
- The family benchmark summaries now report median / worst / repeat-win counts
  for the main ranking metrics.
- Repeated family read:
  - record realism winners:
    - `social_security`: `forest_share`
    - `dividends`: `forest_share`
    - `interest`: `forest_share`
  - observed-start excess-over-oracle winners:
    - `social_security`: `forest_share`
    - `dividends`: `qrf`
    - `interest`: `forest_share`
  - uniform-start remains inadmissible on the two PUF families because oracle
    post-target error is still far above the threshold
- Refreshed the family portfolio artifact against those repeated family results:
  - record-realism screen:
    - `forest_share`
  - observed-start runtime shortlist:
    - `forest_share`
  - uniform-start runtime shortlist:
    - none
- Current read:
  - the one-split promotion story survived repeated validation
  - but it narrowed:
    - `forest_share` still clears the observed-start shortlist
    - `qrf` still holds a real edge on one PUF family under observed-start
      excess-over-oracle
  - the next likely benchmark upgrade is a support-realism gate rather than
    more aggregation work

## 2026-04-04 support-realism gate

- Added an explicit support-realism screen to the family portfolio decision
  layer.
- The portfolio now requires a challenger to clear both:
  - record realism
  - support realism
  before it can appear on an observed-start or uniform-start runtime shortlist.
- Current repeated-split result:
  - record-realism screen:
    - `forest_share`
  - support-realism screen:
    - none
  - observed-start runtime shortlist:
    - none
  - uniform-start runtime shortlist:
    - none
- Current read:
  - `forest_share` still wins the aggregate-side benchmark story
  - `qrf` still dominates support realism on all three current families
  - the benchmark now says the honest thing directly:
    - there is no promoted challenger yet
  - the next high-signal step is a support-aware challenger, not more
    shortlist-policy churn

## 2026-04-04 support-aware challenger reruns

- Added three support-aware challengers in the sibling runtime benchmark code
  and reran the current family-benchmark suite against the updated field:
  - `support_gated_forest_share`
  - `qrf_support_masked_forest_share`
  - `sparse_forest_share`
- Refreshed the saved family artifacts for:
  - `social_security`
  - `dividends`
  - `interest`
- Refreshed the portfolio artifact against those reruns.
- Current family-level read:
  - `social_security`:
    - `forest_share` still wins record realism and observed-start
      excess-over-oracle
    - `sparse_forest_share` narrows the support gap materially but does not win
      the family
  - `dividends`:
    - `qrf_support_masked_forest_share` is now the family winner on both
      record realism and observed-start excess-over-oracle
  - `interest`:
    - `sparse_forest_share` is now the median record-realism winner
    - `forest_share` still wins observed-start excess-over-oracle
- Current portfolio result:
  - record-realism screen:
    - `forest_share`
    - `sparse_forest_share`
    - `support_gated_forest_share`
  - support-realism screen:
    - none
  - observed-start runtime shortlist:
    - none
  - uniform-start runtime shortlist:
    - none
- Current read:
  - `sparse_forest_share` is the first aggregate-side challenger that survives
    the cross-family rerun without collapsing
  - `qrf_support_masked_forest_share` is the strongest support-aware method on
    the current field, but it is too brittle on aggregate/downstream behavior
    to beat incumbent `qrf`
- another benchmark-contract redesign is not justified yet
- the next high-signal step is another model iteration, not another scoring
  rewrite

## 2026-04-04 sampled PUF challenger gate

- Added two cheap observed-start sampled configs to gate new challengers before
  paying for the full repeated PUF reruns:
  - `family-benchmark-puf-dividends-sampled-2026-04.toml`
  - `family-benchmark-puf-interest-sampled-2026-04.toml`
- Each screen uses:
  - `repeat_count = 1`
  - `reweight_initial_weight_modes = ["observed"]`
  - `max_positive_rows = 2000`
- Result:
  - the new `qrf_augmented_sparse_forest_share` challenger does not survive the
    PUF gate
  - on sampled dividends:
    - `qrf_augmented_sparse_forest_share` keeps strong pre-reweight aggregate
      realism
    - but it remains far behind `qrf` on support and
      observed-start excess-over-oracle
  - on sampled interest:
    - `qrf_augmented_sparse_forest_share` again keeps strong aggregate realism
    - but still loses clearly to `qrf` on support and
      observed-start excess-over-oracle
- Current read:
  - the Social Security directional gain was real but does not generalize well
    enough to justify a full PUF rerun for this challenger
  - the next model iteration should continue from the aggregate/support
    frontier, not from more benchmark-contract work
