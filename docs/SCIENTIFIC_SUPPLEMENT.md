# Scientific supplement
Suhas Thota
27 December 2026

> Supports the [final research report](FINAL_RESEARCH_REPORT.md). Not peer reviewed. The phase specifications and reports listed in section 12 remain the detailed record. Where they differ from this summary, they and the [frozen analysis plan](STATISTICAL_ANALYSIS_PLAN.md) decide.

**Contents.** 1 Model equations · 2 Priors · 3 Fitting procedures · 4 Computational settings · 5 Synthetic calibration · 6 Parameter recovery · 7 Failed validations · 8 Sensitivity analyses · 9 Trial scenarios · 10 Joint model scenarios · 11 Assumptions · 12 Reproduction and supporting documents

## 1. Model equations

Indices: patient *i*, eye *j*, exam *k*, time $t$ in years since the first retained exam. All random effects are independent between patients.

### 1.1 Forecasting models

| Model | Equation for MTD | Forecast for a new eye at time $t^*$ |
|:---|:---|:---|
| M0 | None | $\bar y_{ij}$, the mean of the exams up to the landmark |
| M1 | $y = a_{ij} + b_{ij}t + \varepsilon$ | $\hat a_{ij} + \hat b_{ij}t^*$ by least squares |
| M2 | $y = (\beta_0 + u_{0i} + v_{0ij}) + \beta_1 t + \varepsilon$ | Conditional mean given the eye’s exams |
| M3 | $y = (\beta_0 + u_{0i} + v_{0ij}) + (\beta_1 + u_{1i} + v_{1ij})t + \varepsilon$ | The same |
| M4 | M3 with patient slope $u_{1i} + \lambda(1 - w_i)$, $w_i \sim \text{Exp}(1)$ | Mixture over posterior draws |
| M5 | M4 with noise SD that depends on the true level, and a learning term | Failed validation, not used |
| M6 | One line per test location with censoring at 0 dB | Not feasible |
| M7 | M3 with curved population time | Conditional mean |

For M3 let $y$ be the vector of the eye’s history, $X$ and $Z$ its design matrices for fixed and random effects, $G = \Sigma_P + \Sigma_E$, and $V = ZGZ^T + \sigma^2 I$. The forecast at $x^{*} = (1, t^{*})$ is

$$
\hat y^{*} = x^{*}\hat\beta + x^{*}G Z^T V^{-1}(y - X\hat\beta), \qquad
\operatorname{Var} = x^{*}(G - GZ^TV^{-1}ZG)x^{*T} + \sigma^2 .
$$

In M4, $\operatorname{skew} = -2\lambda^3 / (\tau_1^2 + \lambda^2)^{3/2}$, where $\tau_1^2$ is the normal part of the slope variance of patients and eyes together.

**Reliability** of an eye’s least-squares slope is $\tau^2/(\tau^2 + \sigma^2/S_{tt})$, with $\tau^2$ the variance of true slopes and $S_{tt}$ the sum of squared deviations of its exam times.

### 1.2 Association model for RNFL

$$
y_{ijk} = b_0 + b_1R_{ij} + (b_2 + b_3R_{ij})t + c_1A_i + c_2A_it + d_1P_{ij} + d_2P_{ij}t + (u_{0i} + v_{0ij}) + (u_{1i} + v_{1ij})t + \varepsilon_{ijk}
$$

$R$ is baseline RNFL in units of 10 µm, $A$ age, $P$ eye pressure, and $y$ mean sensitivity in dB. With $G = \Sigma_P + \Sigma_E$, $\gamma = G_{12}/G_{11}$ and the primary estimand is $\beta^* = b_3 - \gamma b_1$. For the later-exam estimand the first exam leaves the outcome and enters as a covariate with its product with time.

### 1.3 Risk model for H3

$$
s_{ij} = \alpha_0 + \alpha_1\frac{\text{age}_i - 60}{10} + \alpha_2\frac{\text{MTD}_{ij} + 6}{5} + \alpha_3\frac{\text{PSD}_{ij} - 4}{3} + a_i + e_{ij}, \qquad a_i \sim N(0,\tau_a^2),\ e_{ij}\sim N(0,\sigma_e^2)
$$

$s_{ij}$ is the least-squares slope of the exams after the two baseline exams. A forecast for a new patient uses the fixed effects only. $R^2 = 1 - L_{\text{model}}/L_{\text{mean}}$, where $L$ is the squared error averaged over a patient’s eyes and then over patients.

### 1.4 Joint model of fields and scans (synthetic data only)

The equations are in section 2.15 of the report. Patient effects $(u_1,u_2,u_3,u_4) \sim N(0,P)$ and eye effects $(v_1,\dots,v_4) \sim N(0,E)$, and errors of one visit $(e,d) \sim N(0,R)$ with SDs $\sigma_F$, $\sigma_S$ and correlation $\rho$. The **link** between the rates of an eye is

$$
r = \frac{P_{24} + E_{24}}{\sqrt{(P_{22} + E_{22})(P_{44} + E_{44})}} .
$$

Model B is the first equation alone. Model A is a least-squares line per eye.

### 1.5 Trial model

True MD of a patient at time $t$ is $B + S t + r\,h(t)$. $B$ is the baseline, $S \le 0$ the yearly rate, $h(t)$ the time under an active effect, and $r$ the benefit in treated patients: $0.30\,|S|$ for a proportional 30% slowing, or the same 0.113 dB/year for everyone under a constant benefit. Observed MD adds noise and, where stated, learning. The analysis models are

- **Mixed model:** $y = \theta_0 + \theta_1 t + \theta_2 T_i + \theta_3 T_i t + u_{0i} + u_{1i}t + \varepsilon$, with treatment $T_i$ and a test of $\theta_3$ using Satterthwaite degrees of freedom.
- **Two-stage slopes:** a least-squares slope for each patient with three or more exams, then Welch’s t-test.
- **Event:** log-rank test of the time to a negative slope with P \< 0.05 at two visits in a row.

## 2. Priors

| Parameter | Prior | Origin |
|:---|:---|:---|
| Mean level (dB) | N(−7, 5) | Added in the Phase 3 specification |
| Mean slope (dB/year) | N(−0.3, 0.5) | Analysis plan |
| Residual SD (dB) | Half-normal(2) | Analysis plan |
| SD of slopes, patients and eyes (dB/year) | Half-normal(0.5) | Analysis plan |
| SD of levels, patients and eyes (dB) | Half-normal(5) | Added |
| Correlations of level and slope | LKJ(2) ([Lewandowski et al. 2009](#ref-lewandowski2009)) | Added |
| λ of M4 (dB/year) | Half-normal(0.5) | Added |

Halving and doubling the slope, noise and slope-SD priors is reported in the [Phase 3 report](PHASE_3_REPORT.md).

## 3. Fitting procedures

- **Mixed models.** Restricted maximum likelihood in `lme4`. M3 is never simplified automatically in the frozen test. A second R package and a separate Python likelihood checked the estimates.
- **Bayesian models.** Hamiltonian Monte Carlo in CmdStan with non-centered effects: 4 chains, 1,000 warm-up and 1,000 kept draws each, target acceptance 0.95, maximum tree depth 12. Required: R-hat below 1.01, effective sample size above 400, no divergent transitions. One repeat with longer chains was allowed.
- **RNFL.** REML without simplification, then a percentile bootstrap of 10,000 patient resamples. Singular refits are kept and counted.
- **Risk model.** REML with fixed predictors and no tuning. Ridge regression and boosting were tuned inside each training fold.
- **Joint model.** Latent values integrated out exactly; restricted likelihood with an exact gradient and up to three starting points; no priors.
- **Trials.** A batched REML routine, accepted because it matched `lme4` on 40 of 40 data sets.
- **Uncertainty of forecasts.** Patients are resampled with both eyes and all targets. Models are held fixed.

## 4. Computational settings

| Item | Setting |
|:---|:---|
| Languages | Python 3.13, R 4.6, Stan (CmdStan 2.39.0) |
| Locked packages | `uv.lock` and `renv.lock` |
| Seeds | In the settings file of each phase, under `config/` |
| Random numbers | One stream for each scenario and replicate. The number of workers cannot change a result |
| Replicates | 10,000 null trials and 2,000 trials per power point; 40,000 fresh trials for any method outside 4.5% to 5.5% |
| Hardware | 4 CPU cores. No GPU, paid service or commercial software |

Failed fits are never dropped silently. They count as failures or as “not significant” and are listed. The main trial studies had 0 and 0 failed analyses.

## 5. Synthetic calibration

<div id="fig-s1">

![](../results/final/figures/s1_bayesian_calibration.png)

Figure 1: **Calibration of the Bayesian models and their forecasts.** *Evidence type:* synthetic data, except forecast coverage, which uses real development patients. *Limitation:* uniform ranks show that a program is right for data from its own model, not that the model fits patients.

</div>

<div id="tbl-acceptance">

Table 1: Acceptance rules of the Bayesian phase, fixed before the runs. M5_tails and M5_visit are extensions with heavy tails and shared visit effects.

<div class="cell-output-display">

| Rule | Result | Limit | Met |
|:---|:---|:---|:---|
| M3: calibration in simulation | smallest Holm p 1, 0.0% failed | Holm p at least 0.01, at most 5% failed | Yes |
| M4: calibration in simulation | smallest Holm p 1, 0.1% failed | Holm p at least 0.01, at most 5% failed | Yes |
| M5: calibration in simulation | smallest Holm p 0.597, 14.5% failed | Holm p at least 0.01, at most 5% failed | **No** |
| M4: bias of the mean slope, skewed data | −0.0040 (SE 0.0038) | within 2 Monte Carlo SEs or below 0.01 | Yes |
| M4: coverage of the mean slope, skewed data | 93% | 90% to 99% | Yes |
| M4: coverage of the skew parameter, skewed data | 96% | 90% to 99% | Yes |
| M3: Stan and lme4 mean slopes agree | −0.0001 dB/year | within 0.02 | Yes |
| M3: convergence, all development patients | R-hat 1.0013, ESS 2585, 0 divergences | R-hat below 1.01, ESS above 400, none | Yes |
| M4: convergence, all development patients | R-hat 1.0030, ESS 1630, 0 divergences | R-hat below 1.01, ESS above 400, none | Yes |
| M5: convergence, all development patients | R-hat 1.0062, ESS 445, 0 divergences | R-hat below 1.01, ESS above 400, none | Yes |
| M3: core posterior predictive checks | 5 of 5 | all | Yes |
| M4: core posterior predictive checks | 5 of 5 | all | Yes |
| M5: core posterior predictive checks | 4 of 5 | all | **No** |
| M5_tails: core posterior predictive checks | 5 of 5 | all | Yes |
| M5_visit: core posterior predictive checks | 3 of 5 | all | **No** |

</div>

</div>

M4’s forecast gain when slopes really are skewed was 0.011 dB CRPS, 0.030 with extreme rates and −0.0007 with normal slopes.

## 6. Parameter recovery

<div id="fig-s2">

![](../results/final/figures/s2_known_answers.png)

Figure 2: **Methods against known answers.** *Evidence type:* synthetic data. *Limitation:* recovery holds for the scenarios generated, which are simpler than real data.

</div>

<div id="tbl-recovery">

Table 2: Frequentist M3 on synthetic data: mean slope, its coverage, and coverage for the true slope of one eye.

<div class="cell-output-display">

| Scenario | Data sets | True slope | Bias | Coverage of the mean slope | Coverage of one eye’s slope | Simplified |
|:---|---:|---:|---:|---:|---:|---:|
| base | 1,000 | −0.25 | −0.0018 | 93.9% | 94.4% | 4% |
| high noise | 1,000 | −0.25 | −0.0009 | 94.3% | 93.4% | 38% |
| strong progression | 1,000 | −1.00 | −0.0013 | 95.6% | 94.5% | 2% |
| zero progression | 1,000 | 0.00 | 0.0002 | 95.3% | 94.6% | 2% |
| small variances | 1,000 | −0.25 | −0.0006 | 95.5% | 67.9% | 86% |
| few patients and visits | 1,000 | −0.25 | −0.0024 | 94.2% | 85.9% | 71% |
| noise grows with damage | 1,000 | −0.25 | −0.0007 | 95.3% | 94.2% | 7% |
| skewed slopes | 1,000 | −0.25 | −0.0013 | 95.4% | 94.5% | 2% |

</div>

</div>

- **RNFL.** In the acceptance scenario (2,000 data sets, no true association, realistic confounding) the original estimator was biased by +0.0192 dB/year per 10 µm and the amended one by +0.0011. Coverage of the nominal 95% bootstrap interval was 92.4% and 93.2% for the primary estimand, 90.0% and 95.6% without baseline adjustment and 95.6% and 96.4% for later exams.
- **Trials.** 35 of 36 generated quantities matched their settings. Type I error of both slope methods was 4.6% to 5.5% in all Phase 6A designs.
- **Joint model.** Estimated links were 0.20, 0.40 and 0.70 for true values of 0.2, 0.4 and 0.7.

## 7. Failed and incomplete validations

| What | Result | Consequence |
|:---|:---|:---|
| Original RNFL estimator | Bias of 16.5 Monte Carlo standard errors. It had simplified the model in 29% of data sets and lost the term that the estimand needs | Replaced by Amendment 1 before real outcomes were fitted |
| M5, noise by level | 200 data sets, 29 failed | Not validated; never used as evidence |
| Heavy-tailed and shared-visit extensions of M5 | No accepted validation; the shared-visit version also missed predictive checks | Dropped |
| M6, pointwise model | 0 of 4 attempts met the computational criteria | Dropped |
| Weighting for visit timing | Bias +0.17 dB/year, coverage 46% | Shown, not counted as evidence |
| Joint-model recovery | 34 checks flagged, most of them with lasting noise, a floor or skewed rates | Shown; conclusions limited to scenarios that passed |
| False links with shared noise | 52.5% of cohorts if it lasts, 33.2% if it is shared and the model ignores it | A link between rates can come from noise |
| Event endpoint, first null check | 4.39%; repeat with new trials 5.02% | Both reported |
| Mixed model with unequal informative dropout | False positives 11% to 14% in Phase 6B and up to 44.8% in Phase 7 | No power reported for flagged designs |
| Two-stage slopes when treated patients leave after an observed loss | False positives 18.4% | The earlier reading that this method was safe was withdrawn |
| Published trial sizes | A registered trial: 404, 246 or 193 per arm, against 180 published | Not explained |
| Screening count, first version | Counted one field and not two, a false saving of 14% to 20% of exams | Corrected; old tables kept and labeled |

## 8. Sensitivity analyses

<div id="tbl-conclusions">

Table 3: All conclusions tested for robustness, with the label given by the fixed rules.

<div class="cell-output-display">

| Conclusion | Phase | Label | Reason | Scenarios |
|:---|:---|:---|:---|---:|
| Mean MTD falls in the development cohort (M3: −0.14 dB/year) | 2 | **reversed** | the sign changes in 4 of 53 scenarios, 4 of them planned | 53 |
| Exams come sooner after a fall in MTD | 2 | **reversed** | the sign changes in 1 of 2 scenarios, 1 of them planned | 2 |
| M3 forecasts better than the mean of earlier exams (development 0.096 dB; protected 0.161 dB) | 2, C1 | **reversed** | the sign changes in 1 of 35 scenarios, 1 of them planned | 35 |
| M3 forecasts better than a line per eye | 2, C1 | **robust** | same sign, size and interval above zero in all 35 scenarios | 35 |
| Slopes from two to three years of follow-up are mostly noise | 2 | **robust** | holds in all 7 scenarios | 7 |
| Eye slopes are skewed towards fast loss by more than the noise models studied can produce | 3 | **sensitive** | holds in 6 of 7 scenarios | 7 |
| The size of the mean slope does not depend on the model (M3 −0.140, M4 −0.169, M5 −0.194) | 3 | **sensitive** | holds in 5 of 6 scenarios | 6 |
| M4 was not shown to forecast better than M3 | 3, C1 | **unresolved** | 2 needed checks can’t be done | 15 |
| Thicker baseline RNFL goes with slower loss at equal true baseline sensitivity (0.178) | 4A | **sensitive** | same sign in all 27 scenarios; interval includes zero in 1 | 27 |
| The association at equal age and pressure alone is inconclusive (0.067) | 4A | **reversed** | a useful gain is shown in 2 of 18 scenarios | 18 |
| The association on later exams at equal observed baseline is positive (0.140) | 4A | **sensitive** | same sign in all 18 scenarios; interval includes zero in 1 | 18 |
| Baseline age, MTD and PSD were not shown to predict later slopes usefully (development R2 0.038; protected 0.045) | 5, C1 | **reversed** | a useful gain is shown in 1 of 43 scenarios | 43 |
| Prediction almost vanishes in eyes at −4 dB or worse (R2 0.009) | 5 | **unresolved** | a useful gain can’t be excluded in 1 of 3 scenarios | 3 |
| Model-based intervals of H3 are too narrow if noise grows with damage | 5 | **robust** | holds in all 3 scenarios | 3 |
| About 450 patients per arm give 80% power without enrichment (30% slowing, mixed model) | 6A | **sensitive** | holds in 6 of 12 scenarios | 12 |
| Exams clustered at the start and end need no more patients than even ones | 6A, 6B | **robust** | holds in all 7 scenarios | 7 |
| Selecting on the weak score lowers the number randomised | 6B | **sensitive** | holds in 180 of 216 scenarios | 216 |
| Selecting on the weak score does not lower the total number of exams | 6B | **sensitive** | holds in 187 of 216 scenarios | 216 |
| If benefit is the same for everyone, enrichment does not reduce the number randomised | 6B | **robust** | holds in all 36 scenarios | 36 |
| The mixed model can declare an inactive drug effective if more treated fast progressors leave | 6B | **robust** | holds in all 3 scenarios | 3 |
| Two-stage slopes keep their false positive rate under the dropout patterns studied | 6B | **sensitive** | holds in 7 of 9 scenarios | 9 |
| Dropout that depends on the true rate makes the mixed model understate a real effect | 6B | **sensitive** | holds in 3 of 4 scenarios | 4 |
| Multiplicity correction cannot repair an endpoint test that is biased by dropout | 6B | **robust** | holds in the only scenario | 1 |
| A separate baseline shortly after screening does not remove regression to the mean if noise persists | 6B | **sensitive** | holds in 75 of 80 scenarios | 80 |

</div>

</div>

The lowest and highest result for each conclusion is in the [register](CONCLUSION_ROBUSTNESS_REGISTER.md). Every scenario, with estimate and interval, is in [`conclusion_evidence.csv`](../results/phase7/conclusion_evidence.csv).

**Unrecorded exams.** The mean slope would be zero only if unrecorded exams were better than expected by 1.2 dB (8-year horizon) to 1.4 dB (5-year horizon).

**Noise by level.** The SD is estimated at 2.3 and 0.9 dB at −24 dB and −2 dB. Across noise models the 95% forecast intervals covered 92% to 95%, and the median reliability of a slope from 2 to 3 years was 5% to 13%.

**RNFL.** Further checks of the primary estimate: +0.172 (+0.037 to +0.285) in 201 eyes above 60 µm, +0.179 (+0.054 to +0.305) with missing RNFL imputed, 0.167 (0.029 to 0.306) with unrecorded exams imputed, and 0.153 to 0.189 when any one patient is left out.

## 9. Clinical trial scenarios

**Every effect is hypothetical.** Settings are in [`trial_scenarios.yaml`](../config/trial_scenarios.yaml) and [`enrichment_scenarios.yaml`](../config/enrichment_scenarios.yaml).

<div id="tbl-scenarios">

Table 4: The Phase 6A designs and patients per arm for 80% power. An empty cell means that no size was found in the simulated range or that the method was not used.

<div class="cell-output-display">

| Design | True difference (dB/year) | Exams | Mixed model | Two-stage | Event |
|:---|---:|---:|---:|---:|---:|
| Base case: 30% slowing | 0.113 | 9 | 450 | 625 | 1,275 |
| 20% slowing | 0.075 | 9 | 1,060 | 1,440 | 2,800 |
| 50% slowing | 0.189 | 9 | 155 | 220 | 490 |
| 30% of patients fully halted, others unchanged | 0.113 | 9 | 490 | 655 |  |
| 30% slowing after 6 months | 0.095 | 9 | 690 | 995 |  |
| Gaussian slopes, SD 0.416 | 0.113 | 9 | 545 | 700 |  |
| Log-gamma slopes, SD 0.416 | 0.113 | 9 | 540 | 700 |  |
| Gamma slopes, SD half the mean | 0.113 | 9 | 350 | 515 |  |
| Gamma slopes, SD 0.71 of the mean | 0.113 | 9 | 390 | 555 |  |
| Gamma slopes, SD 1.25 of the mean | 0.113 | 9 | 525 | 695 | 1,185 |
| Noise SD 1.50 dB | 0.113 | 9 | 940 | 1,380 |  |
| Noise SD 1.97 dB | 0.113 | 9 | 1,515 | 2,295 |  |
| Noise depends on severity | 0.113 | 9 | 465 | 630 | 1,250 |
| Noise depends on severity, worse eyes progress faster | 0.113 | 9 | 460 | 620 | 1,440 |
| Heavy-tailed noise, t with 5 df | 0.113 | 9 | 455 | 610 | 1,035 |
| Half of the noise persists between visits | 0.113 | 9 | 505 | 605 |  |
| 9 exams, clustered, 24 months | 0.113 | 9 | 325 | 495 | 645 |
| 5 exams, even, 24 months | 0.113 | 5 | 610 | 650 |  |
| 5 exams, clustered, 24 months | 0.113 | 5 | 445 | 505 |  |
| 9 exams, even, 18 months | 0.113 | 9 | 700 | 1,000 |  |
| 9 exams, clustered, 18 months | 0.113 | 9 | 470 | 770 | 1,055 |
| 5 exams, even, 18 months | 0.113 | 5 | 980 | 1,060 |  |
| 5 exams, clustered, 18 months | 0.113 | 5 | 675 | 785 |  |
| 16 exams, UKGTS timing, 24 months | 0.113 | 16 | 290 | 855 | 585 |
| 9 exams, each up to 30 days early or late | 0.113 | 9 |  |  |  |
| No dropout | 0.113 | 9 | 425 | 425 | 1,160 |
| 20% dropout at random | 0.113 | 9 | 490 | 825 | 1,405 |
| 20% dropout, more after observed worsening | 0.113 | 9 | 515 | 955 |  |
| 10% dropout, more in true fast progressors | 0.113 | 9 | 650 | 655 |  |
| 20% dropout, more in true fast progressors | 0.113 | 9 | 835 | 910 |  |
| 10% dropout and 10% of single visits missed | 0.113 | 9 | 480 | 640 |  |
| 15% stop the study drug, stay in follow-up | 0.104 | 9 |  |  |  |
| Surgery in 10%, more in fast progressors | 0.107 | 9 |  |  |  |
| Early improvement over the first exams | 0.113 | 9 |  |  |  |
| Two treated eyes, rates correlated 0.50 | 0.113 | 9 | 265 | 350 |  |
| Two treated eyes, rates correlated 0.85 | 0.113 | 9 | 285 | 365 |  |
| Two treated eyes, 44% of noise shared on a day | 0.113 | 9 | 360 | 485 |  |
| Noise 1.50, severity-dependent, 20% latent dropout, 9 even | 0.113 | 9 | 1,940 | 2,160 |  |
| The same with clustered exams | 0.113 | 9 | 1,405 | 1,765 |  |
| UWHVF-informed, 9 even exams | 0.042 | 9 | 10,635 | 15,095 |  |
| UWHVF-informed, 9 clustered exams | 0.042 | 9 | 7,210 | 11,855 |  |
| UWHVF-informed, mean slope at its upper limit | 0.030 | 9 |  |  |  |
| UWHVF-informed, mean slope at its lower limit | 0.052 | 9 |  |  |  |
| UWHVF-informed, severity-dependent and persistent noise | 0.042 | 9 |  |  |  |
| UWHVF-informed, two eyes, 44% of noise shared on a day | 0.042 | 9 |  |  |  |
| UWHVF-informed, yearly exams as in the clinic | 0.042 | 3 |  |  |  |
| Both endpoints slowed 30% | 0.113 | 9 |  |  |  |
| The same, noise correlated 0.30 | 0.113 | 9 |  |  |  |
| Only MD slowed | 0.113 | 9 |  |  |  |
| Only RNFL slowed | 0.000 | 9 |  |  |  |
| MD slowed 30%, RNFL 15% | 0.113 | 9 |  |  |  |
| Both slowed 30%, RNFL with a floor | 0.113 | 9 |  |  |  |
| Both slowed 30%, rates correlated 0.40 | 0.113 | 9 |  |  |  |
| Both slowed 30%, rates unrelated | 0.113 | 9 |  |  |  |

</div>

</div>

**Enrichment (Phase 6B).** Strategies: none, random choice, worse baseline damage, a risk score of six accuracies, a run-in of 12 or 24 months, and low variability. Shares enrolled: 10% to 100%. Effects: proportional 20%, 30% and 50%, constant, responders, responders less common among fast progressors, and effects delayed by 6 or 12 months. Populations: literature, unequal noise, damage linked to rate, high noise, lasting noise, noise by severity, and UWHVF.

<div id="tbl-two-field">

Table 5: Enrichment by risk score with the corrected count of two screening fields per eye. Mixed model, 80% power. The ratio compares all exams, screening included, with a trial without enrichment. ‘Yes’ marks a design whose false-positive rate was too high, so its size must not be used.

<div class="cell-output-display">

| Design | Population | Effect | Randomized | Screened | Exam ratio | Flagged |
|:---|:---|:---|---:|---:|---:|:---|
| risk none 10 | literature | slowing 30 | 920 | 9,200 | 4.65 |  |
| risk none 25 | literature | slowing 30 | 900 | 3,600 | 2.30 |  |
| risk none 50 | literature | slowing 30 | 920 | 1,840 | 1.59 |  |
| risk none 75 | literature | slowing 30 | 910 | 1,214 | 1.32 |  |
| risk none 100 | literature | slowing 30 | 910 | 910 | 1.19 |  |
| risk pessimistic 10 | literature | slowing 30 | 620 | 6,200 | 3.14 |  |
| risk pessimistic 25 | literature | slowing 30 | 670 | 2,680 | 1.71 |  |
| risk pessimistic 50 | literature | slowing 30 | 750 | 1,500 | 1.29 |  |
| risk pessimistic 75 | literature | slowing 30 | 800 | 1,067 | 1.16 |  |
| risk pessimistic 100 | literature | slowing 30 | 890 | 890 | 1.16 |  |
| risk weak 10 | literature | slowing 30 | 420 | 4,200 | 2.12 |  |
| risk weak 25 | literature | slowing 30 | 500 | 2,000 | 1.28 |  |
| risk weak 50 | literature | slowing 30 | 610 | 1,220 | 1.05 |  |
| risk weak 75 | literature | slowing 30 | 720 | 960 | 1.04 |  |
| risk weak 100 | literature | slowing 30 | 860 | 860 | 1.12 |  |
| risk moderate 10 | literature | slowing 30 | 260 | 2,600 | 1.31 |  |
| risk moderate 25 | literature | slowing 30 | 350 | 1,400 | 0.90 |  |
| risk moderate 50 | literature | slowing 30 | 480 | 960 | 0.83 |  |
| risk moderate 75 | literature | slowing 30 | 620 | 827 | 0.90 |  |
| risk moderate 100 | literature | slowing 30 | 830 | 830 | 1.09 |  |
| risk strong 10 | literature | slowing 30 | 170 | 1,700 | 0.86 |  |
| risk strong 25 | literature | slowing 30 | 240 | 960 | 0.61 |  |
| risk strong 50 | literature | slowing 30 | 370 | 740 | 0.64 |  |
| risk strong 75 | literature | slowing 30 | 540 | 720 | 0.78 |  |
| risk strong 100 | literature | slowing 30 | 790 | 790 | 1.03 |  |
| risk oracle 10 | literature | slowing 30 | 70 | 700 | 0.35 |  |
| risk oracle 25 | literature | slowing 30 | 140 | 560 | 0.36 |  |
| risk oracle 50 | literature | slowing 30 | 250 | 500 | 0.43 |  |
| risk oracle 75 | literature | slowing 30 | 420 | 560 | 0.61 |  |
| risk oracle 100 | literature | slowing 30 | 700 | 700 | 0.92 |  |
| risk weak low 25 | literature | slowing 30 | 740 | 2,960 | 1.89 |  |
| risk weak low 50 | literature | slowing 30 | 790 | 1,580 | 1.36 |  |
| risk weak high 25 | literature | slowing 30 | 410 | 1,640 | 1.05 |  |
| risk weak high 50 | literature | slowing 30 | 530 | 1,060 | 0.91 |  |
| risk weak uncorrected 25 | literature | slowing 30 | 610 | 2,440 | 1.56 |  |
| risk weak uncorrected 50 | literature | slowing 30 | 690 | 1,380 | 1.19 |  |
| risk protected context 25 | literature | slowing 30 | 480 | 1,920 | 1.23 |  |
| risk protected context 50 | literature | slowing 30 | 590 | 1,180 | 1.02 |  |
| risk weak 25/unequal noise | unequal noise | slowing 30 | 510 | 2,040 | 1.32 |  |
| risk weak 50/unequal noise | unequal noise | slowing 30 | 610 | 1,220 | 1.06 |  |
| risk weak 25/linked | linked | slowing 30 | 600 | 2,400 | 1.49 |  |
| risk weak 50/linked | linked | slowing 30 | 690 | 1,380 | 1.15 |  |
| risk weak 25/noise 197 | noise 197 | slowing 30 | 1,550 | 6,200 | 1.19 |  |
| risk weak 50/noise 197 | noise 197 | slowing 30 | 1,930 | 3,860 | 1.00 |  |
| risk weak 25/persistent | persistent | slowing 30 | 550 | 2,200 | 1.29 |  |
| risk weak 25/slowing 20 | literature | slowing 20 | 1,170 | 4,680 | 1.31 |  |
| risk weak 25/slowing 50 | literature | slowing 50 | 170 | 680 | 1.24 |  |
| risk weak 25/constant | literature | constant | 1,180 | 4,720 | 2.75 |  |
| risk weak 25/responders | literature | responders | 570 | 2,280 | 1.31 |  |
| risk weak 25/responders slow | literature | responders slow | 3,050 | 12,200 | 2.27 |  |
| risk weak 25/delayed 6 | literature | delayed 6 | 790 | 3,160 | 1.32 |  |
| risk strong 25/slowing 20 | literature | slowing 20 | 550 | 2,200 | 0.62 |  |
| risk strong 25/slowing 50 | literature | slowing 50 | 90 | 360 | 0.65 |  |
| risk strong 25/constant | literature | constant | 1,220 | 4,880 | 2.84 |  |
| risk strong 25/responders | literature | responders | 300 | 1,200 | 0.69 |  |
| risk strong 25/responders slow | literature | responders slow | 3,080 | 12,320 | 2.29 |  |
| risk strong 25/delayed 6 | literature | delayed 6 | 370 | 1,480 | 0.62 |  |
| risk oracle 25/slowing 20 | literature | slowing 20 | 310 | 1,240 | 0.35 |  |
| risk oracle 25/slowing 50 | literature | slowing 50 | 50 | 200 | 0.36 |  |
| risk oracle 25/constant | literature | constant | 1,050 | 4,200 | 2.44 |  |
| risk oracle 25/responders | literature | responders | 180 | 720 | 0.41 |  |
| risk oracle 25/responders slow | literature | responders slow | 3,320 | 13,280 | 2.47 |  |
| risk oracle 25/delayed 6 | literature | delayed 6 | 200 | 800 | 0.33 |  |

</div>

</div>

<div id="tbl-dropout-all">

Table 6: Phase 7: false-positive rate (inactive drug), and bias and coverage for a true 30% slowing, by dropout pattern and method. If a first check of 10,000 trials fell outside 4.5% to 5.5%, the value is from 40,000 new trials.

<div class="cell-output-display">

| Pattern | Method | False positives | Bias | Coverage |
|:---|:---|---:|---:|---:|
| No dropout | Two-stage | 5.0% | 0% | 95% |
| No dropout | Mixed model | 5.0% | 0% | 95% |
| No dropout | Adjusted for leaving time | 4.9% | 0% | 95% |
| No dropout | Inverse-probability weights | 5.0% | 0% | 95% |
| 20% at random | Two-stage | 5.2% | 0% | 95% |
| 20% at random | Mixed model | 4.9% | 0% | 95% |
| 20% at random | Adjusted for leaving time | 5.3% | −1% | 95% |
| 20% at random | Inverse-probability weights | 5.1% | −1% | 95% |
| At random, 10% against 30% | Two-stage | 4.8% | 0% | 95% |
| At random, 10% against 30% | Mixed model | 4.6% | 0% | 95% |
| At random, 10% against 30% | Adjusted for leaving time | 5.3% | 0% | 95% |
| At random, 10% against 30% | Inverse-probability weights | 4.8% | 1% | 95% |
| 20% after an observed loss | Two-stage | 5.3% | 4% | 95% |
| 20% after an observed loss | Mixed model | 5.0% | −3% | 95% |
| 20% after an observed loss | Adjusted for leaving time | 5.1% | 6% | 95% |
| 20% after an observed loss | Inverse-probability weights | 5.1% | −2% | 95% |
| After an observed loss, 10% against 30% | Two-stage | 18.4% | −57% | 84% |
| After an observed loss, 10% against 30% | Mixed model | 5.2% | −2% | 95% |
| After an observed loss, 10% against 30% | Adjusted for leaving time | 24.0% | −81% | 79% |
| After an observed loss, 10% against 30% | Inverse-probability weights | 5.0% | 1% | 95% |
| 20% by true rate | Two-stage | 4.8% | −9% | 95% |
| 20% by true rate | Mixed model | 5.0% | −29% | 87% |
| 20% by true rate | Adjusted for leaving time | 5.1% | 7% | 95% |
| 20% by true rate | Inverse-probability weights | 4.9% | −38% | 91% |
| By true rate, 10% against 30% | Two-stage | 5.4% | −2% | 95% |
| By true rate, 10% against 30% | Mixed model | 10.8% | −4% | 95% |
| By true rate, 10% against 30% | Adjusted for leaving time | 5.4% | 1% | 95% |
| By true rate, 10% against 30% | Inverse-probability weights | 8.5% | −3% | 95% |
| By true rate, opposite in the arms | Two-stage | 7.1% | 15% | 94% |
| By true rate, opposite in the arms | Mixed model | 44.8% | 48% | 77% |
| By true rate, opposite in the arms | Adjusted for leaving time | 5.8% | −12% | 94% |
| By true rate, opposite in the arms | Inverse-probability weights | 30.1% | 66% | 83% |
| By true rate, stronger link, unequal | Two-stage | 5.3% | −3% | 95% |
| By true rate, stronger link, unequal | Mixed model | 16.8% | −6% | 95% |
| By true rate, stronger link, unequal | Adjusted for leaving time | 5.4% | 1% | 94% |
| By true rate, stronger link, unequal | Inverse-probability weights | 12.0% | −4% | 95% |

</div>

</div>

No method is acceptable in every row. Settings were chosen by assumption, and real data cannot show which pattern applies.

## 10. Joint model scenarios

<div id="fig-s3">

![](../results/final/figures/s3_joint_model.png)

Figure 3: **Joint model of fields and scans.** *Evidence type:* entirely synthetic. *Units:* dB of mean absolute error. *Limitation:* gains hold for the links and noise that were assumed. They say nothing about OCT in patients.

</div>

<div id="tbl-controls">

Table 7: Zero-link controls without shared information. The gain is that of the joint model over pooled fields, in dB, except for the false-link rows, which are shares of cohorts.

<div class="cell-output-display">

| Scenario | Check | Value | Limit | Result |
|:---|:---|---:|---:|:---|
| none | gain of C over B, absolute, 1.5 years ahead | −0.0029 | 0 | met |
| none | gain of C over B, absolute, last visit | −0.0052 | 0 | met |
| none | gain of C over B, crps, 1.5 years ahead | −0.0020 | 0 | met |
| none | gain of C over B, crps, last visit | −0.0036 | 0 | met |
| none | false alarms for a rate link, model C | 0.0560 | 0.08 | met |
| none | false alarms for a rate link, model C, noise link ignored | 0.0540 | 0.08 | met |
| none other days | gain of C over B, absolute, 1.5 years ahead | −0.0025 | 0 | met |
| none other days | gain of C over B, absolute, last visit | −0.0046 | 0 | met |
| none other days | gain of C over B, crps, 1.5 years ahead | −0.0017 | 0 | met |
| none other days | gain of C over B, crps, last visit | −0.0033 | 0 | met |
| none other days | false alarms for a rate link, model C | 0.0540 | 0.08 | met |
| none other days | false alarms for a rate link, model C, noise link ignored | 0.0540 | 0.08 | met |
| none skewed | gain of C over B, absolute, 1.5 years ahead | −0.0025 | 0 | met |
| none skewed | gain of C over B, absolute, last visit | −0.0048 | 0 | met |
| none skewed | gain of C over B, crps, 1.5 years ahead | −0.0018 | 0 | met |
| none skewed | gain of C over B, crps, last visit | −0.0032 | 0 | met |
| none skewed | false alarms for a rate link, model C | 0.0480 | 0.08 | met |
| none skewed | false alarms for a rate link, model C, noise link ignored | 0.0500 | 0.08 | met |
| none many | gain of C over B, absolute, 1.5 years ahead | −0.0006 | 0 | met |
| none many | gain of C over B, absolute, last visit | −0.0012 | 0 | met |
| none many | gain of C over B, crps, 1.5 years ahead | −0.0004 | 0 | met |
| none many | gain of C over B, crps, last visit | −0.0008 | 0 | met |
| none many | false alarms for a rate link, model C | 0.0590 | 0.08 | met |
| none many | false alarms for a rate link, model C, noise link ignored | 0.0610 | 0.08 | met |

</div>

</div>

**Fewer fields.** With four fields and not seven, forecasts from pooled fields were worse by 0.057 dB. Seven scans gave back 0.008 dB of this at a link of 0.4. Scans did not replace fields.

## 11. Assumptions

| Analysis | Main assumptions | What is known about them |
|:---|:---|:---|
| M3, M4 | Straight courses; constant, independent noise; normal effects (M4: skewed patient slopes); missing at random; visits unrelated to unrecorded change | Noise depends on level and has heavy tails; visits follow severity |
| H1 to H3 | Gains of patients are independent; the t-test is accurate enough for skewed gains | Checked by simulation; fails modestly if the skew is reversed |
| RNFL | Linear association; one scan represents baseline structure; no unmeasured confounding is *claimed* to be absent | Treatment is not recorded; scan error is unknown |
| Risk model | Additive linear effects; the later slope stands for progression | The later slope is mostly noise in short series |
| Joint model | As M3 for both measures; errors of different visits independent | Broken on purpose in some scenarios, with false links as a result |
| Trials | Published rate and noise; effect chosen by us; no intercurrent events except where stated; everyone eligible takes part | Effects are unknown. Real screening would be harder |

## 12. Reproduction and supporting documents

``` bash
git clone https://github.com/srthota11-byte/ophthastat.git && cd ophthastat
uv sync --locked                      # Python packages
Rscript -e 'install.packages("renv", repos = "https://cloud.r-project.org"); renv::restore(prompt = FALSE)'
uv run ophthastat all                 # download, verify, split and build the cohorts
uv run ophthastat phase2              # then phase3, phase4a, phase4b, phase5, phase6a, phase6b, phase7
uv run ophthastat final               # numbers and figures of the final documents
uv run ophthastat final --check       # compare the finished documents with the result files
uv run pytest -m "not needs_r and not real_data"
```

A shortened run (`--scale` below 1) writes to `scratch/` and never replaces production results. It checks that the program works and does **not** reproduce the production study. The protected evaluation is finished and is **not** part of reproduction: its gate refuses, and `ophthastat confirm rehearse` runs the same program on made-up data.

| Phase | Specification | Report |
|:---|:---|:---|
| Plan | [Analysis plan](STATISTICAL_ANALYSIS_PLAN.md) | [Dataset audit](DATASET_AUDIT.md) |
| 1 Data | [Leakage prevention](LEAKAGE_PREVENTION.md) | [Phase 1](PHASE_1_REPORT.md) |
| 2 Mixed models | [Specification](PHASE_2_SPECIFICATION.md) | [Phase 2](PHASE_2_REPORT.md) |
| 3 Bayesian models | [Specification](PHASE_3_SPECIFICATION.md) | [Phase 3](PHASE_3_REPORT.md) |
| 4A RNFL | [Specification](PHASE_4A_SPECIFICATION.md) | [Phase 4A](PHASE_4A_REPORT.md) |
| 4B Joint model | [Specification](PHASE_4B_SPECIFICATION.md) | [Phase 4B](PHASE_4B_REPORT.md) |
| 5 Risk | [Specification](PHASE_5_SPECIFICATION.md) | [Phase 5](PHASE_5_REPORT.md) |
| 6A Trials | [Specification](PHASE_6A_SPECIFICATION.md) | [Phase 6A](PHASE_6A_REPORT.md) |
| 6B Enrichment | [Specification](PHASE_6B_SPECIFICATION.md) | [Phase 6B](PHASE_6B_REPORT.md) |
| 7 Robustness | [Specification](PHASE_7_SPECIFICATION.md) | [Phase 7](PHASE_7_REPORT.md) |
| Confirmatory | [Specification](PROTECTED_EVALUATION_SPECIFICATION.md), [frozen hypotheses](FROZEN_HYPOTHESES.md) | [Result](../results/confirmatory/REPORT.md), [closure](PHASE_C1_CLOSURE.md) |

## References

<div id="refs" class="references csl-bib-body hanging-indent">

<div id="ref-lewandowski2009" class="csl-entry">

Lewandowski, Daniel, Dorota Kurowicka, and Harry Joe. 2009. “<span class="nocase">Generating random correlation matrices based on vines and extended onion method</span>.” *Journal of Multivariate Analysis* 100 (9): 1989–2001. <https://doi.org/10.1016/j.jmva.2009.04.008>.

</div>

</div>
