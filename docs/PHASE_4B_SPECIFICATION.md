# Phase 4B specification: a joint model of fields and RNFL on synthetic data

**Version 1.0, 26 December 2026.** Committed before the production run. Settings are in [`config/joint_models.yaml`](../config/joint_models.yaml). The [statistical analysis plan](STATISTICAL_ANALYSIS_PLAN.md) (SAP 1.0, objective V1) takes precedence. The study is prespecified inside the project; it is not externally preregistered.

> **Everything here is synthetic and not clinical evidence.** This is not an analysis of real repeated OCT, not a validation of combined endpoints, not an external validation of the UWHVF forecasts, and says nothing about treatments.

## 1. Question

When loss of function and loss of structure are related, does adding repeated RNFL measurements improve estimates and forecasts of the field? SAP V1 asks for three models and names the comparison that counts, (c) against (b).

**The dataset may favour the joint model.** LEI-SFD was built from real eyes that have a structure-function relationship, and its field and OCT errors are independent. A gain on it shows only what the method does under those conditions.

## 2. Synthetic data

LEI-SFD, version LEI_SFD1, repository commit `65e41aad77ec352ef93ac317146ae7768889aa47`, BSD-3-Clause ([Turpin et al. 2026](https://doi.org/10.1167/tvst.15.2.28)). The run first checks the recorded SHA-256 of all 14 files ([`datasets.yaml`](../config/datasets.yaml)) and compares the interim tables with a fresh read. The files are never changed.

| Item | Value |
|---|---|
| Synthetic people / eyes | 114 / 162; 48 people have two eyes. The datasheet says 118 people |
| Visits | 10 per eye, 0.5 years apart, 0 to 4.5 years. No missing visits |
| Field | 52 locations (24-2), total deviation in dB. Used here: their plain mean, **MTD** |
| Structure | RNFL thickness in 6 sectors, µm. Used here: the plain mean, because the files do not give sector widths |
| Noise files | Few or more field errors, each with and without one visit shifted by ±2 dB; four "stable" files in which nobody changes |
| Known answer | `true.csv`: straight lines per location and sector |
| Location coordinates | `xys.csv` is missing from the source repository. No spatial model is used |
| Age | One value per eye with no stated visit. Not used |

**What the generator does** (`generate.r`). Final values and rates come from real eyes, so the link between structure and function is whatever those eyes had; no parameter sets it. Field rates were corrected for ageing by 1 dB per decade, RNFL rates were not. Fields are simulated 4-2 staircases, so their error depends on the level; true sensitivities under 0 dB are recorded as 0. RNFL error is independent normal noise. The code applies the baseline error SD at every visit, although the datasheet describes a smaller one for follow-up. A 40 µm floor is only mentioned in a comment.

**Known truth, computed for this specification.** Correlation of the two rates 0.42 (rank correlation 0.18), of the two levels 0.59. Field rate −0.26 dB/year, SD 0.33, strongly skewed (−3.5). RNFL rate −0.63 µm/year, SD 0.85. Measured MTD is on average 0.9 dB below the truth in the files with few errors and 0.2 dB below in the others: a constant offset that every model learns. MTD errors vary by about 0.35 dB within an eye, which is quieter than real fields.

Synthetic records are never pooled with UWHVF or GRAPE; a test checks that no module of this phase names them.

## 3. Models

Eye *j* of person *i*, time *t* in years, field *F* (dB), scan *S* (µm):

`F_ijt = (β₁ + u₁ᵢ + v₁ᵢⱼ) + (β₂ + u₂ᵢ + v₂ᵢⱼ)·t + e_ijt`

`S_ijt = (β₃ + u₃ᵢ + v₃ᵢⱼ) + (β₄ + u₄ᵢ + v₄ᵢⱼ)·t + d_ijt`

`u ~ N(0, P)`, `v ~ N(0, E)`, `(e, d) ~ N(0, R)` with SDs σ_F, σ_S and correlation ρ for a field and a scan of the same visit.

| Model | Uses | Borrows from other people |
|---|---|---|
| **A** | Fields of the eye: a least-squares line | Only the size of the noise, as M1 in Phase 2 |
| **B** | Fields. The first equation alone: 2 fixed effects, 7 variance parameters | Everything. Same structure as M3 |
| **C** | Fields and scans. 4 fixed effects, 23 variance parameters | Everything |
| C without ρ | As C, ρ fixed at 0 | Shows what happens if shared noise is ignored. Secondary |

- **C against B is the main comparison.** Both pool people and eyes in the same way and see the same fields, so a difference comes from the scans. C against A mixes this with pooling and is shown only for completeness.
- **The link** is the correlation of the two rates across eyes: element (2, 4) of P + E over the product of the two SDs. The split between people and eyes is estimated but weakly known, since only 48 people have two eyes.
- **Shared and own variation.** Off-diagonal blocks of P and E carry what the modalities share as biology; ρ carries what they share as measurement error. What is left is specific to one modality.
- **Estimation.** Latent values are integrated out exactly. Restricted maximum likelihood with an exact gradient, quasi-Newton steps, three possible starts. No priors, no sampling, no deep learning, no spatial model. P and E are kept positive semi-definite through triangular factors; they may become singular, which is reported.
- **Intervals.** Observed information and the delta method; Fisher's transformation for correlations, logarithms for SDs.
- **Forecasts** condition on the history of both eyes of a person and add the uncertainty of β, not of the variances.
- **Assumptions:** straight lines, normal effects and errors, constant and serially independent noise, visits that do not depend on the disease. Several are broken on purpose in section 5.

## 4. Forecast evaluation

| Item | Rule |
|---|---|
| Landmarks | After visits 3, 5 and 7 (1, 2, 3 years) |
| Main target | The measured MTD 1.5 years after the landmark |
| Second target | The measured MTD at the last visit, 4.5 years |
| History | Only fields and scans up to the landmark. The code refuses later ones |
| Population values | From training people only. LEI-SFD: five folds by person, 20 divisions. Invented cohorts: a separate test cohort |
| Eyes | Every model forecasts every eye at every target; the run stops otherwise |
| Main summary | MAE, person-weighted, averaged over the three landmarks |
| Also | RMSE, CRPS, bias, coverage and width at 50, 80 and 95%, position of outcomes in the forecast, error against the noise-free value, error of the latent rate, its interval coverage, and the share of the 10% fastest eyes that are found |
| Practical size | 0.10 dB in MAE, the pragmatic threshold of H1. Not clinically validated |

The known truth is used for scoring only. It lives in a separate object that no model receives.

Intervals for LEI-SFD resample the 114 synthetic people (4,000 times) after averaging over repeats. Intervals for invented cohorts are Monte Carlo intervals over 1,000 independent cohorts; they do not measure uncertainty about real patients.

## 5. Invented cohorts

Training cohorts have the size of LEI-SFD (66 people with one eye, 48 with two); test cohorts have 200 people. Round values near LEI-SFD's truth are used, except the field noise: 1 dB, because LEI-SFD's fields are unusually quiet. Half of every variance is shared by the two eyes. **None of these numbers is a clinical measurement.** Every scenario uses the same random numbers, so scenarios can be compared but are not independent.

| Group | Scenarios |
|---|---|
| Strength of the link | 0, 0.2, 0.4, 0.7, independent noise |
| **Zero-link controls, no information** | No link at all; scans on other days; skewed rates; 500 people |
| Zero-link controls with something shared | Shared noise (correlation 0.5); shared noise that lasts; levels linked but not rates |
| Measurement error, link 0.4 | Shared; lasting; shared and lasting; field noise that grows with damage; RNFL floor at 65 µm; quiet fields; noisy fields; noisy scans |
| Cohort, link 0.4 | Skewed rates; unequal follow-up; hardly any spread of rates; 500 people; levels linked too |
| Frequency, link 0.4 | Scans once a year; fields once a year |

LEI-SFD adds: its four noise files; its four stable files; **200 broken links**, in which the scans are dealt out again among people with as many eyes; and extra noise of two sizes that is independent, shared by field and scan, or shared and lasting (100 draws each). The extra noise is our assumption.

**Shared progression and shared noise are different things.** If a field and a scan of one visit err together, the scan tells how wrong that field was. A correct joint model then gains a little with no biological link at all. For this reason the controls come in two groups, with different rules.

**What theory allows.** For normal scenarios the best possible gain follows from the known parameters without simulation. It was computed before this commit and is **small**: at 1.5 years, averaged over landmarks, 0.002 dB for a link of 0.2, 0.006 for 0.4 and 0.021 for 0.7, against an MAE of about 1.04 dB that is mostly the noise of the target exam. A gain of 0.10 dB in MAE is therefore out of reach in these settings.

## 6. Rules fixed in advance

| Check | Rule | If missed |
|---|---|---|
| Recovery: bias | At most 0.02 dB/year, 0.05 µm/year, 10% for SDs, 0.05 for correlations, plus 2 Monte Carlo errors | "Flagged" and shown |
| Recovery: coverage of 95% intervals | 92% to 98%, plus 2 Monte Carlo errors | "Flagged" and shown |
| Fits that do not converge | At most 5% | "Flagged"; they stay in every average |
| **Zero link, no information** | The 95% interval of the gain of C over B does not lie above zero, for MAE and CRPS at both targets | Investigate before any positive result is read |
| Zero link, something shared | Gain not above what theory allows | Same |
| False alarms | A 95% interval for the rate link excludes zero in at most 8% of zero-link cohorts | "Flagged" |
| LEI-SFD with broken links | Mean gain over 200 deals not above zero | Investigate |
| Reference | `nlme` in R gives the same estimates on one file | Stop |

A scenario is kept whatever it shows. No hypothesis test is made, and nothing here changes H1, H2 or H3.

## 7. Fewer observations (secondary, exploratory)

With the last landmark (visit 7) and the last visit as target, histories keep 7, 4, 3 or 2 fields and 0, 2, 4 or 7 scans: seven schedules with scans, and fields alone for each number of fields. Fields and scans are counted separately. Population values still come from people with every visit. No cost, sample size or trial is derived.

## 8. Computing limits

Benchmark: 0.05 s for one joint fit to LEI-SFD, 0.2 to 0.5 s for a whole invented cohort, under 500 MB per process. Expected run: under one hour on 4 cores, far below the 12-hour rule. If the model failed, it would be reported and dropped, not replaced by a larger one. No GPU, no paid service.

## 9. What had been seen before this commit

- The full LEI-SFD file with few errors was fitted once with B and C to test the code: estimated rate correlation 0.37.
- The known truth of section 2 and the theoretical gains of section 5.
- Trial runs with 2% of the repeats: all seven figures and the control table, with 20 cohorts per scenario and 2 to 4 repeats on LEI-SFD. They suggested gains near zero for links up to 0.4, and false alarms under shared lasting noise. No scenario, rule or model was changed after this. One coding fault was corrected (targets had been thinned with the histories in the yearly schedules). The seed was changed afterwards.

## 10. Change log

| Version | Change |
|---|---|
| 1.0 | First version |
| 1.0, note after the run | Reporting only: in "scans on other days" no visit has both measurements, so the correlation of their noise is fixed at zero and is left out of the recovery table. No rule, model or result changed |
