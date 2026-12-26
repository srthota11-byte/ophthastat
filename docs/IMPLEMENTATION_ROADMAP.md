# Implementation roadmap

Updated 26 December 2026. **A phase starts only after the project owner authorises it.** Pass and fail conditions are in [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md).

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
| 11 | 7 | Robustness and sensitivity analysis | **Authorised 26 December 2026, under way.** Moved ahead of 4B by the owner |
| 12 | 4B | Joint model on **synthetic** data | Not authorised |
| 13 | 9 | Full report and reproducibility audit | Not authorised |
| 14 | 8, 10 | Dashboard and public release | Optional |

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
| F3 | Heteroscedastic and heavy-tailed errors | Noise grows with damage, and residuals have heavy tails. Phase 3: M5 evens out coverage but is not validated. A better noise curve is open | 3, open |
| F4 | Visit effects shared by the two eyes | Same-day residuals correlate at 0.36. Phase 3: a shared term of 0.93 dB explains part of it, in a model that fails other checks | 3, open |
| F5 | Informative visit timing | Exams come sooner after worsening | 3, 7 |
| F6 | RNFL measurement error | One RNFL value per eye, treated as exact | 3 or 7 |
| F7 | Bootstrap intervals that cover too rarely | 92% to 93% in place of 95% for the primary RNFL estimate | 3 or 7 |
| F8 | Synthetic joint structural-functional modelling | No open data with repeated OCT and fields | 4B |
| F9 | Patient enrichment | Depends on how well fast progressors can be recognised. Phase 5: poorly (R² 0.04, AUROC 0.65), and hardly at all in eyes with more damage. Phase 6B: a smaller trial, but no fewer examinations, and only if the effect is proportional | Done, 6B |
| F10 | Informative dropout, and dropout that differs between arms | The mixed model is biased by the first; the second was not simulated. Phase 6B: confirmed for both, and slightly worse under enrichment. The mixed model then finds effects of an inactive drug in 11% to 14% of trials | 6B; a sensitivity method is open, 7 |
| F11 | Multiplicity when only one of two endpoints responds | Phase 6B: Hochberg, Holm and closed testing hold in 83 of 84 settings; informative dropout breaks the endpoint's own test in one | Done, 6B |
| F12 | Nonlinear progression with clustered schedules | Phase 6B: clustering kept its advantage in 35 of 36 comparisons, none harmful; more bias with delayed effects and informative dropout | Done, 6B |
| F14 | Predictors that H3 lacks | Eye pressure, corneal thickness, OCT and treatment are not in the UWHVF | Needs other data |
| F15 | Coefficient intervals when noise grows with damage | Too narrow for MTD and PSD in simulation; predictions are unaffected | 7 |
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

- **Work:** R1 to R6; direction across datasets; review of claims.
- **Simulator questions left open by Phase 6A.** Phase 6B answered 1 and 2 for its settings and studied 3 to 5. Still open: a method for 3 and 4 that states its assumption:
  1. combined endpoint procedures when only one endpoint responds;
  2. clustered exams with persistent noise and curved progression;
  3. informative dropout and other estimators;
  4. dropout that differs between arms;
  5. sample-size intervals cover simulation error only, not uncertainty in the clinical assumptions.
- **Limitations:** conclusions that changed.

## Phase 9: full report and audit

- **Work:** full Quarto report; rebuild from raw data on a second machine; check every claim against its result.

## Phases 8 and 10 (optional)

- A viewer of finished results, only for a named audience, with no patient input.
- Public release: licence, citation file, licence check of every file, retraction check of references. Needs separate authorisation.

## Dependencies

- Phases 2, 6A and 4A depend only on Phase 1.
- If **H1 fails**, report it. Simpler models become the default.
- If **M4 does not converge**, H2 enters the family with p = 1.
- If **H3 fails**, enrichment is simulated with the poor accuracy found.
