# Statistical analysis plan

**Version 1.0, frozen 23 December 2026, local Git tag `sap-v1.0`.** It was frozen before any model was fitted to outcomes and before any protected outcome was opened. Later changes need an entry in the [amendment log](#17-amendment-log) first.

**This plan is not externally preregistered.** It is dated only by this repository's own history, which its owner could rewrite. Reports must say "prespecified in a version-controlled plan", not "preregistered".

**Already known when this was frozen**

- Dataset structure and counts, and development-only descriptive summaries ([exploration report](EXPLORATION_REPORT.md)).
- Published results on these datasets, including a median MTD slope of −0.10 dB/year in UWHVF and label rates and AUCs in GRAPE.
- **One disclosure.** Before the split existed, checks of file structure printed the spread of PSD and the out-of-range MTD values for *all* UWHVF exams. No slope, forecast error or link between a predictor and a later value was seen.

## 1. What can be tested

| ID | Question | Type of claim | Data |
|---|---|---|---|
| H1, H2 | Do hierarchical models forecast better? | Predictive, **confirmatory** | UWHVF |
| H3 | Do baseline age and field measures predict later change? | Predictive, **confirmatory** | UWHVF |
| E1 | Among eyes with equal baseline field status, is thinner *baseline* RNFL associated with faster later loss? | Associative, estimation only | GRAPE |
| E2 | Do IOP and corneal thickness relate to later change? | Associative, exploratory | GRAPE |
| V1 | Can a joint model recover known slopes? | **Method check on synthetic data, not clinical evidence** | LEI-SFD |
| S1 to S4 | How do design choices change trial efficiency? | Conditional on **hypothetical** effects | Simulation |
| R1 to R6 | Do conclusions survive other assumptions? | Sensitivity | All |

**Cannot be tested with these data**

- Whether *repeated* OCT improves progression estimates in patients.
- Whether any treatment works, or for whom.
- Whether UWHVF findings hold for people with *diagnosed* glaucoma. UWHVF patients are "people with abnormal visual fields tested in one academic eye department". They are never called glaucoma patients.

## 2. Confirmatory hypotheses

- **H1.** M3 has lower mean absolute error (MAE) for a future MTD than **both** M1 (regression per eye) and M0 (mean of the eye's history).
- **H2.** M4 (skewed slopes) has a lower continuous ranked probability score (CRPS) than M3, with both fitted in Stan.
- **H3.** A model with baseline age, MTD and PSD predicts an eye's later slope with lower squared error than the development-set mean slope.

Each may fail, and failure is a reportable result.

## 3. Cohorts

Rules are applied in this order. They live in `config/study.yaml` and `cohorts.py`, and use no judgement at run time.

### UWHVF, all cohorts

1. **One record number per person.** 42 record numbers share an identical exam with another number. They form 21 pairs, treated as 21 people. The number with more exams is kept, and ties keep the lower number.
2. **Age 18 or over** at the patient's first recorded exam. Otherwise the patient leaves with both eyes.
3. **Exams with MTD above +5 dB are removed one by one.** The eye stays. "First exam" and time zero then refer to the first retained exam.
4. **Same-day repeats:** keep the lowest exam number. None exist in this version. Exams a day or more apart are separate exams.
5. **Order:** by time, then exam number.
6. **Abnormal field:** the mean MTD of the first two retained exams is −2.0 dB or lower.

### Additional rules

| Cohort | Rule | Patients / eyes | Development | Protected |
|---|---|---|---|---|
| Rate | ≥3 exams; last ≥1.0 year after first | 2,053 / 3,593 | 1,423 / 2,486 | 630 / 1,107 |
| Forecast (H1, H2) | Landmark and target below | 1,075 / 1,857 | 752 / 1,301 | 323 / 556 |
| Risk (H3) | Landmark is the 2nd exam; then ≥4 later exams, first to last ≥2.0 years | 661 / 1,106 | 456 / 769 | 205 / 337 |

All limits are inclusive, with an allowance of 1e-9 years for rounding. A patient in several cohorts is always on the same side of the split.

**Forecast algorithm, for each eye**

1. The **landmark** is the earliest exam that is at least the 3rd and at least 1.0 year after the first.
2. **History** is every retained exam up to and including the landmark.
3. The **target** is the first exam 1.0 to 3.0 years after the landmark.
4. An eye with no such target leaves the cohort. Later landmarks are *not* tried, so each eye gives one forecast.
5. The target's date is given to the model. Its value is not.

### GRAPE

| Set | Patients / eyes |
|---|---|
| E1 main: open-angle glaucoma with baseline RNFL | 128 / 237 |
| E1 sensitivity: also baseline mean RNFL above 60 µm | 115 / 201 |
| E1 sensitivity: angle-closure eyes with RNFL added | 132 / 244 |

These cohorts require later visits, so results describe people who return. R3 examines this.

## 4. Outcomes

| | UWHVF | GRAPE |
|---|---|---|
| Primary | H1, H2: MTD (dB) at the target exam. H3: least-squares MTD slope over the exams after the landmark | Mean sensitivity (dB) over 59 locations |
| Secondary | Later slope faster than −1.0 dB/year | Published labels, described only |

MTD, manufacturer MD and mean sensitivity are different quantities. They are never pooled or relabelled. GRAPE values recorded as "not seen" count as 0 dB in the mean and as censored in pointwise models.

## 5. Estimands

### Prediction (H1, H2, H3)

The expected loss for a **new patient** from the same clinic population who returns as the cohort requires, given only information available at the landmark. Patients count equally, whether they contribute one eye or two. Unrecorded treatment changes are part of the course being predicted.

### GRAPE association (E1)

**What version 0.1 got wrong.** It said a correlated random intercept adjusts for baseline sensitivity. It does not. In a mixed model, the RNFL-by-time coefficient compares eyes that differ in RNFL *whatever their baseline sensitivity*. Thinner RNFL goes with lower sensitivity, so that coefficient mixes the two.

With RNFL *x* in units of 10 µm, centred:

`Y = b0 + b1·x + (b2 + b3·x)·t + (u0 + v0) + (u1 + v1)·t + e`

| Estimand | Formula | Meaning |
|---|---|---|
| **Primary: β\*** | `b3 − γ·b1`, where `γ = cov(true intercept, true slope) / var(true intercept)`, adding patient and eye parts | Slope difference per 10 µm between eyes with the same *true* baseline sensitivity, age and IOP |
| Secondary: b3 | `b3` | Slope difference per 10 µm *without* holding baseline sensitivity fixed |
| Sensitivity | Later visits only, with observed baseline sensitivity, and its interaction with time, as covariates | Slope difference at equal *observed* baseline sensitivity |

β\* uses the error-free baseline and so avoids bias from measurement error. It relies on the linear normal model and on a poorly estimated γ. The sensitivity analysis avoids that assumption but adjusts for a noisy baseline. **All three are reported together.** If β\* and the sensitivity analysis differ in sign, or by more than one standard error of β\*, the result is reported as dependent on the adjustment method.

The interval for β\* comes from a patient-level bootstrap that repeats the whole fit. If more than 5% of refits fail or are singular, β\* is reported as unstable and the sensitivity analysis is used to describe the adjusted association.

**E1 is not causal and is not evidence about repeated OCT.**

### Simulated trials (S1 to S4), following ICH E9(R1)

| Attribute | Definition |
|---|---|
| Population | Adults with treated open-angle glaucoma and MD between −3 and −18 dB |
| Treatments | Hypothetical neuroprotective add-on against placebo, both with usual pressure-lowering care |
| Variable | Rate of MD change over 24 months, one study eye per patient |
| Summary | Difference in mean slope (dB/year) |

| Intercurrent event | Main strategy | Sensitivity |
|---|---|---|
| Change in pressure-lowering drugs | Treatment policy | None |
| Stopping study drug | Treatment policy | Hypothetical: as if continued |
| Glaucoma or cataract surgery in the study eye | Treatment policy | Hypothetical: fields after surgery set aside |
| Death | While alive | None |

Missed visits and withdrawal are missing data, not intercurrent events. The estimand holds only in the simulated world.

## 6. Models

Eye *j* of patient *i*, *t* years from the first retained exam:

`Y_ijt = (b0 + u0_i + v0_ij) + (b1 + u1_i + v1_ij)·t + e_ijt`

| Model | Description |
|---|---|
| M0 | Mean of the eye's history |
| M1 | Least-squares line per eye, extrapolated |
| M2 | Population slope with an eye intercept |
| **M3** | **Nested Gaussian mixed model above; intercept and slope correlated at each level** |
| **M4** | **M3 with skewed slopes (Gaussian plus exponential)** |
| M5 | M4 with a learning term and noise that depends on level |
| M6 | Pointwise censored model with visit effects, on a subset |
| M7 | M3 with curved time |

**Software.** M3 is fitted in `lme4` by REML and again in Stan. H1 uses the `lme4` fit. H2 uses Stan for both models, so that it compares slope distributions and not software.

**If a fit is singular or fails to converge,** simplify in this order and report it: remove the eye-level correlation, then the patient-level correlation, then the eye-level slope. The patient level is never removed. The order is applied on development data and fixed before the protected run.

**Bayesian fits.** Priors are weakly informative on the dB scale: population slope Normal(−0.3, 0.5), residual SD half-Normal(2), slope SD half-Normal(0.5). They are checked by prior predictive simulation, may be refined on development data only, and are frozen with each specification. Sensitivity doubles and halves each scale. A fit is interpreted only if R-hat is below 1.01, bulk and tail effective sample sizes exceed 400, there are no divergent transitions, and posterior predictive checks are acceptable. Otherwise it is reported as failed.

**H3 model.** Mixed regression of later slope on baseline age, MTD and PSD, linear terms, with a random patient intercept. Predictors are means over the first two exams, except age, which is taken at the first. Each stored predictor carries the time of its last measurement, and code refuses any that is later than the landmark.

**V1.** Three models on LEI-SFD: (a) field only, no pooling; (b) **field only, pooled**; (c) **joint field and RNFL, pooled**. The question is (c) against (b). LEI-SFD gives OCT and field independent noise, which favours (c), so V1 is repeated with correlated noise added. Every output says "synthetic".

### GRAPE parameter budget

- E1 has **three** terms in the slope: RNFL, age and IOP, each with its main effect. E2 replaces RNFL with corneal thickness. No variable selection, splines or interactions.
- **Why three.** RNFL is the question. Age and IOP are the recorded variables most plausibly related to both RNFL and progression. A longer list is not affordable with 128 patients.
- **GRAPE is too small for a prediction model.** One published criterion asks for the residual SD to be estimated within 10% ([Riley 2019](https://doi.org/10.1002/sim.7993), abstract read). That needs 233 residual degrees of freedom with independent observations. GRAPE has 128 patients. E1 and E2 therefore estimate associations, and no risk score is built.
- **Expected precision.** With assumed residual SDs of 1 to 2 dB and slope SDs of 0.3 to 0.6 dB/year, the standard error of b3 is about 0.02 to 0.05 dB/year per 10 µm (`results/planning_precision.csv`). β\* will be less precise. An interval that includes zero is not evidence of no association.

## 7. New patients: what a forecast may use

1. **Population parameters** (fixed effects, variances, priors) are estimated from development patients only. In cross-validation they come from the training folds only.
2. **Patient and eye effects** of a new patient are the conditional distribution given those parameters and the patient's **permitted history**. Nothing is refitted with the new patient's data.
3. **Main analysis:** each eye's effects are conditioned on that eye's own history. M0 and M1 can use nothing else, so the comparison is like for like.
4. **Secondary analysis:** M3 and M4 may also use the other eye's exams dated on or before the landmark, matched by recorded age. This shows what the patient level adds in use.
5. Point forecasts are predictive medians. Predictive distributions include residual noise.
6. In Stan, population parameters are averaged over the development posterior. Patient effects are drawn for each posterior draw given the history.

`forecasting.py` enforces items 1 and 2, and tests try to break them.

## 8. Partition

- **One assignment for the whole of UWHVF,** shared by all cohorts and hypotheses: 2,708 development and 1,163 protected record numbers.
- **Rule.** People are ranked by SHA-256 of seed 20261223 and record number, and the first 30% are protected. Linked record numbers count as one person.
- **Inputs.** Record numbers, plus the links between those that share an exam. No outcome is used.
- **Committed:** algorithm, seed and membership hash. **Not committed:** the membership list. The record numbers are public and the rule is known, so anyone with the data could rebuild the list. This prevents accidents, not intent.
- **GRAPE has no hold-out.** It uses patient-grouped five-fold cross-validation repeated 50 times, called internal validation.
- Published work may have used UWHVF patients who are protected here. The split guards against our own tuning, not against prior literature.

## 9. Protected evaluation

**No protected outcome is opened until the specifications of H1, H2 and H3 are all frozen.** Then all three are evaluated in **one run**. Because nothing is seen early, no result can influence another specification, and Holm's method applies to the full family.

| Step | Requirement |
|---|---|
| Freeze | Model code, priors, simplification level and scoring code committed for each hypothesis, with the commit recorded in `config/protected_access.yaml` |
| Authorise | The project owner approves in writing; the approver is named in the same file |
| Tag | `confirm-v1` at the exact commit, with a clean working tree |
| Rehearse | The same command runs end to end on synthetic data |
| Run once | The gate opens once and writes to `governance/protected_access_log.jsonl`. Refused attempts are logged too |
| Report | All three results are released together, whatever they show |

- A crash before any score is seen may be rerun after a logged amendment. The fix may not change a specification.
- **If a model cannot be evaluated** (for example M4 never converges), its hypothesis stays in the family with p = 1.
- If a result must be released early, the plan is amended *before* opening anything, and each hypothesis is then tested at 0.05/3.
- The initial research report comes before this run. It uses **development cross-validation only** and labels its results as such.

## 10. Loss, comparison and uncertainty

**Patient-weighted loss.** For patient *i* with eyes *j*: average the loss over the patient's eyes, giving `L_i`, then average `L_i` over patients.

| Hypothesis | Loss per eye |
|---|---|
| H1 | Absolute error of the point forecast |
| H2 | CRPS of the predictive distribution |
| H3 | Squared error of the predicted slope |

**Paired comparison.** `D_i = L_i(comparator) − L_i(model)`, one value for each patient.

- **Test:** two-sided one-sample t-test on `D_i`. A difference in the wrong direction gets p = 1.
- **Interval:** 95% patient-level bootstrap, 10,000 resamples, percentile method. Development parameters stay fixed, so it reflects the sampling of test patients only. This is stated with each result.
- **Check:** a sign-flip permutation test on `D_i`. If it disagrees with the t-test about significance, both are shown and the claim is weakened.
- Eyes are never treated as independent in any interval or test.

**Practical size.** These thresholds are pragmatic. **They are not clinically validated.**

| Hypothesis | Threshold | Reason |
|---|---|---|
| H1 | 0.10 dB in MAE | About a tenth of a 0.94 dB test-retest SD ([Montesano 2024](https://doi.org/10.1167/tvst.13.4.15)); smaller gains would be lost in one field's noise |
| H2 | 0.05 dB in CRPS | Half of the above, because better tails affect fewer eyes |
| H3 | Out-of-sample R² of 0.05 | Below this, baseline data barely improve on the average slope |

| Result | Wording |
|---|---|
| Not significant after Holm | Not shown |
| Significant, estimate below the threshold | Detectable, too small to matter in practice |
| Significant, estimate at or above the threshold, interval reaches below it | Supported; practical size uncertain |
| Significant, whole interval above the threshold | Supported and practically relevant |

**Likely precision.** If patient-level loss differences have an SD of 0.6 dB, one H1 comparison has 85% power for a true 0.10 dB gain, or 72% at the first Holm step. If the SD is 1.0 dB, those fall to 43% and 27%. The true SD is unknown until Phase 2 estimates it on development data. **A non-significant H1 may therefore reflect low power,** and the report must say so.

**Other measures, descriptive:** RMSE, bias, 50%, 80% and 95% coverage and width, by horizon and baseline severity; calibration intercept and slope; for the binary outcome, AUC, Brier score, calibration and decision curves, never accuracy alone.

**Reliability and noise ceiling.** Patients' true rates are never observed. Two quantities are therefore model-based and labelled as such:

- *Reliability* is the share of variance in observed slopes that a fitted model attributes to true slopes. It inherits that model's assumptions.
- *Noise ceiling* is the error a perfect forecaster would still make because the target exam is noisy. It is shown as a **range** for residual SDs from 0.94 to 1.97 dB. No model's score is divided by it, and it is not called the maximum achievable performance.

Only in synthetic data are slope errors measured against truth.

## 11. Multiple testing

H1, H2 and H3 form one family at two-sided 0.05 with Holm's method. H1 needs both comparisons, so it contributes the larger p-value. It covers the whole study, not each phase. Everything else is reported as estimates with intervals and no significance claims.

## 12. Missing data and visit timing

"Missing", "censored at the measurement limit" and "never collected" are stored separately. Never-collected variables are not imputed.

| Problem | Main approach | Check |
|---|---|---|
| Unequal visits, early end of follow-up | Likelihood-based mixed model, valid if data are missing at random | R1, R2 |
| Visits triggered by worsening | Gap times modelled on the last observed MTD and its last change, in development data; then slopes weighted by inverse visit intensity | R3 |
| Target exists only for returners | Compare baseline features of eyes with and without a target; weight forecasts by inverse probability of having one | R3 |
| GRAPE RNFL missing for 19 eyes | Complete cases | Multiple imputation, 20 datasets, grouped by patient |
| UWHVF sex missing for 914 record numbers | Sex is not a main predictor | Missing category |
| Diagnosis, treatment, test strategy and reliability not in UWHVF | Cannot be fixed; stated with each result | Simulated bias where possible |

If gap times depend on recent worsening, slopes from the main model are described as possibly biased by visit timing.

### Limits from treatment

Treatment is unrecorded in both real datasets and responds to disease. Faster or worse eyes are treated more, which can hide or reverse associations with IOP, RNFL and baseline damage. So:

- slopes are "under unrecorded care", never "natural history";
- no covariate effect is read as what would happen if it were changed;
- no treatment benefit is inferred, in either direction.

## 13. Trial simulations

**Every treatment effect is hypothetical.** Tables and figures carry the label "Simulated: hypothetical treatment effect". Aims: compare endpoints (S1), visit schedules (S2), enrichment (S3) and analysis models (S4).

| Factor | Base case | Variations |
|---|---|---|
| True slopes | Exponential, mean −0.377 dB/year (Montesano 2024) | Gaussian; log-gamma; UWHVF *development* estimates after removing noise |
| Within-eye SD | 0.94 dB (test-retest) | 1.5 and 1.97 dB; level-dependent |
| Effect | 30% slowing | **0%**, 20%, 50%; responders only; delayed onset |
| Visits | 9 over 24 months, even | Clustered at both ends; 5 visits; 18 months |
| Dropout | 10%, at random | 0%, 20%; related to true slope |
| Learning | None | Early improvement over the first visits |
| Eyes | One per patient | Two correlated eyes |
| OCT | Published rates, noise and floor | Independent or correlated noise; equal or unequal effect |

Factors vary one at a time, plus a few prespecified combinations.

**Endpoints.** MD slope; event-based progression; RNFL slope; both combined as co-primary with Hochberg's method, or as a joint test. An RNFL result is never called a clinical benefit.

**Enrichment (Phase 6B).** None; severity window; predicted fast progression; observed run-in slope; low test-retest variability. Until the protected run, the accuracy of "predicted fast progression" comes from development cross-validation and is shown as a range. If H3 shows no useful prediction, that is the accuracy used. Selection data and trial baseline are generated as *separate* measurements. Each design reports people screened, people randomised, tests performed and total duration.

**Size.** 10,000 replicates for Type I error (worst-case Monte Carlo SE 0.22 percentage points at 5%) and 2,000 for power (1.1 points). Type I error is checked **before** power. A method outside 4.5% to 5.5% is flagged and its power is not compared as if valid.

**Validation.** The simulator must reproduce closed-form power for two slopes, a published result with fully stated inputs, and the direction and rough size of the Wu 2019 and Montesano 2026 combined-endpoint findings, each under its own assumptions. If that is impossible from what the papers report, this is documented.

**Planning illustration.** Closed form, one eye per patient, 30% effect, 80% power, no dropout. These are hypothetical and are not study results:

| Residual SD | 9 visits, even | 9 visits, clustered |
|---|---|---|
| 0 (noise-free limit) | 130 per arm | 130 per arm |
| 1.0 dB | 458 per arm | 319 per arm |
| 1.97 dB | 1,400 per arm | 863 per arm |

## 14. Sensitivity analyses

| ID | Variation |
|---|---|
| R1 | Shift unobserved later values by −0.25 to −1.0 dB and find where conclusions change |
| R2 | Pattern: early against late leavers |
| R3 | Informative visit timing and selection of returners (section 12) |
| R4 | Noise: constant, level-dependent, heavy-tailed |
| R5 | Cohort rules: baseline cut-off; exams above +5 dB kept; 4 or 5 history exams; first exam dropped for learning; linked record numbers removed entirely |
| R6 | One random eye per patient |

On protected data, R4 to R6 use the frozen models and are descriptive. A conclusion is called robust only if its direction holds in every row and its size stays above the threshold.

## 15. Validation

| Layer | Method | Clinical evidence? |
|---|---|---|
| Code | Recover known parameters from simulated data; compare R and Python | No |
| Bayesian computation | Simulation-based calibration on a small model | No |
| Joint-model method | LEI-SFD true slopes, **synthetic** | **No** |
| Internal | Patient-grouped cross-validation, development only | Yes, exploratory |
| Held-out | Protected UWHVF patients, once | Yes, one clinic |
| Across datasets | Direction only, in GRAPE | Weak. Not external validation of the same model |

Results in reports appear under three separate headings: patient data, synthetic verification and trial simulation. Synthetic and simulated numbers never support a statement about patients.

## 16. Reporting and limits

All prespecified results are published, including nulls and failed fits. Prediction work follows TRIPOD+AI and simulations follow ADEMP. Nothing is presented as clinical advice or as ready for regulators.

1. UWHVF has no diagnosis, treatment, IOP or test strategy.
2. Some people may still appear under two record numbers, if the two share no exam.
3. No open data allow a real test of repeated OCT.
4. GRAPE is small, short, young and from one centre.
5. True slopes are never observed in patients.
6. Returning patients differ from those who leave.
7. Trial results depend on assumptions taken from other cohorts.

## 17. Amendment log

"Data seen" says whether development or other data informed the change.

| Version | Date | Change | Reason | Data seen |
|---|---|---|---|---|
| 0.1 | 2026-12-23 | First draft | Phase 0 | Structure only |
| 1.0 | 2026-12-23 | One patient assignment for all cohorts | Separate splits would let a patient be in training for one hypothesis and testing for another | No |
| 1.0 | 2026-12-23 | 42 record numbers linked as 21 people, kept on one side, one number each analysed | Identical exams found under two numbers. In a draft split that was never used, some pairs straddled the two sides | Yes: exam identity in all UWHVF records. No outcome over time |
| 1.0 | 2026-12-23 | One landmark per eye: earliest exam that is ≥3rd and ≥1 year on, with all history to that point. Version 0.1 read as exactly 3 exams | Removes an unclear rule and a choice among several landmarks | No |
| 1.0 | 2026-12-23 | Exams above +5 dB removed singly; exact order, limits and same-day rules | Ambiguous before | Yes: count of affected exams (56) |
| 1.0 | 2026-12-23 | Random effects of new patients conditioned on own-eye history; other eye secondary | Not stated before; keeps comparisons like for like | No |
| 1.0 | 2026-12-23 | Patient-weighted loss, paired patient-level test, wrong direction gets p = 1 | Weighting and test were not defined | No |
| 1.0 | 2026-12-23 | One joint protected run after H1 to H3 are all frozen, replacing separate runs in Phases 3 and 5 | Releasing H1 and H2 first could influence H3, and Holm needs all p-values | No |
| 1.0 | 2026-12-23 | Practical thresholds for H2 and H3; all described as not clinically validated | Only H1 had one | No |
| 1.0 | 2026-12-23 | Noise ceiling and reliability described as model-based ranges | True rates are never observed | No |
| 1.0 | 2026-12-23 | E1 estimand redefined as β\*; random intercept no longer said to adjust for baseline | The earlier statement was wrong | No |
| 1.0 | 2026-12-23 | GRAPE budget justified; no risk score; corneal thickness only in E2 | Earlier figure came from binary labels, not this outcome | Yes: number of eligible patients, visit times and baseline RNFL, for precision |
| 1.0 | 2026-12-23 | Surgery, death and drug stopping given strategies | Version 0.1 covered two events | No |
| 1.0 | 2026-12-23 | Visit timing: specific gap-time model and returner weighting | Version 0.1 was vague | No |
| 1.0 | 2026-12-23 | Bootstrap raised from 2,000 to 10,000 resamples | Steadier interval ends | No |
| 1.0, amendment 1 | 2026-12-23 | **E1 and E2 only.** β\* is computed from the full nested structure (section 4), even when that fit is singular. The simplification order is used only if the full structure does not converge. The estimate after the original order is still reported. The 5% stability rule, the later-exams estimate and everything about H1 to H3 are unchanged | On synthetic data the original order failed the recovery rule: bias +0.0192 dB/year per 10 µm, 16.5 Monte Carlo SEs. It sets the intercept-slope covariance to zero in 29% of data sets, so β\* turns into b3. The full structure passed: +0.0011, 1.1 SEs. This possibility and its remedy were written down before the simulation ([specification](PHASE_4A_SPECIFICATION.md), section 4) | No model had been fitted to GRAPE outcomes. First-exam sensitivity by RNFL group had been seen |
