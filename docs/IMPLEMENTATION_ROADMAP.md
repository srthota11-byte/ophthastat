# Implementation roadmap

Phase 0, 23 December 2026. **A phase starts only after the project owner authorises it.** Pass and fail conditions are in [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md).

"MVP" shows what the minimum viable study needs from each phase.

| Phase | Goal | MVP |
|---|---|---|
| 0 | Research, audit, plan | Done, awaiting review |
| 1 | Ingestion, validation, exploration, frozen plan | All |
| 2 | Frequentist longitudinal models | All |
| 3 | Bayesian hierarchical models | M3 and M4 |
| 4 | Structure and function | GRAPE baseline RNFL; synthetic joint model |
| 5 | Risk stratification | H3 and small GRAPE model |
| 6 | Trial simulation | All, one factor at a time |
| 7 | Robustness and validation | R1 to R6 |
| 8 | Dashboard | Skip |
| 9 | Report and reproducibility audit | All |
| 10 | Public release | Optional |

## Phase 1: data foundation

- **Work:** download script with checksums; readers for UWHVF, GRAPE and LEI-SFD; core table; cohort rules; patient split; exploration of *development* patients only; SAP version 1.0.
- **Deliverables:** Python package, lock file, interim Parquet, data dictionary, exploration report, frozen split hash.
- **Tests:** audited counts reproduce; data contracts; leakage tests; end-to-end run on synthetic fixtures.
- **Limitations to document:** missing diagnosis, mixed test strategies, anomalies and how each was handled.

## Phase 2: frequentist models

- **Work:** M0 to M3 and M7; forecasts at 3, 4 and 5 history fields; slope reliability; cross-validated comparison.
- **Deliverables:** R package, comparison table, diagnostics.
- **Tests:** parameter recovery; agreement with a second implementation; both eyes handled together.
- **Limitations:** singular fits, non-normal residuals, eyes that never return.

## Phase 3: Bayesian models

- **Work:** timing test first; M3 and M4 in Stan; prior and posterior checks; then M5, and M6 on a subset. When both are ready, the **single protected test run** for H1 and H2.
- **Deliverables:** Stan code, prior sensitivity, diagnostics, test-set log and result.
- **Tests:** simulation-based calibration; recovery; agreement of M3 with Phase 2.
- **Limitations:** models that failed to converge; individual true rates that cannot be identified.

## Phase 4: structure and function

- **Work:** E1 on GRAPE; bivariate model on LEI-SFD against a pooled field-only model; stress test with correlated noise.
- **Deliverables:** effect estimate with interval; synthetic benchmark.
- **Tests:** recovery with zero and non-zero structure-function correlation.
- **Limitations:** **no evidence about repeated OCT in patients.** A real joint model starts only if data are obtained.

## Phase 5: risk stratification

- **Work:** H3 model; calibration and decision curves; GRAPE exploration; one boosting benchmark. Single protected run for H3.
- **Deliverables:** model card, calibration plots, TRIPOD+AI checklist.
- **Tests:** no predictor postdates baseline; performance falls to chance when outcomes are shuffled.
- **Limitations:** noisy outcomes; predictors limited to age and field.

## Phase 6: trial simulation

- **Work:** simulator; validation against closed forms and published work; S1 to S4.
- **Deliverables:** scenario files, power and Type I error tables with Monte Carlo error, enrichment accounting.
- **Tests:** correct Type I error under no effect; agreement with formulas; same results for any number of cores.
- **Limitations:** every effect is hypothetical; inputs come from other cohorts.

## Phase 7: robustness

- **Work:** R1 to R6; direction of effects across datasets; review of claims.
- **Deliverables:** robustness table showing each conclusion under each variation.
- **Tests:** each analysis runs from configuration alone.
- **Limitations:** conclusions that changed.

## Phase 8: dashboard (optional)

- **Work:** a viewer of finished results, only if a named audience needs one. No patient upload and no individual predictions.
- **Tests:** displayed numbers match `results/`.
- **Limitations:** a visible research-only notice.

## Phase 9: report and audit

- **Work:** Quarto report; rebuild from raw data on the second machine; check every claim against its result.
- **Deliverables:** report, reproducibility log, deviations from the SAP.
- **Tests:** clean rebuild within tolerance.
- **Limitations:** full section, including failures.

## Phase 10: release

- **Work:** licence, citation file, licence check of every included file, archived version.
- **Tests:** a new user can follow the README with no private files.
- **Limitations:** no patient-level data in the release.

## Dependencies

- Phases 2, 4 and 6 can each start after Phase 1. The simulator does not need to wait for the Bayesian models.
- Phase 5's result feeds the enrichment arm in Phase 6.
- If **H1 fails**, continue and report it. Simpler models then become the default.
- If **M4 does not converge**, H2 is reported as not evaluable and M3 is used.
- If **H3 fails**, simulate enrichment with the poor accuracy actually observed.
