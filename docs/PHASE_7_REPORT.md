# Phase 7 report: how far do the conclusions depend on their assumptions?

26 December 2026. Tables and figures: [PHASE_7_RESULTS.md](PHASE_7_RESULTS.md), generated from `results/phase7/`. Rules and scenarios: [specification](PHASE_7_SPECIFICATION.md), committed first. Labels and limits of each conclusion: [register](CONCLUSION_ROBUSTNESS_REGISTER.md). Brackets are 95% intervals within one scenario; they do not cover the choice of scenario.

## 1. Executive summary

Of 24 earlier conclusions, **7 are robust, 10 sensitive to assumptions, 5 reversed and 2 unresolved** under rules fixed before the analyses. "Reversed" means that at least one relevant scenario changes the direction. Two of the five (P4-b3 and P5-h3) are "not shown" results that a single assumption or a single subgroup turns into a finding. The register says which scenario did it.

**The confirmatory results are unchanged:** H1 supported, H2 and H3 not shown. No protected patient was used and no protected test was repeated.

| What held | What did not |
|---|---|
| M3 forecasts better than a line per eye, everywhere | M3's gain over the eye's own past mean disappears if exams that nobody recorded followed that mean |
| Short slopes are mostly noise, more so than reported | The average decline is absent in people followed under three years |
| Equal benefit for everyone removes the advantage of enrichment | The planned visit model does not show a separate link with the last change |
| Clustered exams need no more patients | Two-stage slopes are **not** a safe answer to dropout |

Four findings matter most for the final report:

1. **The average slope depends on who is followed, and on learning.** −0.140 dB/year overall; +0.090 (−0.004 to 0.184) in early leavers; −0.088 averaged over both patterns; −0.212 without each eye's first exam.
2. **No trial analysis is safe under all dropout patterns.** The mixed model fails when leaving depends on the unseen true rate (up to 45% false positives). Two-stage slopes fail when more treated patients leave after an observed loss (18%), a pattern that Phase 6B had not studied.
3. **Noise that depends on damage explains part of the "fast tail".** Normal true slopes with such noise give a skewness of −0.30 (−0.69 to 0.05) against −0.71 observed.
4. **The RNFL association keeps its direction, not its certainty.** 0.105 to 0.371 dB/year per 10 µm across counted scenarios. The interval includes zero with one eye per patient.

## 2. Completion commit and CI status

Private repository [srthota11-byte/ophthastat](https://github.com/srthota11-byte/ophthastat), branch `main`.

| Commit | Content |
|---|---|
| `bf964ed` | Phase 6B closure |
| `6c0f3bc` | Specification 1.0, settings, code and tests, **before any new analysis of real data** |
| `f251ac4` | Post hoc table, two unit labels |
| `fe3e5da` | One row added to figure 1, figure layout, label wording |
| Next commit | Results, register, report (completion) |

**CI: no hosted job has run for any Phase 7 commit.** GitHub does not start jobs for this account because of billing. Nothing was bought or changed. Tests passed on Linux in the working environment. Windows and macOS are not tested for this code.

## 3. Phase 6B closure

Done first ([record](PHASE_6B_CLOSURE.md)). The conditional acceptance is recorded, 264 accepted result files are listed with checksums, and a test fails if one changes.

## 4. Prespecified sensitivity analyses: completion

| ID | Status |
|---|---|
| R1 | Complete for slope, H1, RNFL. H3 as arithmetic under assumptions. **H2 not possible** without refitting M4; tipping point only |
| R2 | Complete |
| R3 | Complete. Weighting for visit timing **failed its synthetic validation**, so it is shown but not counted. Weights for returning passed |
| R4 | Complete for slope, H1, RNFL. **H2 not possible** without a validated M4 with other noise |
| R5 | Complete, all planned rules and eight extensions |
| R6 | Complete, 20 random draws |
| R4 to R6 on protected patients | **Deferred.** Not covered by the authorisation (specification, section 9) |

## 5. R1: missing values

- **Slope.** Completing every eye to five years at random missingness gives −0.141. With unrecorded values 0.25 to 1.0 dB lower it runs from −0.165 to −0.237 (to −0.255 at eight years).
- **Tipping point.** Unrecorded values would have to be 1.4 dB (five years) or 1.2 dB (eight years) **better** than expected for the average slope to be zero.
- **H1.** Including the 1,185 eyes without a target, the gain over M0 is 0.100 dB (0.073 to 0.129) if unseen values are centred on M3's forecast, and −0.001 (−0.030 to 0.028) if centred on M0's. Lower unseen values favour M3 in both cases.
- **H2.** Eyes without a target would need a gain of 0.103 dB to bring the average to 0.05.
- **H3.** 0.057 over all eyes if the score works equally well in eyes without a later slope; near zero if it works half as well there.

Missing at random and not at random can't be told apart with these data. All shifts are assumptions.

## 6. R2: early and late

| Group | Slope, dB/year | Patients |
|---|---|---:|
| Followed under 3 years | +0.090 (−0.004 to 0.184) | 455 |
| Longer | −0.170 (−0.204 to −0.136) | 979 |
| Average over both patterns | −0.088 (−0.125 to −0.050) | 1,423 |
| First 3 years of everyone | −0.020 (−0.098 to 0.058) | 1,011 |

A patient whose eyes differ in follow-up can count in both groups. In the **same** 526 eyes followed for five years or more, slopes are −0.136 in the first half and −0.303 in the second, a difference of −0.168 (−0.272 to −0.063). One straight line is therefore too simple. Learning in the first exams is a likely part of it (section 9). Treatment, selection and true change are others, and the data can't separate them. This is not evidence of acceleration of disease.

M3's gain over M0 is 0.045 to 0.061 dB in shorter follow-up, with intervals that include zero, and 0.150 (0.063 to 0.245) from 5.4 years. Median slope reliability rises from 14% to 85%.

## 7. R3: visit timing and return

- **What drives visits.** Worse eyes return sooner: hazard ratio 0.92 (0.89 to 0.94) per 5 dB better. In the plan's model the last change adds nothing (0.978 per 5 dB fall, 0.925 to 1.035). With previous wait, exam number and age it does (1.081, 1.014 to 1.151).
- **Weights are mild.** Cut at 1% and 99% they lie between 0.73 and 1.11 (0.50 to 1.73 with wider predictors); 12,922 of 12,992 effective exams.
- **Weighted slopes.** Within eyes −0.174 against −0.181 without weights. Population line −0.020 against −0.059. Neither estimator recovered the truth in the check at a moderate visit link, so neither counts. The population line mixes levels of different people and is the worst.
- **M3 without weights** had a bias of −0.007 at three times the observed visit link and −0.033 at 17 times. The observed link is therefore unlikely to matter much, if visits depend on recorded values.
- **If visits follow the unseen true rate, every method fails**, weighted or not.
- **Return.** The chance of a target ranged from 0.21 upwards; the largest weight was 1.41. The H1 gain over M0 moves from 0.096 to 0.090, over M1 from 0.706 to 0.736, and H2's from 0.0027 to 0.0014.

Weights correct only for recorded causes.

## 8. R4: measurement noise

| Noise | Slope | Gain over M0 | Patient slope SD |
|---|---|---|---:|
| Constant | −0.140 (−0.172 to −0.108) | 0.096 (0.047 to 0.144) | 0.43 |
| Depends on level | −0.131 (−0.155 to −0.107) | 0.066 (0.032 to 0.101) | 0.31 |
| Heavy tails | −0.144 (−0.166 to −0.122) | 0.110 (0.064 to 0.158) | 0.30 |
| Shared on one day | −0.158 (−0.188 to −0.129) | 0.085 (0.040 to 0.131) | 0.30 |
| Persistent | −0.141 (−0.173 to −0.109) | 0.097 (0.048 to 0.145) | 0.41 |

- **Noise clearly depends on damage:** SD 0.9 dB near −2, 2.6 at −12, 3.6 at −18, 2.3 at −24, near the floor. The fit improves by over 1,200 log-likelihood units.
- **The average slope barely moves; the spread of slopes shrinks by about 30%.** Part of the earlier spread was noise.
- **Persistent noise** is only weakly visible (25% of variance, longest period on the grid). With about one exam a year it is poorly identified.
- **Skewness** of least-squares slopes: observed −0.71. With normal true slopes, constant, heavy-tailed, same-day and persistent noise give about 0. Level-dependent noise gives −0.30 (−0.69 to 0.05); with same-day noise −0.34 (−0.81 to 0.12). Skewed slopes as in M4 give −0.52 (−0.87 to −0.24). The quantile measure is −0.22 and no noise model reaches it. **Noise misspecification can produce a large part of the skew, but probably not all of it.**

M5, M6 and the Student-t extension of Phase 3 stay failed. The level model here uses the eye's mean exam instead of its true level. It answers one question and is not a new preferred model.

## 9. R5: cohort definitions

- **Slope** from −0.080 (follow-up cut at five years) to −0.253 (first two exams dropped); −0.134 to −0.162 for all other rules, apart from longer-follow-up rules (−0.172 and −0.199). Removing all suspected repeated people gives −0.136.
- **Learning.** Without the first exam the slope is −0.212 (−0.250 to −0.175). Post hoc, in the same eyes: −0.179 with all exams and −0.214 without the first. So about half of the change comes from who still qualifies, and half from the exam itself.
- **Gain over M0** is below 0.10 dB for most rules, with an interval including zero when follow-up is cut at five years (0.039, −0.001 to 0.080).
- **H2:** 0.014 (0.004 to 0.024) with four history exams and −0.012 with five. Both are far under 0.05.
- **H3:** 0.009 at −4 dB or worse, −0.006 at −6 dB or worse, and 0.145 (0.064 to 0.221) when the first two exams are dropped, in 223 patients. See the register for why this is only a lead.

Counts of patients, eyes and exams stand beside every row of the results. The primary cohort is unchanged.

## 10. R6: one eye per patient

Mean of 20 random draws: slope −0.157 (−0.191 to −0.124); gain over M0 0.080 (0.027 to 0.134), from 0.051 to 0.107 between draws; over M1 0.702; H2 0.003; H3 0.035 (−0.008 to 0.079). Same reading as with both eyes, with wider intervals for H3. A single draw could have shown almost any gain between half and the full main value, which is why one draw should never be quoted alone.

**Across datasets.** The plan allows only a comparison of direction. In GRAPE the average change of mean sensitivity is −0.14 dB/year (standard error 0.09, Phase 4A), the same direction as MTD in UWHVF, with an interval that includes zero. The measures differ, so the sizes can't be compared.

## 11. RNFL sensitivity

All three estimands, dB/year of mean sensitivity per 10 µm thicker RNFL, 128 patients and 237 eyes:

| Check | Equal true baseline (primary) | Equal age and pressure | Later exams, equal observed baseline |
|---|---|---|---|
| As reported | 0.178 (0.063 to 0.307) | 0.067 (−0.021 to 0.161) | 0.140 (0.028 to 0.252) |
| Interval widened until it covers 95% in invented data | 0.048 to 0.327 | −0.046 to 0.184 | 0.022 to 0.258 |
| Noise by level | 0.143 (0.045 to 0.231) | 0.067 | 0.184 |
| Heavy tails | 0.113 (0.014 to 0.209) | 0.065 | 0.157 |
| Persistent noise | 0.171 (0.067 to 0.291) | 0.066 | 0.140 |
| Scan error of 2.5 µm assumed | 0.190 (0.075 to 0.291) | 0.073 | 0.147 |
| Scan error of 5 µm assumed | 0.205 (0.048 to 0.334) | 0.070 | 0.157 |
| Unrecorded values 1 dB lower for everyone | 0.166 (0.027 to 0.305) | 0.067 | 0.148 |
| Unrecorded values 0.5 dB lower per 10 µm thinner | 0.269 (0.131 to 0.407) | 0.172 | 0.276 |
| One random eye, 20 draws | 0.136 (**−0.031** to 0.303) | 0.047 | 0.129 (**−0.031** to 0.288) |

- **Scan error is assumed.** GRAPE has one OCT per eye, so no repeat error can be estimated from it. 1.7 µm comes from a published repeatability study of the same kind of device; 2.5 and 5 µm are our wider assumptions. Ordinary scan error weakens the primary estimate slightly and does not create it.
- **Link of level and change.** The primary estimate falls as this link rises: 0.105 at −0.02 per year and zero at +0.035. The estimated link is −0.058 (−0.109 to −0.019), and 0.15% of patient resamples give a primary estimate at or below zero.
- **Known truth, 14 scenarios of 800 data sets.** With no association the primary estimate averages between −0.002 and 0.001, also with a positive link, informative leaving or scan error. Its largest bias with an association is −0.029 (scan error 5 µm). The estimate at equal age and pressure is ±0.11 when the true association at equal baseline is zero, so it answers another question. The later-exam estimate is usually 0.01 to 0.03 too high.
- **Coverage.** The usual 95% bootstrap interval covers 92.5% ± 3.3%. A nominal level of 97.5% was needed for the primary estimate.
- **One-sided extension.** The shift that depends on RNFL was planned in one direction only, thin eyes worse, and that direction strengthens the association. By arithmetic, thin eyes would have to be about 0.8 dB **better** than recorded, per 10 µm, to bring the primary estimate to zero.

Unstable covariance estimates (29% singular refits in Phase 4A) are a property of this small cohort and stay. Phase 3's Bayesian result, 0.165 (0.055 to 0.276), is a sensitivity analysis of the same people, not a second study. The association is not causal and has not been replicated.

## 12. Risk prediction uncertainty

- **Intervals.** With noise that grows with damage, model-based 95% intervals for baseline MTD cover 77% (49% with strong growth). Patient-clustered intervals cover 93% to 96% and the patient bootstrap 93% to 98% in all six scenarios.
- **Real coefficients** with clustered errors: age −0.094 per 10 years (−0.137 to −0.052); MTD −0.018 per 5 dB (−0.100 to 0.065); PSD −0.065 per 3 dB (−0.136 to 0.007). Age remains the only clear one.
- **A few patients carry the error.** 1% of patients (5 people) make up 26% of squared error, and 5% make up 53%. R² without them is 0.045 to 0.048, so they do not hide a strong prediction. They were picked by their outcome, so these rows are descriptive.
- **Winsorised slopes:** 0.047 (0.008 to 0.085). **By later follow-up:** 0.051, 0.014 and 0.079 (two to three, three to five, over five years), all with wide intervals.
- **Noisy targets set a ceiling.** With slope spread as in the cohort, a perfect score would reach an R² of 0.24 to 0.44, not 1.

H3 stays not shown. It was not changed or improved.

## 13. Missing data in trials

False positives of a drug that does nothing, 400 per arm (40,000 trials where the first run left 4.5% to 5.5%):

| Who leaves (control / treated) | Mixed model | Two-stage | Adjusted for leaving time | Inverse probability |
|---|---:|---:|---:|---:|
| Nobody | 5.0% | 5.0% | 4.9% | 5.0% |
| Random, 10% / 30% | 4.6% | 4.8% | 5.3% | 4.8% |
| After observed loss, 20% / 20% | 5.0% | 5.3% | 5.2% | 5.1% |
| After observed loss, 10% / 30% | 5.2% | **18.4%** | **24.0%** | 5.0% |
| True fast progressors, 20% / 20% | 5.0% | 4.8% | 5.1% | 4.9% |
| True fast progressors, 10% / 30% | **10.8%** | 5.4% | 5.4% | **8.5%** |
| The same, stronger link | **16.8%** | 5.3% | 5.4% | **12.0%** |
| Slow ones leave control, fast ones treatment | **44.8%** | **7.1%** | **5.9%** | **30.1%** |

- **Power** for a 30% slowing with 20% leaving at random: mixed 71%, two-stage 49%, adjusted 28%, weighted 29%. Robustness is bought with many more patients.
- **Bias.** With 20% leaving by true rate in both arms, the mixed model finds 29% too little. If fast progressors leave only the treated arm, it finds 48% too much.
- **Inverse probability weights** work when leaving depends on recorded values and fail otherwise, as theory says.
- **Assumed extra decline after leaving** (treated arm). In the 10% / 30% pattern an extra 0.20 dB/year brings false positives back to 5.2%; the stronger link needs about 0.25 and the opposed pattern over 0.60. The same 0.20 would cut power from 71% to 42% if leaving were random. A trial can't show which value is right, so the honest output is the value at which its conclusion changes.
- **No fit failed.**

**Combined endpoints.** With informative dropout the mixed model rejects for the endpoint that has no effect in 18.2% of trials, 18.1 points of them in the wrong direction; two-stage 5.9%, adjusted 5.4%, weighted 7.7%. The cause is a biased endpoint estimate. No new multiplicity procedure was tried. A co-primary rule demands both endpoints and an omnibus test asks if anything differs; neither repairs a biased component.

## 14. Enrichment calibration

| Accuracy | Patients, ratio (best 25%) | Exams, ratio (best 25%) | Exams, ratio (best 50%) |
|---|---:|---:|---:|
| Main, R² 0.038, reliability 0.454 (Phase 6B) | 0.55 | 1.28 | 1.05 |
| Main, reliability 0.25 to 1.0 | 0.46 to 0.66 | 1.07 to 1.54 | 0.93 to 1.19 |
| Damaged eyes, R² 0.009 | 0.67 to 0.81 | 1.56 to 1.89 | 1.20 to 1.37 |
| Upper limit, R² 0.075 | 0.35 to 0.57 | 0.81 to 1.33 | 0.77 to 1.08 |
| No signal | 1.00 | 2.33 | 1.58 |
| Benefit equal for all | 1.13 to 1.22 | 2.62 to 2.83 | 1.68 to 1.76 |

- **Exams are saved only from a true R² of about 18%** (best 25%) or 11% (best 50%); 15% to 28% and 9% to 18% with other spreads of slopes.
- **AUROC and R² disagree.** An AUROC of 0.65 fits a true R² of 19% (normal slopes) or 11% (skewed), above the 8% from R². Its interval (0.56 to 0.73) spans 2% to 47%. Observed accuracy does not identify true accuracy.
- Full simulation of four cells gives 79% to 82% power for a target of 80%, and 4.4% to 5.2% false positives.
- Screening rises as Phase 6B showed: four people screened per person enrolled at the best 25%. A smaller trial does not shorten the time per patient.

## 15. Time from screening to baseline

Bias of the controls' rate, best 25% enrolled, half of the noise persistent (negative: too slow):

| Selected on | Noise lasts about | 1 month | 3 | 6 | 12 |
|---|---|---:|---:|---:|---:|
| Worse MD | 0.5 years | −15% | −11% | −7% | −3% |
| | 2 years | −11% | −11% | −10% | −8% |
| | 5 years | −7% | −6% | −6% | −6% |
| 12-month run-in slope | 0.5 years | −33% | −23% | −14% | −6% |
| | 2 years | −13% | −12% | −11% | −8% |

- **Waiting helps only if the noise fades quickly.** Twelve months remove about 80% of the bias if noise lasts half a year, a third if two years, 15% if five.
- **Independent noise leaves no bias** with a separate baseline (at most 0.4%). Reusing the screening exam gives −21% or −45% even then, and was worse than a separate baseline in every setting.
- **The treatment effect stays unbiased** (at most 0.004 dB/year), with 4.3% to 6.1% false positives, because both arms are selected alike.
- The gap adds months and no exams. A new exam is a new observation; it is not an independent error if noise persists. No interval is recommended.

## 16. Validation of new methods

| Method | Result on invented data |
|---|---|
| Five noise models, slope | Recovered; coverage 91% to 97% |
| Imputation with the right shift | Recovered, 95% |
| Imputation or M3 with the wrong shift | Fails as expected (coverage 65% to 69%) |
| Weights for returning | Recovered, 96%; fails if return depends on something unrecorded |
| Weighting for visit timing, population line | **Not recovered** (bias +0.17 and +0.16) |
| Weighting for visit timing, within eyes | **Not recovered** at a moderate link (bias +0.031, coverage 89%), recovered at a strong one |
| M3 without weights | Recovered at a moderate link, biased at a strong one (−0.033, coverage 77%) |
| Everything if visits follow the unseen slope | Fails as expected |
| Clustered risk intervals | 93% to 98% |
| Correction for RNFL error | Primary and equal-age estimates recovered (bias at most 0.005); **later-exam estimate not recovered** (bias +0.016 to +0.021) |

200 data sets per check, 1,000 for risk intervals. The Python engine repeats 18 accepted R estimates to at least four decimals.

## 17. Failed, reversed and unresolved

**Reversed (5)**

| Conclusion | What reverses it |
|---|---|
| Mean MTD falls (P2-slope) | People followed under three years: +0.090 |
| Exams come sooner after a fall (P2-timing) | The plan's smaller visit model: hazard ratio 0.978 (0.925 to 1.035) per 5 dB fall |
| M3 beats the eye's past mean (P2-gain-m0) | Targets nobody recorded assumed to match that mean: −0.001 |
| RNFL at equal age and pressure inconclusive (P4-b3) | Thin eyes assumed to be much worse than recorded |
| H3 does not predict usefully (P5-h3) | First two exams dropped: R² 0.145 (0.064 to 0.221), 223 patients. Without the 5% who gain most: 0.022 |

**Unresolved (2):** H2 (two needed checks can't be done without refitting M4), and prediction in damaged eyes (too few patients to exclude a useful one).

**Methods that failed**

- Weighting for visit timing: population line everywhere, within-eye slopes at a moderate link.
- Every method when visits, return or dropout follow unseen values.
- Two-stage and adjusted slopes under unequal leaving after observed loss.
- The scan error correction for the later-exam estimate.
- The duration of persistent noise: overestimated on average (2.5 years for a true 2) and at the edge of the grid in real data.
- M5, M6 and the Student-t extension of Phase 3 stay failed. No attempt was made to rescue them.

## 18. Computational performance

2.4 hours in total on 4 processors, with at most 0.8 GB per process: RNFL 87 minutes, validation 25, scenarios for the screening gap 7, risk and trials 5 to 6 each, R1 5, everything else under 4. The Python engine for mixed models replaced repeated R calls, which made thousands of refits affordable. No paid service or GPU was used.

## 19. Tests

33 new tests: 32 for the methods and one that runs four stages from the command line on invented outcomes. All 465 fast tests and the Phase 7 run test pass on Linux. One of them failed at first: a new module wrote out a folder path instead of using the shared setting. It was corrected after the production run; the path is the same, so no result depends on it. That test and the affected ones then passed.

They cover the likelihood of the mixed model against direct computation, noise that grows with damage, imputed values, combining rules, the visit model, weights, the random eye, the correction for scan error, assumed decline after leaving, the labelling rules, the list of conclusions, and trial runs that leave `results/` alone and hold no patient rows. Agreement with 18 accepted R estimates is a stage of the run itself. In a quick run, four stages gave identical files with two and with four processes. The run tests of earlier phases were not repeated, because their code did not change.

`ophthastat report --check` finds no problem. `ophthastat confirm preflight` refuses another protected run.

## 20. Robustness register

[The register](CONCLUSION_ROBUSTNESS_REGISTER.md) covers 24 conclusions. Labels are computed by code from rules fixed beforehand.

| Label | Conclusions |
|---|---|
| **Robust (7)** | M3 beats a line per eye; short slopes are mostly noise; model-based H3 intervals too narrow when noise grows; clustered exams need no more patients; equal benefit removes the gain of enrichment; the mixed model can approve an inactive drug if treated fast progressors leave; no multiplicity procedure repairs a biased endpoint |
| **Sensitive (10)** | Skewed slopes; size of the mean slope; RNFL primary; RNFL later exams; trial size of 450; fewer patients by enrichment; no fewer exams by enrichment; two-stage slopes under dropout; direction of the mixed model's bias; regression to the mean after screening |
| **Reversed (5), unresolved (2)** | Section 17 |

"Robust" for the endpoint conclusion rests on one dropout pattern. Most robust labels describe limits of methods, not findings about patients.

## 21. SAP deviations and amendments

No amendment. SAP 1.0 and amendment 1 are unchanged. Departures and readings, all in the specification or its change log:

- R1 and R4 for H2 could not be done faithfully and are left unresolved.
- Slopes weighted by inverse visit intensity (section 12) were computed as planned but failed validation, so they do not decide any label.
- Under the SAP's rule, timing related to worsening means that slopes from the main model are described as possibly biased by visit timing. That description stays.
- The post hoc table was added after the results.
- One unit label in the stored validation table was corrected by hand (hazard ratio per 5 dB, not per dB). The numbers were recomputed from the stored replicates and are identical.

## 22. Protected data

- No protected measurement, prediction or outcome was opened, and no confirmatory statistic was recomputed. Only published aggregates are quoted.
- The access log still has one granted entry. The gate refuses another run.
- The combined checksum of every result outside `results/phase7/` is the same before and after (MD5 `74ef2d78…`), and a test compares the 264 accepted files one by one.
- R4 to R6 on protected patients remain deferred.

## 23. Acceptance criteria

See [the list](ACCEPTANCE_CRITERIA.md#phase-7). All 15 are met, with these qualifications: two checks of H2 are justified omissions; one planned method failed validation; reproduction was shown on Linux only.

## 24. Reproduction

```
uv sync
uv run ophthastat phase7                        # about 2.5 hours on 4 processors; needs the local development data
quarto render report/phase7.qmd --output-dir ../docs
quarto render report/robustness_register.qmd --output-dir ../docs
uv run pytest tests/python/test_sensitivity_methods.py tests/python/test_phase7_run.py
uv run ophthastat phase7 --scale 0.01           # quick trial on invented outcomes; writes to scratch/ only
```

Full runs need committed code. The seed is 20271201, and the number of processes does not change results.

## 25. Limitations

1. Most earlier results were known when the scenarios were chosen. This is prespecified inside the project, not externally preregistered.
2. Labels depend on the list of scenarios and on strict rules. One extreme row can decide a label, and rows are not independent.
3. Missing values not at random, unseen reasons for visits, and true accuracy of a score can't be learned from these data.
4. UWHVF is one clinic, with suspected repeated people, no diagnoses and no treatment. GRAPE is one small cohort with one OCT per eye.
5. Validation used normal random effects and straight courses. Section 6 suggests that courses are not straight.
6. All trial effects are hypothetical.
7. M4 was not refitted, so H2 is only partly examined.

## 26. Recommended minimal scope for Phase 4B

Phase 4B is a method check on made-up data and changes no conclusion. If it is done, keep it small: one joint model of field and OCT on LEI-SFD against a field-only model; recovery with zero and non-zero structure-function link; one run each with correlated noise and with noise that depends on level, which this phase found to matter. Stop after one failed attempt. It can also be left out without a gap in the study.

## 27. Recommended scope for the final integrated report

- One account of all phases with the confirmatory results first and the register beside each claim.
- Quote the average slope with its follow-up pattern and with the first-exam result. State H1 for people who return.
- Replace any wording that calls two-stage slopes robust to dropout.
- Present M4's skew as partly explained by noise. Present RNFL with all three estimands and the assumed link.
- Update the README, brief and portfolio, which still describe the state before C1. No new analyses, dashboard or release.

Neither has started. Both need the owner's authorisation.
