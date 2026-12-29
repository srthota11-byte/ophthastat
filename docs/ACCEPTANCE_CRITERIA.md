# Acceptance criteria

Updated 27 December 2026, with Phase 10. Where a row says that protected outcomes are "unopened", read: protected measurements were processed for structural verification, but protected predictive performance and confirmatory results were not examined ([audit](PROTECTED_DATA_AUDIT.md)). A criterion is met only with the evidence named. **A negative or null scientific result never fails a phase.** Missing, hidden or unreproducible work does.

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
| 1.8 | Plan version 1.0 is tagged before any outcome model | **Met** | Tag `sap-v1.0`; no model code existed at that tag |
| 1.9 | No patient-level data are in Git history | **Met** | `test_no_data_files_are_tracked_by_git`; history scan in the [Phase 1 report](PHASE_1_REPORT.md) |
| 1.10 | Protected outcomes are unopened | **Met** | Gate closed until Phase C1; no access log before it |
| 1.11 | Tests pass on Linux | **Met** | [Phase 1 report](PHASE_1_REPORT.md), section 11 |
| 1.12 | Tests pass on Windows | **Met** | [Phase 1 report](PHASE_1_REPORT.md), section 13 |
| 1.13 | Tests pass on macOS | **Met** for synthetic fixtures; real-data run not done on a Mac | GitHub Actions, [Phase 1 report](PHASE_1_REPORT.md), section 11 |
| 1.14 | `renv.lock` restores a working R library | **Met** in Phase 2, on Windows. The first attempt failed and the lock's sources were fixed | [Log](evidence/r-environment-windows.txt); CI job `locked_r` |
| 1.15 | Continuous integration runs | **Met** | `.github/workflows/checks.yml` passes on Linux, Windows and macOS |

## Phase 2

Accepted by the owner on 23 December 2026, after a review of the documentation.

Planned criteria:

| # | Criterion | Result | Evidence |
|---|---|---|---|
| 2.1 | On simulated data, bias in the mean slope is within 2 Monte Carlo standard errors of zero, and 95% interval coverage is between 93% and 97% | **Met**, narrowly for bias: 1.9 standard errors; coverage 93.9% | `simulation_recovery.csv` |
| 2.2 | `lme4` and a second implementation agree on the mean slope within 0.01 dB/year | **Met**, with two others | `implementations_*.csv` |
| 2.3 | M0 to M3 are compared on the same eyes and folds | **Met**; scoring stops if eyes differ | `scoring.py`, `test_phase2_statistics.py` |
| 2.4 | Every convergence warning is recorded | **Met**; none on patient data | `cv_convergence.csv`, `population_convergence.csv` |
| 2.5 | The SD of patient-level loss differences is reported, with H1's expected power | **Met**, including joint power | `h1_loss_differences.csv`, `h1_power.csv` |
| 2.6 | The protected set is unopened | **Met** | Gate closed until Phase C1; no access log before it |

The owner's conditions:

| # | Condition | Result | Evidence |
|---|---|---|---|
| 2.7 | The R environment restores | **Met** on Windows | [Log](evidence/r-environment-windows.txt) |
| 2.8 | M0 to M3 are implemented | **Met** | `r/ophthastat/R/` |
| 2.9 | Synthetic recovery is tested | **Met**, 8 scenarios of 1,000 studies | `simulation_*.csv` |
| 2.10 | Slope agreement is evaluated | **Met** | `implementations_*.csv` |
| 2.11 | All models use identical folds | **Met** | `test-leakage.R`, `test_phase2_inputs.py` |
| 2.12 | Conditioning on a new patient's history is justified and tested | **Met** | [Specification](PHASE_2_SPECIFICATION.md), section 2; `test-forecast.R`; `implementations_forecasts.csv` |
| 2.13 | Uncertainty and calibration are evaluated | **Met** | `cv_performance.csv`, `cv_calibration.csv`, `cv_subgroups.csv` |
| 2.14 | Every convergence failure is recorded | **Met** | As 2.4, and `simulation_recovery.csv` |
| 2.15 | Leakage tests pass | **Met** | [Phase 2 report](PHASE_2_REPORT.md), sections 15 and 18 |
| 2.16 | The protected partition is unopened | **Met** | As 2.6 |
| 2.17 | Results reproduce from documented commands | **Met** | [Phase 2 report](PHASE_2_REPORT.md), sections 19 and 23 |
| 2.18 | Conclusions match the results | **Met** | [Results](PHASE_2_RESULTS.md); owner's acceptance |

Tables are in `results/phase2/`.

## Phase 3

**Conditionally accepted** by the owner at documentation-review level on 24 December 2026; completion commit `bdddcec`, all 6 GitHub checks passed. Criteria 3.7 to 3.15 were added when the phase was authorised. Tables are in `results/phase3/`; the pass marks set in advance are in `acceptance.csv`.

| ID | Criterion | Result | Evidence |
|---|---|---|---|
| 3.1 | Prior predictive checks are saved before fitting | **Met**, commit `4e427c8` | `prior_predictive.csv`; the driver refuses real outcomes without them |
| 3.2 | Every interpreted model meets the convergence rule; others are listed as failed | **Met** for M3 and M4. M5 met it only on its repeat, and one of its ten forecasting folds never did; it is not interpreted. M6 failed | `diagnostics.csv` |
| 3.3 | Simulation-based calibration shows no material departure from uniform ranks | **Met** for M3 and M4. **Not met for M5:** ranks look uniform, but 14.5% of its fits were flagged (limit 5%) | `sbc.csv`, `sbc_ranks.csv` |
| 3.4 | M3 in Stan and in `lme4` agree on the mean slope within 0.02 dB/year | **Met**: 0.0001 | `agreement.csv`, `agreement_forecasts.csv` |
| 3.5 | Prior sensitivity is reported | **Met** | `sensitivity.csv`, `cv_repeats_and_priors.csv`, `grape_estimates.csv` |
| 3.6 | H1 and H2 are frozen; the protected set is unopened | **Met**, commit `9e72e4d` | [Frozen specifications](FROZEN_HYPOTHESES.md); `config/protected_access.yaml` |
| 3.7 | Feasibility is documented before the full experiments | **Met** | `benchmark.csv` |
| 3.8 | The parameterisation of M4 is validated | **Met** | `recovery.csv`, `sbc.csv` |
| 3.9 | Forecasts include posterior uncertainty, without leakage | **Met** | `test-bayes.R`, `test_phase3.py`; targets are kept in a file the fits never read |
| 3.10 | Models are compared on the same observations | **Met** | `cv_differences.csv`; M5 against M4 on equal training patients in `cv_subset_differences.csv` |
| 3.11 | Failed convergence and weak identifiability are disclosed | **Met** | [Report](PHASE_3_REPORT.md), sections 8, 16 and 19 |
| 3.12 | Existing production results are unchanged | **Met** | `git diff c3c1844 -- results/phase2 results/phase4a results/phase6a results/report` is empty |
| 3.13 | Results are reproducible | **Met** on one machine; not tested on Windows or macOS | `manifest.json`; Stan job in CI |
| 3.14 | No protected outcome was opened | **Met** | No `governance/` folder; gate closed |
| 3.15 | No patient-level information is committed | **Met** | Checked before each commit |

M5, M6 and GRAPE: **M5 completed but not validated; M6 failed its feasibility test and is deferred; GRAPE completed.**

## Phase 4A

**Conditionally accepted** by the owner on 24 December 2026 (UTC). Criteria 4A.5 to 4A.11 were added when the phase was authorised. Tables are in `results/phase4a/`.

| ID | Criterion | Result | Evidence |
|---|---|---|---|
| 4A.1 | All three E1 estimands are reported together, with patient-level bootstrap intervals | **Met** | `estimates.csv`; `test_phase4a_run.py` |
| 4A.2 | On simulated data with known baseline confounding, the estimate of β\* is unbiased within 2 Monte Carlo standard errors | **Met by the amended estimator** (1.1). The original simplification order **failed** (16.5) and was replaced under plan amendment 1 before any real fit | `validation_gate.json`, `validation_recovery.csv` |
| 4A.3 | Results without floor-affected eyes are shown | **Met** | `estimates.csv` |
| 4A.4 | The report says the association is not causal and that repeated OCT in patients was not tested | **Met** | [Report](PHASE_4A_REPORT.md) |
| 4A.5 | Precision is assessed before real outcomes are fitted | **Met**, commit `f7c8495`. The assumed slope variance proved too small | `precision.csv` |
| 4A.6 | Every interpreted estimate has a clear estimand | **Met** | [Specification](PHASE_4A_SPECIFICATION.md), section 3 |
| 4A.7 | Model failures are recorded | **Met** | `model_attempts.csv`, `bootstrap_stability.csv` |
| 4A.8 | Missing-data limits and sensitivity are reported | **Met** | `imputation.csv` |
| 4A.9 | Leakage and statistical tests pass | **Met** | Report, section 18 |
| 4A.10 | Results are reproducible | **Met** on Linux; not rerun on the owner's computers | Report, section 23 |
| 4A.11 | Protected UWHVF outcomes remain unopened | **Met** | Gate closed; no access log |

## Initial integrated report

**Awaiting the owner's review.** These are the owner's 15 conditions.

| # | Criterion | Result | Evidence |
|---|---|---|---|
| R1 | All numerical results trace to verified aggregates | **Met** | [`claims.csv`](../results/report/claims.csv); `ophthastat report --check`; `test_report.py` |
| R2 | Real, synthetic and simulated evidence are clearly separated | **Met** | [Report](INITIAL_RESEARCH_REPORT.md), sections 3.1 to 3.4 and the evidence table |
| R3 | The RNFL section presents all three estimands | **Met** | Report, section 3.2 |
| R4 | Instability and undercoverage are disclosed | **Met** | Abstract, sections 3.2, 3.3 and 5 |
| R5 | The failed original estimator is documented | **Met** | Sections 2.6 and 3.3 |
| R6 | Forecasting is labelled development cross-validation | **Met** | Section 3.1 |
| R7 | Hypothetical effects are labelled | **Met** | Section 3.4 and every trial figure |
| R8 | Failed simulations and negative findings are preserved | **Met** | Sections 3.3 and 3.4 |
| R9 | References are checked and unavailable checks recorded | **Met**; one correction could not be opened | Report appendix; [references](REFERENCES.md) |
| R10 | Figures and tables reproduce programmatically | **Met** | `ophthastat report`; Quarto templates in `report/` |
| R11 | Smoke tests cannot overwrite production results | **Met** | `test_outputs.py` and the run tests of each phase |
| R12 | Resume statements have traceable evidence | **Met** | [Portfolio](PORTFOLIO_SUMMARY.md), last section |
| R13 | No protected outcomes are accessed | **Met** | Gate closed; no access log; the report runs without any data folder |
| R14 | No patient-level data are committed | **Met** | Aggregates only; checked before the push |
| R15 | The repository remains private | **Met** | Checked on GitHub, 24 December 2026 |

## Initial research report

1. Every number comes from `results/`.
2. Patient data, synthetic verification and simulation have separate headings.
3. Cross-validated results are labelled as development results, and the report says that no confirmatory test has been run.

## Phase 4B

**Conditionally accepted by the owner on 26 December 2026** (documentation review). Completed at commit `ceb7194`: [closure](PHASE_4B_CLOSURE.md). Synthetic data only, not clinical evidence. Tables are in `results/phase4b/`. The first three criteria were planned; the others come from the owner's authorisation.

| # | Criterion | Result | Evidence |
|---|---|---|---|
| 4B.1 | The joint model is compared with a pooled field-only model | **Met** | `gains.csv`, `lei_gains.csv` |
| 4B.2 | With no built-in link, the joint model shows no false gain beyond Monte Carlo error | **Met**: slightly worse in all four controls without shared information | `zero_link_controls.csv` |
| 4B.3 | Every output is labelled synthetic and "not clinical evidence" | **Met** | `test_phase4b.py`; figures |
| 4B.4 | Provenance of the synthetic data is verified | **Met**, 14 files | `source_files.csv` |
| 4B.5 | All three comparisons are reported (A, B, C) | **Met** | [Report](PHASE_4B_REPORT.md), section 9 |
| 4B.6 | Parameter recovery is documented | **Met**: 338 of 372 checks pass, 34 are flagged and shown | `recovery.csv` |
| 4B.7 | The zero-link scenario is validated | **Met**, also with LEI-SFD's scans dealt out again | `lei_broken_link.csv` |
| 4B.8 | Sensitivity to correlated error is evaluated | **Met** | Report, section 11 |
| 4B.9 | Models are compared on identical eligible observations | **Met** | `test_phase4b.py` |
| 4B.10 | Failed fits and scenarios stay visible | **Met** | `fits.csv`; report, section 13 |
| 4B.11 | No claim of clinical validation | **Met** | Report, sections 1 and 19 |
| 4B.12 | No additional protected access | **Met** | Access log unchanged |
| 4B.13 | Earlier results are unchanged | **Met**, 319 checksums | `test_results_unchanged.py` |
| 4B.14 | Computing limits are documented | **Met** | Report, section 14 |
| 4B.15 | No individual-level production records in Git | **Met**: tables and figures hold averages of groups | `results/phase4b/` |
| 4B.16 | Results reproduce from documented commands | **Met on Linux**. Windows and macOS untested | Report, section 18 |

## Phase 5

**Conditionally accepted by the owner on 24 December 2026** (documentation review). Completed at commit `96b6fa5`. Criteria 5.5 to 5.15 were added when the phase was authorised. Tables are in `results/phase5/`.

| ID | Criterion | Result | Evidence |
|---|---|---|---|
| 5.1 | Predictors predate outcomes | **Met** | `test_risk_inputs.py` |
| 5.2 | Negative controls are consistent with no signal | **Met**: mean R² −0.005, mean AUROC 0.46 for H3 | `negative_controls.csv` |
| 5.3 | Calibration is reported beside discrimination and accuracy | **Met** | `performance.csv`, `classification.csv`, `calibration_groups.csv` |
| 5.4 | H3 is frozen | **Met**, commit `2439229` | [Frozen specifications](FROZEN_HYPOTHESES.md); `test_frozen_manifest.py` |
| 5.5 | Protected outcomes remain unopened | **Met** | Gate closed; no `governance/` folder |
| 5.6 | All models use the same validation observations | **Met** | `joined` in `phase5_tables.py` stops otherwise; `test_phase5_run.py` |
| 5.7 | The comparator is built inside each training fold | **Met** | `test_phase5_run.py` |
| 5.8 | Outcome uncertainty is evaluated | **Met** | `reliability.csv`, `label_stability.csv`, `halves.csv` |
| 5.9 | Continuous prediction stays primary | **Met** | [Report](PHASE_5_REPORT.md), sections 1 and 11 |
| 5.10 | Classification uses the threshold set in advance | **Met**: −1.0 dB/year | `config/risk_models.yaml` |
| 5.11 | Enrichment inputs reflect the accuracy found | **Met** | `enrichment_inputs.json` |
| 5.12 | Failures are disclosed | **Met** | Report, section 18 |
| 5.13 | Earlier production results are unchanged | **Met** | `git diff bdddcec -- results/phase2 results/phase3 results/phase4a results/phase6a results/report` is empty |
| 5.14 | No patient-level information is committed | **Met** | Checked before each commit |
| 5.15 | Results reproduce from documented commands | **Met** on one Linux machine. GitHub's checks did not start, so Windows and macOS are untested | Report, sections 22 and 26 |

## Phase C0

**Conditionally accepted on 24 December 2026.** Evidence is in the [rehearsal report](PROTECTED_REHEARSAL_REPORT.md) and `results/rehearsal/`.

| ID | Criterion | Result | Evidence |
|---|---|---|---|
| C0.1 | All three hypotheses are unchanged | **Met** | `test_frozen_manifest.py` |
| C0.2 | The evaluation command exists | **Met** | `ophthastat confirm run` |
| C0.3 | Frozen checksums match | **Met**, 15 files | `ophthastat confirm preflight` |
| C0.4 | Development model files are verified | **Met** | `config/protected_execution_manifest.yaml` |
| C0.5 | The end-to-end rehearsal passes | **Met**, 15 scenarios in 29 cases | `scenarios.csv` |
| C0.6 | Statistics match independent references | **Met** | `rehearsal.json`; `test_confirmatory.py` |
| C0.7 | Multiplicity handling is verified | **Met**, with one warning about skewed gains | `multiplicity.csv`; report, section 9 |
| C0.8 | Failure handling is tested | **Met** | Scenarios 8, 9 and 15; `test_protected_gate.py` |
| C0.9 | Temporal leakage tests pass | **Met** | Scenario 12; `test_protected_gate.py` |
| C0.10 | The gate refuses real access | **Met** | `test_looking_at_the_real_gate_changes_nothing`; 12 of 14 checks before approval |
| C0.11 | No protected outcome was opened for evaluation | **Met** | No `governance/` folder; report, section 14 |
| C0.12 | No `confirm-v1` tag exists | **Met** | Preflight at `ff8a1e7`: 12 of 14 |
| C0.13 | CI limits and local checks are documented | **Met** | Report, section 4 |
| C0.14 | Earlier production results are unchanged | **Met** | `git diff 96b6fa5 -- results` shows only `results/rehearsal/` |
| C0.15 | Instructions for the real run are ready | **Met** | Report, section 16 |

## Final checks before the protected run

**Done; the owner then approved Phase C1.** V.9 describes the state before the run. Evidence is in the [readiness report](PROTECTED_EXECUTION_READINESS.md).

| ID | Criterion | Result | Evidence |
|---|---|---|---|
| V.1 | Frozen specifications, split, thresholds and models are unchanged | **Met** | `test_frozen_manifest.py`; `confirm preflight` |
| V.2 | Diagnostics and their interpretation are specified before their code | **Met**, `2a05859` | [Specification](GAIN_DIAGNOSTICS_SPECIFICATION.md) |
| V.3 | Diagnostics cannot change a decision or stop a run | **Met** | `test_gain_diagnostics.py`; rehearsal scenario 16 |
| V.4 | Diagnostics are validated on development and made-up data | **Met** | `results/rehearsal/diagnostics.json` |
| V.5 | Earlier use of protected data is audited and worded correctly | **Met** | [Audit](PROTECTED_DATA_AUDIT.md) |
| V.6 | Simultaneous starts give one run | **Met after a fix** | `test_single_run.py`; rehearsal scenario 17 |
| V.7 | The rehearsal passes again with the final code | **Met**, 17 scenarios in 31 cases | `rehearsal.json` |
| V.8 | The execution environment is verified | **Met** | Readiness report, section 6 |
| V.9 | The gate is closed, with no tag, access log or protected result | **Met** | Preflight at `ff8a1e7`: 12 of 14 |

## Phase C1: the protected run

**Accepted by the owner at documentation-review level on 25 December 2026** ([closure](PHASE_C1_CLOSURE.md)). Result: [REPORT.md](../results/confirmatory/REPORT.md).

| ID | Criterion | Result | Evidence |
|---|---|---|---|
| C1.1 | The owner's approval is committed before the run | **Met** | `c427c13` |
| C1.2 | All 14 gate checks hold at the start | **Met** | Log event `granted` |
| C1.3 | Predictions are sealed before outcomes are opened | **Met** | `governance/protected_access_log.jsonl` |
| C1.4 | Exactly one run | **Met** | `test_protected_outcomes_were_opened_by_one_approved_run_only` |
| C1.5 | All three results are released together, unchanged | **Met** | Checksums in `results/confirmatory/manifest.json` |
| C1.6 | No patient-level data in Git | **Met** | `test_no_patient_identifiers_in_published_results` |

## Protected run

1. H1, H2 and H3 specifications are frozen, and the owner's approval is recorded, before anything is opened.
2. A rehearsal on synthetic data succeeds with the same command.
3. The access log shows exactly one granted entry.
4. All three results are released together with Holm-adjusted decisions.

## Phase 6A

**Conditionally accepted by the owner on 23 December 2026, after a review of the documentation.** Completion commit `1269633`; all five CI jobs passed. Tables are in `results/phase6a/`.

Planned criteria:

| # | Criterion | Result | Evidence |
|---|---|---|---|
| 6A.1 | Type I error is within 4.5% to 5.5%, or the method is flagged | **Met**; one event result was outside once and inside on recheck | `type_i_error.csv` |
| 6A.2 | Simulated power agrees with the closed form within 3 Monte Carlo standard errors where the formula applies | **Met**, 48 of 48 | `closed_form_power.csv` |
| 6A.3 | At least one published result with full inputs is reproduced, or the failure is explained | **Met**, 12 of 12 detectable differences | `published_proudfoot.csv` |
| 6A.4 | Selection and baseline measurements are separate in every enrichment design | **Not applicable**; belongs to Phase 6B | |
| 6A.5 | Screened, randomised, tests and duration appear together | **Met**; screening is marked "not modelled", because no selection is applied | `sample_size.csv` |
| 6A.6 | Every table and figure carries the hypothetical-effect label | **Met** | `label` column; figure footers; test in `test_phase6a_run.py` |

The owner's conditions:

| # | Condition | Result | Evidence |
|---|---|---|---|
| 6A.7 | Data generation is validated against known parameters | **Met**, 35 of 36; the exception is explained | `recovery.csv`, `slope_formulas.csv` |
| 6A.8 | Null scenarios are correct | **Met** | `test_trial_simulator.py`; `type_i_error.csv` |
| 6A.9 | Type I error is evaluated before power | **Met**; the order is fixed in the code | `phase6a.py`; run times in `manifest.json` |
| 6A.10 | Analytical and simulated results are compared | **Met** | As 6A.2, and `known_sample_sizes.csv` |
| 6A.11 | A published result is reproduced, or limits are documented | **Met**; three other sources are only partly checkable | [Report](PHASE_6A_REPORT.md), section 10 |
| 6A.12 | Estimator bias and coverage are evaluated | **Met**; bias is large in some designs, and reported | `estimation.csv` |
| 6A.13 | Sample sizes include Monte Carlo uncertainty | **Met** | `sample_size.csv`, `sample_size_checks.csv` |
| 6A.14 | Sensitivity to measurement variability is shown | **Met** | [Results](PHASE_6A_RESULTS.md) |
| 6A.15 | Exam burden is reported with enrolment and duration | **Met** | [Results](PHASE_6A_RESULTS.md), visit schedules |
| 6A.16 | Failed fits are accounted for | **Met** | `failed` and `singular` columns; `manifest.json` |
| 6A.17 | Parallel execution is deterministic | **Met** | `test_workers_do_not_change_results` |
| 6A.18 | Protected outcomes are unopened | **Met** | Gate closed until Phase C1; no access log before it |
| 6A.19 | No simulated efficacy is presented as clinical evidence | **Met**, subject to the owner's review | [Report](PHASE_6A_REPORT.md) |

## Phase 6B

**Conditionally accepted by the owner at documentation-review level, 26 December 2026** ([closure](PHASE_6B_CLOSURE.md)). Tables are in `results/phase6b/`.

Planned criteria:

| # | Criterion | Result | Evidence |
|---|---|---|---|
| 6B.1 | Type I error is within 4.5% to 5.5%, or the method is flagged | **Met**; the mixed model is **flagged** in 4 designs, all with more dropout of treated fast progressors | `type_i_error.csv` |
| 6B.2 | Simulated power agrees with the closed form within 3 Monte Carlo standard errors where the formula applies | **Met with a note**: 9 of 10 at first; the tenth agreed on repeat | `validation.csv`, `rechecks.csv` |
| 6B.3 | Selection and baseline measurements are separate in every enrichment design | **Met** | `test_enrichment.py`; `validation.csv`, part "separation" |
| 6B.4 | Screened, randomised, tests and duration appear together | **Met** | `sample_size.csv`; test in `test_phase6b_run.py` |
| 6B.5 | Every table and figure carries the hypothetical-effect label | **Met** | `label` column; figure footers; test |

The owner's conditions:

| # | Condition | Result | Evidence |
|---|---|---|---|
| 6B.6 | Prediction scenarios reflect the weak accuracy observed | **Met**: 0.039 simulated for 0.038 | `signal_accuracy.csv` |
| 6B.7 | Screening and randomised baseline measurements are separate | **Met** | As 6B.3; `baseline_reuse.csv` |
| 6B.8 | Null prediction produces no systematic enrichment | **Met**, 26 of 26 controls | `validation.csv` |
| 6B.9 | Screening burden is reported with randomised enrolment | **Met after a correction**: the risk score's second field was missing at first | `two_field_screening.csv`; [specification](PHASE_6B_SPECIFICATION.md), 1.2 |
| 6B.10 | Treatment-policy and missing-data assumptions are explicit | **Met** | Specification, sections 8 and 11 |
| 6B.11 | Informative dropout is evaluated | **Met** | `estimation.csv`, `flagged_direction.csv` |
| 6B.12 | Partial-null multiplicity is investigated | **Met**; one setting of 84 fails and is kept | `endpoint_multiplicity.csv` |
| 6B.13 | Clustered schedule robustness is evaluated | **Met** | `schedules.csv` |
| 6B.14 | Statistical failures are retained | **Met** | [Report](PHASE_6B_REPORT.md), section 20 |
| 6B.15 | All effects are labelled hypothetical | **Met** | As 6B.5 |
| 6B.16 | Production results remain unchanged | **Met**: same checksum over all other results before and after | [Report](PHASE_6B_REPORT.md), section 22 |
| 6B.17 | No patient-level protected outcomes are accessed | **Met** | `patient_level_data_read: none` in `manifest.json` |
| 6B.18 | The confirmatory evaluation is not rerun | **Met** | One granted entry in the access log; test |
| 6B.19 | All numerical results reproduce from documented commands | **Met on Linux**: seeded streams, same result for any number of processes. Windows and macOS untested | `test_phase6b_run.py`; report, section 25 |

## Phase 7

**Conditionally accepted by the owner on 26 December 2026** (documentation review). Completed at commit `59ee489`: [closure](PHASE_7_CLOSURE.md). Tables are in `results/phase7/`.

The first three were planned; all come from the owner's authorisation.

| # | Criterion | Result | Evidence |
|---|---|---|---|
| 7.1 | R1 to R6 are complete, or an omission is justified | **Met**: complete except H2 in R1 and R4, which would need M4 refitted | [Report](PHASE_7_REPORT.md), sections 4 to 10 |
| 7.2 | Every major conclusion is classified | **Met**, 24 of 24, by rules fixed beforehand | `conclusions.csv`; [register](CONCLUSION_ROBUSTNESS_REGISTER.md) |
| 7.3 | No conclusion is omitted because it changes | **Met**; the register shows every label, reversed ones included | Register; `test_sensitivity_methods.py` checks the list |
| 7.4 | New methods are validated on synthetic data before use | **Met with a note**: weighting for visit timing failed and is shown but not counted | `validation.csv`, `rnfl_simex_validation.csv` |
| 7.5 | Assumptions about values missing not at random are explicit | **Met** | `r1_*.csv`; delta rows of `trial_dropout.csv` |
| 7.6 | Informative visit timing is evaluated | **Met** | `r3_*.csv` |
| 7.7 | RNFL measurement error and covariance uncertainty are addressed | **Met**; the error size is assumed, because no repeated scan exists | `rnfl_*.csv` |
| 7.8 | Uncertainty in enrichment accuracy is evaluated | **Met** | `enrichment_*.csv` |
| 7.9 | Persistent noise between screening and baseline is evaluated | **Met** | `gap.csv` |
| 7.10 | Failed or unstable methods stay visible | **Met** | Report, section 17 |
| 7.11 | Confirmatory results are unchanged | **Met** | Checksums; `test_results_unchanged.py` |
| 7.12 | No additional protected evaluation takes place | **Met** | One granted entry in the access log; the gate refuses |
| 7.13 | Checksums of earlier production results are unchanged | **Met** | Report, section 22 |
| 7.14 | Results reproduce from documented commands | **Met on Linux**. Windows and macOS untested | Report, section 24 |
| 7.15 | Patient-level outputs stay outside Git | **Met** | `artifacts/` is ignored by Git; `test_phase7_run.py` |

## Phase 8

**Conditionally accepted by the owner on 27 December 2026** (documentation review): [closure](PHASE_8_CLOSURE.md), [report](PHASE_8_REPORT.md). The criteria come from the owner's authorisation; the three earlier ones (audience recorded, values compared by a test, no patient input) are included in them and in the [specification](DASHBOARD_SPECIFICATION.md).

| # | Criterion | Result | Evidence |
|---|---|---|---|
| 8.1 | A static dashboard builds | **Met** | `npm run build`; [testing](dashboard/TESTING.md) |
| 8.2 | The principal findings are represented accurately | **Met** | [Report](PHASE_8_REPORT.md), section 7 |
| 8.3 | Every displayed value comes from existing aggregate outputs | **Met** | [Provenance](dashboard/DATA_PROVENANCE.md); `test_dashboard_export.py` |
| 8.4 | Confirmatory decisions are unchanged | **Met** | Compared with `result.json` in two test suites |
| 8.5 | Simulated scenarios are labelled hypothetical | **Met** | Label on every section, chart and design; browser tests |
| 8.6 | Real and synthetic results are separated | **Met** | Own section and label; [specification](DASHBOARD_SPECIFICATION.md), section 4 |
| 8.7 | Trial filters expose only available scenarios | **Met** | `explorer.test.ts`, `site.spec.ts` |
| 8.8 | Failed methods stay visible | **Met** | Forecasting, trial and robustness pages; tests |
| 8.9 | All 24 robustness conclusions are included | **Met**: 7, 10, 5 and 2 | Tests of export and page |
| 8.10 | Desktop and mobile layouts are verified | **Met** in emulated sizes; no real phone | [Testing](dashboard/TESTING.md); [screenshots](dashboard/screenshots) |
| 8.11 | Frontend tests pass | **Met locally**: 50 and 105 tests. No hosted run | [Testing](dashboard/TESTING.md) |
| 8.12 | No patient-level information is included | **Met** | Allow-list, field test and scan of the built site |
| 8.13 | Production results are unchanged | **Met** | Checksums; `test_results_unchanged.py` |
| 8.14 | No protected evaluation is rerun | **Met** | One granted entry in the access log; the gate refuses |
| 8.15 | Free static deployment is prepared, not activated | **Met**; the prepared settings have never run at a host | [Deployment](dashboard/DEPLOYMENT.md) |

## Phase 9

**Conditionally accepted by the owner on 27 December 2026** (documentation review). Completed at commit `9341123`: [closure](PHASE_9_CLOSURE.md). Criteria 9.5 to 9.19 were set when the phase was authorised; 9.1 to 9.4 are the earlier ones.

| # | Criterion | Result | Evidence |
|---|---|---|---|
| 9.1 | The report rebuilds from raw data on the second machine within tolerance | **Partly met.** Data and cohorts are exact on Windows. Phases 2, 4B, 5, 6A and 6B agree except for 37 cells of simulated data. Phases 3, 4A and 7 were not rebuilt in full | [Reproducibility audit](REPRODUCIBILITY_AUDIT.md) |
| 9.2 | Every number traces to a file in `results/` | **Met** | [Register](CLAIM_EVIDENCE_REGISTER.md); `ophthastat final --check` |
| 9.3 | All plan deviations and failed models are listed | **Met** | [Audit](FINAL_REPORT_AUDIT.md), section 11; [supplement](SCIENTIFIC_SUPPLEMENT.md), section 7 |
| 9.4 | TRIPOD+AI and ADEMP items are completed | **Partly met.** ADEMP is followed in the report. The TRIPOD+AI checklist was not filled in | Report, section 2.16 |
| 9.5 | All completed phases are represented accurately | **Met** | [Report](FINAL_RESEARCH_REPORT.md), sections 3 to 9 |
| 9.6 | Official confirmatory results are unchanged | **Met** | Checksums; `test_results_unchanged.py`; four-decimal values compared in `test_final_report.py` |
| 9.7 | Every numerical claim is traceable | **Met**: 271 quoted, 411 defined | [Register](CLAIM_EVIDENCE_REGISTER.md) |
| 9.8 | Negative findings and failed models stay visible | **Met** | Report, sections 4, 6, 8.3 and 9; supplement, section 7 |
| 9.9 | Clinical, synthetic and hypothetical evidence are separated | **Met** | Each results section and figure names its evidence type |
| 9.10 | References are verified or marked unresolved | **Met**: 52 checked; the text of three published corrections could not be opened | [Checks](../report/final_reference_checks.csv) |
| 9.11 | The final report renders | **Met**: Markdown, HTML and PDF (20 pages) | `docs/FINAL_RESEARCH_REPORT.*` |
| 9.12 | The brief is readable and accurate | **Met**: 2 pages, 3 figures | [Brief](FINAL_RESEARCH_BRIEF.pdf) |
| 9.13 | Resume claims are backed by evidence | **Met** | [Portfolio](FINAL_PORTFOLIO_SUMMARY.md), last section; register |
| 9.14 | Second-machine reproduction as far as feasible, gaps disclosed | **Met** | [Reproducibility audit](REPRODUCIBILITY_AUDIT.md) |
| 9.15 | Existing production artifacts are unchanged | **Met**: 347 checksums | `test_results_unchanged.py` |
| 9.16 | No protected evaluation is rerun | **Met** | Access log unchanged; the gate refuses |
| 9.17 | No patient-level data are committed | **Met** | [Release audit](PUBLIC_RELEASE_READINESS.md) |
| 9.18 | Blockers of a public release are documented | **Met**: six | [Release audit](PUBLIC_RELEASE_READINESS.md) |
| 9.19 | All automated consistency checks pass | **Met** | `ophthastat final --check`, `ophthastat report --check`, `test_final_report.py` |

## Phase 10

From the owner's authorisation of 27 December 2026. State at the release: [report](PHASE_10_REPORT.md).

| # | Criterion | Result | Evidence |
|---|---|---|---|
| 10.1 | All planned research phases remain documented | **Met** | [Index](INDEX.md), [roadmap](IMPLEMENTATION_ROADMAP.md) |
| 10.2 | Official confirmatory results are unchanged | **Met** | Checksums; [security audit](FINAL_SECURITY_AUDIT.md) |
| 10.3 | Final privacy approval is recorded | **Met** | [Privacy audit](FINAL_PRIVACY_AUDIT.md), 27 December 2026 |
| 10.4 | Licensing is complete | **Met** | MIT for code, CC BY 4.0 for documents, both approved |
| 10.5 | Author attribution is accurate | **Met** | Documents, website, metadata |
| 10.6 | Patient-data and credential scans pass | **Met** | [Security audit](FINAL_SECURITY_AUDIT.md) |
| 10.7 | Confirmatory execution provenance is preserved | **Met**; `confirm-v1` is on GitHub at the execution commit | [Security audit](FINAL_SECURITY_AUDIT.md) |
| 10.8 | Statistical results remain traceable | **Met** | [Claim register](CLAIM_EVIDENCE_REGISTER.md); `ophthastat final --check` |
| 10.9 | The website builds for production | **Met** | [Testing](dashboard/TESTING.md) |
| 10.10 | Automated tests are documented | **Met** | [Report](PHASE_10_REPORT.md) |
| 10.11 | Public GitHub access is verified | **Met** | Cloned without signing in, 29 December 2026 |
| 10.12 | The Vercel deployment is verified | **Met** | [ophthastat.vercel.app](https://ophthastat.vercel.app); [report](PHASE_10_REPORT.md) |
| 10.13 | All seven live pages work | **Met** | 115 browser tests at the public address |
| 10.14 | Approved documents are accessible | **Met** | Same tests; [inventory](PUBLICATION_INVENTORY.md) |
| 10.15 | Search indexing is disabled on the website | **Met** | Header, page and `robots.txt` read at the public address |
| 10.16 | Hosting stays on the free plan | **Met** | Vercel reports the plan Hobby, 0 USD a month |
| 10.17 | Scientific and reproducibility limits remain visible | **Met** | README, report, website |
| 10.18 | The v1.0.0 release exists | **Met** when this file is read at the tag `v1.0.0` | [Release](https://github.com/srthota11-byte/ophthastat/releases/tag/v1.0.0) |
| 10.19 | Public portfolio links are recorded | **Met** | [Portfolio](FINAL_PORTFOLIO_SUMMARY.md) |
| 10.20 | No additional statistical research was started | **Met** | No result file changed |
