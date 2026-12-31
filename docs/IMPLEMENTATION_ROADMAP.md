# Implementation roadmap

Updated 27 December 2026. **A phase starts only after the project owner authorises it.** Pass and fail conditions are in [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md).

## Order of work

| Step | Phase | Goal | Status |
|---|---|---|---|
| 1 | 0 | Research, audit, plan | Conditionally accepted |
| 2 | 1 | Data foundation and frozen plan | Conditionally accepted; closed in Phase 2 |
| 3 | 2 | Frequentist longitudinal models | Accepted |
| 4 | 6A | Core trial simulator and its validation | Conditionally accepted; completion commit `1269633`, CI passed |
| 5 | 4A | GRAPE baseline RNFL association | Conditionally accepted; completion commit `5701381`, CI passed |
| 6 | Report 1 | Initial research report | Accepted at documentation-review level, 24 December 2026; completion commit `c3c1844`, CI passed. Kept unchanged as a milestone |
| 7 | 3 | Bayesian hierarchical models | Conditionally accepted at documentation-review level, 24 December 2026; completion commit `bdddcec`, CI passed |
| 8 | 5 | Risk stratification | Conditionally accepted: [report](PHASE_5_REPORT.md). Moved ahead of 4B by the owner |
| 9 | C0, C1 | Protected evaluation of H1, H2 and H3: build, rehearse, one run | **Accepted** at documentation-review level, 25 December 2026; run at `c427c13`: [closure](PHASE_C1_CLOSURE.md) |
| 10 | 6B | Enrichment and advanced simulations | **Conditionally accepted** at documentation-review level, 26 December 2026; completion commit `d5b3c0d`: [closure](PHASE_6B_CLOSURE.md) |
| 11 | 7 | Robustness and sensitivity analysis | **Conditionally accepted** at documentation-review level, 26 December 2026; completion commit `59ee489`: [closure](PHASE_7_CLOSURE.md). Moved ahead of 4B by the owner |
| 12 | 4B | Joint model on **synthetic** data | **Conditionally accepted** at documentation-review level, 26 December 2026; completion commit `ceb7194`: [closure](PHASE_4B_CLOSURE.md) |
| 13 | 9 | Final report and reproducibility audit | **Conditionally accepted** at documentation-review level, 27 December 2026; completion commit `9341123`: [closure](PHASE_9_CLOSURE.md) |
| 14 | 8 | Dashboard | **Conditionally accepted** at documentation-review level, 27 December 2026; completion commit `3a2e5f5`: [closure](PHASE_8_CLOSURE.md) |
| 15 | 10 | Public release, the last phase | **Complete.** Version 1.0.0 was published on 29 December 2026: [report](PHASE_10_REPORT.md), [checklist](RELEASE_CHECKLIST.md). A correction followed on 31 December: [1.0.1](RELEASE_NOTES_v1.0.1.md) |

**Two consequences of this order**

- **The initial report has no confirmatory results.** It can show development cross-validation, the GRAPE estimate and validated simulations, each labelled. This keeps the protected test valid even if an application deadline comes first.
- **The protected run is its own step after Phase 5,** because all three specifications must be frozen first. They now are. Phase C0 built and rehearsed its command on made-up data. Phase C1, the run itself, was approved and done on 25 December 2026 (UTC).

## Phase 2: frequentist models

- **Work:** M0 to M3 and M7 on **development** patients; patient-grouped cross-validation; slope reliability; noise-ceiling range; gap-time model for informative visits.
- **Deliverables:** R model code, comparison table, diagnostics, estimate of the loss-difference SD and what it means for H1's power.
- **Tests:** parameter recovery; agreement with a second implementation; both eyes handled together.
- **Limitations:** singular fits, non-normal residuals, people who never return.

## Phase 6A: core simulator

- **Work:** simulator for S1 (endpoints) and S2 (schedules); validation against closed forms and published work; analysis models (S4).
- **Deliverables:** scenario files; Type I error and power tables with Monte Carlo error.
- **Tests:** correct Type I error under no effect; agreement with formulas; same results for any number of cores.
- **Limitations:** every effect is hypothetical.
- **Moved here from 6B** at the owner's request: dropout, learning, two eyes and combined endpoints.

## Phase 4A: GRAPE baseline RNFL

- **Work:** E1 with all three estimands; E2; floor and category sensitivity analyses.
- **Deliverables:** estimates with patient-level bootstrap intervals.
- **Tests:** β\* recovered from simulated data with known baseline confounding.
- **Limitations:** 128 patients; not causal; nothing about repeated OCT.

## Future research register

Recorded at the owner's request. Phase 3 has studied F1 to F4 in part. **The others have not started, and each needs separate authorisation.**

| # | Question | Why it is open | Likely phase |
|---|---|---|---|
| F1 | Bayesian regularisation of unstable covariance structures | 28.6% and 89.5% of the RNFL refits were singular. Phase 3: priors remove the singular fits and hardly change the estimates | Done, 3 |
| F2 | Skewed random slopes | Normal slopes understate the fastest decline. Phase 3: skew is clear, and the forecast gain is not | Done, 3; H2 waits for the protected run |
| F3 | Heteroscedastic and heavy-tailed errors | Noise grows with damage, and residuals have heavy tails. Phase 3: M5 evens out coverage but is not validated. Phase 7: a noise curve by level fits far better, hardly moves the average slope, and explains part of the skew | Done, 7; a joint model stays open |
| F4 | Visit effects shared by the two eyes | Same-day residuals correlate at 0.36. Phase 3: a shared term of 0.93 dB explains part of it, in a model that fails other checks. Phase 7: same-day noise is about half of the residual variance; conclusions hold | Done, 7 |
| F5 | Informative visit timing | Worse eyes return sooner, weakly. Phase 7: weighting changes little, but it failed its synthetic check; if visits follow unseen rates no method works | Done, 7 |
| F6 | RNFL measurement error | One RNFL value per eye, treated as exact. Phase 7: correction for assumed error sizes | Done, 7; needs repeated scans |
| F7 | Bootstrap intervals that cover too rarely | 92% to 93% in place of 95% for the primary RNFL estimate. Phase 7: calibrated intervals | Done, 7 |
| F8 | Synthetic joint structural-functional modelling | No open data with repeated OCT and fields. Phase 4B: scans add nothing measurable on LEI-SFD and at most 0.02 to 0.03 dB with a strong link | Done, 4B; real patients need new data |
| F9 | Patient enrichment | Depends on how well fast progressors can be recognised. Phase 5: poorly (R² 0.04, AUROC 0.65), and hardly at all in eyes with more damage. Phase 6B: a smaller trial, but no fewer examinations, and only if the effect is proportional | Done, 6B |
| F10 | Informative dropout, and dropout that differs between arms | The mixed model is biased by the first; the second was not simulated. Phase 6B: confirmed for both, and slightly worse under enrichment. The mixed model then finds effects of an inactive drug in 11% to 14% of trials | Done, 7: no estimator is safe under all patterns; the answer is an assumed loss after leaving and its tipping point |
| F11 | Multiplicity when only one of two endpoints responds | Phase 6B: Hochberg, Holm and closed testing hold in 83 of 84 settings; informative dropout breaks the endpoint's own test in one | Done, 6B |
| F12 | Nonlinear progression with clustered schedules | Phase 6B: clustering kept its advantage in 35 of 36 comparisons, none harmful; more bias with delayed effects and informative dropout | Done, 6B |
| F14 | Predictors that H3 lacks | Eye pressure, corneal thickness, OCT and treatment are not in the UWHVF | Needs other data |
| F15 | Coefficient intervals when noise grows with damage | Too narrow for MTD and PSD in simulation; predictions are unaffected. Phase 7: patient-clustered intervals cover 93% to 96% | Done, 7 |
| F16 | Learning in the first exams | Phase 7: the slope is steeper and later prediction looks better without the first two exams | New data |
| F17 | How long measurement noise persists | It decides what a wait between screening and baseline achieves. One exam a year can't show it | New data with dense exams |
| F18 | H2 with other noise models or missing targets | Needs M4 refitted (11.5 hours) and a validated noise model | Open |
| F19 | R4 to R6 on protected patients | Planned as descriptive in the SAP; opens patient-level protected data again | Separate authorisation |
| F13 | Protected confirmatory testing | One run, only after all three specifications are frozen | Protected run |

## Initial research report

- **Work:** Quarto report of Phases 1, 2, 6A and 4A, with patient data and simulation under separate headings.
- **Tests:** every number comes from `results/`; a statement of what was done with protected data ([audit](PROTECTED_DATA_AUDIT.md)).

## Phase 3: Bayesian models

- **Done, conditionally accepted.** See the [report](PHASE_3_REPORT.md). M3 and M4 converged and passed calibration in simulation. M5 is not validated, M6 failed its feasibility test, and GRAPE was completed.
- **H1 and H2 are frozen** at commit `9e72e4d`. H3 followed in Phase 5.

## Phase 4B: synthetic joint model

- **Work:** joint model on LEI-SFD against a pooled field-only model; repeat with correlated noise.
- **Tests:** recovery with zero and non-zero structure-function correlation.
- **Limitations:** a method check, not clinical evidence.
- **Conditionally accepted** by the owner on 26 December 2026 ([closure](PHASE_4B_CLOSURE.md)). See the [report](PHASE_4B_REPORT.md) and the [specification](PHASE_4B_SPECIFICATION.md). The joint model passes its zero-link controls and recovers a known link, but hardly improves forecasts over pooled fields. Noise that lasts between visits misleads it. This was the last modelling phase.

## Phase 5: risk stratification

- **Conditionally accepted** by the owner on 24 December 2026 (documentation review). See the [report](PHASE_5_REPORT.md). Baseline age, MTD and PSD predict later slopes a little (R² 0.038, 0.004 to 0.075; useful from 0.05).
- **H3 is frozen** at commit `2439229`, unchanged from the plan.

## Protected run

- **Phase C0, conditionally accepted; [final checks](PROTECTED_EXECUTION_READINESS.md) done:** command, gate, [rehearsal](PROTECTED_REHEARSAL_REPORT.md) on synthetic data, development model files, [power statement](POWER_STATEMENT.md).
- **Phase C1, accepted ([closure](PHASE_C1_CLOSURE.md)):** one approved run at `c427c13`, all three results released together ([result](../results/confirmatory/REPORT.md)). H1 supported, practical size uncertain; H2 and H3 not shown. No rerun is approved.
- **Limitations:** one clinic; people who returned.

## Phase 6B: enrichment

- **Conditionally accepted ([closure](PHASE_6B_CLOSURE.md)).** See the [report](PHASE_6B_REPORT.md) and the [specification](PHASE_6B_SPECIFICATION.md).
- **Result:** with Phase 5's accuracy and a proportional effect, 33% to 45% fewer patients are randomised and 5% to 28% more examinations are made. Without signal, nothing is gained.
- **Open for Phase 7:** a sensitivity analysis for dropout that depends on unseen values; the gap needed between screening and baseline when noise persists; learning during a run-in.

## Phase 7: robustness

- **Conditionally accepted** by the owner on 26 December 2026 ([closure](PHASE_7_CLOSURE.md)). See the [report](PHASE_7_REPORT.md), the [register](CONCLUSION_ROBUSTNESS_REGISTER.md) and the [specification](PHASE_7_SPECIFICATION.md).
- **Simulator questions left open by Phase 6A:**
  1. *One endpoint responds:* answered in Phase 6B; the one failing setting comes from a biased endpoint estimate, not from the correction.
  2. *Clustered exams:* answered in Phase 6B.
  3. *Informative dropout, other estimators:* four compared. Each fails somewhere.
  4. *Unequal dropout:* the mixed model fails if leaving follows unseen rates, two-stage slopes if it follows observed loss.
  5. *Uncertainty in clinical assumptions:* the trial size changes by more than 25% within plausible inputs, so it stays "sensitive".
- **Left out:** R4 to R6 on protected patients and a refit of M4 (specification, sections 9 and 10); learning during a run-in, which was not requested and stays open.

## Phase 9: full report and audit

- **Work:** final [report](FINAL_RESEARCH_REPORT.md), [supplement](SCIENTIFIC_SUPPLEMENT.md), [brief](FINAL_RESEARCH_BRIEF.md) and [portfolio](FINAL_PORTFOLIO_SUMMARY.md); a [register](CLAIM_EVIDENCE_REGISTER.md) of every quoted result; check of references; rebuild on a second machine; audit for a public release.
- **Conditionally accepted ([closure](PHASE_9_CLOSURE.md)).** What was rebuilt and what was not is in the [reproducibility audit](REPRODUCIBILITY_AUDIT.md). No model was added and no protected data were opened.
- **Not done:** the full Bayesian run on another machine and any rebuild on macOS. Hosted tests run since the public release.

## Phase 8: dashboard

- **Accepted.** A static site of finished results for recruiters and researchers, with no patient input: [report](PHASE_8_REPORT.md), [specification](DASHBOARD_SPECIFICATION.md).
- **Open:** a real phone, Safari and a screen reader.

## Phase 10: public release

- Attribution, licenses, citation, audits, website, release 1.0.0: [specification](PHASE_10_SPECIFICATION.md).
- **No phase follows.** After the release: corrections, security updates and hosting only. The register below lists questions for possible later studies, each needing its own authorisation.

## Dependencies

- Phases 2, 6A and 4A depend only on Phase 1.
- If **H1 fails**, report it. Simpler models become the default.
- If **M4 does not converge**, H2 enters the family with p = 1.
- If **H3 fails**, enrichment is simulated with the poor accuracy found.
