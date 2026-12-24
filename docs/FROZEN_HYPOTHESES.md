# Frozen specifications of H1, H2 and H3

**Written before anyone opened a protected outcome. None of the three is confirmed or rejected.** H1 and H2 were frozen in Phase 3 and H3 in Phase 5. The gate stays closed until the owner approves in writing ([plan](STATISTICAL_ANALYSIS_PLAN.md), section 9). All three are then evaluated once, together. Nothing here changes the plan.

## H1 and H2

The table is unchanged since commit `9e72e4d`.

| | H1 | H2 |
|---|---|---|
| Claim | M3 has a lower mean absolute error than **both** M0 (mean of the history) and M1 (line per eye) | M4 (skewed slopes) has a lower CRPS than M3 |
| Software | `lme4`, REML | CmdStan 2.39.0 for **both** models |
| Model code | `fit_population("M3")` in `r/ophthastat/R/population.R` | `stan/core.stan` with `skewed` = 0 and 1 |
| Structure | Patient and eye intercepts and slopes with both correlations; no simplification was needed | The same, with `λ(1 − w)` added to the patient slope in M4 |
| Priors | None | [`config/bayesian_models.yaml`](../config/bayesian_models.yaml), `priors`, for level, slope, SDs, correlation and skew |
| Sampling | Not applicable | `sampling: main`, seed `fit`; one repeat with longer chains if the rule fails |
| Training data | All 1,423 development patients | The same |
| Input for a protected eye | Its own exams up to the landmark, main task (3 or more exams) | The same |
| Forecast | Conditional mean at the target time | Mixture of normals over 1,000 posterior draws (`forecast_bayes`) |
| Loss | Absolute error, averaged within patients | CRPS, averaged within patients (`phase3_tables.score`) |
| Test | `scoring.confirmatory_test` for each comparator; H1 takes the larger p | `scoring.confirmatory_test` of CRPS(M3) − CRPS(M4) |
| Practical threshold | 0.10 dB | 0.05 dB |
| Interval | 95% patient bootstrap, 10,000 resamples | The same |
| If it cannot be evaluated | p = 1 | p = 1, for example if M4 fails the convergence rule on the training data |

## H3

| | H3 |
|---|---|
| Claim | Baseline age, MTD and PSD predict an eye's later MTD slope with a lower squared error than the development-set mean slope |
| Software | `lme4`, REML |
| Model code | `fit_risk` and `predict_risk` in `r/ophthastat/R/risk.R`: `slope ~ age + mtd + psd + (1 \| patient)`, one row per eye, unweighted |
| Predictors | Age at the first retained exam; mean MTD and mean PSD of the first two (`baseline_table` in `python/ophthastat/risk_inputs.py`). The second exam is the landmark. Nothing measured later may enter |
| Preprocessing | Fixed constants, not estimates: (age − 60) / 10, (MTD + 6) / 5, (PSD − 4) / 3. No imputation |
| Outcome | Least-squares slope of MTD (dB/year) over all retained exams after the landmark: 4 or more, first to last 2.0 years or more (`later_slopes`) |
| Training data | All 456 development patients, 769 eyes |
| Hyperparameters | None. Optimiser `bobyqa`; `nloptwrap` only if it does not converge |
| Prediction for a protected eye | Fixed effects only. The patient effect is unknown and has mean zero. Outcomes stay blank until predictions are stored |
| Comparator | One constant from development patients: the mean of the patients' average slopes |
| Loss | Squared error, averaged over a patient's eyes, then over patients |
| Test | `scoring.confirmatory_test` of loss(comparator) − loss(H3), one gain per patient |
| Practical threshold | Out-of-sample R² of 0.05, where R² = 1 − loss(H3) / loss(comparator) |
| Interval | 95% patient bootstrap, 10,000 resamples (`risk_scoring.Resampler`), for the gain and for R² |
| If it cannot be evaluated | p = 1: neither optimiser converges on the training data, or a predictor is missing |
| A patient variance of zero | A valid fit. It is reported and the model is not simplified |

**The development results did not change this model.** It is the form fixed in the plan and in the [Phase 5 specification](PHASE_5_SPECIFICATION.md), which was committed before any later slope was computed. Other models scored in Phase 5 have no part in the test.

## All three

**Test, as in the plan.** Two-sided one-sample t-test on one gain per patient; a gain of zero or less gives p = 1. A sign-flip permutation test checks it. Holm's method covers H1, H2 and H3 at 0.05.

**Not part of any test:** M5, M6, the other eye's history, other tasks, subgroups, prior sensitivity, ridge, gradient boosting, the fast-progression label and decision curves. They stay descriptive, whatever they show in development.

**Still missing before the protected run:** the owner's written approval and the tag `confirm-v1`. Phase C0 built the command and [rehearsed it](PROTECTED_REHEARSAL_REPORT.md) on synthetic data. The [run manifest](../config/protected_run_manifest.yaml) lists the inputs, the code with its checksums, and the open steps.

The commits that froze these are recorded in [`config/protected_access.yaml`](../config/protected_access.yaml). `authorised` stays `false`. A later change to any item above needs a dated plan amendment made before the run.
