# Longitudinal Visual Field Modeling and Ophthalmic Clinical Trial Design: A Hierarchical Statistical Analysis, Confirmatory Evaluation, and Simulation Study
Suhas Thota
27 December 2026

> **Research report, not peer reviewed.** It has not been submitted to or accepted by any journal. It is an independent project. Suhas Thota is an undergraduate student at UC San Diego. The university has not sponsored, supervised or endorsed this work. Nothing in it is clinically validated or suitable for a regulatory submission. Real patient data, synthetic data and simulated trials are kept apart throughout. Every treatment effect is hypothetical.

## Abstract

**Background.** Visual field tests used to follow glaucoma are noisy, and most eyes change slowly. This makes it hard to forecast later fields, to estimate how fast one eye is getting worse, and to run trials of affordable size.

**Objectives.** To compare hierarchical models with simple rules for forecasting visual fields, and to confirm the main findings once in patients set aside for that purpose. Also to estimate how baseline retinal nerve fiber layer (RNFL) thickness relates to later change, and to study by simulation how enrichment, exam schedules and dropout affect trials.

**Methods.** *Real data:* the open UWHVF dataset (28,943 exams) was divided by person into development and protected partitions. The analysis plan was frozen inside the project before any outcome model was fitted. It was not registered externally. Mixed and Bayesian hierarchical models were developed on development patients only. Three hypotheses, H1 to H3, were then evaluated once in protected patients with Holm’s correction. The RNFL analysis used 128 people from the open GRAPE dataset. *Synthetic data:* each estimator was tested against known answers. A joint model of repeated structural and functional measurements was studied on synthetic data only. *Simulation:* two-arm trials were simulated with hypothetical effects.

**Principal results.** *Confirmatory, real data.* **H1 was supported:** the hierarchical model had a lower forecast error than the mean of an eye’s history, by 0.161 (0.073 to 0.260) dB, and than a line fitted to each eye, by 0.875 (0.694 to 1.065) dB (Holm p = 0.0027; 323 patients). Whether the first gain reaches the 0.10 dB set as useful is uncertain. **H2 was not shown:** skewed slopes changed the forecast score by 0.008 (−0.024 to 0.047) dB (Holm p = 0.6636). **H3 was not shown:** baseline age, mean deviation and pattern deviation explained 0.045 (0.002 to 0.107) of the variance in later slopes (R²; Holm p = 0.0814). *Observational, real data.* RNFL thicker by 10 µm went with a yearly change that was +0.178 (+0.063 to +0.307) dB/year more favorable at equal true baseline sensitivity. The estimate depends on the model and is unstable. *Synthetic.* Adding repeated scans to a pooled model of fields changed the forecast error by −0.004 (−0.010 to 0.002) dB. *Simulated trials.* Selecting patients with a weak risk score reduced the number randomized by 33% to 45% and multiplied total exams by 1.05 to 1.28. No analysis method kept its false-positive rate under every dropout pattern.

**Conclusions.** Pooling information across patients improved forecasts in patients the model had never seen. More complex models, baseline risk factors and, in synthetic data, repeated scans added little or were not shown to help. Of 24 conclusions tested for robustness, 7 held in every relevant scenario. The results describe methods on open data and support no claim about clinical benefit.

## 1. Introduction

**Progression is slow and measurement is noisy.** Untreated open-angle glaucoma progresses at a median of 0.40 dB/year, while the mean is 1.08 dB/year because a minority of patients decline quickly ([Heijl et al. 2009](#ref-heijl2009)). Under routine care the median rate is close to zero ([Chauhan et al. 2014](#ref-chauhan2014)). A single visual field varies by about 1 dB to 2 dB between tests ([Montesano et al. 2024](#ref-montesano2024); [Chauhan et al. 2008](#ref-chauhan2008)). The noise grows as sensitivity falls ([Russell et al. 2012](#ref-russell2012)), and all locations of one field can shift together on one day ([Bryan et al. 2015](#ref-bryan2015)). New test takers also improve with practice ([Heijl and Bengtsson 1996](#ref-heijl1996)). Several years of tests are therefore needed before the rate of one eye is known with useful precision.

**Hierarchical models share information.** Mixed models borrow strength across patients ([Laird and Ware 1982](#ref-laird1982)) and respect the correlation between a person’s two eyes, which should not be treated as independent ([Murdoch et al. 1998](#ref-murdoch1998); [Ying et al. 2017](#ref-ying2017)). Bayesian versions have been used for visual fields before, with better estimates from short series ([Murata et al. 2014](#ref-murata2014)) and earlier detection of progression, though prediction error was similar between methods ([Montesano, Garway-Heath, et al. 2021](#ref-montesano2021)). More elaborate regressions for single locations have not always predicted better than a plain line ([Bryan et al. 2013](#ref-bryan2013)). Normal models also shrink the fastest rates toward the average ([Swaminathan et al. 2022](#ref-swaminathan2022)).

**Structure and function are related but not interchangeable.** The relation of RNFL thickness to sensitivity is curved, with a floor below which thickness stops falling ([Hood and Kardon 2007](#ref-hood2007); [Mwanza et al. 2015](#ref-mwanza2015)). *Change* in RNFL is associated with later field loss ([Swaminathan et al. 2021](#ref-swaminathan2021)). One well-known joint model improved estimates of progression ([Medeiros et al. 2012](#ref-medeiros2012)). It was compared with separate regression for each eye, so the benefit of structure cannot be told apart from the benefit of pooling.

**Trials pay for the noise.** Lowering eye pressure slows field loss ([<span class="nocase">Heijl et al.</span> 2002](#ref-heijl2002); [Garway-Heath et al. 2015](#ref-garwayheath2015)), but trials with event endpoints need many patients. Slope endpoints need fewer in simulations ([Wu et al. 2019](#ref-wu2019trend)). Published simulations disagree on whether adding structural imaging helps ([Wu and Medeiros 2019](#ref-wu2019combined); [Montesano et al. 2026](#ref-montesano2026)), and imaging is not an accepted surrogate for vision ([Medeiros 2017](#ref-medeiros2017)).

**Prognostic enrichment** means enrolling patients who are more likely to have the event or decline of interest ([Temple 2010](#ref-temple2010); [U.S. Food and Drug Administration 2019](#ref-fda2019)). It has already been simulated for glaucoma, including with the dataset used here ([Chen et al. 2022](#ref-chen2022); [Montesano, Quigley, et al. 2021](#ref-montesano2021power); [Wang et al. 2024](#ref-wang2024)). Those studies report fewer patients in the trial. The people screened and the exams made before randomization are a further cost.

**Missing data can change the answer.** If patients leave because of a decline that was not recorded, standard analyses can be biased ([Diggle and Kenward 1994](#ref-diggle1994); [Wu and Bailey 1989](#ref-wubailey1989)). If visits depend on the disease, the available methods each need their own assumptions ([Pullenayegum and Lim 2016](#ref-pullenayegum2016)).

**Purpose.** These points are established. This project contributes a reproducible, leakage-controlled evaluation on open data in which methods are tested on known answers first and failures are reported. It asks four questions:

1.  Do hierarchical models forecast visual fields better than simple rules, and does added complexity help?
2.  Can baseline measurements predict how fast an eye will lose sensitivity?
3.  How is baseline RNFL associated with later change, and could repeated scans improve forecasts?
4.  When do enrichment, clustered exams and the choice of analysis make a simulated trial more efficient, and when do they fail?

No claim of novelty is made. The literature search was targeted and not systematic.

## 2. Methods

### 2.1 Data sources and provenance

<div id="tbl-data">

Table 1: Datasets.

| Dataset | Content | Use here | License |
|:---|:---|:---|:---|
| UWHVF ([Montesano et al. 2022](#ref-montesano2022)) | Real. 3,871 record numbers, 7,428 eyes, 28,943 Humphrey fields from one US academic clinic | Forecasts, progression, H1 to H3 | BSD 3-Clause |
| GRAPE ([Huang et al. 2023](#ref-huang2023)) | Real. 144 patients, 263 eyes, 1,115 Octopus fields, with **one** baseline scan | RNFL association | CC0 |
| LEI-SFD ([Turpin et al. 2026](#ref-turpin2026)) | **Synthetic.** 114 people, 162 eyes, 10 visits each, with known true rates | Joint model | BSD 3-Clause |

</div>

UWHVF records no diagnosis, treatment or eye pressure. Its patients are therefore not described as having glaucoma. Files were downloaded at fixed versions and verified by checksum. Raw and patient-level data stay outside the repository.

### 2.2 Inclusion and exclusion criteria

- **UWHVF.** Adults; eyes with at least two retained exams; average mean total deviation (MTD) of the first two exams at −2 dB or worse. Single exams with MTD above +5 dB and same-day repeats were removed. The *rate cohort* needs three exams over at least one year (2,053 record numbers, 3,593 eyes). The *forecasting cohort* also needs an exam 1 to 3 years after the landmark (1,075, 1,857 eyes). The *risk cohort* needs four later exams over at least two years (661, 1,106 eyes).
- **GRAPE.** Open-angle glaucoma with a baseline RNFL value: 128 patients, 237 eyes, 1,021 exams, median follow-up 2.4 years.

<div id="fig-cohorts">

![](../results/final/figures/1_cohorts.png)

Figure 1: **Study workflow and cohorts.** Blue: real data, UWHVF development. Black: real data, UWHVF protected, scored once. Orange: real data, GRAPE. Green: synthetic data and simulation. *Units:* counts of record numbers, patients, eyes and exams. The columns answer different questions and are never pooled.

</div>

### 2.3 Suspected repeated people

UWHVF record numbers are not verified unique people. Some shared identical exams, which suggested 21 repeated people. These are **suspected** repeats, not confirmed by the dataset’s authors, and others may remain. Linked records were kept in one partition, and one record number of each pair was left out.

### 2.4 Harmonized measurements

Every exam was stored in one format with patient, eye, time since the first exam and value. The two real datasets use different instruments and were never pooled.

- **UWHVF outcome:** MTD in dB, the average difference from age-normal values. It is *not* the instrument’s mean deviation (MD), which weights locations.
- **GRAPE outcome:** mean sensitivity in dB over 59 locations. It is not corrected for age.
- **RNFL:** mean thickness in µm from one scan at the first visit.

### 2.5 Development and protected partitions

People, not eyes or exams, were divided once by a seeded random ranking, with about 30% protected: 2,708 record numbers for development and 1,163 protected. Both eyes, all visits and all linked records of a person stay together.

**Disclosure.** Protected measurements were processed for structural verification: reading, validation, detection of identical exams, and building of cohorts. Before the split, summaries over all patients helped to set eligibility limits. Protected predictive performance and confirmatory results were not examined before the one approved run.

### 2.6 Statistical analysis plan

The statistical analysis plan (SAP) was written and frozen in version control before any outcome model was fitted. **It is an internal plan and not an external preregistration.** It has one amendment, which concerns the RNFL estimator (section 2.10) and was logged before any model was fitted to GRAPE outcomes. Later phases each had a specification that was committed before the production run. Deviations and post hoc analyses are labeled.

### 2.7 Frequentist longitudinal models

For patient *i*, eye *j* and exam *k* at time $t_{ijk}$ in years, the main model M3 is

$$
y_{ijk} = (\beta_0 + u_{0i} + v_{0ij}) + (\beta_1 + u_{1i} + v_{1ij})\, t_{ijk} + \varepsilon_{ijk}
$$

$$
(u_{0i}, u_{1i}) \sim N(0, \Sigma_P), \qquad (v_{0ij}, v_{1ij}) \sim N(0, \Sigma_E), \qquad \varepsilon_{ijk} \sim N(0, \sigma^2)
$$

Here $y$ is MTD, $\beta_0$ and $\beta_1$ are the population level and slope, $u$ and $v$ are departures of a patient and of an eye within a patient, $\Sigma_P$ and $\Sigma_E$ are their covariance matrices, and $\sigma$ is the measurement noise. Models were fitted by restricted maximum likelihood in `lme4` ([Bates et al. 2015](#ref-bates2015)).

<div id="tbl-models">

Table 2: Main forecasting models.

| Model | Forecast | Fitted by |
|:---|:---|:---|
| M0 | Mean of the eye’s earlier exams | None needed |
| M1 | Least-squares line of that eye alone, extended | Least squares |
| M2 | Common slope, own level for each eye | REML |
| M3 | Nested mixed model, as above | REML and Bayesian |
| M4 | M3 with skewed patient slopes | Bayesian |
| M7 | M3 with curved time in the population (exploratory) | REML |

</div>

### 2.8 Bayesian hierarchical models

M3 was refitted in Stan ([Carpenter et al. 2017](#ref-carpenter2017)) with weakly informative priors (supplement, section 2). M4 lets some patients decline much faster than the rest. It adds $\lambda(1 - w_i)$ to the patient slope, with $w_i$ exponential with mean 1 and $\lambda \ge 0$, so the average is unchanged and the tail points toward faster loss. Two richer models were tried: M5, in which noise depends on the level, and M6, which uses each test location. A fit was used only if every R-hat was below 1.01, every effective sample size above 400, and there were no divergent transitions ([Vehtari et al. 2021](#ref-vehtari2021)). Bayesian intervals are 95% posterior intervals and are not confidence intervals.

### 2.9 Simulation-based calibration

Parameters were drawn from the priors, data were generated from them, and each model was fitted to the result. If the program is right, the rank of the true value among posterior draws is uniform ([Talts et al. 2018](#ref-talts2018)). M3 was fitted to 1,000 data sets, 0 failed; M4 to 1,000 data sets, 1 failed; and M5 to 200 data sets, 29 failed. More than 5% failed fits counted as failure of the model.

### 2.10 RNFL association models

Mean sensitivity in GRAPE was modeled as in M3, with baseline RNFL (R, per 10 µm), age and eye pressure, each with its product with time:

$$
y_{ijk} = b_0 + b_1 R_{ij} + (b_2 + b_3 R_{ij})\, t_{ijk} + \text{(age and pressure terms)} + \text{(patient and eye effects)} + \varepsilon_{ijk}
$$

Three quantities were defined, following the estimand idea ([Kahan et al. 2024](#ref-kahan2024)). Positive values mean slower loss with thicker RNFL.

<div id="tbl-estimands">

Table 3: The RNFL estimands.

| Estimand | Compares eyes with equal | Role |
|:---|:---|:---|
| $\beta^* = b_3 - \gamma b_1$ | age, eye pressure and **true** baseline sensitivity | Primary |
| Later exams | age, eye pressure and **observed** first sensitivity; later exams are the outcome | Alternative adjustment |
| $b_3$ | age and eye pressure only | No baseline adjustment |

</div>

$\gamma$ is the slope of the regression of an eye’s true rate on its true baseline level, computed from $\Sigma_P + \Sigma_E$. The planned estimator dropped random effects whenever a fit was singular. It failed on synthetic data, and **Amendment 1** keeps the full structure. An estimate is called *unstable* if more than 5% of its bootstrap refits are singular or fail.

### 2.11 Prognostic regression

The risk model for H3 predicts an eye’s later slope $s_{ij}$ from three baseline values: $s_{ij} = \alpha_0 + \alpha_1\,\text{age}_i + \alpha_2\,\text{MTD}_{ij} + \alpha_3\,\text{PSD}_{ij} + a_i + e_{ij}$. PSD is pattern standard deviation, $a_i$ is a patient effect that is unknown for a new patient, and $e$ is residual error. MTD and PSD are means of the first two exams, and the later slope uses only exams after them. It is a noisy measurement and not the true rate. Ridge regression and gradient boosting ([Friedman 2001](#ref-friedman2001)) were exploratory comparators. The measure is out-of-sample $R^2$, the share of squared error removed relative to one constant, the development mean.

### 2.12 Grouped cross-validation

Ten-fold cross-validation kept both eyes and all visits of a person in one fold. A new patient’s forecast uses population values from other people and that person’s own exams up to the landmark, never later ones. Forecasts were scored with mean absolute error (MAE) and the continuous ranked probability score (CRPS), which scores the whole forecast distribution ([Gneiting and Raftery 2007](#ref-gneiting2007)). Each patient has equal weight. The plan set gains of 0.10 dB in MAE and 0.05 dB in CRPS as practically useful before any result was seen. These limits are pragmatic and not clinically validated.

### 2.13 Protected confirmatory evaluation

<div id="tbl-hypotheses">

Table 4: The three hypotheses, fixed before the protected run.

|  | Claim | Loss | Useful size |
|:---|:---|:---|:---|
| **H1** | M3 forecasts better than **both** M0 and M1 | Absolute error (dB) | 0.10 dB |
| **H2** | M4 forecasts better than M3 | CRPS (dB) | 0.05 dB |
| **H3** | Age, MTD and PSD predict the later slope better than the development mean | Squared error | R² of 0.05 |

</div>

For each patient the gain is the loss of the comparator minus the loss of the model, averaged over that patient’s eyes and targets. A two-sided one-sample t-test asks whether the mean gain is zero, and a gain of zero or less counts as p = 1. For H1 the larger of the two p-values is used. Intervals come from 10,000 resamples of patients, with all models held fixed. A sign-flip permutation test is a check on the t-test. It assumes that gains are symmetric around zero under the null, which skewed gains can violate.

**Workflow.** All models were fitted to development patients and frozen by checksum. A gate refused to run without the owner’s written approval, a clean and tagged code version, and matching files. Predictions were written and sealed by checksum before any outcome table was opened. The program was rehearsed on made-up data, where 31 of 31 scenarios behaved as specified. The owner approved one run. It was carried out once, and no rerun has been made.

### 2.14 Multiple testing

Holm’s step-down method ([Holm 1979](#ref-holm1979)) controls the family-wise error of H1 to H3 at 0.05. Exploratory results carry no adjusted p-values and are not described as significant.

**A known weakness, disclosed before the run.** The t-test is approximate for skewed gains. In rehearsal the family-wise false-positive rate was at most 2.3% with gains shaped like those in development. If the skew were reversed, it reached 7.4%, above the nominal level in 3 of 10 settings.

### 2.15 Synthetic structural-functional models

Field F and scan S at the same visit follow two linked equations of the form of M3:

$$
F_{ijt} = (\beta_1 + u_{1i} + v_{1ij}) + (\beta_2 + u_{2i} + v_{2ij})\,t + e_{ijt}, \qquad S_{ijt} = (\beta_3 + u_{3i} + v_{3ij}) + (\beta_4 + u_{4i} + v_{4ij})\,t + d_{ijt}
$$

The four patient effects share one covariance matrix and the four eye effects another. This carries **shared biological progression**. The errors $e$ and $d$ of one visit have correlation $\rho$, which carries **shared measurement error**. Model A is a line per eye, model B pools the fields alone, and model C is the full joint model. **C against B is the comparison that measures what scans add.** C against A also contains the benefit of pooling.

### 2.16 Clinical trial simulation

The simulations are described with the ADEMP scheme ([Morris et al. 2019](#ref-morris2019)).

<div id="tbl-ademp">

Table 5: Simulation design.

| Part | Choice |
|:---|:---|
| **Aims** | Compare endpoints, analyses, exam schedules, enrichment and dropout |
| **Data** | True MD of a patient: baseline plus rate times time, with a mean decline of 0.377 dB/year, noise of 0.94 dB, 9 exams in 24 months and 10% dropout in the base case ([Montesano et al. 2024](#ref-montesano2024)). Treated patients decline more slowly by an assumed amount, 30% in the base case |
| **Estimand** | Difference between arms in mean slope over 24 months, all randomized patients |
| **Methods** | Mixed model of all exams; two-stage slopes, meaning one line per patient and then a comparison of means; time to a published progression event |
| **Performance** | Type I error, power, bias, coverage, sample size, people screened and exams used |

</div>

**Enrichment.** People are screened, scored and selected if the score passes a fixed limit. They are then randomized 1:1, and a *new* baseline exam is taken. The *weak* score has the accuracy found in development for H3, corrected for noise in the later slopes to 0.084 of true variance. A score without information has equal standing, because H3 was not shown. Selected patients are a different population, so each strategy has its own estimand.

**Exams counted.** Screening counts both eyes of everyone screened, and the trial counts one study eye. The risk score averages two baseline exams, so screening needs two fields per eye. The first calculation counted one. That error made enrichment appear to save 14% to 20% of exams. It was found after the results were seen, corrected and recorded, and the wrong tables are kept and labeled.

**Multiple endpoints** were tested with Hochberg’s ([Hochberg 1988](#ref-hochberg1988)) and Holm’s methods. **Monte Carlo error** describes how precisely a simulation answers its own question. It says nothing about whether the assumptions are right.

### 2.17 Sensitivity and robustness analyses

Six planned checks and further labeled scenarios covered unrecorded exams, length of follow-up, visit timing, noise models, cohort rules, one eye per patient, RNFL error, risk-model error, trial dropout and enrichment calibration. Rules committed before the analyses gave each of 24 conclusions a label. *Robust* means the same reading in every relevant scenario. *Sensitive* means that size or certainty changes. *Reversed* means that at least one relevant scenario changes the direction. *Unresolved* means that a needed check cannot be done. RNFL scan error was studied by simulation-extrapolation ([Cook and Stefanski 1994](#ref-cook1994)), with assumed errors, one of them near a published test-retest value ([Mwanza et al. 2010](#ref-mwanza2010)).

### 2.18 Reproducibility

Code is in Python, R and Stan under version control with locked package versions. Each result file is stored with its settings, seeds and code version. Every result in this report is inserted by program from a committed file. The [claim register](CLAIM_EVIDENCE_REGISTER.md) lists source, stored value and rounding for each one. The [reproducibility audit](REPRODUCIBILITY_AUDIT.md) reports what was rebuilt from a fresh copy and what was not.

## 3. Results: real visual field data, development patients

*Evidence type: real data, internal cross-validation. Not confirmatory.*

### 3.1 Forecasting

Models were trained on 1,423 patients (2,486 eyes, 12,992 exams). Forecasts were scored in 752 patients (1,301 eyes).

<div id="tbl-forecast">

Table 6: Forecast error in development cross-validation, with the gain of M3 over each model. Brackets are 95% patient-bootstrap intervals.

<div class="cell-output-display">

| Model                      |            MAE (dB) |         Gain of M3 (dB) |
|:---------------------------|--------------------:|------------------------:|
| M0, mean of history        | 1.70 (1.58 to 1.83) |  0.096 (0.048 to 0.146) |
| M1, line per eye           | 2.31 (2.15 to 2.49) |  0.706 (0.579 to 0.839) |
| M2, common slope           | 1.77 (1.65 to 1.89) |  0.157 (0.114 to 0.203) |
| **M3, nested mixed model** | 1.61 (1.50 to 1.72) |                         |
| M7, curved time            | 1.61 (1.50 to 1.73) | 0.001 (−0.005 to 0.008) |

</div>

</div>

- **M3 had the lowest error of the planned models.** Its gain over a line per eye was large. Its gain over the mean of history was small, and the interval lay on both sides of 0.10 dB.
- **An eye’s own history carries most of the information.** Without it the error was 4.77 dB. The other eye’s exams did not help: −0.019 (−0.039 to 0.000) dB.
- **Curved time added nothing.**

<div id="fig-forecast">

![](../results/final/figures/2_forecasting.png)

Figure 2: **Forecasting performance.** *Evidence type:* real data, UWHVF development patients, internal cross-validation. Left: error of each model. Right: gain of M3 over each other model. *Units:* dB of MTD. Lines are 95% patient-bootstrap intervals. *Limitations:* only people who returned can be scored, and the result is not confirmatory.

</div>

### 3.2 Agreement of frequentist and Bayesian estimates

The mean slope was −0.140 (−0.174 to −0.101) dB/year in `lme4` and −0.140 (−0.173 to −0.108) in Stan. The difference of −0.0001 dB/year was far below the 0.02 accepted in advance. This shows that two programs fit the same model to the same patients in the same way. It is not independent replication. The slope describes a clinic population under unrecorded care and is neither natural history nor a treatment effect.

### 3.3 Skewed slopes

M4 estimated a skewness of true slopes of −1.14 (−1.44 to −0.79) and a mean slope of −0.169 (−0.201 to −0.136) dB/year. **This is not confirmed evidence of a fast-progressing group,** because noise that grows with damage can produce part of the skew (section 9). M4 did not forecast better in development: its CRPS gain was 0.003 (−0.009 to 0.017) dB.

### 3.4 Forecast uncertainty

The 95% intervals of M3 covered 95% of later exams, but the 50% intervals covered 67% and the 80% intervals 87%. The middle of the forecast distribution is therefore too wide. The 95% intervals were 9.4 dB wide on average, much wider than the differences between models. In the worst-covered group of damaged eyes, coverage fell to 90%.

### 3.5 Measurement noise and reliability of progression rates

- **Noise is not constant.** The residual SD rose from 0.85 dB in the mildest eyes to 2.34 dB in severe damage. Tails were heavy, and errors of the two eyes on one day were correlated (0.36).
- **One eye’s slope is unreliable for years.** The median share of variation that reflects true differences was 18% with 2 to 3 years of follow-up, 39% with 3 to 5 years, and 90% beyond 8 years. These values are implied by M3 and depend on its noise assumptions.
- **Few slopes can be told from zero.** In the Bayesian M3, 98% of eyes had a 95% slope interval that included zero. The median width was 1.66 dB/year.

### 3.6 Predicting later slopes

In 456 development patients (769 eyes) the H3 model reached an R² of 0.038 (0.004 to 0.075). Most of this came from age: −0.094 (−0.135 to −0.054) dB/year for each 10 years. Baseline severity alone gave 0.004 (−0.007 to 0.014). Gradient boosting reached 0.056 (0.015 to 0.097), and the difference from the H3 model was −0.018 (−0.044 to 0.010). For later slopes below −1 dB/year, the area under the ROC curve was 0.65 (0.56 to 0.73). Later slopes are noisy, so even a perfect predictor of true rates could reach only an estimated R² of 0.24 to 0.44.

## 4. Results: protected confirmatory evaluation

*Evidence type: real data, UWHVF patients never used to build the models. This is the only confirmatory part of the study.*

<div id="tbl-confirm">

Table 7: The one protected evaluation of H1, H2 and H3. Brackets are 95% patient-bootstrap intervals with models held fixed. The decision uses the Holm-adjusted p.

<div class="cell-output-display">

| Hypothesis | Patients | Result | Useful size | Holm p | Decision |
|:---|---:|---:|---:|---:|:---|
| **H1:** M3 against the historical mean | 323 | 0.1614 (0.0727 to 0.2601) dB | 0.10 dB | 0.0027 | **Supported** |
| **H1:** M3 against a line per eye | 323 | 0.8749 (0.6944 to 1.0647) dB | 0.10 dB | same test | **Supported** |
| **H2:** skewed slopes (M4) against M3 | 323 | 0.0080 (−0.0237 to 0.0474) dB CRPS | 0.05 dB | 0.6636 | **Not shown** |
| **H3:** baseline age, MTD and PSD | 205 | R² 0.045 (0.002 to 0.107) | 0.05 | 0.0814 | **Not shown** |

</div>

</div>

<div id="fig-confirm">

![](../results/final/figures/3_confirmatory.png)

Figure 3: **Confirmatory results.** *Evidence type:* real data, protected UWHVF patients, evaluated once. Points are estimates, lines are 95% patient-bootstrap intervals, and dashed lines are the sizes fixed in advance as useful. *Units:* dB of absolute error (H1), dB of CRPS (H2), share of variance (H3). *Limitation:* intervals do not include uncertainty from fitting the models.

</div>

**H1 is supported.** M3 forecast better than both comparators in 323 patients and 556 eyes. The gain over a line per eye clearly exceeds 0.10 dB. The gain over the historical mean is estimated above 0.10 dB, but its interval reaches below, so **its practical size remains uncertain.**

**H2 is not shown.** The estimate is close to zero, and the interval stays below the useful size of 0.05 dB. No equivalence test was planned, so this is not a claim that the two models are equal.

**H3 is not shown.** The unadjusted p-value was 0.0407 and the Holm-adjusted value 0.0814. The plan’s decision rests on the adjusted value. The estimate lies near the useful size of 0.05, and the interval runs from almost nothing to twice that size. This is **not** evidence that baseline measurements carry no information.

**Limited power was stated in advance.** For H1, power was 8% to 10% if both true gains were exactly 0.10 dB, and 53% to 74% if the development gains were true. For H2 it was 4.5% at the gain seen in development. For H3 it was 17% to 31% at the development R² and 31% to 48% at an R² of 0.05.

**Influence of extreme patients.** These checks are descriptive and change no decision.

- **H1 against the mean:** 59% of patients had a better forecast. The four most extreme patients account for 56% of the variation in gains. Without the 1% of patients with the largest gains, the average gain was 0.092 dB. One further patient with a loss of 12.6 dB would have brought the unadjusted p above 0.05. The 99th percentile of such values in development was 2.6 dB.
- **H1 against the line:** 74% of patients had a better forecast, and 117 patients would have to be removed to bring the average to zero.
- **H2:** removing 1 patient brings the average gain to zero.
- **H3:** removing 11 patients brings the average gain to zero.

**Checks on the test.** Sign-flip tests agreed with every decision (Holm p 0.0009, 0.7183 and 0.0736). Gains in H1 and H2 were skewed toward large gains (skewness 4.5 for H1 against the mean, 7.8 for H2), as in development, and those in H3 were mildly skewed the other way (−1.3). The shape that inflated false positives in rehearsal was therefore not seen for H1. This is weak reassurance, because the null distribution itself cannot be observed.

## 5. Results: baseline RNFL in GRAPE

*Evidence type: real data, observational association in one dataset. Not causal. RNFL was measured once per eye.*

<div id="tbl-rnfl">

Table 8: Association of baseline RNFL with yearly change in mean sensitivity, in dB/year for each 10 µm of thicker RNFL. The widened interval was enlarged until it covered 95% in synthetic data. The Bayesian analysis uses the same patients and is not a replication.

<div class="cell-output-display">

| Estimand | Original (95% bootstrap) | Widened interval | Bayesian (95% posterior) |
|:---|---:|---:|---:|
| $\beta^*$: equal true baseline (primary) | +0.178 (+0.063 to +0.307) | 0.178 (0.048 to 0.327) | 0.165 (0.055 to 0.276) |
| Later exams: equal observed baseline | +0.140 (+0.028 to +0.252) | 0.140 (0.022 to 0.258) | 0.140 (0.010 to 0.263) |
| $b_3$: equal age and pressure only | +0.067 (−0.021 to +0.161) | 0.067 (−0.046 to 0.184) | 0.068 (−0.028 to 0.161) |

</div>

</div>

**The association is suggestive, depends on the model and is statistically unstable.** Among eyes with equal true baseline sensitivity, thinner RNFL went with faster loss. Without baseline adjustment the result is inconclusive. An interval that includes zero does not show that there is no association.

**Why adjustment changes the estimand.** Eyes with thicker RNFL started 1.9 dB higher for each 10 µm, and eyes that started higher declined faster. The two patterns partly cancel unless baseline is held fixed. The adjusted and unadjusted numbers therefore answer different questions, and neither corrects the other. Why higher-starting eyes declined faster is unknown. Possible reasons are less room to decline in damaged eyes, a dB scale that is not linear, and stronger treatment of sicker eyes.

<div id="fig-rnfl">

![](../results/final/figures/4_rnfl.png)

Figure 4: **RNFL association and its sensitivity.** *Evidence type:* real data, observational, 128 GRAPE patients. *Units:* dB/year of mean sensitivity for 10 µm of thicker baseline RNFL. Lines are 95% intervals. *Limitations:* RNFL was measured once, treatment is not recorded, and all analyses share the same patients, so agreement between them is not replication.

</div>

- **Unstable covariance.** 28.6% of bootstrap refits for the primary estimate were singular, and 89.5% for later exams, against a limit of 5%.
- **Intervals too narrow.** In two synthetic checks the nominal 95% interval for the primary estimand covered the truth in 92.4% and 93.2% of data sets, and in 92.5% in a later, separate check.
- **One eye per patient.** With one random eye the estimate was 0.136 (−0.031 to 0.303), and the interval includes zero.
- **Noise models.** It was 0.143 (0.045 to 0.231) when noise grew with damage, 0.113 (0.014 to 0.209) with heavy tails and 0.171 (0.067 to 0.291) when noise lasted between visits.
- **RNFL measurement error.** Correction for an *assumed* scan error of 1.7 µm gave 0.179 (0.063 to 0.294), and for 5 µm 0.205 (0.048 to 0.334). The dataset has no repeated scans, so the real error is unknown.

## 6. Results: synthetic verification of methods

*Evidence type: data generated with a known answer. It shows how methods behave, not how patients do.*

**What passed.** M3 and M4 passed simulation-based calibration (smallest adjusted p 1.00). The amended RNFL estimator was biased by only +0.0011 dB/year per 10 µm. The trial simulator matched 48 of 48 closed-form comparisons, 40 of 40 fits of `lme4`, and 12 of 12 published detectable differences from one paper ([Proudfoot et al. 2021](#ref-proudfoot2021)).

**What failed or fell short.**

- **The original RNFL estimator failed,** with a bias of 16.5 Monte Carlo standard errors. It was replaced before it was used on real outcomes.
- **M5 failed:** 14.5% of its calibration fits failed. Its forecasts are not used as evidence.
- **M6 was not feasible:** 0 of 4 attempts met the computational criteria.
- **The fastest eyes are hard to describe.** In synthetic data the 95% slope intervals covered the truth in 48% of the fastest 5% of eyes with M3, 72% with M4 and 92% with a line per eye.
- **Weights for visit timing failed.** With a moderate link between visits and disease, the weighted population slope had a bias of +0.17 dB/year, and its interval covered the truth 46% of the time.
- **Some published results were not reproduced.** For a registered trial planned with 180 patients per arm the simulator gave 404, 246 or 193, depending on the number of fields per visit.

## 7. Results: joint structural-functional forecasting

*Evidence type: entirely synthetic. The real datasets used here contain no repeated scans, so **this study does not establish whether repeated OCT improves forecasts in real patients.***

**Known-truth dataset (LEI-SFD).** Pooling fields across people (B) beat a line per eye (A) by 0.197 (0.151 to 0.243) dB. Adding scans (C) changed the error by −0.004 (−0.010 to 0.002) dB, although the true rates of field and RNFL had a correlation of 0.42. No gain was seen in 0 of 8 files. Comparing C with A alone would have given 0.193 (0.146 to 0.239) dB and credited scans with the benefit of pooling.

**Invented cohorts.** The gain of C over B in MAE depended on the assumed link between the two rates.

<div id="tbl-joint">

Table 9: Gain from adding scans to pooled fields, invented cohorts. Brackets are 95% Monte Carlo intervals. They do not describe uncertainty about patients.

<div class="cell-output-display">

| True link and noise | Gain in MAE (dB) |
|:---|---:|
| No link | −0.0029 (−0.0031 to −0.0026) |
| Correlation 0.4 | 0.0038 (0.0034 to 0.0042) |
| Correlation 0.7 | 0.0189 (0.0183 to 0.0195) |
| Correlation 0.4, noise shared by field and scan | −0.0027 (−0.0029 to −0.0024) |
| Correlation 0.4, shared noise that lasts between visits | −0.0005 (−0.0007 to −0.0003) |

</div>

</div>

- **Even the strongest link gave a gain far below 0.10 dB,** because the target exam itself is noisy. The hidden rate improved more: its squared error fell by 11% at a correlation of 0.7 and 2% at 0.4.
- **Controls without shared information passed:** 24 of 24 checks. With no link, scans made forecasts slightly worse.
- **Parameters were recovered** with 94% to 96% coverage of the link in the main scenarios. Over all scenarios 338 of 372 recovery checks were met.
- **Shared biology and shared error can be confused.** When noise was shared and lasted between visits, a link that did not exist was declared in 52.5% of cohorts, against 5.6% with independent noise. Lasting noise that was not shared hid part of a real link: an estimate of 0.26 for a true value of 0.4.

## 8. Results: simulated clinical trials

*Evidence type: simulation with hypothetical treatment effects. No treatment was studied. Sample sizes hold under the stated assumptions only and are not enrollment recommendations.*

### 8.1 Endpoint, noise and schedule

In the base case the mixed model needed 450 (445 to 460) patients per arm for 80% power, two-stage slopes 625 (615 to 640), and time to a progression event 1,275 (1,245 to 1,315). Brackets are simulation error only.

<div id="fig-trials">

![](../results/final/figures/5_trial_size.png)

Figure 5: **Trial size, power and schedule.** *Evidence type:* simulation with a hypothetical slowing of decline. *Units:* patients per arm, or power in percent. Intervals show Monte Carlo error only. *Limitation:* decline is assumed to be straight, which favors exams grouped at the start and end.

</div>

- **Assumed effect.** A 20% slowing needed 1,060 (1,040 to 1,075) per arm, and a 50% slowing 155 (155 to 160).
- **Noise.** At 1.97 dB of noise the mixed model needed 1,515 (1,485 to 1,540) per arm. Both noise values come from one publication ([Montesano et al. 2024](#ref-montesano2024)).
- **Schedule.** Grouping exams at the start and end of follow-up lowered the size to 0.70 (0.69 to 0.72) of that with even spacing, and it needed fewer patients in 35 of 36 comparisons. Such a schedule cannot show whether decline was straight.
- **A population like UWHVF** would need 7,210 to 10,635 per arm, because it changes slowly and its measurements are noisy.

### 8.2 Enrichment and screening burden

<div id="tbl-enrich">

Table 10: Enrichment with a hypothetical 30% proportional slowing (first four rows). Mixed model, 80% power, corrected screening count of two fields per eye. All patients are totals for both arms.

<div class="cell-output-display">

| Strategy | Screened | Randomized | Total exams, relative |
|:---|---:|---:|---:|
| No enrichment |  | 910 | 1 |
| Best 50% on the weak score | 1,220 | 610 | 1.05 |
| Best 25% on the weak score | 2,000 | 500 | 1.28 |
| Best 25% on a score **without information** | 3,600 | 900 | 2.30 |
| Best 25% on the weak score, **same benefit in dB for everyone** |  | 1,180 | 2.75 |

</div>

</div>

**Enrichment traded randomized patients for exams.** The weak score reduced the number randomized by 33% (best half) and 45% (best quarter). Total exams did not fall: they were multiplied by 1.05 and 1.28.

<div id="fig-enrich">

![](../results/final/figures/6_enrichment.png)

Figure 6: **Enrichment and screening burden.** *Evidence type:* simulation with hypothetical effects. *Units:* patients in both arms and total exams relative to no enrichment. *Limitation:* everyone eligible is assumed to take part, and no costs are assigned.

</div>

- **Enrichment can fail.** With a score that carries no information, almost as many patients were needed and exams rose to 2.30 times. H3 was not shown, so this case cannot be set aside.
- **It can increase enrollment.** If the drug gives everyone the same benefit in dB, selecting the best quarter needed 1,180 patients. Without enrichment that trial needed 1,000.
- **It favors itself by assumption.** A proportional effect gives fast progressors the largest benefit in dB. Whether they would respond better is unknown.
- **Accuracy needed.** Total exams break even at a true R² of about 18% for the best quarter and 11% for the best half.
- **Regression to the mean.** Reusing the screening exam as the baseline distorted the control group’s decline by 21%. Single-arm comparisons with screening wrongly showed success in 96% of trials of an inactive drug. A separate baseline exam avoids most of this ([Barnett et al. 2005](#ref-barnett2005)).

### 8.3 Dropout

<div id="tbl-dropout">

Table 11: False-positive rate for an inactive drug under four dropout patterns. The nominal level is 5%. Values far above it mean that the analysis fails.

<div class="cell-output-display">

| Who leaves | Mixed model | Two-stage slopes |
|:---|---:|---:|
| More treated patients after an *observed* loss | 5.2% | 18.4% |
| More treated patients whose *unseen true* decline is fast | 10.8% | 5.4% |
| The same, with a stronger link | 16.8% |  |
| Fast treated patients and slow control patients | 44.8% | 7.1% |

</div>

</div>

<div id="fig-dropout">

![](../results/final/figures/7_dropout.png)

Figure 7: **Informative dropout.** *Evidence type:* simulation. *Units:* percent of trials of an inactive drug that wrongly show an effect, and bias in percent of a true hypothetical effect. *Limitation:* the strength of the link between dropout and the true rate is assumed and cannot be checked in data.

</div>

**No analysis was safe in every pattern.** The mixed model kept its level when leaving followed recorded values and failed when it followed the unseen true rate. Two-stage slopes did the opposite, and were slightly above their level in the last pattern. Dropout also biased real effects: by −29% for the mixed model when both arms lost fast progressors, and by −57% for two-stage slopes in the pattern of the first row. None of these estimators solves missing-not-at-random data without further assumptions.

### 8.4 Two endpoints

Hochberg’s procedure kept false claims at 5.5% or less in 83 of 84 settings. Correction for multiplicity cannot repair a biased endpoint test: with dropout linked to the true rate, a false RNFL effect was found in 18% of trials.

### 8.5 Simulation error and input uncertainty

For the unenriched trial, simulation error alone gives 445 to 460 patients per arm. The choice of analysis, noise and population gives 450 to 2,285, and uncertainty about the assumed effect gives 252 to 985. **The narrow interval says how well the computer answered the question, not how many patients a trial needs.** Over all inputs together, the best quarter needed fewer exams in 10% of draws and the best half in 38%.

Across Phases 6A and 6B, 5.47 million and 12.9 million statistical analyses were run. These are neither patients nor distinct trials, because several methods analyze the same simulated trial.

## 9. Results: robustness

*Evidence type: sensitivity analyses of development data, GRAPE and simulations. No protected patient was used.*

Of 24 conclusions, 7 were **robust**, 10 **sensitive**, 5 **reversed** in at least one relevant scenario, and 2 **unresolved**. All rows are in the [register](CONCLUSION_ROBUSTNESS_REGISTER.md) and in the [supplement](SCIENTIFIC_SUPPLEMENT.md). **These labels do not overturn the confirmatory decisions.** They say how far a reading depends on assumptions.

<div id="fig-robust">

![](../results/final/figures/8_robustness.png)

Figure 8: **Robustness of the conclusions.** *Evidence type:* sensitivity analyses. Labels follow rules committed before the analyses. *Limitation:* “robust” covers the scenarios tested and is not proof.

</div>

<div id="tbl-robust">

Table 12: Main findings of the robustness analyses.

<div class="cell-output-display">

| Topic | Finding |
|:---|:---|
| Missing outcomes | The gain over the historical mean was 0.100 (0.073 to 0.129) dB if unrecorded exams followed M3 and −0.001 (−0.030 to 0.028) dB if they equaled the eye’s own past mean. No data can decide between the two. H1 stands for people with a later exam. |
| Follow-up selection | The mean slope was 0.090 (−0.004 to 0.184) dB/year in people followed for less than three years and −0.170 (−0.204 to −0.136) in the others. Averaged over both it was −0.088 (−0.125 to −0.050). |
| Early exams | Without the first exam the mean slope was −0.212 (−0.250 to −0.175), without the first two −0.253 (−0.294 to −0.211). Practice effects and a changed cohort both contribute. |
| Informative timing | Eyes with a level 5 dB better had a hazard ratio of 0.92 (0.89 to 0.94) for the next exam. Weighting did not recover the truth in synthetic data and is not used. |
| Noise models | Across five noise models the gain over the mean was 0.060 to 0.110 dB, the gain over a line 0.67 to 0.72 dB, and the mean slope −0.131 to −0.158 dB/year. Noise that grows with damage explains part, probably not all, of the skew in slopes. |
| Persistent noise | With about one exam a year, lasting noise can hardly be told from true change. In synthetic data it also creates false links between field and scan. |
| One eye per patient | The gain over the mean was 0.080 (0.027 to 0.134) dB, and the R² of the H3 model 0.035 (−0.008 to 0.079). |
| Risk prediction | In eyes at −4 dB or worse the R² was 0.009 (−0.027 to 0.046). Without the first two exams it was 0.145 (0.064 to 0.221) in 223 patients. That is one favorable scenario of many, and a lead for new data only. |
| RNFL | The direction held in every counted scenario. Certainty did not: see section 5. |
| Trial analysis | When more treated fast progressors left, the mixed model declared an inactive drug effective in 11% to 14% of trials in Phase 6B. Phase 7 showed that two-stage slopes fail in other patterns. |
| Enrichment | Results depend on the calibration of the score, the form of the effect and the share selected. |

</div>

</div>

## 10. Discussion

**Principal findings.** One confirmatory hypothesis was supported and two were not shown. A hierarchical model forecast later fields better than the mean of history and much better than a line per eye, in patients it had never seen. Skewed slopes and baseline risk factors were not shown to improve prediction by the planned criteria. In synthetic data repeated scans added little to a model that already pooled fields. In simulation, enrichment lowered the number randomized but not the number of exams.

**Comparison with the literature.** That individual regression forecasts poorly from few exams agrees with earlier Bayesian work, in which the advantage of pooling faded with longer series ([Murata et al. 2014](#ref-murata2014)). That richer models forecast about as well as simpler ones agrees with a large multicenter analysis ([Montesano, Garway-Heath, et al. 2021](#ref-montesano2021)) and with single-location models ([Bryan et al. 2013](#ref-bryan2013)). The broad noise and the effect of severity agree with published estimates ([Russell et al. 2012](#ref-russell2012); [Montesano et al. 2024](#ref-montesano2024)). An association of older age with progression is known from a trial cohort ([Leske et al. 2007](#ref-leske2007)). Two earlier studies of enrichment by predicted decline or low variability found substantially smaller trials ([Chen et al. 2022](#ref-chen2022); [Montesano, Quigley, et al. 2021](#ref-montesano2021power)). The present simulations agree on the number randomized and add screening exams, where the advantage disappears for a weak score. Error measures of different studies are not directly comparable, because outcomes, horizons and cohorts differ.

**Why pooling improves forecasts.** A line through three noisy points mostly extends noise. The hierarchical model shrinks each eye’s slope toward the population by an amount that depends on how much the data say. This also explains why the plain mean is hard to beat. Most eyes in this clinic changed slowly, so the recent past already describes the next exam well. *Methodological reading:* a model compared only with individual regression will look better than it is.

**Why more complexity did not guarantee a benefit.** The skew in slopes may be partly real, but it concerns few eyes and is hard to see in short, noisy series. The forecast error of one exam is dominated by its own noise, which no model of rates can remove. In synthetic data with truly skewed slopes, M4 gained only 0.011 dB in CRPS. The two richest Bayesian models could not be validated or fitted.

**Measurement variability and rates.** At 2 to 3 years most of the variation in observed slopes is noise. This limits any use of single-eye slopes, whether for counting fast progressors, for training prediction models or for selecting trial patients. Shrinkage improves the average but understates the fastest decline.

**Limits of baseline prediction.** Age carried most of the small signal. The outcome is noisy, which lowers the best R² that anyone could observe. Even so, the estimate leaves little room for a strong predictor among the three variables tested. Better prediction may need other information, such as repeated scans, eye pressure and treatment, which UWHVF does not record.

**Uncertainty in the structure-function association.** The direction agrees with published work on RNFL *change* ([Swaminathan et al. 2021](#ref-swaminathan2021)), which is a different exposure. Three estimands gave different readings, the variance structure could not be estimated firmly, and scan error is unknown. The finding is a hypothesis for a larger dataset with repeated scans.

**Enrichment is conditional.** It helps the number randomized if the score is informative *and* the effect is proportional to decline. It wastes screening if the score is uninformative, and it enlarges the trial if the benefit is the same for everyone. A smaller randomized trial is not by itself an efficient one.

**Missing-data assumptions decide the inference.** The two common analyses failed in opposite patterns, and data cannot show which pattern holds. This supports planning the assumptions and the sensitivity analyses together with the primary analysis ([Carpenter et al. 2013](#ref-carpenter2013)), and continuing to examine patients who stop treatment. It does not support calling any single estimator robust.

**Implications for methodological studies.** (1) Compare longitudinal models with the mean of history as well as with individual regression. (2) Compare joint structure-function models with a pooled model of fields. (3) Test estimators on known answers that resemble the real data before use. Here this caught an estimator that removed the term that defined its own target. (4) Count screening exams when enrichment is evaluated. (5) Report a hypothesis that was not shown with the same prominence as one that was.

## 11. Limitations

<div id="tbl-limits">

Table 13: Consolidated limitations.

<div class="cell-output-display">

| Limitation | Consequence |
|:---|:---|
| Single clinic (UWHVF) | Development and protected patients share instruments, staff and referral. H1 is confirmed for new patients of this clinic, not for other clinics. |
| Diagnosis and treatment not recorded | UWHVF patients cannot be called glaucoma patients, and rates are neither natural history nor treatment effects. Some repeated people may be undetected. |
| Selection of people who returned | Forecasts can be scored only in people with a later exam. The gain over the mean could vanish in the others under one plausible assumption. |
| Visual field noise | Single-eye slopes are unreliable for years. Noise changes with damage, which the main model ignores. |
| Possible learning effects | First exams may be too low. Removing them makes decline steeper and changes who qualifies. |
| Informative visit timing | Exams may come sooner when an eye is worse. The size of the bias is unknown. |
| Limited generalizability | Different populations, instruments and test strategies were not studied. There is no external validation. |
| No repeated scans in the real cohorts | Whether repeated OCT improves forecasts in patients was not studied. |
| Size of GRAPE | 128 patients with short follow-up. The RNFL result needs a larger and separate dataset. |
| Covariance instability | Many bootstrap refits of the RNFL model were singular, and its original intervals were too narrow. |
| Limited confirmatory power | Power was low for H1 at its useful size, for H2 at the development gain and for H3. “Not shown” is not “absent”. |
| Model misspecification | Straight courses, constant noise and normal effects are approximations. 50% forecast intervals were too wide. |
| Failed Bayesian extensions | Models with noise that depends on level, with test locations, with heavy tails and with shared visit effects failed or were not feasible. |
| Failed weighting for visit timing | The method did not recover known truths, so the effect of visit timing on the slope is not resolved. |
| Synthetic structural-functional assumptions | Links, noise and visits were chosen or taken from one generator. Real data could be better or worse for the joint model. |
| Hypothetical treatment effects | No result shows that a treatment works. Sample sizes depend strongly on assumed inputs. |
| Informative dropout | The mechanisms simulated cannot be verified in real data, and no analysis was safe in all of them. |
| Earlier structural processing of protected data | Protected measurements were read for validation and cohort building, and pooled summaries informed eligibility limits before the split. No protected forecast or test was computed before the approved run. |
| No external preregistration | The plan was frozen inside the project only. Readers must rely on the version history. |
| No peer review | No independent expert has reviewed the analysis. |
| Reproducibility | Not every phase was rerun on a second computer, macOS is untested, and hosted automated tests did not start. See the reproducibility audit. |

</div>

</div>

## 12. Conclusions

In protected patients from one clinic, a hierarchical model forecast later visual fields better than two simple rules. The gain over individual regression was large. The gain over the average of an eye’s history was smaller, and its practical size is uncertain. Two other planned hypotheses were not shown. Baseline RNFL thickness was associated with later change in one small dataset, with an estimate that depends on the model. In synthetic data and simulated trials, the benefit of repeated scans, enrichment and particular analyses depended on assumptions that data of this kind cannot verify. The code, frozen plans, failed attempts and aggregate results are kept so that each statement can be checked.

## Data, code and supporting documents

The analysis plan, phase specifications, phase reports, [scientific supplement](SCIENTIFIC_SUPPLEMENT.md), [claim register](CLAIM_EVIDENCE_REGISTER.md) and [reproducibility audit](REPRODUCIBILITY_AUDIT.md) are in the [project repository](https://github.com/srthota11-byte/ophthastat), which also states the licenses. The three datasets can be downloaded from their original sources and are not redistributed. The depth to which each reference was read is recorded in the [audit of this report](FINAL_REPORT_AUDIT.md).

## References

<div id="refs" class="references csl-bib-body hanging-indent">

<div id="ref-barnett2005" class="csl-entry">

Barnett, Adrian G., Jolieke C. van der Pols, and Annette J. Dobson. 2005. “<span class="nocase">Regression to the mean: what it is and how to deal with it</span>.” *International Journal of Epidemiology* 34 (1): 215–20. <https://doi.org/10.1093/ije/dyh299>.

</div>

<div id="ref-bates2015" class="csl-entry">

Bates, Douglas, Martin Mächler, Ben Bolker, and Steve Walker. 2015. “<span class="nocase">Fitting Linear Mixed-Effects Models Using lme4</span>.” *Journal of Statistical Software* 67 (1). <https://doi.org/10.18637/jss.v067.i01>.

</div>

<div id="ref-bryan2015" class="csl-entry">

Bryan, Susan R., Paul H. C. Eilers, Emmanuel M. E. H. Lesaffre, Hans G. Lemij, and Koenraad A. Vermeer. 2015. “<span class="nocase">Global Visit Effects in Point-Wise Longitudinal Modeling of Glaucomatous Visual Fields</span>.” *Investigative Ophthalmology & Visual Science* 56 (8): 4283. <https://doi.org/10.1167/iovs.15-16691>.

</div>

<div id="ref-bryan2013" class="csl-entry">

Bryan, Susan R., Koenraad A. Vermeer, Paul H. C. Eilers, Hans G. Lemij, and Emmanuel M. E. H. Lesaffre. 2013. “<span class="nocase">Robust and Censored Modeling and Prediction of Progression in Glaucomatous Visual Fields</span>.” *Investigative Ophthalmology & Visual Science* 54 (10): 6694–700. <https://doi.org/10.1167/iovs.12-11185>.

</div>

<div id="ref-carpenter2017" class="csl-entry">

Carpenter, Bob, Andrew Gelman, Matthew D. Hoffman, et al. 2017. “Stan: A Probabilistic Programming Language.” *Journal of Statistical Software* 76 (1). <https://doi.org/10.18637/jss.v076.i01>.

</div>

<div id="ref-carpenter2013" class="csl-entry">

Carpenter, James R., James H. Roger, and Michael G. Kenward. 2013. “<span class="nocase">Analysis of Longitudinal Trials with Protocol Deviation: A Framework for Relevant, Accessible Assumptions, and Inference via Multiple Imputation</span>.” *Journal of Biopharmaceutical Statistics* 23 (6): 1352–71. <https://doi.org/10.1080/10543406.2013.834911>.

</div>

<div id="ref-chauhan2008" class="csl-entry">

Chauhan, B C, D F Garway-Heath, F J Goñi, et al. 2008. “<span class="nocase">Practical recommendations for measuring rates of visual field change in glaucoma</span>.” *British Journal of Ophthalmology* 92 (4): 569–73. <https://doi.org/10.1136/bjo.2007.135012>.

</div>

<div id="ref-chauhan2014" class="csl-entry">

Chauhan, Balwantray C., Rizwan Malik, Lesya M. Shuba, Paul E. Rafuse, Marcelo T. Nicolela, and Paul H. Artes. 2014. “<span class="nocase">Rates of Glaucomatous Visual Field Change in a Large Clinical Population</span>.” *Investigative Ophthalmology & Visual Science* 55 (7): 4135. <https://doi.org/10.1167/iovs.14-14643>.

</div>

<div id="ref-chen2022" class="csl-entry">

Chen, Andrew, Giovanni Montesano, Randy Lu, Cecilia S. Lee, David P. Crabb, and Aaron Y. Lee. 2022. “<span class="nocase">Visual Field Endpoints for Neuroprotective Trials: A Case for AI-Driven Patient Enrichment</span>.” *American Journal of Ophthalmology* 243: 118–24. <https://doi.org/10.1016/j.ajo.2022.07.013>.

</div>

<div id="ref-cook1994" class="csl-entry">

Cook, J. R., and L. A. Stefanski. 1994. “<span class="nocase">Simulation-Extrapolation Estimation in Parametric Measurement Error Models</span>.” *Journal of the American Statistical Association* 89 (428): 1314–28. <https://doi.org/10.2307/2290994>.

</div>

<div id="ref-diggle1994" class="csl-entry">

Diggle, P., and M. G. Kenward. 1994. “<span class="nocase">Informative Drop-Out in Longitudinal Data Analysis</span>.” *Applied Statistics* 43 (1): 49. <https://doi.org/10.2307/2986113>.

</div>

<div id="ref-friedman2001" class="csl-entry">

Friedman, Jerome H. 2001. “<span class="nocase">Greedy function approximation: A gradient boosting machine</span>.” *The Annals of Statistics* 29 (5): 1189–232. <https://doi.org/10.1214/aos/1013203451>.

</div>

<div id="ref-garwayheath2015" class="csl-entry">

Garway-Heath, David F, David P Crabb, Catey Bunce, et al. 2015. “<span class="nocase">Latanoprost for open-angle glaucoma (UKGTS): a randomised, multicentre, placebo-controlled trial</span>.” *The Lancet* 385 (9975): 1295–304. <https://doi.org/10.1016/S0140-6736(14)62111-5>.

</div>

<div id="ref-gneiting2007" class="csl-entry">

Gneiting, Tilmann, and Adrian E Raftery. 2007. “<span class="nocase">Strictly Proper Scoring Rules, Prediction, and Estimation</span>.” *Journal of the American Statistical Association* 102 (477): 359–78. <https://doi.org/10.1198/016214506000001437>.

</div>

<div id="ref-heijl1996" class="csl-entry">

Heijl, Anders, and Boel Bengtsson. 1996. “<span class="nocase">The Effect of Perimetric Experience in Patients With Glaucoma</span>.” *Archives of Ophthalmology* 114 (1): 19–22. <https://doi.org/10.1001/archopht.1996.01100130017003>.

</div>

<div id="ref-heijl2009" class="csl-entry">

Heijl, Anders, Boel Bengtsson, Leslie Hyman, and M. Cristina Leske. 2009. “<span class="nocase">Natural History of Open-Angle Glaucoma</span>.” *Ophthalmology* 116 (12): 2271–76. <https://doi.org/10.1016/j.ophtha.2009.06.042>.

</div>

<div id="ref-heijl2002" class="csl-entry">

<span class="nocase">Heijl, Anders, M. Cristina Leske, Boel Bengtsson, et al.</span> 2002. “<span class="nocase">Reduction of Intraocular Pressure and Glaucoma Progression: Results From the Early Manifest Glaucoma Trial</span>.” *Archives of Ophthalmology* 120 (10): 1268. <https://doi.org/10.1001/archopht.120.10.1268>.

</div>

<div id="ref-hochberg1988" class="csl-entry">

Hochberg, Yosef. 1988. “<span class="nocase">A sharper Bonferroni procedure for multiple tests of significance</span>.” *Biometrika* 75 (4): 800–802. <https://doi.org/10.1093/biomet/75.4.800>.

</div>

<div id="ref-holm1979" class="csl-entry">

Holm, Sture. 1979. “A Simple Sequentially Rejective Multiple Test Procedure.” *Scandinavian Journal of Statistics* 6 (2): 65–70. <https://www.jstor.org/stable/4615733>.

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

<div id="ref-leske2007" class="csl-entry">

Leske, M. Cristina, Anders Heijl, Leslie Hyman, Boel Bengtsson, LiMing Dong, and Zhongming Yang. 2007. “<span class="nocase">Predictors of Long-term Progression in the Early Manifest Glaucoma Trial</span>.” *Ophthalmology* 114 (11): 1965–72. <https://doi.org/10.1016/j.ophtha.2007.03.016>.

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

<div id="ref-montesano2021" class="csl-entry">

Montesano, Giovanni, David F. Garway-Heath, Giovanni Ometto, and David P. Crabb. 2021. “<span class="nocase">Hierarchical Censored Bayesian Analysis of Visual Field Progression</span>.” *Translational Vision Science & Technology* 10 (12): 4. <https://doi.org/10.1167/tvst.10.12.4>.

</div>

<div id="ref-montesano2021power" class="csl-entry">

Montesano, Giovanni, Harry A. Quigley, and David P. Crabb. 2021. “<span class="nocase">Improving the Power of Glaucoma Neuroprotection Trials Using Existing Visual Field Data</span>.” *American Journal of Ophthalmology* 229: 127–36. <https://doi.org/10.1016/j.ajo.2021.04.008>.

</div>

<div id="ref-morris2019" class="csl-entry">

Morris, Tim P., Ian R. White, and Michael J. Crowther. 2019. “<span class="nocase">Using simulation studies to evaluate statistical methods</span>.” *Statistics in Medicine* 38 (11): 2074–102. <https://doi.org/10.1002/sim.8086>.

</div>

<div id="ref-murata2014" class="csl-entry">

Murata, H., M. Araie, and R. Asaoka. 2014. “<span class="nocase">A New Approach to Measure Visual Field Progression in Glaucoma Patients Using Variational Bayes Linear Regression</span>.” *Investigative Ophthalmology & Visual Science* 55 (12): 8386–92. <https://doi.org/10.1167/iovs.14-14625>.

</div>

<div id="ref-murdoch1998" class="csl-entry">

Murdoch, I E, S S Morris, and S N Cousens. 1998. “<span class="nocase">People and eyes: statistical approaches in ophthalmology</span>.” *British Journal of Ophthalmology* 82 (8): 971–73. <https://doi.org/10.1136/bjo.82.8.971>.

</div>

<div id="ref-mwanza2010" class="csl-entry">

Mwanza, Jean-Claude, Robert T. Chang, Donald L. Budenz, et al. 2010. “<span class="nocase">Reproducibility of Peripapillary Retinal Nerve Fiber Layer Thickness and Optic Nerve Head Parameters Measured with Cirrus HD-OCT in Glaucomatous Eyes</span>.” *Investigative Ophthalmology & Visual Science* 51 (11): 5724–30. <https://doi.org/10.1167/iovs.10-5222>.

</div>

<div id="ref-mwanza2015" class="csl-entry">

Mwanza, Jean-Claude, Hanna Y. Kim, Donald L. Budenz, et al. 2015. “<span class="nocase">Residual and Dynamic Range of Retinal Nerve Fiber Layer Thickness in Glaucoma: Comparison of Three OCT Platforms</span>.” *Investigative Ophthalmology & Visual Science* 56 (11): 6344. <https://doi.org/10.1167/iovs.15-17248>.

</div>

<div id="ref-proudfoot2021" class="csl-entry">

Proudfoot, James A., Linda M. Zangwill, Sasan Moghimi, et al. 2021. “<span class="nocase">Estimated Utility of the Short-term Assessment of Glaucoma Progression Model in Clinical Practice</span>.” *JAMA Ophthalmology* 139 (8): 839. <https://doi.org/10.1001/jamaophthalmol.2021.1812>.

</div>

<div id="ref-pullenayegum2016" class="csl-entry">

Pullenayegum, Eleanor M, and Lily SH Lim. 2016. “<span class="nocase">Longitudinal data subject to irregular observation: A review of methods with a focus on visit processes, assumptions, and study design</span>.” *Statistical Methods in Medical Research* 25 (6): 2992–3014. <https://doi.org/10.1177/0962280214536537>.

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

<div id="ref-talts2018" class="csl-entry">

Talts, Sean, Michael Betancourt, Daniel Simpson, Aki Vehtari, and Andrew Gelman. 2018. *<span class="nocase">Validating Bayesian Inference Algorithms with Simulation-Based Calibration</span>*. <https://arxiv.org/abs/1804.06788>.

</div>

<div id="ref-temple2010" class="csl-entry">

Temple, R. 2010. “<span class="nocase">Enrichment of Clinical Study Populations</span>.” *Clinical Pharmacology & Therapeutics* 88 (6): 774–78. <https://doi.org/10.1038/clpt.2010.233>.

</div>

<div id="ref-turpin2026" class="csl-entry">

Turpin, Andrew, Vasanth Muthusamy, Munis Raviselvan, and Allison M McKendrick. 2026. “<span class="nocase">A Structure–Function Dataset With Known Rates of Glaucomatous Progression</span>.” *Translational Vision Science & Technology* 15 (2): 28. <https://doi.org/10.1167/tvst.15.2.28>.

</div>

<div id="ref-fda2019" class="csl-entry">

U.S. Food and Drug Administration. 2019. *<span class="nocase">Enrichment Strategies for Clinical Trials to Support Approval of Human Drugs and Biological Products: Guidance for Industry</span>*. U.S. Food; Drug Administration.

</div>

<div id="ref-vehtari2021" class="csl-entry">

Vehtari, Aki, Andrew Gelman, Daniel Simpson, Bob Carpenter, and Paul-Christian Bürkner. 2021. “<span class="nocase">Rank-Normalization, Folding, and Localization: An Improved R-hat for Assessing Convergence of MCMC (with Discussion)</span>.” *Bayesian Analysis* 16 (2): 667–718. <https://doi.org/10.1214/20-BA1221>.

</div>

<div id="ref-wang2024" class="csl-entry">

Wang, Ruolin, Chris Bradley, Patrick Herbert, et al. 2024. “<span class="nocase">Opportunities for Improving Glaucoma Clinical Trials via Deep Learning-Based Identification of Patients with Low Visual Field Variability</span>.” *Ophthalmology Glaucoma* 7 (3): 222–31. <https://doi.org/10.1016/j.ogla.2024.01.005>.

</div>

<div id="ref-wubailey1989" class="csl-entry">

Wu, Margaret C., and Kent R. Bailey. 1989. “<span class="nocase">Estimation and Comparison of Changes in the Presence of Informative Right Censoring: Conditional Linear Model</span>.” *Biometrics* 45 (3): 939–55. <https://doi.org/10.2307/2531694>.

</div>

<div id="ref-wu2019trend" class="csl-entry">

Wu, Zhichao, David P. Crabb, Balwantray C. Chauhan, Jonathan G. Crowston, and Felipe A. Medeiros. 2019. “<span class="nocase">Improving the Feasibility of Glaucoma Clinical Trials Using Trend-Based Visual Field Progression End Points</span>.” *Ophthalmology Glaucoma* 2 (2): 72–77. <https://doi.org/10.1016/j.ogla.2019.01.004>.

</div>

<div id="ref-wu2019combined" class="csl-entry">

Wu, Zhichao, and Felipe A. Medeiros. 2019. “<span class="nocase">Sample Size Requirements of Glaucoma Clinical Trials When Using Combined Optical Coherence Tomography and Visual Field Endpoints</span>.” *Scientific Reports* 9 (1): 18886. <https://doi.org/10.1038/s41598-019-55345-x>.

</div>

<div id="ref-ying2017" class="csl-entry">

Ying, Gui-shuang, Maureen G. Maguire, Robert Glynn, and Bernard Rosner. 2017. “<span class="nocase">Tutorial on Biostatistics: Linear Regression Analysis of Continuous Correlated Eye Data</span>.” *Ophthalmic Epidemiology* 24 (2): 130–40. <https://doi.org/10.1080/09286586.2016.1259636>.

</div>

</div>
