# Acceptance criteria

Updated 23 December 2026, at the end of Phase 1. A criterion is met only with the evidence named. **A negative or null scientific result never fails a phase.** Missing, hidden or unreproducible work does.

## Phase 0

| # | Criterion | Result | Evidence |
|---|---|---|---|
| 0.1 | Literature covers all nine requested topics, with depth of reading marked | **Met** | [Review](LITERATURE_REVIEW.md), [references](REFERENCES.md) |
| 0.2 | Every cited paper matched to a PubMed, Crossref or publisher record | **Met** | [References](REFERENCES.md) |
| 0.3 | Both named datasets inspected from actual files | **Partly met** | Tables inspected in full. GRAPE images and the 9.5 GB Harvard-GDP archive were not opened |
| 0.4 | Access, licence, cohort, visits, IDs, missingness and suitability recorded | **Met** | [Audit](DATASET_AUDIT.md) |
| 0.5 | Alternatives identified | **Met** | Audit, sections 4 to 6 |
| 0.6 | Testable and untestable hypotheses separated | **Met** | [SAP](STATISTICAL_ANALYSIS_PLAN.md), section 1 |
| 0.7 | Architecture, roadmap, risks and criteria written | **Met** | `docs/` |
| 0.8 | Proposal critically reviewed, with alternatives | **Met** | [Specification](PROJECT_SPEC.md), section 3 |
| 0.9 | Compute feasibility checked | **Partly met** | Simulation and one mixed model timed; Stan was not |
| 0.10 | No production model or dashboard built | **Met** | Only audit, planning and timing scripts exist |
| 0.11 | Owner reviews the plan and authorises Phase 1 | **Met** | Conditional acceptance, 23 December 2026 |

## Phase 1

| # | Criterion | Result | Evidence |
|---|---|---|---|
| 1.1 | Downloads are pinned to full commits and verified; a mismatch stops the run | **Met** | `config/datasets.yaml`, `results/provenance.json`, `test_acquire.py` |
| 1.2 | Licences are confirmed to cover the data, not only the code | **Met** | [Data sources](DATA_SOURCES.md) |
| 1.3 | Audited counts reproduce from raw files with one command | **Met** | `ophthastat all`; `results/counts.csv`; `test_audited_counts_are_reproduced` |
| 1.4 | Every exclusion is counted in a flow table that adds up | **Met** | `results/cohort_flow.csv`; `test_flow_and_exclusion_log_account_for_every_exam` |
| 1.5 | No person is known to be on both sides; the split hash is committed | **Met**, as far as shared exams reveal | `config/study.yaml`; `test_split_and_access.py` |
| 1.6 | Injected bad records and leaks are refused | **Met** | `tests/python/`, [leakage prevention](LEAKAGE_PREVENTION.md) |
| 1.7 | Exploration uses development patients only | **Met** | `test_exploration_ignores_protected_patients` |
| 1.8 | Plan version 1.0 is tagged before any outcome model | **Met** | Tag `sap-v1.0`; no model code exists |
| 1.9 | No patient-level data are in Git history | **Met** | `test_no_data_files_are_tracked_by_git`; history scan in the [Phase 1 report](PHASE_1_REPORT.md) |
| 1.10 | Protected outcomes are unopened | **Met** | `test_protected_data_are_closed_in_this_repository` |
| 1.11 | Tests pass on Linux | **Met** | [Phase 1 report](PHASE_1_REPORT.md), section 11 |
| 1.12 | Tests pass on Windows | **Met** | [Phase 1 report](PHASE_1_REPORT.md), section 13 |
| 1.13 | Tests pass on macOS | **Met** for synthetic fixtures; real-data run not done on a Mac | GitHub Actions, [Phase 1 report](PHASE_1_REPORT.md), section 11 |
| 1.14 | `renv.lock` restores a working R library | **Not verified** | Written, but CRAN could not be reached to test a restore |
| 1.15 | Continuous integration runs | **Met** | `.github/workflows/checks.yml` passes on Linux, Windows and macOS |

## Phase 2

1. On simulated data, bias in the mean slope is within 2 Monte Carlo standard errors of zero, and 95% interval coverage is between 93% and 97%.
2. `lme4` and a second implementation agree on the mean slope within 0.01 dB/year on the same model.
3. M0 to M3 are compared on the same eyes and folds.
4. Every convergence warning is recorded.
5. The SD of patient-level loss differences is reported, with H1's expected power.
6. The protected set is unopened.

## Phase 3

1. Prior predictive checks are saved before fitting.
2. Every interpreted model meets the SAP convergence rule. Others are listed as failed.
3. Simulation-based calibration shows no material departure from uniform ranks.
4. M3 in Stan and in `lme4` agree on the mean slope within 0.02 dB/year under weak priors.
5. Prior sensitivity is reported.
6. H1 and H2 specifications are frozen. The protected set is unopened.

## Phase 4A

1. All three E1 estimands are reported together, with patient-level bootstrap intervals.
2. On simulated data with known baseline confounding, the estimate of β\* is unbiased within 2 Monte Carlo standard errors.
3. Results without floor-affected eyes are shown.
4. The report says the association is not causal and that repeated OCT in patients was not tested.

## Initial research report

1. Every number comes from `results/`.
2. Patient data, synthetic verification and simulation have separate headings.
3. Cross-validated results are labelled as development results, and the report says that no confirmatory test has been run.

## Phase 4B

1. The joint model is compared with a pooled field-only model.
2. With no built-in structure-function link, the joint model shows no false gain beyond Monte Carlo error.
3. Every output is labelled synthetic and "not clinical evidence".

## Phase 5

1. Predictors predate outcomes, as proved by an automated test.
2. Shuffled outcomes give out-of-sample R² no better than zero.
3. Calibration is reported, not only discrimination.
4. The H3 specification is frozen. The protected set is unopened.

## Protected run

1. H1, H2 and H3 specifications are frozen, and the owner's approval is recorded, before anything is opened.
2. A rehearsal on synthetic data succeeds with the same command.
3. The access log shows exactly one granted entry.
4. All three results are released together with Holm-adjusted decisions.

## Phases 6A and 6B

Criterion 4 applies to 6B. The rest apply to both.

1. Type I error is within 4.5% to 5.5%, or the method is flagged.
2. Simulated power agrees with the closed form within 3 Monte Carlo standard errors where the formula applies.
3. At least one published result with full inputs is reproduced, or the failure is explained.
4. Selection and baseline measurements are separate in every enrichment design.
5. Screened, randomised, tests and duration appear together.
6. Every table and figure carries the hypothetical-effect label.

## Phase 7

1. R1 to R6 are complete, or an omission is justified.
2. Each main conclusion is marked robust, sensitive or reversed.
3. No conclusion is dropped because it changed.

## Phase 8 (optional)

1. A named audience and need are recorded.
2. Displayed values match `results/` in an automated test.
3. There is no patient data entry, and a research-only notice is visible.

## Phase 9

1. The report rebuilds from raw data on the second machine within tolerance.
2. Every number traces to a file in `results/`.
3. All SAP deviations and failed models are listed.
4. TRIPOD+AI and ADEMP items are completed.

## Phase 10

1. The licence of every included file is confirmed.
2. A scan finds no patient-level data or secrets.
3. A clean install works from the README alone.
4. The release is authorised by the owner.
