# Phase 5 specification: predicting later visual field slopes (H3)

> **Correction, 25 December 2026.** Where this document says that protected data or outcomes are "unopened", "not opened" or "sealed", read: protected measurements were processed for structural verification, but protected predictive performance and confirmatory results were not examined. See the [audit](PROTECTED_DATA_AUDIT.md). The text below is unchanged.

**Version 5.0, 24 December 2026. Committed before any later slope of the risk cohort was computed, summarised or fitted.** It fills in details that the frozen [statistical analysis plan](STATISTICAL_ANALYSIS_PLAN.md) (SAP 1.0) leaves open. Values are in [`config/risk_models.yaml`](../config/risk_models.yaml). The plan wins wherever the two differ.

**This is prognostic research.** It is not a diagnostic tool, not a treatment-response model and not clinically validated. Everything here is internal cross-validation on development patients. H3 is neither confirmed nor rejected by it.

## 1. Closure of Phase 3

| Item | State |
|---|---|
| Final commit | `bdddcec87072a34f79fa4476bf9a88acdadfc85a`; all 6 GitHub checks passed |
| Bayesian results, calibration results, and the M5 and M6 failures | Unchanged in `results/phase3`. No attempt is made to rescue those models |
| H1 and H2 | Frozen at `9e72e4d1d478e79191699fc75f1c6cd81238235b` |
| Plan and split | Tag `sap-v1.0` at `3eca4b5`; split hash `7cee8496…6637a` |
| Protected outcomes | Unopened; the gate is closed and no access log exists |

## 2. What was already known

- **From Phase 1:** cohort sizes, visit times, and the distributions of the three predictors.
- **From Phases 2 and 3, on the larger development rate cohort:** true slopes and true levels were almost uncorrelated (M3: 0.01 between patients, 0.12 between eyes). **So a strong effect of baseline MTD is not expected.** The mean slope is −0.14 (M3) or −0.17 (M4) dB/year; 9.9% of observed slopes were below −1.0 dB/year, but the models put 2 to 5% of true slopes there. Slopes of an eye are noisy, noise grows with damage, residuals of the two eyes move together, and exams come sooner after worsening. Those cohorts contain the risk cohort's patients.
- **Seen while writing this:** correlations among the predictors (MTD and PSD −0.78), between the eyes, and the later visit *times*. They set the synthetic data.
- **Not seen:** any slope over the later exams of this cohort, its distribution, the number of fast eyes, or any relation of an outcome to age, MTD or PSD here.

M5 forecasts are not evidence. The skew found by M4 is not treated as confirmed biology.

## 3. Cohort

The frozen risk cohort: the shared exam rules, mean MTD of the first two exams at or below −2.0 dB, then 4 or more later exams spanning 2.0 years or more. Verified from the pipeline: **456 patients and 769 eyes in development** (313 patients have both eyes), 205 and 337 protected, 661 and 1,106 in all. The run stops if the development numbers differ. Of each suspected repeated person, only the record number with the most exams is used, as before.

## 4. Predictors

| Predictor | Definition | Time of measurement |
|---|---|---|
| Age | At the eye's first retained exam | 0 |
| MTD | Mean of the first two retained exams (dB) | Second exam, the landmark |
| PSD | Mean of the same two exams (dB) | Second exam, the landmark |

No others are used in any model, including the benchmarks. Code refuses any other name, any measurement after the landmark, any outcome exam at or before it, and any precomputed slope. All three are recorded for every eye, so nothing is imputed; a missing value stops the run. Diagnosis, treatment, pressure and OCT are not in the UWHVF.

## 5. Outcome

**Least-squares slope of MTD (dB/year) on years, over every retained exam after the landmark.** The two baseline exams never enter it, so their noise cannot create a false link between baseline and slope. Follow-up length and number of later exams are never predictors.

It is a noisy estimate, not the true rate. **Fast** means a slope below −1.0 dB/year (SAP section 4). That line is not tuned.

## 6. Models

| Model | Role | Prediction for a new patient |
|---|---|---|
| **Training mean** | **Comparator of H3** | Mean of patient averages in the training folds |
| **H3** | **Confirmatory form.** `slope ~ age + MTD + PSD + (1 | patient)`, one row per eye, REML, `lme4` | Fixed effects only; the patient effect is unknown and has mean zero |
| MTD only | Simple clinical baseline | The same, with MTD alone |
| Ridge | Exploratory. Adds squares and products, which H3 cannot represent | Penalty from inner folds |
| Gradient boosting | The plan's single benchmark | Trees and leaves from inner folds; 10 settings |

- **Choice made here:** the plan says "development-set mean slope". Patients count equally in the loss, so the mean gives each patient equal weight. That is also the hardest constant to beat. The plain mean over eyes is a sensitivity check.
- **Predictive distribution of H3:** normal, with variance = patient variance + residual variance + uncertainty of the fixed effects.
- **Failures.** A fit that does not converge is tried once with the second optimiser. If both fail the fold fails, is reported, and H3 counts as not evaluable. A patient variance of zero is a valid fit and is counted. The patient term is never removed.
- **No neural networks and no automated search.**

**Probability of a fast slope.** H3, MTD only: normal predictive distribution at −1.0. Boosting: normal, with the SD of inner-fold errors. Two logistic regressions (three predictors; MTD only) model the binary outcome directly. The comparator is the training prevalence.

## 7. Cross-validation

Ten folds of patients, dealt by hash with a fixed seed, repeated five times. Repeat 1 is the main result; the rest show stability. Both eyes stay together. Every model predicts the same 769 eyes. Ridge and boosting are tuned on five patient folds **inside** each training set. Scaling for ridge, comparator, prevalence and cut-offs come from training patients only. Held-out outcomes are blanked before any model sees the data.

## 8. Performance

**Every score weights patients equally:** averaged over a patient's eyes, then over patients.

| Continuous | Definition |
|---|---|
| **Gain (H3)** | MSE of the training mean minus MSE of the model |
| **Out-of-sample R²** | 1 − MSE(model) / MSE(training mean). **Practical threshold: 0.05** |
| MSE, RMSE, MAE, bias | Bias is predicted minus observed |
| Calibration | Intercept and slope of observed on predicted, patient-weighted |
| Intervals | Coverage and width at 50, 80 and 95% |

| Fast slope (secondary) | Definition |
|---|---|
| Discrimination | AUROC and average precision |
| Accuracy of probabilities | Brier score, and its difference from the training prevalence |
| Calibration | Logistic intercept (slope fixed at 1) and slope; plots by fifths |
| At thresholds 5, 10 and 20%, and for the riskiest quarter by a training cut-off | Sensitivity, specificity, PPV, NPV |

**Uncertainty:** 95% percentile intervals from 10,000 resamples of whole patients, predictions fixed. Cross-validation folds share training data, so these intervals are approximate. No p-value is computed on development data. Overall accuracy is not reported.

**Power for the protected run** is worked out from the development spread of patient-level gains, for 205 patients, at a true R² of 0.05 and at the observed gain.

## 9. Outcome reliability

- **From the visit times and Phase 2's noise:** standard error of each slope, reliability by follow-up and number of exams, for noise SDs of 0.94, 1.5, 1.82 and 1.97 dB.
- **Fast labels:** how often an observed label would match the true one, simulated from M3 on the real visit times. Model-based, not a finding about patients.
- **From the data alone:** slopes and labels from odd against even later exams, in eyes with 8 or more. Regression to the mean: the fastest quarter by odd exams, seen again in even exams.
- **Noisy target:** MSE and R² by thirds of slope precision; H3 refitted with weights for precision.

R² is never divided by reliability.

## 10. Synthetic validation, before any real outcome

Random patients with known effects: 456 for training, 205 new ones for testing, visit patterns like the cohort's, noise partly shared by the eyes. Thirteen scenarios: signal explaining 0, 5, 15 and 40% of true slope variance; very similar eyes; rare fast progression; noise that grows with damage; visits that follow recent change (three times the strength found in Phase 2); low noise; and a curved effect that H3 cannot represent but boosting can. 1,000 data sets each for H3; 50 for the benchmarks in four scenarios.

**Gate. The real outcomes stay unused unless all hold:**

1. Weak, moderate, strong: bias of each coefficient within 3 Monte Carlo SEs; coverage of its 95% interval between 92.5 and 97.5%.
2. All no-signal scenarios: mean cross-validated R² and mean AUROC minus 0.5 not above zero by more than 3 Monte Carlo SEs.
3. The plan's test on 205 new patients rejects in 5% or fewer of the no-signal data sets.

They also show how good a perfect rule would look: the error left when the true slope, or the true effect of the predictors, is known.

## 11. Negative controls on real data

**Whole patients swap outcomes.** Those with two eyes swap pairs with each other; those with one eye likewise. So the link between the two eyes' outcomes, and every predictor, stays intact. Eyes are never shuffled singly. All folds, tuning and scoring are repeated: 1,000 shuffles for the mixed regressions, 100 for ridge and boosting. **Pass:** mean R² and mean AUROC minus 0.5 are not above zero by more than 3 Monte Carlo SEs. A failure is investigated and reported.

## 12. Inputs for enrichment (Phase 6B is not started)

- **Fractions:** the 10, 25, 50 and 75% of patients with the fastest predicted decline. All are reported.
- **Study eye:** the eligible eye with the faster *predicted* slope; a tie takes the right eye. Sensitivity: the eye with the worse baseline MTD. No outcome is used.
- **Cut-off:** the matching quantile among training patients, so the realised fraction may differ and is reported.
- **Reported:** predicted and observed distributions, mean observed slope of those selected and its difference from all, share of fast progressors captured, calibration, each with patient-level intervals. For eyes as well as for patients.

Only aggregates are exported, with their uncertainty, whatever their quality. Nothing here shows that enrichment makes a trial smaller.

## 13. Decision curve (exploratory)

Target: an observed later slope below −1.0 dB/year. Action: flag the eye as likely to progress fast, for example for closer follow-up or trial screening. Threshold *p*: the risk at which one accepts (1 − *p*)/*p* false flags for one true flag; 2 to 30%. Net benefit = share of true flags − share of false flags × *p*/(1 − *p*), against flagging everyone and no one. **No agreed clinical threshold or cost is known to us, so this supports no recommendation.** The target itself is noisy.

## 14. Sensitivity and subgroups (descriptive, no tests)

| Check | How |
|---|---|
| Baseline severity, follow-up, later exams, slope precision | The main predictions scored in groups; groups under 20 patients get no estimate |
| Linked record numbers | All linked patients removed, refitted |
| One eye per patient | A random eye, fixed seed, refitted |
| Cohort rules (SAP R5) | Baseline cut-off −4 dB; exams above +5 dB kept; first exam dropped for learning |
| Comparator | Mean over eyes |
| Missing predictors | Counted before the follow-up rules |
| Returning patients (SAP R3) | Baseline of eligible eyes with and without an outcome; scores weighted by the inverse probability of having one |

The main cohort never changes because of these. SAP check R1 shifts unobserved values in likelihood-based models of exams; H3 has no such values, because it concerns people who return, so R1 is not applied. R4 is covered by the synthetic scenarios.

## 15. Freeze

After the development results, whatever they show, H3 is recorded in `FROZEN_HYPOTHESES.md` with its code commit, and a manifest lists what the single protected run needs. **The confirmatory model stays the regression in section 6 even if another model does better.** The run itself is not authorised.

## 16. What goes into Git

Aggregate tables and figures, settings and code. Slopes, predictions and risks of single patients stay in `artifacts/`, outside Git.

## Change log

| Version | Date | Change |
|---|---|---|
| 5.0 | 2026-12-24 | First version, before any outcome was used |
| 5.0 | 2026-12-24 | Rounded predictor and visit features for the synthetic data added to the settings; gaps between synthetic visits limited to 0.02 to 10 years, because three times the real timing effect ran away. Still before any outcome was used |
