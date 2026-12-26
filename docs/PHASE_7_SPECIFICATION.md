# Phase 7 specification: how far do the conclusions depend on their assumptions?

**Version 1.2, 26 December 2026.** Version 1.0 was committed (`6c0f3bc`) before any new sensitivity analysis was run on real data; the change log lists what was added later. Settings are in [`config/sensitivity_scenarios.yaml`](../config/sensitivity_scenarios.yaml). The [statistical analysis plan](STATISTICAL_ANALYSIS_PLAN.md) (SAP 1.0, sections 12 and 14, with amendment 1) takes precedence over everything here. The study is prespecified inside the project. It is not externally preregistered, and most earlier results were known when this was written.

## 1. Rules

- **The confirmatory results stand.** H1 was supported; H2 and H3 were not shown ([record](PHASE_C1_CLOSURE.md)). Nothing here is a new confirmatory test, whatever it shows, and no hypothesis is redefined.
- **No protected patient is used.** Section 9 lists what is deferred because of this.
- Accepted result files do not change. A test compares 264 checksums.
- A scenario is reported even if it weakens or reverses a conclusion. Scenarios were not chosen by their effect; the disclosures in section 11 say what had been seen.
- Every method that is new here is tried on invented outcomes with a known answer first. If it does not recover the answer, its results are shown but do not count (section 7).

### Five kinds of evidence, always labelled

| Kind | In this phase |
|---|---|
| 1. Prespecified sensitivity analysis | R1 to R6 as SAP section 14 words them. Status `sap` |
| 2. Exploratory extension motivated by earlier results | Status `extension` |
| 3. Post-confirmatory analysis | Everything here was run after the protected evaluation; none of it uses protected patients |
| 4. Synthetic methodological study | Known truth, invented outcomes |
| 5. Hypothetical trial simulation | Invented patients and treatment effects |

## 2. Data

| Source | Patients / eyes / exams | Used for |
|---|---|---|
| UWHVF development, rate cohort | 1,423 / 2,486 / 12,992 | Mean slope, visit timing, noise |
| UWHVF development, forecast cohort | 752 / 1,301 | H1 and H2 measures by internal cross-validation |
| UWHVF development, risk cohort | 456 / 769 | H3 measure by internal cross-validation |
| GRAPE | 128 / 237 / 1,021 | RNFL association |
| Released aggregates of Phases 2 to 6B and C1 | | Inputs of the simulations, comparison |

The global patient partition is unchanged. Record numbers are not verified people. No diagnoses or treatments are recorded in UWHVF, and none is imputed.

## 3. Measures

| Measure | How it is computed for each variant |
|---|---|
| Mean slope | Model M3 (patient and eye intercepts and slopes, REML), refitted. An own Python engine; it must first repeat the accepted `lme4` result |
| H1 gains | MAE of M0 minus M3 and of M1 minus M3; M3 refitted in each of the ten stored folds, repeat 1; patient bootstrap, 4,000 |
| H2 gain | CRPS of M3 minus M4 from the forecasts stored in Phase 3. M4 is **not** refitted (11 hours a run), so only variants that leave landmark and target alone can be judged |
| H3 | R² against a constant, model refitted in the same folds, patient bootstrap |
| RNFL | The three Phase 4A estimands, always together: equal true baseline (beta-star), equal age and pressure (b3), later exams at equal observed baseline |

Practical thresholds stay 0.10 dB, 0.05 dB, R² 0.05 and 0.10 dB/year per 10 µm. None is clinically validated. Intervals from UWHVF and GRAPE resample or cluster patients, never eyes. Counts of patients, eyes and exams stand beside every variant.

## 4. Assumption matrix

Each row is a conclusion fixed before the phase, with its kind (section 8). `config/sensitivity_scenarios.yaml` holds the same list for the code.

| ID | Conclusion | Rests on | Checked by |
|---|---|---|---|
| P2-slope | Mean MTD falls in the cohort (M3: −0.14 dB/year) | Missing at random given recorded exams; visit times unrelated to unrecorded worsening; straight course; normal effects; constant noise; cohort rules | R1 to R6 |
| P2-timing | Exams come sooner after a fall in MTD | Last waits left out (no calendar dates); log-linear link | R3 |
| P2-gain-m0 | M3 beats the mean of earlier exams (development 0.096 dB, protected 0.161 dB) | Eyes with a target resemble those without; noise; cohort rules | R1 to R6 |
| P2-gain-m1 | M3 beats a line per eye | Same | R1 to R6 |
| P2-reliability | Slopes over two to three years are mostly noise | Noise SD and spread of true slopes from M3 | R2, R4 |
| P3-skew | Eye slopes are skewed by more than the noise models studied can produce | Constant normal noise in M4; Phase 3 left the cause unresolved | R4 |
| P3-size | Size of the mean slope does not depend on the model (within 20% of M3) | Shape of slopes, noise | R4 |
| P3-h2 | M4 not shown better than M3 | As P2-gain-m0 | R1 to R6 |
| P4-beta-star | Thicker RNFL goes with slower loss at equal true baseline (0.178) | Weakly estimated link of level and change; no RNFL error; missing at random; constant noise | R1, R4, R6, RNFL |
| P4-b3 | Association at equal age and pressure alone inconclusive (0.067) | Same | R1, R4, R6, RNFL |
| P4-later | Association on later exams positive (0.140) | Same, and noise in the observed baseline | R1, R4, R6, RNFL |
| P5-h3 | Useful prediction of later slopes not shown (development R² 0.038, protected 0.045) | Eyes with later slopes resemble those without; equal weights for noisy slopes; cohort rules | R1, R5, R6, risk |
| P5-damaged | Prediction almost vanishes at −4 dB or worse (R² 0.009) | Same | R5, risk |
| P5-intervals | H3's model-based intervals too narrow if noise grows with damage | Size of that growth | Risk |
| P6A-size | About 450 per arm for 80% power (within 25% of 455) | Noise, dropout, slope spread, effect | Phase 6B inputs |
| P6A-clustered | Clustered exams need no more patients | Independent noise, straight course | Phase 6B schedules |
| P6B-fewer | Selecting on the weak score lowers the number randomised (by over 5%) | Correction for noisy slopes; proportional benefit | Enrichment |
| P6B-exams | It does not lower total exams | Same; two screening fields per eye | Enrichment |
| P6B-constant | No fewer patients if benefit is the same for all | Constant benefit | Enrichment |
| P6B-mixed-error | Mixed model can declare an inactive drug effective if more treated fast progressors leave | Dropout depends on the true rate | Trials |
| P6B-two-stage | Two-stage slopes keep their false positive rate | Dropout patterns studied | Trials |
| P6B-bias | Dropout by true rate makes the mixed model understate an effect | Arms leave alike | Trials |
| P6B-endpoint | Multiplicity correction cannot repair a biased endpoint test | Dropout depends on the true rate | Trials |
| P6B-gap | A baseline soon after screening does not remove regression to the mean if noise persists | Strength and duration of persistent noise | Gap |

## 5. R1 to R6

### R1. Values that were never recorded

Missing at random (MAR) means that, given an eye's recorded exams, unrecorded values follow the same model. Missing not at random (MNAR) means that they do not. **The data can't tell these apart.** Each MNAR scenario is a stated assumption with a number that we choose.

- **Slope.** Every eye is completed to 5 and to 8 years with one exam a year, drawn from M3 with its parameter uncertainty (20 imputations, Rubin's rules). Unrecorded values then get a shift of 0, −0.25, −0.5, −0.75, −1.0 dB (`sap`). Extensions: +2 to −4 dB, and a drift that grows by 0.10, 0.25 or 0.50 dB per year since the last exam. The tipping point is where the slope, or the end of its interval, reaches zero.
- **Forecasts.** Some eyes have enough history for a forecast but no exam one to three years later. Their errors are computed from the noise model for a target 1.36 years on, centred on M3's forecast or on M0's, with the same shifts. The two centres show how much rests on that choice.
- **H2.** Unrecorded targets need forecasts of M4 that do not exist. Only arithmetic: which gain would these eyes need for an average of 0.05 dB?
- **H3.** Eyes without a later slope get prediction strength 0 to 2 times the fit and a shift of their mean slope. No interval.
- **RNFL.** GRAPE eyes are completed to 5 years, with the plan's shifts and with a shift that is larger in thinner eyes.

This is the delta-adjusted multiple imputation of [Ratitch, O'Kelly and Tosiello 2013](https://doi.org/10.1002/pst.1549), applied to eyes instead of trial arms.

### R2. Early and late

Slopes of eyes followed under 3 years and longer; slope by follow-up third; the first 3 years of everyone; first 3 years of eyes that stayed longer. Within the **same eyes**, first and second half of follow-up are compared (at least three exams each, over 5 years in total). H1 and H2 gains and slope reliability by total follow-up. Curvature from Phase 2's M7 stays as published. A difference between short and long followers compares different people. It is never described as acceleration within a patient.

### R3. Visit timing and return

- **Visit model.** Cox model for the wait to the next exam, given the last MTD and its last change (`sap`); extension adds the previous wait, exam number and age. Predictors are known before the exam they predict. UWHVF has no calendar dates, so the wait after an eye's last exam has no known end. Only completed waits enter, and this limits every result of the model.
- **Weights.** Stabilised inverse intensity, following the design reviewed by [Pullenayegum and Lim 2016](https://doi.org/10.1177/0962280214536537); the principle is from [Lin, Scharfstein and Rosenheck 2004](https://ideas.repec.org/a/bla/jorssb/v66y2004i3p791-813.html). Cut at the 1st and 99th percentile, fixed here. Reported again at 5/95 and uncut.
- **Two weighted estimates:** a population line, and a line within each eye. Unweighted versions of the same estimator stand beside them, so that weights and estimator are not confused.
- **Return.** Logistic weights for having a forecast target, and for enough follow-up to enter the rate cohort. They are fitted again in each of 1,000 patient resamples.
- **Reported:** weight distribution, largest weight, effective sample size, share near the limits (positivity).

Weights correct only for causes that were recorded. They do not remove bias from pain, treatment or anything else that is unrecorded. M3 without weights is itself valid if visits depend only on recorded values and the model is right. A joint model of visits and outcome is not fitted (section 10).

### R4. Measurement noise

| Noise | Status | Model |
|---|---|---|
| Constant normal | sap | M3 |
| Depends on level | sap | Log SD linear between knots at 0, −6, −18 and −30 dB of the eye's mean exam |
| Heavy tails | sap | Student t with 5 degrees of freedom, by EM |
| Shared by two eyes on one day | extension | Extra day effect |
| Persistent within an eye | extension | Exponential decay over 0.5, 1, 2 or 5 years |
| Level and same day together | extension, not counted | Combination |

**Purpose of the new model:** to ask if M3's slope and forecasts change when the noise assumption does. It is not a replacement for M4, M5 or M6. Phase 3's failures stand: M5 is not validated, M6 was not feasible, the Student-t extension failed. A model that converges here is not thereby validated.

**Could noise alone make slopes look skewed?** True slopes are drawn from a normal distribution; noise follows each model above, or M3's own residuals resampled by level. Least-squares slopes of these invented eyes are compared with the observed ones (400 data sets). If the observed skewness lies inside what one noise model produces, noise of that kind could explain it. If it lies outside all of them, other noise could still do so. Neither result shows biology. Learning is covered by R5 (first exams dropped).

### R5. Cohort rules

One rule changes at a time. Planned: baseline −4 dB or worse; exams above +5 dB kept; 4 and 5 history exams; first exam dropped; all suspected repeated people removed. Extensions: −6 and −1 dB; two exams dropped; three-exam baseline; five exams; three years; exams below −30 dB removed; follow-up cut at five years. The primary cohort is not redefined, and no further attempt is made to link records to people.

### R6. One eye per patient

The eye is drawn from the seed and the patient's number, 20 times. No outcome enters the rule, and the SAP gives no other. Means over draws, their spread, and one draw's uncertainty are reported. Two eyes are never counted as two independent patients.

### If a check can't be done

| Check | Reason | Result |
|---|---|---|
| R1 and R4 for H2 | M4 would have to be refitted for each assumption, and no noise extension of it passed validation | Unresolved; arithmetic only |
| Level noise with true level instead of mean exam | Needs the nonlinear model that failed in Phase 3 (M5) | Approximation, stated |
| Visit model with unfinished waits | No calendar dates | Completed waits only |
| R4 to R6 on protected patients | Section 9 | Deferred |

## 6. Extensions

**RNFL association.** Truth-known data built on GRAPE's real visit pattern: 14 scenarios of 800 data sets with no association, positive link of level and change, heavy tails, growing and persistent noise, RNFL error, half and double follow-up, informative leaving and a floor. Coverage of the patient bootstrap is measured at several nominal levels; the reported interval is then shown again at the level that reaches 95%. Baseline RNFL error is assumed, never estimated, because GRAPE has one OCT per eye:

| SD | Where it comes from |
|---|---|
| 1.7 µm | Inter-visit tolerance 3.89 µm for average thickness with Cirrus in 55 glaucomatous eyes, according to PubMed ([Mwanza 2010](https://doi.org/10.1167/iovs.10-5222)); SD is tolerance / (1.645 × √2) |
| 2.5 µm | Our assumption. Close to a tolerance of 4.89 µm in normal eyes ([Tan 2012](https://doi.org/10.1097/IJG.0b013e3182071cdd)) with some more error |
| 5.0 µm | Our assumption, a poor case |

Correction by SIMEX ([Cook and Stefanski 1994](https://portal.mardi4nfdi.de/wiki/Publication:144129)). A table over the assumed link of true level and true change shows what beta-star rests on. The Bayesian estimate of Phase 3 is a sensitivity analysis on the same eyes, not a replication. No result here is causal.

**Risk prediction (H3).** Three intervals (model, patient sandwich, patient bootstrap) in six synthetic scenarios, then for the real development coefficients. Share of squared error from the patients with the largest errors, R² without them (descriptive only, since the outcome picks them), winsorised slopes, R² by later follow-up and baseline level, and the R² that a perfect score could reach given noisy targets. The model is not improved and no new predictor is tried.

**Dropout in trials.** 400 per arm, nine leaving patterns, 10,000 data sets for false positives and as many for a 30% slowing. Same estimand throughout: difference in mean MD slope over 24 months in everyone randomised. Methods: mixed model; two-stage slopes; adjusted for leaving time (a pattern mixture); inverse probability weights from recorded values; mixed model with an assumed extra decline after leaving. The extra decline is an assumption for the reader. A trial can't show the right value. A false positive rate outside 4.5% to 5.5% is run again with 40,000 new data sets. Reference-based imputation is left out: with linear courses it only rescales the mixed-model estimate. No method is recommended because it wins in one pattern.

**Two endpoints.** For the setting in which Phase 6B's error control failed, each endpoint's own test is examined with the same methods. No new multiplicity procedure is tried. A correction shares out error between valid tests. It can't make a biased test valid.

**Enrichment.** Phase 6B turned an observed R² of 0.038 into a true R² of 0.084 with a slope reliability of 0.454. Here: six observed values (none, damaged eyes, lower limit, main, protected published, upper limit) × six reliabilities × best 25% and 50% × three slope distributions, by the design equations, with four cells checked by full simulation. The published AUROC is matched separately. **Observed accuracy does not identify true accuracy.** Benefit equal for everyone is shown beside proportional benefit.

**Screening to baseline.** 1, 3, 6 and 12 months; 25%, 50%, 75% of noise variance persistent over 0.5, 2 or 5 years; selection on worse MD or on a run-in slope; independent noise as reference. Bias of the controls' rate, bias of the effect, false positives, exams, added months. No interval is recommended. A new exam is a new observation, but it is not an independent error if noise persists.

## 7. Validation before interpretation

Invented outcomes on the visit times of 400 real development patients, 200 data sets per check.

| Method | Known truth | Expected |
|---|---|---|
| M3 with the right noise, and with constant noise when that is wrong | Mean slope −0.14 dB/year | Recovers |
| Imputation at MAR and with the true −0.5 dB shift | Slope to 5 years | Recovers |
| Imputation at MAR when the truth is shifted | Same | **Fails** |
| Weighted and unweighted slopes, moderate link of visits with recorded values (about 3 times Phase 2's) and strong (17 times) | Mean slope | Judged by result |
| The same when visits follow the unseen true slope | Mean slope | **All fail** |
| Weights for having a target | Known gain | Recovers |
| SIMEX, 200 data sets at 2.5 and 5 µm | Known association | Judged by result |

**Recovered** means: bias at most 10% of the truth or three Monte Carlo errors, whichever is larger, and coverage of the 95% interval between 90% and 98%. SIMEX: bias at most 20% of the truth or three Monte Carlo errors. Each table gives truth, mean, bias with its Monte Carlo error, coverage and fits that did not converge. Failures stay in the tables.

## 8. How a conclusion is classified

The owner's definitions: **robust**, same reading across the prespecified plausible scenarios; **sensitive**, direction or practical reading depends on assumptions; **reversed**, changes direction in a relevant scenario; **unresolved**, information, identifiability, feasibility or validation is missing. The SAP adds that a robust conclusion keeps its direction in every row and its size above the threshold. The code applies these rules without judgement calls:

| Kind | Robust | Sensitive | Reversed | Unresolved |
|---|---|---|---|---|
| Statement | Holds in every scenario | Holds in some | Holds in none | No usable check |
| Gain or decline | Same sign, size at or above the threshold, interval excludes zero, everywhere | Below threshold or interval includes zero somewhere; or sign changes only in an extension | Sign changes in a planned scenario | Same sign, but a needed check can't be done |
| Useful gain not shown | Upper limit below the threshold everywhere, so a useful gain is excluded | Estimate reaches the threshold somewhere | Lower limit above the threshold somewhere | Upper limit reaches the threshold: a useful gain is neither shown nor excluded |

- A wide interval never earns "robust". Many tests that fail to find a difference are not evidence that there is none.
- Rows are shown but do not count if their method failed validation, if they lie beyond the plan's range and only look for a tipping point, or if patients were picked by their outcome.
- "Robust" covers only the scenarios listed. It is not proof, and it says nothing on other clinics.
- A single extreme row can make a conclusion "sensitive". The reason is printed beside every label.

## 9. Protected data

The one approved run is used up. SAP section 14 also foresees R4 to R6 on protected patients with frozen models, descriptively. **The existing authorisation does not cover that, and it is deferred.** It would need: patient-level protected visual fields and stored protected forecasts; frozen M0, M1, M3, M4 and H3 without refitting; output of MAE, CRPS and R² gains for the forecast and risk cohorts by noise level (R4), under the planned cohort rules (R5) and for one random eye (R6); no p-values. R1 to R3 are not foreseen there. The owner may authorise this separately. No conclusion of this phase waits for it.

## 10. Priorities, cost and what is left out

Order: R1 to R6; dropout; RNFL; enrichment; noise and screening gap. All on 4 CPU cores, no paid service or GPU. Expected: about 2 to 3 hours, most of it GRAPE refits.

| Not done | Why |
|---|---|
| Refits of M4 under other cohorts or noise; rescue of M5, M6, Student-t | 11 hours a run; earlier failures; the owner limits this effort |
| Joint model of visits and MTD | Not identified without assumptions that can't be checked, and no calendar dates |
| Phase 4B, final report, dashboard, public release | Not authorised |
| Windows and macOS runs | Hosted checks do not start (billing) |

## 11. What had been seen before this was committed

- All earlier results, including the protected ones.
- While the code was tested on real data: repeats of accepted numbers, and patient-clustered standard errors of the H3 coefficients (age 0.0216 against 0.0208 from the model; MTD 0.0422 against 0.0335; PSD 0.0364 against 0.0330).
- Enrichment equations with 50,000 to 100,000 invented people: exams at the best 25% change by a factor of 1.28 (main), 1.71 (damaged) and 1.04 (upper); fewer exams would need a true R² near 18% (best 25%) or 11% (best 50%); an AUROC of 0.65 implies a true R² near 18% (normal slopes) or 11% (skewed), above the 8.4% used in Phase 6B.
- Small synthetic trials of the validation (16 data sets). They showed that population-line weighting overcorrects; a moderate visit link was then added beside the strong one.
- Everything else new ran only on invented outcomes.

## 12. Running it

```
uv run ophthastat phase7                     # everything; needs committed code and settings
uv run ophthastat phase7 --scale 0.01        # trial run on invented outcomes, never into results/
uv run ophthastat phase7 --stages r1 r2      # parts
```

Seeds come from one number (20271201) and the name of each job, so the number of workers changes nothing. Tables go to `results/phase7`, eye-level and replicate-level files to `artifacts/phase7`, outside Git.

## Change log

| Version | Date | Change |
|---|---|---|
| 1.0 | 26 December 2026 | First version, before any new analysis of real data |
| 1.1 | 26 December 2026 | After R1 to R6 were seen: a **post hoc** table explains three rows (visit timing after a fall; mean slope and H3 when first exams are dropped). It changes no label. Two table labels said "per dB" where the unit is 5 dB. No scenario, rule or threshold changed |
| 1.2 | 26 December 2026 | After all results: figure 1 also shows the row without a shift, in which the gain over M0 vanishes; layout and wording of a label reason. No number, scenario, rule or threshold changed |
