# Phase 3 specification: Bayesian longitudinal models

**Version 3.3, 24 December 2026. Version 3.0 was committed before any Bayesian model was fitted to a real outcome.** It fills in details that the frozen [statistical analysis plan](STATISTICAL_ANALYSIS_PLAN.md) (SAP 1.0) leaves open and changes nothing in it. Values are in [`config/bayesian_models.yaml`](../config/bayesian_models.yaml).

All UWHVF work uses **development patients only**. Results are internal cross-validation results. H1 and H2 stay unconfirmed until the protected run.

## 1. What was already known

This document was written after Phases 2 and 4A, so it is **not blind to development data**. Known facts that influenced it:

- frequentist M3 estimates: slope −0.140 dB/year, slope SD 0.43 between patients and 0.18 between eyes, residual SD 1.82 dB;
- residuals have heavy tails, and their SD grows from 0.85 dB in mild eyes to 2.34 dB in damaged eyes, then falls below −24 dB;
- the first exam lies about 0.17 dB below the fitted line;
- same-day residuals of the two eyes correlate at 0.36;
- observed slopes of well-followed eyes have skewness −1.2.

Software was tried on made-up data only.

## 2. Status of each part

| Part | Status |
|---|---|
| M3 and M4 in Stan, CRPS comparison (H2), priors on slope, residual SD and slope SD, convergence rule | **Prespecified in the SAP** |
| M5 (learning, level-dependent noise), M6 on a subset | Named in the SAP; details set here |
| Level at which M4 is skewed; priors marked "added" in the settings | Left open by the SAP; **set here** |
| Student-t errors, visit effects, eye-level skewness, Bayesian GRAPE model | **Exploratory**, prompted by earlier results |
| Integrating effects out, coordinates, chains, iterations | Computational; the statistical model is unchanged |
| Anything changed after a development result is seen | Listed in section 14 with the reason |

There are no new confirmatory hypotheses.

## 3. Models

Eye *j* of patient *i*, *t* years after the first retained exam:

`Y = (b0 + u0 + v0) + (b1 + u1 + v1 + λ(1 − w))·t + e`

| Symbol | Meaning |
|---|---|
| `b0`, `b1` | Population mean level (dB) and mean slope (dB/year) |
| `u`, `v` | Patient and eye effects, bivariate normal, each with two SDs and a correlation |
| `w` | One value per **patient**, exponential with mean 1. **M4 only** |
| `λ ≥ 0` | SD of the exponential part, dB/year. `λ = 0` is M3 |
| `e` | Normal noise with SD `σ` |

**Why this form.** `w` has mean 1, so **`b1` is the mean slope in both models**, whatever the shape. The long tail points towards faster loss because `λ ≥ 0`. Patient-level slope SD is `√(τ² + λ²)`. Skewness of an eye's true slope is `−2(λ / total slope SD)³`. M3 is a special case of M4, so the two differ in one parameter.

**Identifiability.** The sign of the skew is fixed, `w` has a fixed scale, and `λ` is separate from the Gaussian SD. With few exams the split between `τ` and `λ` is weak, and the prior then matters. This is tested in sections 6 and 7.

**Why the patient level.** The SAP says "Gaussian plus exponential" without a level. Most slope variance was between patients in Phase 2, and one skewed term per patient can be integrated out exactly. Skewness at the **eye** level is a sensitivity analysis on synthetic data (section 7). For a forecast from one eye's history the two versions have the same form.

**Integration.** Given the parameters, an eye's exams matter only through its least-squares line and residual sum of squares. Patient effects, eye effects and `w` are therefore integrated out **exactly**, and Stan samples 9 parameters for M3 and 10 for M4. `stan/latent.stan` samples every effect instead, in centred and non-centred forms, as a check on synthetic data.

## 4. Priors

| Parameter | Prior | Source | Meaning |
|---|---|---|---|
| `b1` | Normal(−0.3, 0.5) dB/year | SAP | 95% of prior mean rates between −1.3 and +0.7 |
| `σ` | half-Normal(2) dB | SAP | Most weight below 4 dB |
| slope SDs, patient and eye | half-Normal(0.5) dB/year | SAP | Most weight below 1 |
| `λ` | half-Normal(0.5) dB/year | Added: the plan's slope SD prior, since `λ` is a slope SD | |
| `b0` | Normal(−7, 5) dB | Added | Eyes were selected at or below −2 dB |
| level SDs, patient and eye | half-Normal(5) dB | Added | Covers the whole MTD range |
| both correlations | LKJ(2) | Added | Mild preference for no correlation |
| learning effect `δ` | Normal(0, 1) dB | Added, M5 | Better or worse first exam |
| noise trend `κ1`; `κ2` | Normal(0, 0.5); Normal(0, 0.2), per 10 dB, log scale | Added, M5 | SD may change by about 2.7 times over 10 dB |
| visit SD | half-Normal(1) dB | Added, extension | |
| Student-t `ν − 2` | Gamma(2, 0.1) | Added, extension | From very heavy tails to nearly normal |

Priors are not tuned to match the frequentist estimates. Centres and widths come from the SAP, from the range of the MTD scale and from the eligibility rule.

**Prior predictive check, saved before any real fit.** 1,000 data sets of 200 patients per model. Reported: level at the first exam, yearly rates, SDs, trajectories, share of rates faster than −3 dB/year or better than +2, and share of values outside −35 to +5 dB. Priors are meant to be wide; a share of impossible values is expected, since the models have no floor. A prior is revised only if more than 20% of eye slopes are faster than −3 dB/year or more than half of the exams fall outside the scale. A revision and its reason would go into section 14.

## 5. Sampling and interpretation rule

Four chains, 1,000 warm-up and 1,000 kept draws each, `adapt_delta` 0.95, tree depth 12, fixed seeds. CmdStan 2.39.0 through `cmdstanr` 1.0.0.

**SAP rule:** a fit is interpreted only with R-hat below 1.01, bulk and tail effective sample sizes above 400, no divergent transitions and acceptable posterior predictive checks. Tree-depth hits and energy diagnostics (E-BFMI) are also reported. The worst parameter is always named.

- A fit that fails is repeated **once** with twice the iterations and `adapt_delta` 0.99, which leaves the model unchanged. Both attempts are listed. If the second fails, the fit is **failed**.
- In simulations a fit counts as failed if it stops, has a divergence, or has R-hat above 1.05. Failed fits are counted and **kept** in all summaries.

**"Acceptable" predictive checks.** The SAP gives no definition. It is set here, before any fit. 500 data sets are drawn with new patients on the real exam times.

| Type | Quantities | Rule |
|---|---|---|
| **Core** | Mean and SD of the levels of eyes; mean and SD of eyes' least-squares slopes (eyes followed 3 years or more); pooled residual SD | Observed value inside the central 99% of the replicates, **or** within 10% of their median (0.05 dB/year for the mean slope) |
| **Shape** | Skewness of levels and slopes; 1st, 5th and 95th percentile of slopes; residual SD in mild, moderate and damaged eyes; kurtosis of residuals; same-day correlation between eyes | Reported as passed or failed. A failure does not stop interpretation but must be stated wherever it limits a conclusion |

Phase 2 already showed that normal, constant noise is wrong, so **M3 and M4 are expected to fail several shape checks**. The split keeps the comparison possible without hiding this.

## 6. Simulation-based calibration

Parameters are drawn from the priors, data are simulated by separate R code that draws every effect, the model is fitted, and the rank of the true value among 99 thinned draws is recorded.

| Model | Data sets | Patients in each |
|---|---|---|
| M3, M4 | 1,000 each | 100 |
| M5 | 200 | 60 |

Thinning keeps about every tenth draw to remove autocorrelation. **Test:** chi-squared over 20 bins for each parameter, adjusted by Holm within each model. A **material departure** is an adjusted p-value below 0.01, or more than 5% failed fits. The largest gap between the rank distribution and uniformity is shown too, so that calibration is not judged by eye. The smallest gap that 1,000 ranks can reliably show is about 0.05; for 200 ranks it is about 0.12.

## 7. Recovery with fixed parameters

Twelve scenarios with 100 data sets each (settings, `recovery`), 200 patients unless stated: Gaussian and skewed slopes, small variances, strong and negative correlations, few exams, low and high noise, extreme rates, and three in which **both models are wrong on purpose** (eye-level skew, noise by level, heavy tails). M3 and M4 are fitted to the same data. Reported with Monte Carlo errors: bias and 95% interval coverage of the mean slope, slope SD, skewness and share of eyes faster than −1 dB/year; and CRPS, error and coverage for 100 new patients.

**M4 is validated** if, in the skewed scenario, the bias of the mean slope is within 2 Monte Carlo standard errors or below 0.01 dB/year, coverage of the mean slope and of `λ` is between 90% and 99%, and SBC shows no material departure.

**Individual slopes.** 1,000 training and 3,000 new patients for three slope shapes. Compared: least-squares line, `lme4` M3, Stan M3 and Stan M4. Reported: bias, RMSE, shrinkage, interval coverage and detection of eyes truly faster than −1 dB/year, by true rate. True slopes exist only in synthetic data.

## 8. Agreement and forecasting on development data

**Agreement.** M3 is fitted to the same 12,992 exams as the Phase 2 `lme4` fit. Target: mean slopes within **0.02 dB/year**. All other parameters and all cross-validated forecasts are compared too. A discrepancy is investigated and never removed by changing priors.

**Forecasting.** The folds, tasks, permitted histories and target exams are **exactly those of Phase 2**.

1. Population parameters: posterior draws from the training folds only.
2. For each of 1,000 draws, the new eye's line is conditioned on its own history up to the landmark.
3. The forecast is the average over draws of a normal distribution that includes uncertainty about the line and the noise of the target exam. Population, individual and measurement uncertainty are therefore all included.
4. Point forecasts are predictive medians. CRPS and intervals come from the full mixture.
5. The other eye's history is a secondary analysis.

Target values are kept in a separate file that the fitting code never opens. A test changes them and requires identical forecasts.

**Comparison.** `D = CRPS(M3) − CRPS(M4)`, patient-weighted, both in Stan, same eyes. The interval is a 95% patient bootstrap with 10,000 resamples. The practical threshold is 0.05 dB. Fold assignment 1 is the main result; assignments 2 and 3 show stability. Also reported: MAE, RMSE, bias, 50/80/95% coverage and width, worst errors, and results by severity, horizon and history length. The chance that the protected run could confirm H2 is projected from the development SD of `D`.

If grouped cross-validation proves too slow, 5 folds or a patient subset is used for **both** models, and the change is labelled.

## 9. M5

M4 with two additions. The first retained exam is shifted by `−δ`. The noise SD is `σ·exp(κ1·s + κ2·s²)` with `s = (−true level − 7)/10`, so it follows the **true** level at that exam and not the noisy reading. The square allows noise to fall again in very damaged eyes. The first *retained* exam need not be the patient's first ever, so `δ` is at most a partial measure of learning.

Effects are now sampled (`stan/flexible.stan`), in coordinates that remove most of the correlation between effects and variances. Forecasts use importance resampling with 100 proposals per draw; the effective number is reported. M5 is compared with M4 on the same eyes as in section 8, for fold assignment 1.

## 10. Exploratory extensions, after M3, M4 and M5

- **Heavy tails:** Student-t errors added to M5.
- **Shared visits:** a patient-level effect for each day, estimated from days on which both eyes were tested (matched by recorded age, tolerance half a day). The observed correlation of 0.36 is not taken as a variance share. A forecast from one eye alone cannot use this effect.
- **Visit timing:** every model here assumes that exam times carry no information given the modelled outcomes. Phase 2 showed that visits follow recent worsening. Phase 7 examines this; no joint model is fitted here.
- **M6:** pointwise sensitivities of 60 development patients with 5 or more exams, chosen by hash. Location effects within eyes, eye slopes, a visit effect, and censoring at 0 dB. It is a feasibility study. Model: sensitivity = location intercept of the eye (at the eye's mean exam time) + eye slope x time + visit effect + normal error; values at 0 dB are left-censored. The slope is shared by the locations of an eye. One synthetic data set of the same size is fitted first, and both are also fitted without censoring to show what censoring changes.

They run only if time allows and are otherwise reported as deferred. None can change H2.

## 11. GRAPE (exploratory)

Same cohort (128 patients, 237 eyes), measurements, covariates and **three estimands** as Phase 4A. The nested model is fitted with the priors of section 4; level Normal(20, 10) dB, effects on level Normal(0, 5) dB, effects on slope Normal(0, 0.5) dB/year, each per unit of the predictor. β\* is computed for every draw.

- **Prior sensitivity:** slope SD scale, correlation prior and effect prior, each made wider and narrower.
- **How much is prior:** posterior SD against prior SD for every variance parameter. Good convergence does not show that the data identify a parameter.
- **Recovery:** 500 synthetic data sets on GRAPE's own exam times, with the Phase 4A confounded scenario.
- **RNFL measurement error** cannot be identified from one value per eye. It is not modelled.

Bayesian and frequentist estimates are shown together, whatever they say. The Phase 4A results stay unchanged.

## 12. Computing plan

| Step | What is timed |
|---|---|
| 1 | 50 and 200 synthetic patients, three coordinate choices |
| 2 | 1,400 synthetic patients |
| 3 | 300 development patients, chosen by hash |
| 4 | All 1,423 development patients |

Compilation, warm-up and sampling time, memory, and effective draws per second are recorded. **If the projected main run exceeds 12 hours, the subset rule of the risk register applies**, and the result is labelled as a subset analysis.

Draws, forecasts and fits stay in `artifacts/`, outside Git. Shortened runs go to `scratch/smoke/`.

## 13. Expected limitations

- One clinic, returning patients, and no diagnosis or treatment data.
- M3 and M4 assume normal, constant noise, which is known to be wrong.
- Individual true rates cannot be checked in patients.
- Priors and scenarios were written with knowledge of Phase 2.
- Cross-validation intervals treat fitted parameters as fixed.
- A better slope distribution need not give better forecasts.

## 14. Changes after this version

| Date | Change | Reason | Development results seen |
|---|---|---|---|
| 24 December 2026 | 3.1: the prior SD of `κ2` is 0.2 in place of 0.5 | Prior simulation gave absurd noise in very damaged eyes (first exams with an SD near 100 dB), because the square grows quickly | None |
| 24 December 2026 | 3.1: 100 recovery data sets per scenario in place of 150 | Running time of a small synthetic trial | None |
| 24 December 2026 | 3.2: details of M6 (section 10) and its settings; the benchmark also records peak memory | The first version named M6 only in outline | None |
| 24 December 2026 | 3.3: M5 is trained on 300 random patients of each training fold, and **M4 is refitted to the same patients beside it**. All held-out eyes are still forecast. Prior sensitivity of M5 and fits of the extensions use the 300 development patients of the timing test | One M5 fit to all patients needs over 30 minutes, and up to three times that if it is repeated. Ten folds and four prior changes would exceed the 12-hour limit of section 12 | M3 and M4 results; running time of M5 only, no M5 estimate |
