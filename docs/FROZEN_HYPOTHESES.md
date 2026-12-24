# Frozen specifications of H1 and H2

**Written before anyone opened a protected outcome. H1 and H2 are neither confirmed nor rejected.** The gate stays closed until H3 is frozen too and the owner approves in writing ([plan](STATISTICAL_ANALYSIS_PLAN.md), section 9). All three are then evaluated once, together. Nothing here changes the plan.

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

**Test, as in the plan.** Two-sided one-sample t-test on one gain per patient; a gain of zero or less gives p = 1. A sign-flip permutation test checks it. Holm's method covers H1, H2 and H3 at 0.05.

**Not part of either test:** M5, M6, the other eye's history, other tasks, subgroups and prior sensitivity. They stay descriptive, whatever they show in development.

**Still missing before the protected run:** the H3 specification, the command that evaluates all three, its rehearsal on synthetic data, the owner's written approval, and the tag `confirm-v1`.

The commit that froze these is recorded in [`config/protected_access.yaml`](../config/protected_access.yaml). `authorised` stays `false`. A later change to any item above needs a dated plan amendment made before the run.
