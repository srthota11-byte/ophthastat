# Conclusion robustness register


**Phase 4B, added later:** the synthetic joint model changes no label
below. It uses no patient data, so its findings are in the [Phase 4B
report](PHASE_4B_REPORT.md) and not among these conclusions.

Labels follow the rules in the
[specification](PHASE_7_SPECIFICATION.md), section 8, which were
committed before the analyses. Code applies them; nobody chose a label
by hand. All 922 rows are in `results/phase7/conclusion_evidence.csv`.

- **Robust:** the reading is the same in every counted scenario. It
  covers those scenarios only and is not proof.
- **Sensitive:** direction or practical size depends on the scenario.
- **Reversed:** the conclusion changes direction under a relevant
  scenario. One such scenario is enough, so read which one.
- **Unresolved:** a needed check can’t be done, or the data can’t tell.

**The confirmatory results do not change.** H1 is supported; H2 and H3
are not shown. A label here describes how far a reading depends on
assumptions. It is not a new test.

## Overview

| ID | Phase | Conclusion | Label | Reason |
|:---|:---|:---|:---|:---|
| [P2-slope](#p2-slope) | 2 | Mean MTD falls in the development cohort (M3: -0.14 dB/year) | **reversed** | the sign changes in 4 of 53 scenarios, 4 of them planned |
| [P2-timing](#p2-timing) | 2 | Exams come sooner after a fall in MTD | **reversed** | the sign changes in 1 of 2 scenarios, 1 of them planned |
| [P2-gain-m0](#p2-gain-m0) | 2, C1 | M3 forecasts better than the mean of earlier exams (development 0.096 dB; protected 0.161 dB) | **reversed** | the sign changes in 1 of 35 scenarios, 1 of them planned |
| [P2-gain-m1](#p2-gain-m1) | 2, C1 | M3 forecasts better than a line per eye | **robust** | same sign, size and interval above zero in all 35 scenarios |
| [P2-reliability](#p2-reliability) | 2 | Slopes from two to three years of follow-up are mostly noise | **robust** | holds in all 7 scenarios |
| [P3-skew](#p3-skew) | 3 | Eye slopes are skewed towards fast loss by more than the noise models studied can produce | **sensitive** | holds in 6 of 7 scenarios |
| [P3-size](#p3-size) | 3 | The size of the mean slope does not depend on the model (M3 -0.140, M4 -0.169, M5 -0.194) | **sensitive** | holds in 5 of 6 scenarios |
| [P3-h2](#p3-h2) | 3, C1 | M4 was not shown to forecast better than M3 | **unresolved** | 2 needed checks can’t be done |
| [P4-beta-star](#p4-beta-star) | 4A | Thicker baseline RNFL goes with slower loss at equal true baseline sensitivity (0.178) | **sensitive** | same sign in all 27 scenarios; interval includes zero in 1 |
| [P4-b3](#p4-b3) | 4A | The association at equal age and pressure alone is inconclusive (0.067) | **reversed** | a useful gain is shown in 2 of 18 scenarios |
| [P4-later](#p4-later) | 4A | The association on later exams at equal observed baseline is positive (0.140) | **sensitive** | same sign in all 18 scenarios; interval includes zero in 1 |
| [P5-h3](#p5-h3) | 5, C1 | Baseline age, MTD and PSD were not shown to predict later slopes usefully (development R2 0.038; protected 0.045) | **reversed** | a useful gain is shown in 1 of 43 scenarios |
| [P5-damaged](#p5-damaged) | 5 | Prediction almost vanishes in eyes at -4 dB or worse (R2 0.009) | **unresolved** | a useful gain can’t be excluded in 1 of 3 scenarios |
| [P5-intervals](#p5-intervals) | 5 | Model-based intervals of H3 are too narrow if noise grows with damage | **robust** | holds in all 3 scenarios |
| [P6A-size](#p6a-size) | 6A | About 450 patients per arm give 80% power without enrichment (30% slowing, mixed model) | **sensitive** | holds in 6 of 12 scenarios |
| [P6A-clustered](#p6a-clustered) | 6A, 6B | Exams clustered at the start and end need no more patients than even ones | **robust** | holds in all 7 scenarios |
| [P6B-fewer](#p6b-fewer) | 6B | Selecting on the weak score lowers the number randomised | **sensitive** | holds in 180 of 216 scenarios |
| [P6B-exams](#p6b-exams) | 6B | Selecting on the weak score does not lower the total number of exams | **sensitive** | holds in 187 of 216 scenarios |
| [P6B-constant](#p6b-constant) | 6B | If benefit is the same for everyone, enrichment does not reduce the number randomised | **robust** | holds in all 36 scenarios |
| [P6B-mixed-error](#p6b-mixed-error) | 6B | The mixed model can declare an inactive drug effective if more treated fast progressors leave | **robust** | holds in all 3 scenarios |
| [P6B-two-stage](#p6b-two-stage) | 6B | Two-stage slopes keep their false positive rate under the dropout patterns studied | **sensitive** | holds in 7 of 9 scenarios |
| [P6B-bias](#p6b-bias) | 6B | Dropout that depends on the true rate makes the mixed model understate a real effect | **sensitive** | holds in 3 of 4 scenarios |
| [P6B-endpoint](#p6b-endpoint) | 6B | Multiplicity correction cannot repair an endpoint test that is biased by dropout | **robust** | holds in the only scenario |
| [P6B-gap](#p6b-gap) | 6B | A separate baseline shortly after screening does not remove regression to the mean if noise persists | **sensitive** | holds in 75 of 80 scenarios |

## P2-slope

**Mean MTD falls in the development cohort (M3: -0.14 dB/year)**

- **Label:** reversed (the sign changes in 4 of 53 scenarios, 4 of them
  planned)
- **Evidence when first reported:** M3 slope −0.140 dB/year (−0.172 to
  −0.107), 1,423 patients ([Phase 2](PHASE_2_REPORT.md)).
- **Kind of evidence:** Real development data; planned checks R1 to R6.
- **Assumptions:** missing at random given recorded exams; visit times
  unrelated to unrecorded worsening; straight course; normal effects;
  constant noise; cohort rules
- **What the checks show:** The average decline survives every shift in
  the plan’s range, every noise model, every cohort rule and one eye per
  patient. It does **not** hold in people whose eyes were followed under
  three years: +0.090 dB/year (−0.004 to 0.184) for early leavers
  against −0.170 for the rest. Averaged over both groups, decline is
  −0.088 (−0.125 to −0.050), a third less than reported. Dropping first
  exams makes it steeper (−0.212 and −0.253), partly because of learning
  and partly because other eyes then qualify.
- **Limits:** Short slopes carry little information, and early leavers
  are different people. Neither the direction in one subgroup nor the
  difference between groups shows biology. The size of the average
  depends on follow-up, so −0.140 should be quoted with this cohort’s
  follow-up.

| Check | Counted / shown | Lowest | Highest |
|:---|:---|:---|:---|
| Main analysis | 1 / 1 | -0.140 (-0.172 to -0.107), Main cohort | -0.140 (-0.172 to -0.107), Main cohort |
| R5 | 12 / 12 | -0.253 (-0.294 to -0.211), First two exams dropped | -0.080 (-0.125 to -0.034), Follow-up cut at five years |
| R6 | 1 / 1 | -0.157 (-0.191 to -0.124), One random eye, mean of 20 draws | -0.157 (-0.191 to -0.124), One random eye, mean of 20 draws |
| R1 | 16 / 26 | -0.338 (-0.370 to -0.306), Unrecorded values, drift -0.5, to year 8 | -0.139 (-0.170 to -0.108), Unrecorded values, shift 0, to year 8 |
| R2 | 17 / 21 | -0.303 (-0.385 to -0.221), same eyes, 5 years or more: second half | 0.107 (-0.012 to 0.227), first 3 years only: early leaver |
| R3 | 1 / 13 | -0.179 (-0.208 to -0.148), Weighted for having a target or enough exams | -0.179 (-0.208 to -0.148), Weighted for having a target or enough exams |
| R4 | 5 / 6 | -0.158 (-0.188 to -0.129), same day noise | -0.131 (-0.155 to -0.107), level noise |

Shown but not counted: beyond the plan, to find the tipping point; a
difference between groups, not a mean slope; did not recover the known
slope on invented data.

## P2-timing

**Exams come sooner after a fall in MTD**

- **Label:** reversed (the sign changes in 1 of 2 scenarios, 1 of them
  planned)
- **Evidence when first reported:** A field 5 dB worse than the one
  before went with a wait about 14% shorter, given last level, previous
  wait, exam number and age (Phase 2).
- **Kind of evidence:** Real development data; the plan’s own visit
  model.
- **Assumptions:** final waits left out; log-linear link
- **What the checks show:** In the plan’s smaller model (last level and
  last change), change adds nothing: hazard ratio per 5 dB of fall 0.978
  (0.925 to 1.035). The last level carries the link instead: worse eyes
  return sooner. With the wider predictors the reported direction
  returns. A post hoc rewriting shows why: among eyes that started from
  the same previous level, a 5 dB fall goes with a hazard 1.07 times as
  high (1.01 to 1.13).
- **Limits:** The label is reversed by the fixed rule, but the estimate
  is near zero and its meaning differs between the models. The safe
  statement: visit timing is related to recorded values, weakly. Waits
  after the last exam are unknown.

| Check | Counted / shown | Lowest | Highest |
|:---|:---|:---|:---|
| R3 | 2 / 2 | -0.022 (-0.078 to 0.034), plan predictors, log hazard ratio per 5 dB of fall | 0.078 (0.014 to 0.141), wider predictors, log hazard ratio per 5 dB of fall |

## P2-gain-m0

**M3 forecasts better than the mean of earlier exams (development 0.096
dB; protected 0.161 dB)**

- **Label:** reversed (the sign changes in 1 of 35 scenarios, 1 of them
  planned)
- **Evidence when first reported:** Development 0.096 dB (0.048 to
  0.147); protected 0.161 dB (0.073 to 0.260), H1 supported.
- **Kind of evidence:** Real development data for the checks. The
  protected result is confirmatory and is not recomputed.
- **Assumptions:** eyes with a target resemble those without; constant
  noise; cohort rules; one landmark per eye
- **What the checks show:** M3 stays ahead in all cohort rules, noise
  models and weights, though the gain is below 0.10 dB in most. It
  vanishes under one planned assumption: if the exams nobody recorded
  were centred on the eye’s own past mean instead of M3’s forecast, the
  gain over all eyes is −0.001 dB (−0.030 to 0.028). It is 0.100 if they
  were centred on M3.
- **Limits:** The adverse case assumes that M0 is exactly right for
  every eye without a later exam. No data can confirm or exclude it. H1
  is a statement about eyes with a target, and stands for them. Its
  extension to people who did not return is what fails.

| Check | Counted / shown | Lowest | Highest |
|:---|:---|:---|:---|
| Main analysis | 1 / 1 | 0.096 (0.047 to 0.144), Main cohort | 0.096 (0.047 to 0.144), Main cohort |
| R5 | 14 / 14 | 0.039 (-0.001 to 0.080), Follow-up cut at five years | 0.218 (0.120 to 0.319), Five history exams |
| R6 | 1 / 1 | 0.080 (0.027 to 0.134), One random eye, mean of 20 draws | 0.080 (0.027 to 0.134), One random eye, mean of 20 draws |
| R1 | 10 / 20 | -0.001 (-0.030 to 0.028), Eyes without a target follow M0, shifted 0 dB | 0.144 (0.116 to 0.175), Eyes without a target follow M3, shifted -1 dB |
| R2 | 3 / 3 | 0.045 (-0.004 to 0.093), Total follow-up 3.12 to 5.43 years | 0.150 (0.063 to 0.245), Total follow-up 5.43 years or more |
| R3 | 1 / 1 | 0.090 (0.045 to 0.137), Weighted for having a target or enough exams | 0.090 (0.045 to 0.137), Weighted for having a target or enough exams |
| R4 | 5 / 6 | 0.066 (0.032 to 0.101), level noise | 0.110 (0.064 to 0.158), heavy tails noise |

Shown but not counted: beyond the plan, to find the tipping point.

## P2-gain-m1

**M3 forecasts better than a line per eye**

- **Label:** robust (same sign, size and interval above zero in all 35
  scenarios)
- **Evidence when first reported:** Development 0.706 dB (0.582 to
  0.838); protected 0.875 dB (0.694 to 1.065).
- **Kind of evidence:** Real development data for the checks;
  confirmatory result unchanged.
- **Assumptions:** as P2-gain-m0
- **What the checks show:** The gain stays far above 0.10 dB everywhere.
  It shrinks as eyes have more history, to 0.33 dB with five earlier
  exams.
- **Limits:** A line through three exams is a weak competitor. This says
  little on how good M3 is.

| Check | Counted / shown | Lowest | Highest |
|:---|:---|:---|:---|
| Main analysis | 1 / 1 | 0.706 (0.573 to 0.842), Main cohort | 0.706 (0.573 to 0.842), Main cohort |
| R5 | 14 / 14 | 0.329 (0.233 to 0.432), Five history exams | 0.948 (0.773 to 1.130), First exam dropped (learning) |
| R6 | 1 / 1 | 0.702 (0.547 to 0.860), One random eye, mean of 20 draws | 0.702 (0.547 to 0.860), One random eye, mean of 20 draws |
| R1 | 10 / 20 | 0.888 (0.787 to 0.992), Eyes without a target follow M3, shifted 0 dB | 1.004 (0.896 to 1.115), Eyes without a target follow M0, shifted -1 dB |
| R2 | 3 / 3 | 0.524 (0.374 to 0.689), Total follow-up 5.43 years or more | 1.214 (0.657 to 1.815), Total follow-up 0 to 3.12 years |
| R3 | 1 / 1 | 0.736 (0.607 to 0.864), Weighted for having a target or enough exams | 0.736 (0.607 to 0.864), Weighted for having a target or enough exams |
| R4 | 5 / 6 | 0.677 (0.534 to 0.822), level noise | 0.720 (0.578 to 0.865), heavy tails noise |

Shown but not counted: beyond the plan, to find the tipping point.

## P2-reliability

**Slopes from two to three years of follow-up are mostly noise**

- **Label:** robust (holds in all 7 scenarios)
- **Evidence when first reported:** About 18% of the variance of slopes
  over two to three years is true variation (Phase 2).
- **Kind of evidence:** Real development data.
- **Assumptions:** noise SD and spread of true slopes from M3
- **What the checks show:** For a typical eye the share is even lower:
  13% with M3’s own noise model and 5.5% to 11% with the others, because
  part of what M3 called slope spread may be noise.
- **Limits:** All values rest on a model of true slopes. No true slope
  is observed.

| Check | Counted / shown | Holds in | Lowest | Highest |
|:---|:---|:---|:---|:---|
| R2 | 1 / 1 | 1 of 1 | 0.135 (0.090 to 0.196), Total follow-up 0 to 3.12 years | 0.135 (0.090 to 0.196), Total follow-up 0 to 3.12 years |
| R4 | 6 / 6 | 6 of 6 | 0.055, level and same day noise | 0.127, constant noise |

## P3-skew

**Eye slopes are skewed towards fast loss by more than the noise models
studied can produce**

- **Label:** sensitive (holds in 6 of 7 scenarios)
- **Evidence when first reported:** M4 slope skewness −1.14; the cause
  was left open in Phase 3.
- **Kind of evidence:** Observed slopes against invented eyes with
  normal true slopes.
- **Assumptions:** constant normal noise in M4; normal true slopes in
  the comparison
- **What the checks show:** Observed skewness is −0.71. Constant,
  heavy-tailed, same-day or persistent noise gives about 0. Noise that
  depends on level gives −0.30 on average (−0.69 to 0.05), and with
  same-day noise the observed value falls inside the range (−0.81 to
  0.12). So noise can explain about half of the skew, and possibly all
  of it by this measure. The quantile-based measure (−0.22) stays
  outside every noise model.
- **Limits:** Skewed true slopes are more likely than none, but the size
  of the tail is not identified. A floor, nonlinear courses or treatment
  could do the same. This is not confirmed biology.

| Check | Counted / shown | Holds in | Lowest | Highest |
|:---|:---|:---|:---|:---|
| R4 | 7 / 7 | 6 of 7 | -0.336 (-0.805 to 0.116), normal slopes, level and same day noise | 0.007 (-0.213 to 0.201), normal slopes, serial noise |

## P3-size

**The size of the mean slope does not depend on the model (M3 -0.140, M4
-0.169, M5 -0.194)**

- **Label:** sensitive (holds in 5 of 6 scenarios)
- **Evidence when first reported:** M3 −0.140, M4 −0.169, M5 −0.194
  dB/year (M5 is not validated).
- **Kind of evidence:** Real development data and Phase 3 estimates.
- **Assumptions:** shape of slopes; noise model
- **What the checks show:** Noise models move M3’s slope between −0.131
  and −0.158, within 20%. M4 is 21% steeper, just past the limit set.
- **Limits:** The 20% limit is ours. Follow-up pattern and learning
  (P2-slope) matter more than the noise model.

| Check | Counted / shown | Holds in | Lowest | Highest |
|:---|:---|:---|:---|:---|
| R4 | 5 / 5 | 5 of 5 | -0.158 (-0.188 to -0.129), M3 with same day noise | -0.131 (-0.155 to -0.107), M3 with level noise |
| Earlier tables | 1 / 2 | 0 of 1 | -0.169, M4 (Phase 3) | -0.169, M4 (Phase 3) |

Shown but not counted: M5 is not a validated model.

## P3-h2

**M4 was not shown to forecast better than M3**

- **Label:** unresolved (2 needed checks can’t be done)
- **Evidence when first reported:** Development CRPS gain 0.003 dB
  (−0.009 to 0.017); protected 0.008 dB (−0.024 to 0.047), not shown.
- **Kind of evidence:** Stored development forecasts; confirmatory
  result unchanged.
- **Assumptions:** eyes with a target resemble those without; constant
  noise; cohort rules
- **What the checks show:** In every version that can be judged the gain
  is far below 0.05 dB and the interval excludes it. Two needed checks
  can’t be done: shifted unrecorded targets and other noise both need M4
  refitted. Eyes without a target would need a gain of 0.103 dB to lift
  the average to 0.05.
- **Limits:** On what can be judged, a useful gain looks unlikely. That
  is not proof of equivalence.

| Check | Counted / shown | Lowest | Highest |
|:---|:---|:---|:---|
| Main analysis | 1 / 1 | 0.003 (-0.010 to 0.018), Main cohort | 0.003 (-0.010 to 0.018), Main cohort |
| R5 | 7 / 7 | -0.012 (-0.034 to 0.009), Five history exams | 0.014 (0.004 to 0.024), Four history exams |
| R6 | 1 / 1 | 0.003 (-0.011 to 0.019), One random eye, mean of 20 draws | 0.003 (-0.011 to 0.019), One random eye, mean of 20 draws |
| R1 | 1 / 1 |  |  |
| R4 | 1 / 1 |  |  |
| R2 | 3 / 3 | -0.005 (-0.024 to 0.011), Total follow-up 0 to 3.12 years | 0.010 (-0.006 to 0.029), Total follow-up 5.43 years or more |
| R3 | 1 / 1 | 0.001 (-0.010 to 0.015), Weighted for having a target or enough exams | 0.001 (-0.010 to 0.015), Weighted for having a target or enough exams |

## P4-beta-star

**Thicker baseline RNFL goes with slower loss at equal true baseline
sensitivity (0.178)**

- **Label:** sensitive (same sign in all 27 scenarios; interval includes
  zero in 1)
- **Evidence when first reported:** 0.178 dB/year per 10 µm (0.063 to
  0.307), 128 patients; called unstable in Phase 4A.
- **Kind of evidence:** Real development data (GRAPE), one cohort;
  synthetic checks.
- **Assumptions:** link of level and change estimated from few exams; no
  RNFL error; missing at random; constant noise
- **What the checks show:** Same direction in all 27 counted scenarios,
  from 0.105 to 0.371. The interval stays above zero when widened to 95%
  coverage in invented data (0.048 to 0.327), after correction for an
  assumed scan error (0.179 to 0.205), and with other noise models
  (0.113 with heavy tails, 0.143 with noise by level). With one random
  eye per patient it includes zero: 0.136 (−0.031 to 0.303), from 0.029
  to 0.241 between draws. The estimate would be zero if true level and
  true change had a link of +0.035 per year; the estimated link is
  −0.058 (−0.109 to −0.019).
- **Limits:** One small cohort and one scan per eye. Repeat error is
  assumed, never measured here. The size rests on a link that few exams
  per eye estimate poorly. The planned extension let only thin eyes be
  worse than recorded, which strengthens the association; if they were
  better instead, arithmetic puts the tipping point near 0.8 dB per 10
  µm. Not causal, not replicated.

| Check | Counted / shown | Lowest | Highest |
|:---|:---|:---|:---|
| Main analysis | 1 / 1 | 0.178 (0.063 to 0.307), Interval as reported | 0.178 (0.063 to 0.307), Interval as reported |
| RNFL extensions | 13 / 25 | 0.105 (0.019 to 0.196), Link of level and change set to -0.02 per year | 0.257 (0.168 to 0.343), Link of level and change set to -0.1 per year |
| R4 | 3 / 3 | 0.113 (0.014 to 0.209), heavy_tails | 0.171 (0.067 to 0.291), serial |
| R6 | 1 / 1 | 0.136 (-0.031 to 0.303), one random eye | 0.136 (-0.031 to 0.303), one random eye |
| R1 | 9 / 9 | 0.166 (0.027 to 0.305), shift -1 dB | 0.371 (0.233 to 0.508), shift per 10 um thinner -1 dB |

Shown but not counted: outside the 95% interval of the link.

## P4-b3

**The association at equal age and pressure alone is inconclusive
(0.067)**

- **Label:** reversed (a useful gain is shown in 2 of 18 scenarios)
- **Evidence when first reported:** 0.067 (−0.021 to 0.161).
- **Kind of evidence:** Real development data (GRAPE), one cohort;
  synthetic checks.
- **Assumptions:** as P4-beta-star
- **What the checks show:** In 16 of 18 scenarios nothing useful is
  shown (0.047 to 0.226, most near 0.067). It becomes a useful
  association only if unrecorded values are assumed to be 0.75 to 1 dB
  lower for each 10 µm of thinner RNFL. That assumption puts the
  association in by hand.
- **Limits:** The label is reversed by the fixed rule, through an
  extension that favours one direction. In invented data without any
  association at equal baseline, this estimate is still −0.11 or +0.11,
  depending on the link of level and change. It answers a different
  question from the primary estimate.

| Check | Counted / shown | Lowest | Highest |
|:---|:---|:---|:---|
| Main analysis | 1 / 1 | 0.067 (-0.021 to 0.161), Interval as reported | 0.067 (-0.021 to 0.161), Interval as reported |
| RNFL extensions | 4 / 4 | 0.065 (-0.027 to 0.177), Corrected for an assumed RNFL error of 1.7 um | 0.073 (-0.030 to 0.143), Corrected for an assumed RNFL error of 2.5 um |
| R4 | 3 / 3 | 0.065 (-0.021 to 0.151), heavy_tails | 0.067 (-0.018 to 0.143), level |
| R6 | 1 / 1 | 0.047 (-0.074 to 0.169), one random eye | 0.047 (-0.074 to 0.169), one random eye |
| R1 | 9 / 9 | 0.066 (-0.027 to 0.158), shift 0 dB | 0.279 (0.185 to 0.373), shift per 10 um thinner -1 dB |

## P4-later

**The association on later exams at equal observed baseline is positive
(0.140)**

- **Label:** sensitive (same sign in all 18 scenarios; interval includes
  zero in 1)
- **Evidence when first reported:** 0.140 (0.028 to 0.252).
- **Kind of evidence:** Real development data (GRAPE), one cohort;
  synthetic checks.
- **Assumptions:** as P4-beta-star; observed baseline carries noise
- **What the checks show:** Same direction in all 18 scenarios, 0.129 to
  0.406. The widened interval stays above zero (0.022 to 0.258). With
  one random eye it includes zero (0.129, −0.031 to 0.288).
- **Limits:** In invented data this estimate is usually 0.01 to 0.03 too
  high, because the observed baseline carries noise, and the correction
  for scan error does not remove that. Same cohort and limits as the
  primary estimate.

| Check | Counted / shown | Lowest | Highest |
|:---|:---|:---|:---|
| Main analysis | 1 / 1 | 0.140 (0.028 to 0.252), Interval as reported | 0.140 (0.028 to 0.252), Interval as reported |
| RNFL extensions | 4 / 4 | 0.140 (0.030 to 0.253), Corrected for an assumed RNFL error of 1.7 um | 0.157 (0.015 to 0.294), Corrected for an assumed RNFL error of 5 um |
| R4 | 3 / 3 | 0.140 (0.042 to 0.260), serial | 0.184 (0.057 to 0.300), level |
| R6 | 1 / 1 | 0.129 (-0.031 to 0.288), one random eye | 0.129 (-0.031 to 0.288), one random eye |
| R1 | 9 / 9 | 0.147 (0.029 to 0.265), shift 0 dB | 0.406 (0.287 to 0.525), shift per 10 um thinner -1 dB |

## P5-h3

**Baseline age, MTD and PSD were not shown to predict later slopes
usefully (development R2 0.038; protected 0.045)**

- **Label:** reversed (a useful gain is shown in 1 of 43 scenarios)
- **Evidence when first reported:** Development R² 0.038 (0.004 to
  0.075); protected 0.045 (0.002 to 0.107), Holm p 0.081, not shown.
- **Kind of evidence:** Real development data for the checks;
  confirmatory result unchanged.
- **Assumptions:** eyes with later slopes resemble those without; equal
  weight for noisy slopes; cohort rules
- **What the checks show:** In observed eyes R² stays between −0.006 and
  0.079 with one exception. If each eye’s first two exams are dropped,
  R² is 0.145 (0.064 to 0.221) in 223 patients. That single extension
  decides the label. Post hoc, the same patients reach 0.084 (−0.018 to
  0.164) with the planned baseline, and 0.022 without the 5% who
  contribute most. Elsewhere the data neither show nor exclude a useful
  prediction. Assumptions about eyes without later slopes move R²
  anywhere from −0.05 to 0.14.
- **Limits:** One favourable result among 43 scenarios, in a small
  group, found after the protected test. It is a hypothesis for new data
  (a baseline taken after the learning phase), not support for H3.
  Results for eyes without later slopes are assumptions, not estimates.

| Check | Counted / shown | Lowest | Highest |
|:---|:---|:---|:---|
| Main analysis | 1 / 1 | 0.038 (0.004 to 0.074), Main cohort | 0.038 (0.004 to 0.074), Main cohort |
| R5 | 12 / 12 | -0.006 (-0.054 to 0.037), Baseline MTD -6 dB or worse | 0.145 (0.064 to 0.221), First two exams dropped |
| R6 | 1 / 1 | 0.035 (-0.008 to 0.079), One random eye, mean of 20 draws | 0.035 (-0.008 to 0.079), One random eye, mean of 20 draws |
| R1 | 25 / 25 | -0.046, Eyes without a later slope: strength 0, shift 0 | 0.138, Eyes without a later slope: strength 2, shift 0 |
| Risk extensions | 4 / 7 | 0.014 (-0.034 to 0.060), later follow-up 3 to 5 years | 0.079 (-0.001 to 0.153), later follow-up 5 to inf years |

Shown but not counted: patients removed by their outcome.

## P5-damaged

**Prediction almost vanishes in eyes at -4 dB or worse (R2 0.009)**

- **Label:** unresolved (a useful gain can’t be excluded in 1 of 3
  scenarios)
- **Evidence when first reported:** R² 0.009 in eyes at −4 dB or worse
  (−0.027 to 0.046).
- **Kind of evidence:** Real development data, subgroup.
- **Assumptions:** as P5-h3
- **What the checks show:** Estimates stay between −0.006 and 0.020.
  With the model trained on everybody, the upper limit reaches 0.059, so
  a useful prediction is not excluded there.
- **Limits:** Subgroups are small (about 320 patients or fewer).

| Check | Counted / shown | Lowest | Highest |
|:---|:---|:---|:---|
| R5 | 2 / 2 | -0.006 (-0.054 to 0.037), Baseline MTD -6 dB or worse | 0.009 (-0.027 to 0.046), Baseline MTD -4 dB or worse |
| Risk extensions | 1 / 1 | 0.020 (-0.018 to 0.059), baseline MTD -4 dB or worse | 0.020 (-0.018 to 0.059), baseline MTD -4 dB or worse |

## P5-intervals

**Model-based intervals of H3 are too narrow if noise grows with
damage**

- **Label:** robust (holds in all 3 scenarios)
- **Evidence when first reported:** Coverage of the model-based interval
  fell to 77% in Phase 5’s simulation.
- **Kind of evidence:** Synthetic.
- **Assumptions:** size of the growth
- **What the checks show:** Confirmed: 77% to 79% for baseline MTD with
  moderate growth of noise, 49% with strong growth. Patient-clustered
  intervals reach 93% to 96%. In the real cohort they widen MTD from
  ±0.066 to ±0.083 and change no reading.
- **Limits:** Depends on how fast noise grows. Predictions are not
  affected.

| Check | Counted / shown | Holds in | Lowest | Highest |
|:---|:---|:---|:---|:---|
| Risk extensions | 3 / 3 | 3 of 3 | 0.486, noise_grows_fast | 0.788, rare_fast_noise_grows |

## P6A-size

**About 450 patients per arm give 80% power without enrichment (30%
slowing, mixed model)**

- **Label:** sensitive (holds in 6 of 12 scenarios)
- **Evidence when first reported:** 450 per arm (simulation), 455 in
  Phase 6B.
- **Kind of evidence:** Hypothetical trials.
- **Assumptions:** noise; dropout; spread of slopes; effect
- **What the checks show:** Plausible inputs move the size by far more
  than 25% in several directions.
- **Limits:** The number is a property of its assumptions, not an
  enrolment requirement.

| Check | Counted / shown | Holds in | Lowest | Highest |
|:---|:---|:---|:---|:---|
| Earlier tables | 12 / 12 | 6 of 12 | 252.000, Inputs: treatment effect (closed form, central 95%), low end | 2600.350, Inputs: all together (closed form, central 95%), high end |

## P6A-clustered

**Exams clustered at the start and end need no more patients than even
ones**

- **Label:** robust (holds in all 7 scenarios)
- **Evidence when first reported:** 14% to 32% fewer patients in Phase
  6B; 35 of 36 comparisons beneficial, none harmful.
- **Kind of evidence:** Hypothetical trials; nothing new was run.
- **Assumptions:** noise independent between visits; straight course
- **What the checks show:** Holds for persistent noise, curved courses,
  delayed effects and informative dropout as studied.
- **Limits:** Cited from Phase 6B. Practical limits of clustered exams,
  such as fatigue, are not modelled.

| Check | Counted / shown | Holds in | Lowest | Highest |
|:---|:---|:---|:---|:---|
| Earlier tables | 7 / 7 | 7 of 7 | 0.774, literature, random_10, decelerating | 0.925, literature, random_10, linear |

## P6B-fewer

**Selecting on the weak score lowers the number randomised**

- **Label:** sensitive (holds in 180 of 216 scenarios)
- **Evidence when first reported:** 33% to 45% fewer randomised with the
  weak score (true R² 0.084).
- **Kind of evidence:** Hypothetical trials, design equations; four
  cells checked by simulation.
- **Assumptions:** score accuracy after correction for noisy slopes;
  proportional benefit
- **What the checks show:** Holds for every accuracy above zero that
  Phase 5’s interval allows, by 9% to 69%. It fails only without signal,
  which the protected test did not exclude.
- **Limits:** Proportional benefit is assumed (see P6B-constant). True
  accuracy can’t be derived from observed accuracy without assuming the
  reliability of slopes.

| Check | Counted / shown | Holds in | Lowest | Highest |
|:---|:---|:---|:---|:---|
| Enrichment | 216 / 216 | 180 of 216 | 0.313, upper, reliability 0.25, best 25%, gamma_wide slopes | 1.005, none, reliability 0.25, best 50%, gamma_wide slopes |

## P6B-exams

**Selecting on the weak score does not lower the total number of exams**

- **Label:** sensitive (holds in 187 of 216 scenarios)
- **Evidence when first reported:** Exams 1.05 (best 50%) and 1.28 (best
  25%) times those without enrichment.
- **Kind of evidence:** Hypothetical trials, design equations.
- **Assumptions:** as P6B-fewer; two screening fields per eye
- **What the checks show:** Holds in most scenarios. It fails if later
  slopes were much noisier than assumed (reliability 0.25 to 0.35) or
  accuracy sits at the top of Phase 5’s interval. Break-even needs a
  true R² of 9% to 18% at the best 50% and 15% to 28% at the best 25%,
  depending on the spread of slopes. The AUROC alone would put the weak
  score near that point (11% to 19%); R² puts it at 8%.
- **Limits:** Phase 5’s two accuracy measures don’t agree on one true
  accuracy. Neither identifies it.

| Check | Counted / shown | Holds in | Lowest | Highest |
|:---|:---|:---|:---|:---|
| Enrichment | 216 / 216 | 187 of 216 | 0.716, upper, reliability 0.25, best 50%, gamma_wide slopes | 2.327, none, reliability 0.25, best 25%, gamma_narrow slopes |

## P6B-constant

**If benefit is the same for everyone, enrichment does not reduce the
number randomised**

- **Label:** robust (holds in all 36 scenarios)
- **Evidence when first reported:** 18% more patients when the benefit
  is the same for everyone.
- **Kind of evidence:** Hypothetical trials, design equations.
- **Assumptions:** constant benefit in dB
- **What the checks show:** Holds in every scenario: 3% to 37% more
  patients.
- **Limits:** How a real drug’s benefit relates to a patient’s rate is
  unknown.

| Check | Counted / shown | Holds in | Lowest | Highest |
|:---|:---|:---|:---|:---|
| Enrichment | 36 / 36 | 36 of 36 | 1.031, main, constant benefit, reliability 1, best 50%, gamma_narrow slopes | 1.374, main, constant benefit, reliability 0.25, best 25%, gamma_wide slopes |

## P6B-mixed-error

**The mixed model can declare an inactive drug effective if more treated
fast progressors leave**

- **Label:** robust (holds in all 3 scenarios)
- **Evidence when first reported:** 10.9% to 13.5% false positives in
  four settings of Phase 6B.
- **Kind of evidence:** Hypothetical trials.
- **Assumptions:** dropout depends on the true rate
- **What the checks show:** 10.8% with 10% and 30% leaving, 16.8% if
  leaving depends more strongly on the true rate, 44.8% if fast
  progressors leave the treated arm and slow ones the control arm.
- **Limits:** The direction depends on who leaves. The last pattern is
  extreme on purpose.

| Check | Counted / shown | Holds in | Lowest | Highest |
|:---|:---|:---|:---|:---|
| Simulated trials | 3 / 3 | 3 of 3 | 0.108 (0.105 to 0.111), latent_10_30 | 0.448 (0.443 to 0.453), latent_opposed |

## P6B-two-stage

**Two-stage slopes keep their false positive rate under the dropout
patterns studied**

- **Label:** sensitive (holds in 7 of 9 scenarios)
- **Evidence when first reported:** Two-stage slopes stayed valid in
  Phase 6B’s dropout settings.
- **Kind of evidence:** Hypothetical trials.
- **Assumptions:** patterns studied
- **What the checks show:** **This advantage does not generalise.** If
  patients leave after an observed loss, and more leave the treated arm,
  two-stage slopes give 18.4% false positives and slopes adjusted for
  leaving time 24.0%. The mixed model stays at 5.2% there. If fast
  progressors leave the treated arm and slow ones the control arm,
  two-stage slopes give 7.1%.
- **Limits:** Phase 6B had not studied that pattern. No method here is
  safe in all nine.

| Check | Counted / shown | Holds in | Lowest | Highest |
|:---|:---|:---|:---|:---|
| Simulated trials | 9 / 9 | 7 of 9 | 0.048 (0.044 to 0.052), latent_20 | 0.184 (0.180 to 0.188), observed_10_30 |

## P6B-bias

**Dropout that depends on the true rate makes the mixed model understate
a real effect**

- **Label:** sensitive (holds in 3 of 4 scenarios)
- **Evidence when first reported:** The effect was understated by 28% to
  35% when both arms leave by true rate.
- **Kind of evidence:** Hypothetical trials.
- **Assumptions:** both arms leave alike
- **What the checks show:** Holds when arms leave alike (−29%), and
  weakly with 10% and 30% (−4% and −6%). It turns into an overstatement
  of 48% if fast progressors leave only the treated arm.
- **Limits:** Without knowing who leaves, the sign of the bias is
  unknown.

| Check | Counted / shown | Holds in | Lowest | Highest |
|:---|:---|:---|:---|:---|
| Simulated trials | 4 / 4 | 3 of 4 | -29.018, latent_20 | 47.794, latent_opposed |

## P6B-endpoint

**Multiplicity correction cannot repair an endpoint test that is biased
by dropout**

- **Label:** robust (holds in the only scenario)
- **Evidence when first reported:** One of 84 settings failed under
  Hochberg; the endpoint’s own test was biased.
- **Kind of evidence:** Hypothetical trials.
- **Assumptions:** dropout depends on the true rate
- **What the checks show:** The mixed model rejects for the silent
  endpoint in 18.2% of trials, almost always in the wrong direction.
  Two-stage slopes give 5.9% and adjusted slopes 5.4%, at the price of
  power. The correction was never the problem.
- **Limits:** One dropout pattern. Two-stage slopes fail elsewhere
  (P6B-two-stage).

| Check | Counted / shown | Holds in | Lowest | Highest |
|:---|:---|:---|:---|:---|
| Simulated trials | 1 / 2 | 1 of 1 | 0.182 (0.175 to 0.190), latent_20, mixed, silent endpoint | 0.182 (0.175 to 0.190), latent_20, mixed, silent endpoint |

Shown but not counted: false positive rate of the endpoint’s own test.

## P6B-gap

**A separate baseline shortly after screening does not remove regression
to the mean if noise persists**

- **Label:** sensitive (holds in 75 of 80 scenarios)
- **Evidence when first reported:** Controls 12% too slow with half of
  the noise persistent and a baseline one month after screening.
- **Kind of evidence:** Hypothetical trials.
- **Assumptions:** strength and duration of persistent noise
- **What the checks show:** The bias remains in most of 80 settings and
  shrinks with waiting. Twelve months remove about 80% of it if noise
  lasts half a year, but only about a third if it lasts two years, and
  little if it lasts five.
- **Limits:** Nobody has measured how long such noise lasts in these
  patients. No waiting time is recommended. The treatment effect itself
  stays unbiased.

| Check | Counted / shown | Holds in | Lowest | Highest |
|:---|:---|:---|:---|:---|
| Screening gap | 80 / 80 | 75 of 80 | -48.275, runin_12, 1 months, 75% persistent over 0.5 years | -1.326, severity, 12 months, 25% persistent over 0.5 years |
