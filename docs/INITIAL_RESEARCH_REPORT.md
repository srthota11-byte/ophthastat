# Longitudinal Visual Field Modeling, Retinal Biomarker Associations, and Simulation-Based Ophthalmic Clinical Trial Design

24 December 2026

> **OphthaStat: preliminary computational research.** This report has not been peer reviewed. Nothing in it is clinically validated or suitable for a regulatory submission. It mixes three kinds of evidence, and they are kept apart throughout: real patient data, synthetic checks of the methods, and simulated trials in which every treatment effect is hypothetical.

## Abstract

**Background.** Glaucoma damages vision slowly, and visual field tests are noisy. This makes it hard to forecast the next field, to relate structure to function, and to run affordable trials.

**Objective.** To measure how well longitudinal models forecast visual fields, to estimate the association between baseline retinal nerve fiber layer (RNFL) thickness and later loss of sensitivity, and to find how measurement, schedule and dropout affect the size and accuracy of glaucoma trials.

**Methods.** Nested linear mixed models were compared with simple rules in the open UWHVF dataset, using patient-level cross-validation within a development partition. The RNFL association was estimated in 128 people with open-angle glaucoma (237 eyes) from the open GRAPE dataset, with three estimands and a patient-level bootstrap. Estimators were first tested on synthetic data with known answers. Trials were simulated with hypothetical effects. The analysis plan was written and frozen in the repository before any model was fitted. It is not an external preregistration.

**Results.** *Forecasting, internal development data:* the mixed model had a mean absolute error of 1.61 dB. Its gain was 0.096 (0.048 to 0.146) dB over the mean of the eye’s own history and 0.706 (0.579 to 0.839) dB over a separate line for each eye. *Association:* for each 10 µm of thicker baseline RNFL, the yearly change in mean sensitivity was +0.178 (+0.063 to +0.307) dB/year higher at equal true baseline sensitivity and +0.140 (+0.028 to +0.252) at equal observed baseline sensitivity. Without baseline adjustment it was inconclusive, +0.067 (−0.021 to +0.161). *Simulated trials:* a hypothetical 30% slowing needed 450 patients per arm when measurement noise was 0.94 dB and 1,515 when it was 1.97 dB. Dropout by true fast progressors biased the mixed model’s estimate by −28.3%.

**Conclusions.** Pooling information across patients helped far more against individual regression than against a plain average. The RNFL association is suggestive, but it is model-dependent and statistically unstable. In simulation, the higher of two published noise levels changed trial size more, relative to the base case, than any change of exam schedule tested.

**Limitations.** No confirmatory hypothesis was tested, and the protected test partition is unopened. UWHVF records no diagnosis. In GRAPE, RNFL was measured once, 28.6% and 89.5% of bootstrap refits were singular, and intervals may be too narrow. The original RNFL estimator failed its synthetic check and was amended before it was used on real outcomes. Trial sizes hold only under the stated assumptions.

## 1. Introduction

**Progression is slow and noisy.** Untreated open-angle glaucoma progresses at a median of 0.40 dB/year, but the mean is 1.08 dB/year because a minority of patients decline quickly ([Heijl et al. 2009](#ref-heijl2009)). Under routine care the median is close to zero ([Chauhan et al. 2014](#ref-chauhan2014)). A single visual field, by comparison, varies by about 1 dB to 2 dB from test to test ([Montesano et al. 2024](#ref-montesano2024); [Chauhan et al. 2008](#ref-chauhan2008)). The noise grows as sensitivity falls ([Russell et al. 2012](#ref-russell2012)), and all locations of one field can shift together on a bad day ([Bryan et al. 2015](#ref-bryan2015)). Several years of tests are therefore needed before one eye’s rate is known with any confidence.

**Pooling is the usual remedy.** Mixed models borrow strength across patients ([Laird and Ware 1982](#ref-laird1982)) and handle the correlation between a person’s two eyes, which must not be treated as independent ([Murdoch et al. 1998](#ref-murdoch1998); [Ying et al. 2017](#ref-ying2017)). The cost is shrinkage: normal models can understate the fastest decline ([Swaminathan et al. 2022](#ref-swaminathan2022)).

**Structure and function are related but not interchangeable.** The relation between RNFL thickness and sensitivity is curved, with a floor below which thickness stops falling ([Hood and Kardon 2007](#ref-hood2007); [Mwanza et al. 2015](#ref-mwanza2015)). *Change* in RNFL is associated with later field loss ([Swaminathan et al. 2021](#ref-swaminathan2021)). One well-known joint model improved estimates of progression, but it was compared with separate regression for each eye, so the benefit of structure cannot be told apart from the benefit of pooling ([Medeiros et al. 2012](#ref-medeiros2012)).

**Trials pay for the noise.** Lowering eye pressure slows field loss ([<span class="nocase">Heijl et al.</span> 2002](#ref-heijl2002); [Garway-Heath et al. 2015](#ref-garwayheath2015)), but trials with event endpoints need many patients. Slope endpoints need fewer ([Wu et al. 2019](#ref-wu2019trend)), and so may exams grouped at the start and end of follow-up ([Crabb and Garway-Heath 2012](#ref-crabb2012); [Wu and Medeiros 2018](#ref-wu2018)). Published simulations disagree on whether adding OCT helps ([Wu and Medeiros 2019](#ref-wu2019combined); [Montesano et al. 2026](#ref-montesano2026)), and imaging is not accepted as a surrogate for vision ([Medeiros 2017](#ref-medeiros2017)).

**Purpose of this work.** The points above are established literature. This project contributes a reproducible, leakage-controlled evaluation on open data, in which methods are tested on known answers first and failures are reported. It asks three questions:

1.  How much does a nested mixed model improve forecasts over simple rules?
2.  Is baseline RNFL associated with later change in sensitivity, and how far does the answer depend on the adjustment?
3.  How do noise, schedule and dropout change the size and accuracy of a hypothetical trial?

No claim of novelty is made. The literature search was targeted and not systematic.

## 2. Materials and methods

<div id="fig-workflow">

![](../results/report/figures/1_workflow.png)

Figure 1: **Study workflow.** Blue and orange columns use real patient data. The green column uses simulated data only. *Units:* counts of record numbers, patients, eyes and exams. *Limitation:* the columns answer different questions, and their results are never combined into one claim.

</div>

### 2.1 Datasets, provenance and licences

<div id="tbl-data">

Table 1: Real datasets.

| Dataset | Content | Use here | Licence |
|:---|:---|:---|:---|
| UWHVF ([Montesano et al. 2022](#ref-montesano2022)) | 3,871 record numbers, 7,428 eyes, 28,943 Humphrey fields from one US academic clinic | Forecasting | BSD 3-Clause |
| GRAPE ([Huang et al. 2023](#ref-huang2023)) | 144 patients, 263 eyes, 1,115 Octopus fields, with **one** baseline OCT | RNFL association | CC0 |

</div>

UWHVF records no diagnosis, treatment or eye pressure, so its patients are not described as having glaucoma. A third dataset, LEI-SFD, is synthetic ([Turpin et al. 2026](#ref-turpin2026)). It was checked and set aside for later work, and no result here uses it. Files were downloaded at fixed versions and verified by checksum. Raw and patient-level data stay outside the repository.

### 2.2 Cohorts and duplicate records

UWHVF record numbers are not verified unique people. Some shared identical exams, which suggested 21 repeated people. These are **suspected** repeats. The dataset’s authors have not confirmed them, and others may remain. Suspected pairs were kept in the same partition, and one record number of each pair was set aside.

- **Forecasting.** Models were trained on 1,423 patients (2,486 eyes, 12,992 exams). Forecasts were scored in 752 patients (1,301 eyes) who had at least 3 earlier exams and one 1 to 3 years later.
- **RNFL association.** Open-angle eyes with a baseline RNFL value: 128 patients, 237 eyes and 1,021 exams. Median follow-up was 2.4 years and mean age 41 years.

### 2.3 Measurements

- **UWHVF outcome:** mean total deviation (MTD, dB), the average difference from age-normal values.
- **GRAPE outcome:** mean sensitivity (dB) over 59 locations of the Octopus G1 pattern. It is **not** MD or MTD and is not corrected for age. The two datasets were never pooled.
- **RNFL:** mean thickness (µm) from Cirrus OCT at the first visit.

### 2.4 Analysis plan, amendment and protected data

The statistical analysis plan (SAP) was frozen in the repository before any outcome model was fitted. **It is an internal plan and was not registered externally.** Patients in UWHVF were divided at random, by person, into a development partition (2,708 record numbers) and a protected partition (1,163). Three confirmatory hypotheses are reserved for the protected partition. It has not been opened, so **H1, on forecasting, is neither confirmed nor rejected.**

The plan has one amendment. It concerns the RNFL estimator only and is described in section 2.6. It was logged after synthetic checks and **before any model was fitted to GRAPE outcomes**. First-exam sensitivity by RNFL group had been seen by then.

### 2.5 Forecasting models

<div id="tbl-models">

Table 2: Forecasting models.

| Model | Forecast |
|:---|:---|
| M0 | Mean of the eye’s earlier exams |
| M1 | Straight line fitted to that eye alone, extended |
| M2 | Mixed model with one common slope and a level for each eye |
| M3 | Nested mixed model: level and slope vary between patients and between eyes within patients |
| M7 | M3 with curved time in the population (exploratory) |

</div>

For patient *i*, eye *j* and time *t* in years, M3 is

> y<sub>ijt</sub> = (β<sub>0</sub> + a<sub>i</sub> + u<sub>ij</sub>) + (β<sub>1</sub> + b<sub>i</sub> + w<sub>ij</sub>) t + ε<sub>ijt</sub>

where (a, b) and (u, w) are correlated normal effects of patient and eye, and ε is independent normal noise. Models were fitted by restricted maximum likelihood in `lme4` ([Bates et al. 2015](#ref-bates2015)). A second R package and a separate Python likelihood gave the same mean slope.

**Validation.** Ten-fold cross-validation was grouped by patient, so both eyes and all visits of a person stay in one fold. A new patient’s forecast uses population values from other patients and that person’s own earlier exams. Later exams never enter. The measure is mean absolute error (MAE), with equal weight for each patient. A gain of 0.10 dB was set in the plan as the practical reference before any result was seen. It is not clinically validated.

### 2.6 RNFL estimands

A mixed model of mean sensitivity included RNFL, age and eye pressure, each with its product with time, and nested effects of patient and eye. “Association” is always the difference in yearly change for 10 µm of thicker baseline RNFL. **Positive values mean slower loss with thicker RNFL.** Following the estimand idea ([Kahan et al. 2024](#ref-kahan2024)), three quantities were defined and are reported together:

<div id="tbl-estimands">

Table 3: The three RNFL estimands.

| Estimand | Compares eyes with equal | Role |
|:---|:---|:---|
| β\* | age, eye pressure and **true** baseline sensitivity | Primary |
| Later exams | age, eye pressure and **observed** first sensitivity; only later exams are outcomes | Alternative adjustment |
| b3 | age and eye pressure only | No baseline adjustment |

</div>

The primary quantity is β\* = b3 − γ b1. Here b1 is the difference in baseline sensitivity for 10 µm of RNFL, and γ is the link between an eye’s baseline level and its slope.

**Synthetic check and amendment.** The planned estimator simplified the model whenever a fit was singular. A singular fit is one that puts a variance or correlation at the edge of its possible range. This estimator failed on synthetic data (section 3.3). Amendment 1 keeps the full structure even when the fit is singular.

### 2.7 Uncertainty and missing data

- **Clustering.** Intervals are 95% percentile intervals from resampling patients with both eyes and all visits (10,000 resamples in each main analysis).
- **Stability rule.** The plan calls an RNFL estimate **unstable** if more than 5% of its bootstrap refits are singular or fail.
- **Missing RNFL.** 17 open-angle eyes lack baseline RNFL. The main analysis leaves them out. A sensitivity analysis imputes them 20 times, assuming that they are missing at random.
- **Return visits.** Forecasts can be scored only in people who came back.

### 2.8 Simulated trials

Two arms are randomised 1:1 and followed for 24 months. Each synthetic patient has a true rate of decline, visits, measurement noise and possible dropout. The base case has a mean decline of 0.377 dB/year and noise of 0.94 dB, both from one published paper ([Montesano et al. 2024](#ref-montesano2024)), with 9 evenly spaced exams and 10% random dropout. The assumed effect is a **hypothetical** 30% slowing. In all, 54 designs vary one or more of these settings.

Three analyses were compared: a mixed model of all visits; two-stage slopes, meaning one line per patient followed by a comparison of means; and time to a published progression event. Sample size is the smallest size with 80% power. Type I error was measured in trials with no effect before power was studied. Results carry Monte Carlo error, as recommended for simulation studies ([Morris et al. 2019](#ref-morris2019)). Programs were checked against closed-form results, `lme4`, and published trial calculations ([Proudfoot et al. 2021](#ref-proudfoot2021); [Wu et al. 2019](#ref-wu2019trend); [Wu and Medeiros 2019](#ref-wu2019combined); [Montesano et al. 2026](#ref-montesano2026)).

Dropout may depend on what has been observed or on a patient’s unseen true rate. The second kind is informative and can bias mixed models ([Diggle and Kenward 1994](#ref-diggle1994)).

### 2.9 Reproducibility

Code is in Python and R under version control. Settings, seeds, package versions and code versions are stored with every result. Automated tests run on three operating systems with made-up data. Every result in this report is read from a results file by the program that builds it, and a separate check compares the finished text with those files.

## 3. Results

<a href="#tbl-evidence" class="quarto-xref">Table 4</a> summarises the evidence. The letter shows its type: **A** real data, internal cross-validation; **B** real data, observational association; **C** synthetic checks of methods; **D** simulated trials with hypothetical effects. **The four types answer different questions, and none of them shows that a treatment works.**

<div id="tbl-evidence">

Table 4: Consolidated evidence. A and B use real patients. C and D do not.

<div class="cell-output-display">

| Type | Question, data and sample | Method | Result | Uncertainty | Validation status | Main limitation |
|:---|:---|:---|:---|:---|:---|:---|
| **A** | **How well can a later field be forecast?** UWHVF, development partition. 752 patients, 1,301 eyes; models trained on 12,992 exams. | Nested linear mixed model (M3) against the mean of the eye’s history (M0) and a line per eye (M1) | Error 1.61 dB; gain 0.096 dB over M0 and 0.71 dB over M1 | 95% intervals: 0.096 (0.048 to 0.146) and 0.706 (0.579 to 0.839); 10,000 patient resamples | Development cross-validation, 10 folds of patients. Protected test unopened | Gain over M0 is below the 0.10 dB reference. No diagnosis or treatment recorded |
| **A** | **How reliable is one eye’s slope?** UWHVF, development partition. 1,423 patients, 2,486 eyes. | Reliability implied by M3 | 18% at 2 to 3 years; 90% beyond 8 years | Model-based medians; no interval. Slopes from odd and even exams correlate 0.49 (0.42 to 0.55) | Development estimate. True slopes are never observed | Depends on noise assumptions that fail |
| **B** | **Is thinner baseline RNFL associated with faster later loss?** GRAPE, open-angle eyes. 128 patients, 237 eyes, 1,021 exams. | Mixed model; three estimands that differ in how baseline sensitivity is held fixed | +0.178 (equal true baseline); +0.140 (equal observed baseline) dB/year per 10 µm | 95% intervals: +0.178 (+0.063 to +0.307); +0.140 (+0.028 to +0.252). Without baseline adjustment: +0.067 (−0.021 to +0.161) | Observational association in one dataset; no replication | Unstable: 28.6% and 89.5% of refits singular. RNFL measured once. Not causal |
| **C** | **Does the RNFL estimator recover a known answer?** Synthetic outcomes on GRAPE visit times. 2,000 data sets in the acceptance scenario. | Original and amended model structure | Bias +0.0192 (original, failed) and +0.0011 (amended, passed) | 16.5 and 1.1 Monte Carlo standard errors | Synthetic verification. Estimator amended before real outcomes were fitted | Interval coverage 92.4% and 93.2%, below 95% |
| **C** | **Does the trial simulator control false positives?** Simulated null trials. 10,000 trials for each design and method. | Mixed model and two-stage slopes | Type I error 4.6% to 5.5% | One other check at 4.39%; 5.02% when repeated | Synthetic verification; 48 of 48 closed forms and 12 of 12 published differences matched | Published match covers one paper. Unequal dropout between arms not tested |
| **D** | **How many patients would a trial need?** Simulated trials, literature-based parameters. 5.47 million analyses of simulated trials. | Mixed model, 80% power, hypothetical 30% slowing over 24 months | 450 per arm at 0.94 dB noise; 1,515 at 1.97 dB | Simulation error only: 450 (445 to 460); 1,515 (1,485 to 1,540) | Hypothetical trial simulation; 43 of 44 sizes confirmed | Every effect is hypothetical. Clinical assumptions add far more uncertainty |
| **D** | **Does the timing of exams matter?** Simulated trials, literature-based parameters. 9 exams in 24 months, 30% slowing. | Even against clustered at the start and end, mixed model | 450 against 325 per arm | Simulation error only: 450 (445 to 460); 325 (320 to 330) | Hypothetical trial simulation | Assumes straight-line decline, which favours clustering |
| **D** | **What does dropout do to the estimate?** Simulated trials, literature-based parameters. 10,000 trials of 400 per arm for each pattern. | Mixed model against two-stage slopes | Bias −28.3% and −8.6% with 20% dropout, more in fast progressors | 95% interval covers the truth 87.9% and 94.6% of the time | Hypothetical trial simulation | The strength of such dropout cannot be checked in data |

</div>

</div>

### 3.1 Section A. Real clinical data: forecasting in UWHVF

*Evidence type: internal cross-validation in development patients. Not confirmatory.*

<div id="tbl-forecast">

Table 5: Forecast error in development cross-validation. Brackets are 95% intervals. CRPS scores the whole forecast distribution, and lower is better. Bias is predicted minus observed.

<div class="cell-output-display">

| Model | MAE (dB) | RMSE (dB) | CRPS (dB) | Bias (dB) | Coverage of 95% interval |
|:---|---:|---:|---:|---:|---:|
| M0, mean of history | 1.70 (1.58 to 1.83) | 2.61 | 1.30 | +0.49 | 90.8% |
| M1, line per eye | 2.31 (2.15 to 2.49) | 3.52 | 1.77 | +0.21 | 92.9% |
| M2, common slope | 1.77 (1.65 to 1.89) | 2.57 | 1.32 | −0.04 | 94.5% |
| **M3, nested mixed model** | 1.61 (1.50 to 1.72) | 2.43 | 1.24 | +0.08 | 95.1% |
| M7, curved time | 1.61 (1.50 to 1.73) | 2.44 | 1.24 | +0.10 | 94.9% |

</div>

</div>

<div id="fig-forecast">

![](../results/report/figures/2_forecast_accuracy.png)

Figure 2: **Forecast accuracy.** Left: mean absolute error of each model. Right: how much M3 lowers the error. *Population:* 752 UWHVF development patients, 1,301 eyes, forecasts 1 to 3 years ahead. *Units:* dB of mean total deviation. Lines are 95% intervals from resampling patients. *Limitations:* internal cross-validation, no recorded diagnosis, and only people who returned are scored.

</div>

- **M3 had the lowest error of the four planned models,** 1.61 (1.50 to 1.72) dB. Curved time (M7) added nothing: gain 0.001 (−0.005 to 0.008) dB.
- **The gain over the mean of history is small,** 0.096 (0.048 to 0.146) dB. The estimate is below the 0.10 dB practical reference, and the interval lies on both sides of it. Across five random fold assignments it was 0.095 to 0.097 dB, and without any suspected repeated record number 0.098 dB.
- **The gain over a line per eye is much larger,** 0.706 (0.579 to 0.839) dB.
- **An eye’s own history carries most of the information.** Forecasts without it had an error of 4.77 dB.
- **Adding the other eye did not help:** −0.019 (−0.039 to 0.000) dB.
- **More history helps the individual line and not M3.** With the target held fixed, using 5 exams and not 3 lowered the error of M1 by 0.78 (0.44 to 1.27) dB. For M3 the change was −0.024 (−0.053 to 0.005) dB.
- **Overall coverage hides a weakness.** M3’s 95% intervals covered 95.1% of later exams, but only 90% in the worst-covered group with baseline damage beyond −6 dB.

<div id="fig-reliability">

![](../results/report/figures/3_slope_reliability.png)

Figure 3: **Reliability of one eye’s slope, by length of follow-up.** Reliability is the share of variation in observed slopes that reflects true differences between eyes. *Population:* 1,423 UWHVF development patients, 2,486 eyes. *Units:* median percent in each group. *Limitations:* values are implied by M3 and depend on noise assumptions that do not hold. They have no intervals, and true slopes are never observed.

</div>

**Individual slopes are unreliable for years.** Median reliability was 18% at 2 to 3 years of follow-up and 90% beyond 8 years. Slopes from the odd and even exams of the same eye had a rank correlation of only 0.49 (0.42 to 0.55). The mean slope was −0.140 (−0.174 to −0.101) dB/year. It describes a clinic population under unrecorded care, and it is neither natural history nor a treatment effect.

**The model’s assumptions do not hold.** The residual SD rose from 0.85 dB in the mildest eyes to 2.34 dB in severe damage, tails were heavy (excess kurtosis 10.8), and the two eyes’ errors on one day correlated at 0.36 where the model expects −0.06. Visits also followed the disease: after a field 5 dB worse than the one before, the next wait was 14% (10% to 18%) shorter. Such informative timing may bias slopes.

**The planned confirmatory test has low power.** H1 requires a gain over both M0 and M1. If each true gain were exactly 0.10 dB, the chance of showing both in the 323 protected patients would be 8% to 10% before correction for multiple testing and 2% to 3% at the strictest step. If the gains seen here are true, it would be 53% to 74%, which is optimistic. A future null result could therefore not be read as no difference.

### 3.2 Section B. Real glaucoma data: baseline RNFL in GRAPE

*Evidence type: observational association in one dataset. Not causal, and not evidence about repeated OCT.*

<div id="tbl-rnfl">

Table 6: Association of baseline RNFL with yearly change in mean sensitivity, in dB/year for each 10 µm of thicker RNFL. Positive means slower loss with thicker RNFL.

<div class="cell-output-display">

| Estimand | Estimate (95% interval) | Singular refits | Reading |
|:---|---:|---:|:---|
| β\*: equal true baseline sensitivity (primary) | +0.178 (+0.063 to +0.307) | 28.6% | Unstable under the plan’s rule |
| Later exams: equal observed baseline sensitivity | +0.140 (+0.028 to +0.252) | 89.5% | Unstable under the plan’s rule |
| b3: equal age and eye pressure only | +0.067 (−0.021 to +0.161) | same model as β\* | Inconclusive |

</div>

</div>

<div id="fig-estimands">

![](../results/report/figures/4_rnfl_estimands.png)

Figure 4: **The three RNFL estimands.** *Population:* 128 people with open-angle glaucoma in GRAPE, 237 eyes, 1,021 exams. *Units:* dB/year of mean sensitivity for 10 µm of thicker baseline RNFL. Lines are 95% intervals from 10,000 patient resamples. *Limitations:* RNFL was measured once, treatment is not recorded, both baseline-adjusted estimates are unstable, and the associations are not causal.

</div>

**The finding is suggestive but model-dependent and statistically unstable.**

- **At equal true baseline sensitivity,** eyes with thinner RNFL lost sensitivity faster: +0.178 (+0.063 to +0.307) dB/year for 10 µm.
- **At equal observed baseline sensitivity** the estimate was similar: +0.140 (+0.028 to +0.252).
- **Without baseline adjustment** the result is inconclusive: +0.067 (−0.021 to +0.161). An interval that includes zero does not show that there is no association.

**Why the adjustment matters.** Eyes with thicker RNFL started 1.9 dB higher for 10 µm, and eyes that started higher declined faster. The two patterns partly hide each other unless baseline is held fixed. Why higher-starting eyes declined faster is unknown. Possible reasons are less room for decline in damaged eyes, a dB scale that is not linear, and stronger treatment of sicker eyes. β\* inherits this uncertainty.

<div id="fig-sensitivity">

![](../results/report/figures/5_rnfl_sensitivity.png)

Figure 5: **Sensitivity analyses and model stability.** Left: the three estimands in six versions of the analysis. Right: the share of bootstrap refits that were singular. *Population:* open-angle eyes in GRAPE, except where angle closure is added; eyes per analysis are shown. *Units:* dB/year for 10 µm of RNFL (left) and percent of refits (right). *Limitations:* the versions share most patients, so their agreement is not replication. Every version exceeds the 5% limit.

</div>

- **Instability.** 28.6% of refits for β\* and 89.5% for later exams were singular, against a limit of 5%. The data cannot firmly separate all the variances in the model.
- **Eyes near the RNFL floor do not drive the result.** Above 60 µm (201 eyes) β\* was +0.172 (+0.037 to +0.285). No universal floor is claimed.
- **Missing RNFL.** After imputation β\* was +0.179 (+0.054 to +0.305).
- **Influence.** Leaving out any one patient kept β\* within 0.153 to 0.189.
- **Exploratory predictors.** Corneal thickness (+0.181 (+0.036 to +0.331) for 30 µm) and eye pressure (−0.133 (−0.262 to +0.074) for 5 mmHg) were examined without correction for multiple looks. These results suggest questions and are not findings.

### 3.3 Section C. Synthetic verification of the estimators

*Evidence type: data generated with a known answer. It shows how methods behave, not how patients do.*

**The original RNFL estimator failed.** With no true association but realistic confounding by baseline, it was biased by +0.0192 dB/year for 10 µm, or 16.5 Monte Carlo standard errors, across 2,000 data sets. It had simplified the model in 29% of them and thereby dropped the term that β\* needs. The amended estimator passed: +0.0011, or 1.1 standard errors. The failed result is kept in the repository. In the real analysis both versions give the same point estimate, because that fit was not singular.

**The bootstrap interval is somewhat too narrow.** In 250 synthetic data sets for each of two scenarios, the 95% interval for β\* covered the truth 92.4% and 93.2% of the time. For b3 the figures were 90.0% and 95.6%, and for later exams 95.6% and 96.4%.

**A post hoc check,** designed after the GRAPE fit and with settings like it, recovered β\* within 0.004 dB/year for 10 µm.

**Forecasting models.** Failed fits numbered 0 of 8,000, and 8 of 8 scenarios met both limits for the mean slope. Two weaknesses appeared. When variances were small, up to 86% of fits had to be simplified, and intervals for a single eye’s true slope covered as little as 68%. Shrinkage also hid fast decline: the fastest 5% of synthetic eyes truly changed by −0.92 dB/year, and M3 gave −0.56.

**Trial simulator.**

- **Closed forms:** 48 of 48 power comparisons agreed.
- **Independent software:** 40 of 40 trials matched `lme4`.
- **Generated data:** 35 of 36 quantities matched their settings. The exception was one dropout rate.
- **Type I error,** nominal 5%, was 4.6% to 5.5% for both slope methods over all designs, with 10,000 null trials each. **One other check fell outside the 4.5% to 5.5% band:** the event endpoint with severity-dependent noise, at 4.39%. A planned repeat with 40,000 new trials gave 5.02%. Both results are reported, and no method was adjusted.
- **A deliberately wrong analysis,** counting two eyes as two patients, raised the error to 7.8% and 11.8%.

**Published results.** The program reproduced 12 of 12 detectable differences, all from **one** publication ([Proudfoot et al. 2021](#ref-proudfoot2021)). Other attempts were incomplete or failed:

- A registered trial’s published 180 patients per arm was not reproduced. Depending on the number of tests at each visit, the program gave 404, 246 or 193.
- A gap in another paper, 277 patients per group by mixed model against 652 by formula ([Wu et al. 2019](#ref-wu2019trend)), remains unexplained.
- Two papers that disagree on combined endpoints ([Wu and Medeiros 2019](#ref-wu2019combined); [Montesano et al. 2026](#ref-montesano2026)) fit different assumed correlations between tests. The dispute is not settled here.

### 3.4 Section D. Hypothetical trial simulations

*Evidence type: simulation. No treatment was studied, and every effect is assumed.*

Across the project, 5.47 million **statistical analyses** of simulated trials were run. This is neither a number of patients nor a number of distinct trials, because several methods often analyse the same trial. Fits that failed: 0. 4,420 fits had a slope variance of zero and were kept. 66 of 326 combinations of design, method and power needed more patients than were simulated and are reported as “not found”.

<div id="tbl-size">

Table 7: Patients per arm for 80% power at 24 months, by method. All effects are hypothetical. Brackets are 95% intervals for simulation error only.

<div class="cell-output-display">

| Design | Mixed model | Two-stage slopes | Event, log-rank |
|:---|---:|---:|---:|
| **Base case:** 30% slowing, noise 0.94 dB, 9 even exams | 450 (445 to 460) | 625 (615 to 640) | 1,275 (1,245 to 1,315) |
| 20% slowing | 1,060 (1,040 to 1,075) | 1,440 (1,415 to 1,465) | 2,800 (2,735 to 2,875) |
| 50% slowing | 155 (155 to 160) | 220 (215 to 225) | 490 (475 to 505) |
| Noise 1.50 dB | 940 (925 to 960) | 1,380 (1,355 to 1,405) | not found |
| Noise 1.97 dB | 1,515 (1,485 to 1,540) | 2,295 (2,255 to 2,335) | not found |
| 9 exams clustered at start and end | 325 (320 to 330) | 495 (485 to 505) | 645 (630 to 655) |
| 20% dropout, more in true fast progressors | 835 (820 to 850) | 910 (895 to 930) | not found |

</div>

</div>

<div id="fig-noise">

![](../results/report/figures/6_noise_and_trial_size.png)

Figure 6: **Trial size and measurement noise.** *Population:* simulated trials with a hypothetical 30% slowing, 24 months, 9 even exams and 10% dropout. *Units:* patients per arm for 80% power, against the SD of mean deviation in dB. *Limitations:* intervals cover simulation error only and are mostly smaller than the marks. The event endpoint is shown only where a size was found within the simulated range.

</div>

- **Noise strongly changed trial size.** The mixed model needed 450 (445 to 460) patients per arm at 0.94 dB and 1,515 (1,485 to 1,540) at 1.97 dB. Both noise values come from one published paper, which found the lower one in test-retest data and the higher one in long clinical series ([Montesano et al. 2024](#ref-montesano2024)), so one sample size should never be quoted alone.
- **The endpoint mattered.** In the base case, two-stage slopes needed 625 (615 to 640) and an event endpoint 1,275 (1,245 to 1,315).
- **Slow, noisy populations are costly.** With parameters informed by UWHVF, the mixed model needed 7,210 to 10,635 per arm. This is a sensitivity analysis and not a trial plan.

<div id="fig-schedules">

![](../results/report/figures/7_schedules.png)

Figure 7: **Exam schedule, enrolment and burden.** Each mark is one 24-month schedule at the size that gives 80% power with the mixed model. *Population:* simulated trials with a hypothetical 30% slowing. *Units:* patients in both arms (horizontal) and planned exams in both arms (vertical). *Limitations:* decline is assumed to be straight, which favours clustered exams, and persistent noise was not combined with clustering.

</div>

**Fewer patients does not always mean fewer exams.** With 9 exams, clustering lowered the total from 900 to 650 patients. The timetable of the UKGTS trial needed the fewest patients, 580, but the most exams of these five, 9,280. Five clustered exams needed the fewest exams, 4,450, with 890 patients.

<div id="fig-dropout">

![](../results/report/figures/8_dropout.png)

Figure 8: **Dropout, bias and coverage.** Left: average error of the estimated effect. Right: how often the 95% interval contains the true effect. *Population:* simulated trials with 400 patients per arm and a hypothetical 30% slowing. *Units:* percent of the true effect (left) and percent of trials (right, with 95% Monte Carlo intervals). *Limitations:* the strength of dropout by unseen true rate is assumed and cannot be checked in data. Dropout is generated by the same rule in both arms.

</div>

- **Random dropout did not bias either method:** +0.2% and +0.1%.
- **Informative dropout did.** With 20% dropout, more often in true fast progressors, the mixed model was biased by −28.3% and its interval covered the truth 87.9% of the time. Two-stage slopes were biased by −8.6% with 94.6% coverage.
- **Dropout after observed worsening** gave small biases in opposite directions, −4.4% and +3.2%.
- **Size checks.** New trials confirmed 43 of 44 sample sizes at 80% power.

**Joint RNFL and field endpoints were only simulated.** With both slowed by 30% and highly correlated rates, power at 400 per arm was 62% for the field alone, 86% for RNFL alone and 87% for a combined test. No repeated OCT from patients was used, and a combined endpoint is not validated here or shown to benefit patients.

## 4. Discussion

**What pooling buys.** M3 beat individual regression by a wide margin and a plain average by little. Both facts have the same cause. Most eyes in this clinic changed slowly, so the last few fields already describe the next one well, while a line through three noisy points adds mostly noise. The historical mean is thus a strong baseline. A model that is compared only with individual regression will look better than it is.

**What individual slopes can support.** At 2 to 3 years most of the variation in observed slopes is noise. This limits patient-level monitoring, the counting of “fast progressors”, and the selection of such patients for trials. Shrinkage improves average error but understates the fastest decline, which is the decline that matters most.

**Baseline adjustment.** The three RNFL estimands answer different questions, and here they lead to different readings. Quoting only the largest would mislead. The direction agrees with published work on RNFL *change* ([Swaminathan et al. 2021](#ref-swaminathan2021)), but that is a different exposure. Repeated OCT and a second dataset would be needed to go further.

**Identifiability.** Singular fits are information and not just a nuisance: 128 patients with short follow-up cannot pin down every variance and correlation. The synthetic check showed the danger of automatic simplification, which removed the very term that defined the primary estimand. This was found only because the estimator was tested on a known answer before use.

**Trial efficiency.** Relative to the base case, noise of 1.97 dB and not 0.94 dB changed trial size more than any change of schedule tested. Clustered exams are attractive on paper but cannot show whether decline was straight. The mixed model was the most efficient analysis when dropout was random and the most fragile when true fast progressors left early. A real trial would do well to plan both analyses, continue exams after treatment stops, and report how conclusions change under informative dropout.

**Next steps.** The most useful are Bayesian models that stabilise small variances and allow skewed slopes, uneven noise and shared visit effects; correction for RNFL measurement error; better-calibrated intervals; and dropout that differs between arms. The protected test should be run once, after all specifications are frozen. None of this has started.

## 5. Limitations

<div id="tbl-limits">

Table 8: Consolidated limitations.

| Area | Limitation | Consequence |
|:---|:---|:---|
| Dataset | UWHVF has no diagnosis, treatment, eye pressure or test strategy. Some repeated people may be undetected | Results describe a clinic population and not glaucoma |
| Dataset | GRAPE is small, short and young. Treatment is not recorded | Wide intervals, and confounding by treatment is possible |
| Statistical assumptions | Noise varies with damage, has heavy tails and is shared by both eyes on a day | M3’s standard errors and reliability figures are approximate |
| Statistical assumptions | Visits follow recent worsening | Slopes may be biased |
| Statistical assumptions | RNFL models are singular in many resamples, and intervals cover slightly too rarely | The association is labelled unstable |
| Measurement | RNFL was measured once, with error that is not modelled | Nothing can be said about RNFL change |
| Measurement | Mean sensitivity, MTD and MD differ | Results from the two datasets cannot be compared or pooled |
| Generalizability | One clinic in each dataset. Forecasts are scored only in people who returned | Performance elsewhere is unknown |
| Validation | Forecast results are internal, from the patients who shaped the models | No confirmatory claim. H1 has low power |
| Validation | The RNFL association has no replication. GRAPE does not validate the UWHVF model | One suggestive result |
| Simulation assumptions | Effects, dropout and noise are assumed. Decline is a straight line | Sizes are conditional, and real uncertainty is larger than the intervals show |
| Simulation assumptions | Several published results were not reproduced, and dropout that differs between arms was not simulated | Validation of the simulator is partial |
| Unfinished components | Bayesian models, joint modelling, risk stratification, enrichment and the protected test are not done | No results are claimed for them |

</div>

## 6. Conclusion

**Supported by the present evidence.** In internal validation, a nested mixed model forecast visual fields better than individual regression and slightly better than the mean of an eye’s history. Individual slopes stayed unreliable for years. In one small dataset, thinner baseline RNFL was associated with faster later loss of sensitivity when baseline sensitivity was held fixed. In simulation, trial size depended strongly on measurement noise, and informative dropout biased the mixed model.

**Unresolved.** Whether the forecasting gain holds in the protected patients. Whether the RNFL association survives better models, other datasets and repeated measurement. How large real glaucoma trials need to be.

Nothing here shows that a treatment works, that RNFL loss causes field loss, or that any method is ready for clinical or regulatory use.

## 7. Reproducibility and availability

- **Code.** The repository is private, so readers cannot yet inspect or rerun it. This report was built from commit ef5c9e9.
- **Results.** Forecasting results were made by commit 5092eaa, GRAPE results by 38ac6c0, and trial results by ce23a0b. The [report manifest](../results/report/manifest.json) lists a checksum for each of the 47 result files used, with all code and dataset versions.
- **Analysis plan.** SAP 1.0, tag `sap-v1.0`, with 1 amendment. The protected partition is unopened.
- **Data.** Both real datasets are open: [UWHVF](https://github.com/uw-biomedical-ml/uwhvf) and [GRAPE](https://doi.org/10.6084/m9.figshare.c.6406319.v1). Patient-level rows, predictions and the list of protected patients are not shared.
- **Environment.** Python packages are fixed by `uv.lock` and R packages by `renv.lock`. All software is free.
- **Assistance.** Code and text were prepared with an AI coding assistant under the direction of the project owner.

``` bash
uv sync && Rscript -e "renv::restore(prompt = FALSE)"
uv run ophthastat all        # download, verify, split; development data only
uv run ophthastat phase2     # forecasting
uv run ophthastat phase6a    # trial simulation
uv run ophthastat phase4a    # RNFL association
uv run ophthastat report     # numbers and figures of this report
quarto render report/integrated.qmd --output-dir ../docs
uv run ophthastat report --check
```

## Appendix: how the references were checked

Every DOI was looked up in Crossref, which carries the publisher’s record, and every reference was searched for in PubMed, on 24 December 2026. No reference is marked as retracted or carries an expression of concern in either. The table states how much of each paper was read. **Most were read as abstracts only, and they are cited only for what the abstract reports.**

<div id="tbl-references">

Table 9: Reference checks. Full: methods and results read. Summary: full text read through an automatic summary. Abstract: abstract only. Record: bibliographic record only. No notice: the entry was found and shows no retraction or expression of concern.

<div class="cell-output-display">

| Reference | Read | Crossref | PubMed | Correction |
|:---|:---|:---|:---|:---|
| Bates et al. ([2015](#ref-bates2015)) | Record | no notice | not listed | none listed |
| Bryan et al. ([2015](#ref-bryan2015)) | Abstract | no notice | no notice | none listed |
| Chauhan et al. ([2008](#ref-chauhan2008)) | Summary | no notice | no notice | none listed |
| Chauhan et al. ([2014](#ref-chauhan2014)) | Abstract | no notice | no notice | none listed |
| Crabb and Garway-Heath ([2012](#ref-crabb2012)) | Abstract | no notice | no notice | none listed |
| Diggle and Kenward ([1994](#ref-diggle1994)) | Record | no notice | not listed | none listed |
| Garway-Heath et al. ([2015](#ref-garwayheath2015)) | Abstract | no notice | no notice | Correction published: Lancet 2015;386:136, doi 10.1016/S0140-6736(15)61242-9. Its text could not be opened |
| <span class="nocase">Heijl et al.</span> ([2002](#ref-heijl2002)) | Abstract | no notice | no notice | none listed |
| Heijl et al. ([2009](#ref-heijl2009)) | Abstract | no notice | no notice | none listed |
| Hood and Kardon ([2007](#ref-hood2007)) | Abstract | no notice | no notice | none listed |
| Huang et al. ([2023](#ref-huang2023)) | Full | no notice | no notice | none listed |
| Kahan et al. ([2024](#ref-kahan2024)) | Abstract | no notice | no notice | none listed |
| Laird and Ware ([1982](#ref-laird1982)) | Abstract | no notice | no notice | none listed |
| Medeiros et al. ([2012](#ref-medeiros2012)) | Full | no notice | no notice | none listed |
| Medeiros ([2017](#ref-medeiros2017)) | Abstract | no notice | no notice | none listed |
| Montesano et al. ([2022](#ref-montesano2022)) | Abstract | no notice | no notice | none listed |
| Montesano et al. ([2024](#ref-montesano2024)) | Full | no notice | no notice | none listed |
| Montesano et al. ([2026](#ref-montesano2026)) | Summary | no notice | no notice | none listed |
| Morris et al. ([2019](#ref-morris2019)) | Abstract | no notice | no notice | none listed |
| Murdoch et al. ([1998](#ref-murdoch1998)) | Abstract | no notice | no notice | none listed |
| Mwanza et al. ([2015](#ref-mwanza2015)) | Abstract | no notice | no notice | none listed |
| Proudfoot et al. ([2021](#ref-proudfoot2021)) | Summary | no notice | no notice | none listed |
| Russell et al. ([2012](#ref-russell2012)) | Abstract | no notice | no notice | none listed |
| Swaminathan et al. ([2021](#ref-swaminathan2021)) | Abstract | no notice | no notice | none listed |
| Swaminathan et al. ([2022](#ref-swaminathan2022)) | Full | no notice | no notice | none listed |
| Turpin et al. ([2026](#ref-turpin2026)) | Full | no notice | no notice | none listed |
| Wu and Medeiros ([2018](#ref-wu2018)) | Summary | no notice | no notice | none listed |
| Wu and Medeiros ([2019](#ref-wu2019combined)) | Full | no notice | no notice | none listed |
| Wu et al. ([2019](#ref-wu2019trend)) | Summary | no notice | no notice | none listed |
| Ying et al. ([2017](#ref-ying2017)) | Abstract | no notice | no notice | none listed |

</div>

</div>

**Could not be verified.** The published correction to Garway-Heath et al. ([2015](#ref-garwayheath2015)) could not be opened, so its content is unknown. This report uses that paper only for the direction of its main result. Two references are not listed in PubMed and were checked in Crossref only. Publisher pages were not checked one by one.

## References

<div id="refs" class="references csl-bib-body hanging-indent">

<div id="ref-bates2015" class="csl-entry">

Bates, Douglas, Martin Mächler, Ben Bolker, and Steve Walker. 2015. “<span class="nocase">Fitting Linear Mixed-Effects Models Using lme4</span>.” *Journal of Statistical Software* 67 (1). <https://doi.org/10.18637/jss.v067.i01>.

</div>

<div id="ref-bryan2015" class="csl-entry">

Bryan, Susan R., Paul H. C. Eilers, Emmanuel M. E. H. Lesaffre, Hans G. Lemij, and Koenraad A. Vermeer. 2015. “<span class="nocase">Global Visit Effects in Point-Wise Longitudinal Modeling of Glaucomatous Visual Fields</span>.” *Investigative Ophthalmology & Visual Science* 56 (8): 4283. <https://doi.org/10.1167/iovs.15-16691>.

</div>

<div id="ref-chauhan2008" class="csl-entry">

Chauhan, B C, D F Garway-Heath, F J Goñi, et al. 2008. “<span class="nocase">Practical recommendations for measuring rates of visual field change in glaucoma</span>.” *British Journal of Ophthalmology* 92 (4): 569–73. <https://doi.org/10.1136/bjo.2007.135012>.

</div>

<div id="ref-chauhan2014" class="csl-entry">

Chauhan, Balwantray C., Rizwan Malik, Lesya M. Shuba, Paul E. Rafuse, Marcelo T. Nicolela, and Paul H. Artes. 2014. “<span class="nocase">Rates of Glaucomatous Visual Field Change in a Large Clinical Population</span>.” *Investigative Ophthalmology & Visual Science* 55 (7): 4135. <https://doi.org/10.1167/iovs.14-14643>.

</div>

<div id="ref-crabb2012" class="csl-entry">

Crabb, David P., and David F. Garway-Heath. 2012. “<span class="nocase">Intervals between Visual Field Tests When Monitoring the Glaucomatous Patient: Wait-and-See Approach</span>.” *Investigative Ophthalmology & Visual Science* 53 (6): 2770. <https://doi.org/10.1167/iovs.12-9476>.

</div>

<div id="ref-diggle1994" class="csl-entry">

Diggle, P., and M. G. Kenward. 1994. “<span class="nocase">Informative Drop-Out in Longitudinal Data Analysis</span>.” *Applied Statistics* 43 (1): 49. <https://doi.org/10.2307/2986113>.

</div>

<div id="ref-garwayheath2015" class="csl-entry">

Garway-Heath, David F, David P Crabb, Catey Bunce, et al. 2015. “<span class="nocase">Latanoprost for open-angle glaucoma (UKGTS): a randomised, multicentre, placebo-controlled trial</span>.” *The Lancet* 385 (9975): 1295–304. <https://doi.org/10.1016/S0140-6736(14)62111-5>.

</div>

<div id="ref-heijl2009" class="csl-entry">

Heijl, Anders, Boel Bengtsson, Leslie Hyman, and M. Cristina Leske. 2009. “<span class="nocase">Natural History of Open-Angle Glaucoma</span>.” *Ophthalmology* 116 (12): 2271–76. <https://doi.org/10.1016/j.ophtha.2009.06.042>.

</div>

<div id="ref-heijl2002" class="csl-entry">

<span class="nocase">Heijl, Anders, M. Cristina Leske, Boel Bengtsson, et al.</span> 2002. “<span class="nocase">Reduction of Intraocular Pressure and Glaucoma Progression: Results From the Early Manifest Glaucoma Trial</span>.” *Archives of Ophthalmology* 120 (10): 1268. <https://doi.org/10.1001/archopht.120.10.1268>.

</div>

<div id="ref-hood2007" class="csl-entry">

Hood, Donald C., and Randy H. Kardon. 2007. “<span class="nocase">A framework for comparing structural and functional measures of glaucomatous damage</span>.” *Progress in Retinal and Eye Research* 26 (6): 688–710. <https://doi.org/10.1016/j.preteyeres.2007.08.001>.

</div>

<div id="ref-huang2023" class="csl-entry">

Huang, Xiaoling, Xiangyin Kong, Ziyan Shen, et al. 2023. “<span class="nocase">GRAPE: A multi-modal dataset of longitudinal follow-up visual field and fundus images for glaucoma management</span>.” *Scientific Data* 10 (1): 520. <https://doi.org/10.1038/s41597-023-02424-4>.

</div>

<div id="ref-kahan2024" class="csl-entry">

Kahan, Brennan C, Joanna Hindley, Mark Edwards, Suzie Cro, and Tim P Morris. 2024. “<span class="nocase">The estimands framework: a primer on the ICH E9(R1) addendum</span>.” *BMJ*, e076316. <https://doi.org/10.1136/bmj-2023-076316>.

</div>

<div id="ref-laird1982" class="csl-entry">

Laird, Nan M., and James H. Ware. 1982. “<span class="nocase">Random-Effects Models for Longitudinal Data</span>.” *Biometrics* 38 (4): 963. <https://doi.org/10.2307/2529876>.

</div>

<div id="ref-medeiros2017" class="csl-entry">

Medeiros, Felipe A. 2017. “<span class="nocase">Biomarkers and Surrogate Endpoints: Lessons Learned From Glaucoma</span>.” *Investigative Ophthalmology & Visual Science* 58 (6): BIO20. <https://doi.org/10.1167/iovs.17-21987>.

</div>

<div id="ref-medeiros2012" class="csl-entry">

Medeiros, Felipe A., Linda M. Zangwill, Christopher A. Girkin, Jeffrey M. Liebmann, and Robert N. Weinreb. 2012. “<span class="nocase">Combining Structural and Functional Measurements to Improve Estimates of Rates of Glaucomatous Progression</span>.” *American Journal of Ophthalmology* 153 (6): 1197–1205.e1. <https://doi.org/10.1016/j.ajo.2011.11.015>.

</div>

<div id="ref-montesano2022" class="csl-entry">

Montesano, Giovanni, Andrew Chen, Randy Lu, Cecilia S. Lee, and Aaron Y. Lee. 2022. “<span class="nocase">UWHVF: A Real-World, Open Source Dataset of Perimetry Tests From the Humphrey Field Analyzer at the University of Washington</span>.” *Translational Vision Science & Technology* 11 (1): 2. <https://doi.org/10.1167/tvst.11.1.1>.

</div>

<div id="ref-montesano2026" class="csl-entry">

Montesano, Giovanni, David P. Crabb, Giovanni Ometto, and David F. Garway-Heath. 2026. “<span class="nocase">Comparing the Rate of Retinal Nerve Fiber Layer and Visual Field Loss as Outcomes in Glaucoma Trials</span>.” *Ophthalmology Glaucoma* 9 (4): 390–400. <https://doi.org/10.1016/j.ogla.2026.01.010>.

</div>

<div id="ref-montesano2024" class="csl-entry">

Montesano, Giovanni, David P. Crabb, David M. Wright, Alessandro Rabiolo, Giovanni Ometto, and David F. Garway-Heath. 2024. “<span class="nocase">Estimating the Distribution of True Rates of Visual Field Progression in Glaucoma</span>.” *Translational Vision Science & Technology* 13 (4): 15. <https://doi.org/10.1167/tvst.13.4.15>.

</div>

<div id="ref-morris2019" class="csl-entry">

Morris, Tim P., Ian R. White, and Michael J. Crowther. 2019. “<span class="nocase">Using simulation studies to evaluate statistical methods</span>.” *Statistics in Medicine* 38 (11): 2074–102. <https://doi.org/10.1002/sim.8086>.

</div>

<div id="ref-murdoch1998" class="csl-entry">

Murdoch, I E, S S Morris, and S N Cousens. 1998. “<span class="nocase">People and eyes: statistical approaches in ophthalmology</span>.” *British Journal of Ophthalmology* 82 (8): 971–73. <https://doi.org/10.1136/bjo.82.8.971>.

</div>

<div id="ref-mwanza2015" class="csl-entry">

Mwanza, Jean-Claude, Hanna Y. Kim, Donald L. Budenz, et al. 2015. “<span class="nocase">Residual and Dynamic Range of Retinal Nerve Fiber Layer Thickness in Glaucoma: Comparison of Three OCT Platforms</span>.” *Investigative Ophthalmology & Visual Science* 56 (11): 6344. <https://doi.org/10.1167/iovs.15-17248>.

</div>

<div id="ref-proudfoot2021" class="csl-entry">

Proudfoot, James A., Linda M. Zangwill, Sasan Moghimi, et al. 2021. “<span class="nocase">Estimated Utility of the Short-term Assessment of Glaucoma Progression Model in Clinical Practice</span>.” *JAMA Ophthalmology* 139 (8): 839. <https://doi.org/10.1001/jamaophthalmol.2021.1812>.

</div>

<div id="ref-russell2012" class="csl-entry">

Russell, Richard A, David P Crabb, Rizwan Malik, and David F Garway-Heath. 2012. “<span class="nocase">The Relationship between Variability and Sensitivity in Large-Scale Longitudinal Visual Field Data</span>.” *Investigative Ophthalmology & Visual Science* 53 (10): 5985. <https://doi.org/10.1167/iovs.12-10428>.

</div>

<div id="ref-swaminathan2022" class="csl-entry">

Swaminathan, Swarup S., Samuel I. Berchuck, Alessandro A. Jammal, J. Sunil Rao, and Felipe A. Medeiros. 2022. “<span class="nocase">Rates of Glaucoma Progression Derived from Linear Mixed Models Using Varied Random Effect Distributions</span>.” *Translational Vision Science & Technology* 11 (2): 16. <https://doi.org/10.1167/tvst.11.2.16>.

</div>

<div id="ref-swaminathan2021" class="csl-entry">

Swaminathan, Swarup S., Alessandro A. Jammal, Samuel I. Berchuck, and Felipe A. Medeiros. 2021. “<span class="nocase">Rapid initial OCT RNFL thinning is predictive of faster visual field loss during extended follow-up in glaucoma</span>.” *American Journal of Ophthalmology* 229: 100–107. <https://doi.org/10.1016/j.ajo.2021.03.019>.

</div>

<div id="ref-turpin2026" class="csl-entry">

Turpin, Andrew, Vasanth Muthusamy, Munis Raviselvan, and Allison M McKendrick. 2026. “<span class="nocase">A Structure–Function Dataset With Known Rates of Glaucomatous Progression</span>.” *Translational Vision Science & Technology* 15 (2): 28. <https://doi.org/10.1167/tvst.15.2.28>.

</div>

<div id="ref-wu2019trend" class="csl-entry">

Wu, Zhichao, David P. Crabb, Balwantray C. Chauhan, Jonathan G. Crowston, and Felipe A. Medeiros. 2019. “<span class="nocase">Improving the Feasibility of Glaucoma Clinical Trials Using Trend-Based Visual Field Progression End Points</span>.” *Ophthalmology Glaucoma* 2 (2): 72–77. <https://doi.org/10.1016/j.ogla.2019.01.004>.

</div>

<div id="ref-wu2018" class="csl-entry">

Wu, Zhichao, and Felipe A. Medeiros. 2018. “<span class="nocase">Impact of Different Visual Field Testing Paradigms on Sample Size Requirements for Glaucoma Clinical Trials</span>.” *Scientific Reports* 8 (1): 4889. <https://doi.org/10.1038/s41598-018-23220-w>.

</div>

<div id="ref-wu2019combined" class="csl-entry">

Wu, Zhichao, and Felipe A. Medeiros. 2019. “<span class="nocase">Sample Size Requirements of Glaucoma Clinical Trials When Using Combined Optical Coherence Tomography and Visual Field Endpoints</span>.” *Scientific Reports* 9 (1): 18886. <https://doi.org/10.1038/s41598-019-55345-x>.

</div>

<div id="ref-ying2017" class="csl-entry">

Ying, Gui-shuang, Maureen G. Maguire, Robert Glynn, and Bernard Rosner. 2017. “<span class="nocase">Tutorial on Biostatistics: Linear Regression Analysis of Continuous Correlated Eye Data</span>.” *Ophthalmic Epidemiology* 24 (2): 130–40. <https://doi.org/10.1080/09286586.2016.1259636>.

</div>

</div>
