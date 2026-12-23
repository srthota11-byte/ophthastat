# Phase 2 specification

**Version 2.0, 23 December 2026.** Written and committed before any model was fitted to real outcomes. It fills in details that the [statistical analysis plan](STATISTICAL_ANALYSIS_PLAN.md) (SAP 1.0) leaves open. It changes nothing in the plan. Machine-readable values are in `config/models.yaml`.

Everything here uses **development patients only**. Results are internal cross-validation results. They do not confirm or reject H1.

## 1. Details the plan leaves open

| Topic | Choice | Reason |
|---|---|---|
| Exams used to learn population parameters | All retained exams of rate-cohort eyes whose patients are in the training folds | Every forecast eye is in the rate cohort, so training and prediction concern the same population. More exams give better variance estimates |
| Folds | 10 folds of patients, ranked by SHA-256 of seed, repeat and patient number | The plan asks for patient grouping but gives no number for UWHVF. Hash ranking gives the same folds on every computer |
| Repeats | 5. Repeat 1 is the main result | Shows how much results depend on the fold assignment |
| "Fails to converge" | Neither of two optimisers (`bobyqa`, then `nloptwrap`) finishes without a convergence warning | A warning from one optimiser is often a false alarm. Both attempts are recorded |
| "Singular" | `lme4::isSingular`, tolerance 1e-4 | Package default |
| Where the simplification order applies | Separately inside each training fold | Choosing it on all patients would let validation patients influence the model |
| If the last step is still singular | It is used and flagged | The plan never removes the patient level |
| M2 | `(1 | eye)`: common slope, eye intercept, no patient level | This is the plan's definition. M2 is a comparator and ignores that two eyes share a patient |
| M7 | M3 plus a population term in t². Random effects stay linear | Smallest curved model. With a median of 4 exams per eye, eye-specific curvature cannot be estimated |
| History lengths 3, 4 and 5 | The plan's landmark rule with a minimum of 3, 4 or 5 exams | Minimum 3 is the plan's main analysis. 4 and 5 are its R5 variations |
| Same eyes at each history length | (a) Eyes present in all three. (b) Eyes of the minimum-5 set, with landmark and target fixed and only the last 3, 4 or 5 exams supplied | (a) keeps patients constant, but landmark and target still move. (b) isolates the value of extra exams |
| Exams of the other eye (secondary analysis) | Allowed if dated on or before the landmark by recorded age, and if that eye has at least two such exams whose first two average −2 dB or lower | Decided from information available at the landmark only |

## 2. Forecast for a new patient

**Population step.** Training patients give fixed effects `β`, patient covariance `Gp`, eye covariance `Ge` and residual variance `σ²`. These are then frozen.

**Conditioning step.** For a new patient, let `y` hold the *permitted* exams, with rows `x = (1, t)` (or `(1, t, t²)` for M7) and `z = (1, t)`. For exams *a* and *b*:

`K_ab = z_a Gp z_b' + [same eye] · z_a Ge z_b' + [a = b] · σ²`

For the target exam at `t*` in the eye of interest, `k_a = z* Gp z_a' + [same eye] · z* Ge z_a'`. Under the Gaussian model `(y, y*)` is jointly normal, so

- mean: `x*β + k' K⁻¹ (y − Xβ)`
- variance: `z*(Gp + Ge)z*' + σ² − k' K⁻¹ k`

This equals the usual formula for conditional random effects, `b | y ~ N(G Z'V⁻¹(y − Xβ), G − G Z'V⁻¹Z G)`, followed by `x*β + z*b + e*`. The R code uses the first form. The Python check uses the second, through the precision matrix `G⁻¹ + Z'Z/σ²`. They must agree.

The target *date* enters. The target *value* is stored in a separate file that the R code never opens. Setting the random effects to zero gives the **population-only** forecast, which is reported as a diagnostic because it is not the same thing.

**What the interval covers.** It includes residual noise and uncertainty in the patient's own effects. It treats `β`, `Gp`, `Ge` and `σ²` as known. A second version adds uncertainty in `β`; the difference is reported. Uncertainty in the variances is excluded from both.

## 3. Intervals for M0 and M1

Three exams leave one degree of freedom for an individual line. Its predictive distribution is then a Cauchy distribution, whose **CRPS is infinite**. So two versions are reported:

| Version | Residual variance | Use |
|---|---|---|
| Own | From the eye's own history, with a *t* distribution | Coverage and width, as the textbook interval |
| Pooled | Pooled over the histories of training patients, with a normal distribution | Coverage, width and CRPS |

Neither affects point forecasts, so H1's loss is unchanged.

## 4. Scoring

- Loss is averaged over a patient's eyes, then over patients. RMSE is the square root of the patient-weighted mean squared error.
- All models are scored on identical eyes. Scoring stops if they differ.
- Intervals are 95% percentile intervals from 10,000 resamples of patients, with predictions held fixed. They do not include variation from refitting.
- Differences are paired by patient. **No p-values are reported**, because H1 is tested only in the protected run.
- The SD of patient-level differences gives the expected power of H1 at 323 protected patients for a true gain of 0.10 dB.
- Groups with fewer than 20 patients are listed without estimates.

## 5. Checks on synthetic data

| Scenario | Purpose |
|---|---|
| Base | Two eyes for most patients, correlated effects, irregular and unequal visits |
| High noise; strong progression; zero progression | Range of conditions |
| Small variances; few patients and visits | Singular fits and hard convergence |
| Noise that grows with damage; skewed slopes | **Wrong model on purpose** |

There are 1,000 replicates in each. The acceptance criterion (bias within 2 Monte Carlo standard errors, coverage of 93% to 97%) is judged on the base scenario. All others are reported with the same measures. With several scenarios, about 1 in 20 correct ones will exceed 2 standard errors by chance. Failed fits are counted and never dropped silently.

**Second implementations:** `nlme` in R and an independent REML likelihood in Python, on the same data, model and REML criterion.

## 6. Diagnostics and slope reliability

Diagnostics describe the M3 fit on all development patients of the rate cohort. They may motivate checks already in the plan (R3, R4, M5, M7). They cannot add a confirmatory test.

Three things are kept apart: **observed slopes** (least squares), **model slopes** (shrunken) and **true slopes** (synthetic data only). Real data can show how consistent slopes are, for example between odd and even exams. They cannot show the true rate of any person.
