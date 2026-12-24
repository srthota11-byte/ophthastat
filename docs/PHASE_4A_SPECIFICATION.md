# Phase 4A specification: baseline RNFL and later field change in GRAPE

**Version 1.1, 23 December 2026. Version 1.0 was committed before any link between a baseline measurement and a GRAPE outcome was examined; the change log lists what came later.** It fills in details that the frozen [statistical analysis plan](STATISTICAL_ANALYSIS_PLAN.md) (SAP 1.0, sections 3 to 6, 12 and 14) leaves open. Values are in [`config/biomarker_models.yaml`](../config/biomarker_models.yaml).

**This phase estimates associations.** It does not predict, classify, or estimate treatment effects, and it is not causal. RNFL was measured **once**, at baseline. No result here concerns repeated OCT.

## 1. What was already known

- Cohort sizes, visit times, and the separate distributions of RNFL, corneal thickness, IOP and mean sensitivity (Phase 1).
- Correlations of baseline RNFL with age, IOP and corneal thickness, and between the two eyes' RNFL. These were seen while this document was written, to set the synthetic data. No visual field value was used.
- **Not seen:** RNFL, IOP, age or corneal thickness against any mean sensitivity, at baseline or later; any slope of mean sensitivity.

## 2. Cohort and measurements

| Set | Patients / eyes / exams | Use |
|---|---|---|
| **Main:** open-angle glaucoma with baseline RNFL | 128 / 237 / 1,021 | E1 |
| RNFL above 60 µm | 115 / 201 / 864 | Floor sensitivity |
| Angle-closure eyes added | 132 / 244 / 1,052 | Diagnosis sensitivity |
| All open-angle eyes | 139 / 254 / 1,078 | E2; imputation (17 eyes without RNFL) |

The run stops if the pipeline gives other sizes. "Open-angle" is the category recorded by GRAPE. Its criteria come from the dataset paper and cannot be checked here.

| Quantity | Definition | Unit in the models |
|---|---|---|
| Outcome | **Mean sensitivity** over 59 locations, Octopus 900 G1. "Not seen" counts as 0 dB; the two blind-spot locations are left out. It is **not** MD or MTD, is not age-corrected and is never pooled with UWHVF | dB |
| Time | Years since the eye's first exam | years |
| RNFL | Mean thickness, Cirrus, first visit | 10 µm |
| Age, IOP | First visit | 10 years, 5 mmHg |
| Corneal thickness | First visit; E2 only | 30 µm |

Predictors are centred on the mean over the eyes of each cohort. Stored values keep three states apart: never collected (treatment, repeated OCT), missing (RNFL), and censored ("not seen").

## 3. Models and estimands

For eye *j* of patient *i*, with baseline RNFL *x*, age *a* and IOP *p*:

`Y = b0 + b1·x + c1·a + d1·p + (b2 + b3·x + c3·a + d3·p)·t + (u0 + v0) + (u1 + v1)·t + e`

*u* are patient effects and *v* eye effects, each with a correlated intercept and slope. Fitted by REML in `lme4`.

| Estimand, dB/year per 10 µm | How it is computed | Holds fixed |
|---|---|---|
| **β\*, primary** | `b3 − γ·b1`, `γ = (cov u + cov v) / (var u0 + var v0)` | Age, IOP and **true** baseline sensitivity |
| **b3** | Coefficient of RNFL × time | Age and IOP only |
| **Later visits** | Coefficient of RNFL × time in the same model fitted to visits after the first, with the first visit's mean sensitivity and its product with time added | Age, IOP and **observed** baseline sensitivity |

**All three always appear together.** A fourth number, b3 with neither age nor IOP, is shown as a supplement and labelled "unadjusted".

A positive value means that eyes with thicker RNFL decline more slowly.

**Why β\* works.** Given the covariates, true intercept *A* and slope *S* are jointly normal, so `E(S | A, x) = … + b3·x + γ·(A − b0 − b1·x)`. The coefficient of *x* at fixed *A* is `b3 − γ·b1`. A random intercept alone gives b3, which mixes both routes.

**Why the later-visits estimate differs even when both are right.** Observed baseline is true baseline plus noise. Conditioning on it removes only part `λ = var(A | x) / (var(A | x) + σ²)` of the confounding, so its target is about `b3 − λ·γ·b1`. The first exam is not in its outcome, so its noise does not create false regression to the mean. A model of *change from baseline* on observed baseline would have that fault, and is not used.

**Assumptions of β\*:** straight lines, normal effects, constant noise, the same γ between patients and within patients, and data missing at random given what is modelled. The third row avoids the first normality assumption but adjusts for a noisy baseline.

**Plan's rule for disagreement:** if β\* and the later-visits estimate differ in sign, or by more than one standard error of β\*, the result is reported as **dependent on the adjustment method**.

**Exploratory check of the baseline definition.** The later-visits model is repeated with the mean of the first two exams as baseline, and outcomes from the third exam on.

## 4. Fitting, simplification and failures

- Two optimisers, as in Phase 2. "Fails" means that neither ends without a warning. "Singular" is `isSingular` at 1e-4. Every attempt is stored.
- The plan's simplification order applies: drop the eye correlation, then the patient correlation, then the eye slope.
- **A known problem.** Steps 1 to 3 set part or all of the intercept-slope covariance to zero, which changes γ by assumption. At steps 2 and 3, γ = 0 and β\* equals b3. So β\* is computed in **two** ways: after the plan's simplification, and from the full structure even if singular. Both go through the synthetic validation. The plan's version is primary. **If it fails to recover β\* and the full structure succeeds, a dated amendment is written before the real fit**, on synthetic evidence only. If both fail, β\* is not interpreted.
- No variable selection, splines or interactions other than those above. Three predictors, as budgeted in the plan.

## 5. Uncertainty

- 95% percentile intervals from a **patient-level bootstrap**, 10,000 resamples for the main cohort and 2,000 elsewhere. A drawn patient brings both eyes and all visits. Each copy of a patient gets its own patient and eye labels.
- All three estimands come from the same resample, so their differences also get intervals.
- Each resample repeats the whole fit from the structure that was used for the estimate. Covariate centres stay fixed. One optimiser without extra warnings checks is used for speed.
- **If more than 5% of refits fail or are singular, β\* is called unstable** and the later-visits estimate describes the adjusted association, as the plan says. Singular refits stay in the interval; failed ones are counted.
- **Expected in advance:** in trial fits to synthetic data with this many eyes, about 40% of fits were singular even though the model was correct. So the plan's label "unstable" is likely whatever the data show. It will be applied and explained.

No p-values and no significance claims are reported.

## 6. Precision, before any outcome was fitted

From GRAPE's visit times and RNFL values with **assumed** variances ([`precision.csv`](../results/phase4a/precision.csv)). They apply to b3. β\* and the later-visits estimate will be less precise, by an amount that the validation will show.

| Assumption changed from the base case | SE of b3 | Width of 95% interval |
|---|---|---|
| Base: noise 1.5 dB, slope SD 0.45 dB/year, half of the variance shared by the eyes | 0.036 | 0.14 |
| Noise 1.0 or 2.0 dB | 0.029 or 0.044 | 0.12 or 0.17 |
| Slope SD 0.30 or 0.60 | 0.032 or 0.042 | 0.13 or 0.16 |
| Share between eyes 20% or 80% | 0.036 or 0.037 | 0.14 or 0.14 |
| Follow-up half or twice as long | 0.060 or 0.026 | 0.24 or 0.10 |
| RNFL spread 25% smaller or larger | 0.049 or 0.029 | 0.19 or 0.11 |

**Reference size: 0.10 dB/year per 10 µm.** The middle half of the eyes spans 24 µm, so this is about 0.24 dB/year between the 25th and 75th percentiles, close to a typical mean decline in treated glaucoma. It is a pragmatic yardstick and **not clinically validated**. It will not be changed after the results.

**Reading.** GRAPE can probably separate an association of 0.10 from zero for b3 (power 78% in the base case), but not one of 0.05. An interval that includes zero is not evidence that there is no association.

## 7. Synthetic validation

Outcomes, RNFL, age and IOP are random numbers. Patients, eyes and visit times follow GRAPE's real pattern, so visits are unequal and irregular. There are 2,000 data sets for each scenario.

| Scenario | Purpose |
|---|---|
| **Confounded (acceptance)** | β\* = 0, but thin RNFL goes with low baseline, and low baseline with faster loss. b3 is then 0.084 |
| Null | No association and no confounding |
| Positive, negative | β\* = +0.10 or −0.10, with confounding |
| Strong structure-function link; high noise; small slope variance | Harder versions |
| Many patients | 1,024 patients: is bias a small-sample matter? |
| Noise grows with damage; skewed slopes | **Wrong model on purpose** |
| RNFL floor | RNFL cannot read below 57 µm, so the estimate should shrink. No exact target exists |
| Missing RNFL | 7% missing, more often in patients with low baseline; complete cases and imputation |

Reported: truth, mean estimate, bias, Monte Carlo standard error (MCSE), empirical SE, failures and singular fits, and for b3 and later visits the coverage of model-based intervals. Bootstrap coverage of all three is checked on 250 data sets with 200 resamples each in two scenarios (MCSE about 1.4 points).

**Gate.** In the confounded scenario, the bias of β\* must be within 2 MCSE. The validation is committed **before** the real outcomes are fitted.

## 8. Missing RNFL

17 open-angle eyes have no RNFL; 11 patients have none in either eye. Main analysis: complete cases. Sensitivity: **20 imputed data sets**.

- **Imputation model.** RNFL follows a normal model with age, IOP and corneal thickness and a patient effect shared by the eyes. The outcome follows the E1 model. Both together give an exact normal distribution of each missing RNFL given the patient's **whole outcome course**, covariates and the other eye's RNFL. Imputation therefore uses the same model as the analysis.
- **Parameter uncertainty.** Each data set starts from a bootstrap sample of patients and runs 20 rounds of "draw the missing values, refit both models". The last parameters are used to impute the original data.
- **Convergence** is judged from the course of b3 and the mean imputed RNFL over the rounds.
- **Pooling:** Rubin's rules, with the variance within each data set from 200 patient-level resamples.
- **Assumption:** missing at random given these variables. Whether that holds cannot be checked. Only RNFL is imputed. No later OCT is invented.

## 9. Other sensitivity analyses

| Check | Rule |
|---|---|
| RNFL floor | Only eyes above 60 µm, as frozen in the plan. No other threshold is tried |
| Diagnosis | Angle-closure eyes added |
| "Not seen" locations | (a) counted as −5 dB and not 0; (b) eyes with more than 10% unseen locations at baseline left out |
| Simplification | All three estimands at every step of the order |
| Influence | Each patient left out in turn |

Informative visits, noise models, one random eye and pattern mixtures (R1 to R6) stay in Phase 7. The plan's cross-validation for GRAPE concerns predictions. None is made here, so it is not run.

## 10. E2, exploratory

The same model with corneal thickness in place of RNFL, in all open-angle eyes. The associations of corneal thickness and of IOP are reported with the same three estimands. A second fit uses the main cohort only. No other variable is examined and no risk score is built.

## 11. Diagnostics

Residuals against fitted values, normal plots, residual spread by baseline sensitivity, random effects, patient influence, RNFL range. Anything added after seeing results is labelled **post hoc**. Tables show groups of at least 10 patients and no individual records. Points in figures carry no identity and are binned where they show single eyes.

## 12. Order of work

1. This document, settings and precision table are committed.
2. Code and tests are committed.
3. The validation runs and is committed. An amendment follows if section 4 requires it.
4. Only then are the real outcomes fitted.

**Feasibility.** One fit takes about 0.1 seconds. The validation needs about 2 hours and the real analysis about half an hour on 4 cores. Free software only.

## Change log

| Date | Version | Change | Results seen |
|---|---|---|---|
| 2026-12-23 | 1.0 | First version | None from GRAPE outcomes. Speed trials on synthetic data |
| 2026-12-23 | 1.0 | Settings gained `structure_rule: plan`, which names the version of β\* that section 4 makes primary. The code refuses to fit real outcomes until that version has passed the gate in section 7 | None from GRAPE outcomes |
| 2026-12-23 | 1.0 | **Disclosure.** The baseline table made with the code commit `8af2bdd` lists first-exam mean sensitivity separately for eyes at or below 60 µm (mean 14.8 dB) and above (22.0 dB). That is a baseline structure-function association, seen before the synthetic validation was finished. The commit message says that no baseline measure was related to an outcome, which is wrong for baseline sensitivity. Nothing in this specification or in the settings was changed because of it | Baseline sensitivity by RNFL group. No later exam and no slope |
| 2026-12-23 | 1.1 | **Section 4 applied.** In the acceptance scenario the plan's version of β\* failed the gate (bias +0.0192, 16.5 MCSE) and the full structure passed (+0.0011, 1.1 MCSE). `structure_rule` is now `full`, under [amendment 1 of the plan](STATISTICAL_ANALYSIS_PLAN.md#17-amendment-log). The plan's version stays in the table of simplification steps | None from GRAPE outcomes over time |
| 2026-12-23 | 1.1 | **Correction to section 7.** It said that an RNFL floor should shrink the estimate. The simulation shows a small bias **away from** zero (β\* +0.004, b3 +0.009). The floor compresses the RNFL scale among the most damaged eyes, so each recorded micrometre there stands for more loss | None from GRAPE outcomes over time |
| 2026-12-24 (UTC) | 1.1 | **Interval check recorded before the real fit.** The patient bootstrap covered β\* in 93% and 92% of 250 synthetic data sets, and b3 in 96% and 90% (Monte Carlo SE 1.3 to 1.9 points). Intervals may be slightly too narrow. The method is not changed | None from GRAPE outcomes over time |
