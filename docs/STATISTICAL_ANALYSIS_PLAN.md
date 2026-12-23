# Statistical analysis plan

**Version 0.1, preliminary, 23 December 2026.** It becomes version 1.0 at the end of Phase 1, before any model is fitted to outcomes and before the protected test set is opened. Later changes go in the amendment log at the end, with date and reason.

**Already known when this was written:** dataset structure and counts; the published median MTD slope in UWHVF (−0.10 dB/year); published label rates and AUCs in GRAPE. No outcome model has been fitted.

## 1. What can be tested

| ID | Question | Status with open data |
|---|---|---|
| H1, H2 | RQ1: do hierarchical models forecast better? | **Testable** in UWHVF |
| H3 | RQ3: do baseline age and field measures predict later change? | **Testable** in UWHVF, for field and age only |
| E1 | RQ2: does *baseline* RNFL add to baseline field data? | Estimable in GRAPE with low precision |
| E2 | RQ3: do IOP, corneal thickness and RNFL predict change? | Exploratory in GRAPE |
| V1 | RQ2: can a joint model recover known slopes? | Verification on **synthetic** LEI-SFD |
| S1 to S4 | RQ4: trial efficiency under hypothetical effects | Simulation; conditional on assumptions |
| R1 to R6 | RQ5: robustness | Mostly testable |
| N1 | RQ2: does *repeated* OCT improve progression estimates in patients? | **Not testable.** Needs paired longitudinal OCT and VF |
| N2 | Does any treatment work, or who responds to it? | **Not testable.** Needs randomised data |
| N3 | Do findings hold for *diagnosed* glaucoma in UWHVF? | **Not testable.** No diagnosis recorded |

**Type of claim.** H1 to H3 and E2 are predictive. E1 is associative. Cohort summaries are descriptive. S1 to S4 are causal only inside the simulated world. No observational analysis here estimates a treatment effect.

## 2. Confirmatory hypotheses

All three use the UWHVF protected test patients.

- **H1.** A Gaussian linear mixed model has lower mean absolute error (MAE) for future MTD than **both** (a) ordinary regression per eye and (b) the mean of the eye's previous fields. Both comparisons must succeed.
- **H2.** A mixed model with skewed random slopes has a lower continuous ranked probability score (CRPS) than the Gaussian mixed model.
- **H3.** A model with baseline age, MTD and PSD predicts an eye's later slope with lower squared error than the training-set mean slope.

Each may fail. Comparator (b) in H1 matters because "no change" is hard to beat when true change is small relative to noise.

## 3. Populations

### UWHVF

| Step | Rule | Reason |
|---|---|---|
| Include | Age 18 or over at first field | Removes implausible ages |
| Include | Mean MTD of the first two fields ≤ −2 dB | Abnormal field; averaging two reduces regression to the mean |
| Exclude | Any field with MTD above +5 dB | Implausible; repeated in a sensitivity analysis without this rule |
| Rate cohort | ≥3 fields over ≥1 year | Describes slopes |
| Forecast cohort | 3 history fields over ≥1 year, and a later field 1 to 3 years on | H1, H2 |
| Risk cohort | 2 baseline fields, then ≥4 later fields over ≥2 years | H3 |

Counts before the +5 dB rule are in the [dataset audit](DATASET_AUDIT.md). The forecast and risk cohorts require later follow-up, so results apply to patients who return. Sensitivity R3 examines this.

### GRAPE

All 263 eyes for descriptive work. Main analysis: open-angle glaucoma with baseline RNFL. Sensitivity: exclude eyes with RNFL at or below 60 µm; add angle-closure eyes.

## 4. Outcomes

| | UWHVF | GRAPE |
|---|---|---|
| Primary | MTD (dB) at the first field 1 to 3 years after the landmark | Mean sensitivity (dB) over 59 locations, at visits after baseline |
| Secondary | MTD slope; pointwise sensitivity | Published labels PLR2, PLR3, MD (descriptive only) |
| Secondary classification | Later observed slope faster than −1.0 dB/year | None |

A binary fast-progressor label from a noisy slope is itself noisy. It is therefore secondary, and results are shown beside the accuracy that noise alone would permit.

GRAPE values of −1 (not seen) are treated as censored below 0 dB. The summary uses 0 for them, and a censored pointwise model is the sensitivity analysis.

## 5. Estimands

**Prediction (H1, H2).** Expected loss for a new patient from the same clinic population, given fields up to the landmark, averaged with equal weight per *patient*. Treatment changes are part of the predicted course because they are not recorded.

**Association (E1).** Difference in mean sensitivity slope per 10 µm of baseline RNFL, among eyes with the same baseline sensitivity, age and IOP.

**Simulated trial (S1 to S4),** following ICH E9(R1):

| Attribute | Definition |
|---|---|
| Population | Adults with treated open-angle glaucoma and MD between −3 and −18 dB |
| Treatments | Hypothetical neuroprotective add-on against placebo |
| Variable | Rate of MD change over 24 months |
| Intercurrent events | Change in pressure-lowering therapy: treatment policy. Stopping study drug: treatment policy |
| Summary | Difference in mean slope (dB/year) |

## 6. Models

Eye *j* of patient *i*, at time *t* years from the first field:

`Y_ijt = (b0 + u0_i + v0_ij) + (b1 + u1_i + v1_ij) * t + e_ijt`

with patient effects *u* and eye effects *v*. Intercept and slope are correlated at each level where the data can support it.

| Model | Purpose |
|---|---|
| M0 | Mean of history (no change) |
| M1 | Ordinary regression per eye |
| M2 | Population slope with eye intercept |
| **M3** | **Gaussian mixed model above** |
| **M4** | **M3 with skewed slopes (exponential plus Gaussian)** |
| M5 | M4 with learning term and noise that depends on level |
| M6 | Pointwise censored hierarchical model with visit effects, on a subset |
| M7 | M3 with quadratic or piecewise time |

M3 is fitted in `lme4` by REML. M4 to M6 are fitted in Stan. M3 is also fitted in Stan, so the H2 comparison is not confused with a change of software or fitting method.

**If a fit is singular or fails to converge,** simplify in this order and report it: remove the eye-level intercept-slope correlation, then the patient-level correlation, then the eye-level slope. Never drop the patient level.

**Priors** are weakly informative on the dB scale, checked by prior predictive simulation before fitting. Defaults to be confirmed in Phase 3: population slope Normal(−0.3, 0.5), residual SD half-Normal(2), slope SD half-Normal(0.5). Sensitivity: double and halve each scale.

**Bayesian convergence rule:** R-hat below 1.01, bulk and tail effective sample size above 400, no divergent transitions, and acceptable posterior predictive checks. A model that fails is reported as failed and is not interpreted.

### Structure and function (E1, V1)

- **E1 (GRAPE):** M3 on mean sensitivity plus `time × RNFL`, `time × age` and `time × IOP`. Baseline sensitivity enters as the correlated random intercept, so its error is not counted twice.
- **V1 (synthetic):** (a) field only, no pooling; (b) **field only, pooled**; (c) **joint field and RNFL, pooled**. The question is (c) against (b). Because LEI-SFD draws OCT and field noise independently, V1 is repeated with correlated noise added.

### Risk (H3, E2)

Mixed regression with a random patient intercept. Continuous predictors use linear terms, and restricted cubic splines only where the parameter budget allows. GRAPE models use at most three prespecified parameters. Gradient boosting may be run once in UWHVF as a benchmark, with the same folds. Deep learning is excluded.

## 7. Partitioning and leakage control

1. **Split by patient.** 70% development, 30% protected test, from a recorded seed, with only patient IDs as input. About 310 of the 1,035 forecast-cohort patients would be in the test set.
2. **Both eyes stay together**, as do all visits.
3. **Tune inside the development set** with five-fold cross-validation grouped by patient.
4. **Respect time.** A forecast uses only fields up to the landmark. Imputation, scaling and priors use development patients only.
5. **Test once.** Code, hyperparameters and SAP version are tagged in Git first. The run writes a log. A second run needs an amendment.
6. **Do not use** the ready-made UWHVF slope files or any GRAPE follow-up field as a predictor.
7. **GRAPE has no hold-out.** With 144 patients a single split would be too noisy, so use patient-grouped five-fold cross-validation repeated 50 times, and describe it as internal validation.

Automated tests enforce items 1, 2, 4 and 6.

UWHVF patients in the test set may also appear in published work on this dataset. The split protects against our own tuning, not against knowledge from the literature.

## 8. Performance and uncertainty

| Aim | Measures |
|---|---|
| Point forecasts | MAE (primary), RMSE, bias; by horizon and baseline severity |
| Probabilistic forecasts | CRPS (primary for H2); 50%, 80% and 95% interval coverage and width |
| Continuous risk | MSE, out-of-sample R², calibration intercept and slope |
| Binary risk | AUC, Brier score, calibration curve, decision curve; never accuracy alone |
| Known truth | Bias, empirical SE, coverage, false-positive rate, with Monte Carlo error |

- Confidence intervals come from a patient-level bootstrap with 2,000 resamples.
- Fixed effects in M3 use Kenward-Roger or Satterthwaite degrees of freedom.
- **Smallest difference worth calling useful** (to be confirmed at version 1.0): 0.10 dB in MAE, roughly a tenth of the 0.94 dB test-retest SD in [Montesano 2024](https://doi.org/10.1167/tvst.13.4.15). A significant but smaller gain is reported as statistically detectable and practically negligible.
- **Noise ceiling.** The target field is itself noisy, so no model can reach zero error. An estimate of the achievable error is shown beside every model.

## 9. Multiple testing

H1, H2 and H3 form one family at a two-sided 0.05, controlled by Holm's method. H1 needs both comparisons to pass, so it contributes its larger p-value. Everything else is reported with intervals and without significance claims. Subgroups are descriptive.

## 10. Missing data

| Problem | Main approach | Check |
|---|---|---|
| Unequal visits and early end of follow-up | Likelihood-based mixed model, valid if missing at random | R1, R3 |
| Visits triggered by worsening | Describe whether interval length follows recent change | R3 |
| GRAPE RNFL missing in 19 eyes | Complete cases | Multiple imputation, 20 or more datasets, grouped by patient |
| UWHVF sex missing for 914 patients | Sex is not a main predictor | Missing category |
| No treatment, diagnosis or reliability data | Cannot be fixed; stated with each result | Simulated bias where possible |

## 11. Trial simulations

**Every treatment effect is hypothetical.** Figures and tables carry the label "Simulated: hypothetical treatment effect".

**Aims.** Compare endpoints (S1), visit schedules (S2), enrichment (S3) and analysis models (S4).

**Data generation: base case and variations**

| Factor | Base case | Variations |
|---|---|---|
| True slopes | Exponential, mean −0.377 dB/year (Montesano 2024) | Gaussian; log-gamma; UWHVF estimates after removing noise |
| Within-eye SD | 0.94 dB (test-retest) | 1.5 and 1.97 dB; level-dependent |
| Effect | 30% slowing | **0%**, 20%, 50%; responders only; delayed onset |
| Visits | 9 over 24 months, even | Clustered at both ends; 5 visits; 18 months |
| Dropout | 10%, at random | 0%, 20%; related to true slope |
| Learning | None | Early improvement over the first visits |
| Eyes | One per patient | Two correlated eyes |
| OCT | Published rates, noise and floor | Independent or correlated noise; equal or unequal effect |

Factors vary one at a time from the base case, plus a few prespecified combinations. A full grid is not needed.

**Endpoints.** MD slope; event-based progression; RNFL slope; VF and OCT combined as co-primary with Hochberg's method, or as a joint test. RNFL results are never called a clinical benefit.

**Enrichment arms**

1. None.
2. Severity window.
3. Predicted fast progression, with accuracy set by the H3 result. **If H3 shows no useful prediction, that is the accuracy used.**
4. Observed slope in a run-in period.
5. Low test-retest variability.

Selection data and the trial baseline are generated as *separate* measurements to avoid regression-to-the-mean bias. Each design reports people screened, people randomised, tests performed and total duration.

**Analysis methods.** Mixed model with random slopes; two-stage comparison of slopes; event comparison.

**Performance and size**

| Quantity | Replicates | Worst-case Monte Carlo SE |
|---|---|---|
| Type I error | 10,000 | 0.22 percentage points at 5% |
| Power | 2,000 | 1.1 percentage points |

Type I error is checked **before** power. A method outside 4.5% to 5.5% is flagged and its power is not compared as if it were valid.

**Validation against known answers.** The simulator must reproduce, within stated tolerance, (a) closed-form power for two slopes, (b) a published result with fully stated inputs, and (c) the direction and approximate size of the Wu 2019 and Montesano 2026 combined-endpoint findings, each under its own assumptions. If (c) cannot be reproduced from what the papers report, that is documented.

**Planning illustration.** Closed form, one eye per patient, 30% effect, 80% power, no dropout, exponential slopes with mean 0.377 dB/year. These are hypothetical and are not study results:

| Residual SD | 9 visits, even | 9 visits, clustered |
|---|---|---|
| 0 (noise-free limit) | 130 per arm | 130 per arm |
| 1.0 dB | 458 per arm | 319 per arm |
| 1.97 dB | 1,400 per arm | 863 per arm |

Even perfect measurement needs 130 per arm, because patients truly differ. Better schedules can only remove the part caused by noise.

## 12. Sensitivity analyses

| ID | Variation |
|---|---|
| R1 | Shift unobserved later values by −0.25 to −1.0 dB and find where conclusions change |
| R2 | Pattern: early against late leavers |
| R3 | Informative visit timing: weight by inverse visit intensity where feasible, plus simulation |
| R4 | Noise: constant, level-dependent, heavy-tailed |
| R5 | Cohort rules: baseline cut-off, minimum fields, 3, 4 or 5 history fields, first field removed for learning |
| R6 | One random eye per patient instead of both |

A conclusion is called robust only if its direction holds in every row and its size stays above the smallest useful difference.

## 13. Validation

| Layer | Method |
|---|---|
| Code | Recover known parameters from simulated data; compare R and Python fits |
| Bayesian computation | Simulation-based calibration on a small model |
| Model verification | LEI-SFD true slopes |
| Internal | Grouped cross-validation |
| Held-out | Protected UWHVF test patients, once |
| Across datasets | Direction only, in GRAPE. **Not** called external validation of the same model |

## 14. Reporting

All prespecified results are published, including nulls and failed fits. Prediction work follows TRIPOD+AI and simulations follow ADEMP. Every output states the dataset, the claim type and whether data are real or synthetic. No output is presented as clinical advice or as ready for regulators.

## 15. Main limitations

1. The primary dataset has no diagnosis, treatment or IOP.
2. No open data allow a real test of repeated OCT.
3. GRAPE is small, short, young and from one centre.
4. True slopes are never observed in patients.
5. Patients with more visits differ from those with fewer.
6. Trial results depend on assumptions taken from other cohorts.

## 16. Amendment log

| Version | Date | Change | Reason |
|---|---|---|---|
| 0.1 | 2026-12-23 | First draft | Phase 0 |
