# Forecasting visual fields with frequentist models


**Who these results describe.** People with abnormal visual fields
tested in one academic eye department. Diagnosis and treatment are not
recorded, so they are not called glaucoma patients. “Patient” means a
record number after suspected repeats are set aside, not a verified
person. MTD is mean total deviation in dB; lower is worse.

## Main findings

- **The nested mixed model (M3) had the lowest error of the four planned
  models.** Its mean absolute error was 1.61 dB, against 1.70 for the
  eye’s own mean (M0) and 2.31 for a line through the eye’s own exams
  (M1).
- **The gain over M0 is small:** 0.10 (0.05 to 0.15) dB. The estimate is
  about the size of the plan’s 0.10 dB practical threshold, and the
  interval reaches well below it.
- **A line fitted to three exams of one eye forecasts badly.** It did
  worse than assuming no change.
- **M3’s 95% intervals have the right coverage on average (95.1%), but
  not in every group.** They are too wide for mild damage and too narrow
  for worse damage.
- **Short follow-up says little about one eye’s rate.** With 2 to 3
  years of follow-up, M3 attributes about 18% of the variance of
  observed slopes to real differences.
- **Three findings limit how far M3 can be trusted:** both eyes share
  good and bad test days, noise depends on the level of damage, and
  people with worse or worsening fields return sooner.
- **H1 may still fail in the protected run.** If the true gain were 0.10
  dB over both M0 and M1, the chance that *both* comparisons succeed
  would be only 8% to 10%, before adjustment for multiple tests.

## Data

| Set                                     | Patients |  Eyes |  Exams |
|:----------------------------------------|---------:|------:|-------:|
| Training exams (rate cohort)            |    1,423 | 2,486 | 12,992 |
| Main forecasts: 3 or more earlier exams |      752 | 1,301 |  3,974 |
| 4 or more earlier exams                 |      548 |   934 |  3,749 |
| 5 or more earlier exams                 |      370 |   623 |  3,118 |

Exams in the forecast rows are the *earlier* exams supplied to the
models. Each eye gives one forecast, 1 to 3 years after its landmark.
Fold assignment is by patient, in 10 folds.

## Synthetic checks

**Synthetic data, not patients.** 1,000 made-up studies per scenario,
with known true values.

| Scenario | True slope | Bias (MC error) | Empirical / model SE | 95% CI coverage (MC error) | Forecast interval coverage | Simplified fits | Failed |
|:---|---:|---:|---:|---:|---:|---:|---:|
| Base | -0.25 | -0.0018 (0.0009) | 0.0290 / 0.0285 | 93.9% (0.8) | 94.9% | 3.6% | 0 |
| High noise | -0.25 | -0.0009 (0.0013) | 0.0396 / 0.0397 | 94.3% (0.7) | 94.9% | 37.6% | 0 |
| Strong progression | -1.00 | -0.0013 (0.0009) | 0.0284 / 0.0285 | 95.6% (0.6) | 94.9% | 1.9% | 0 |
| No progression | 0.00 | 0.0002 (0.0009) | 0.0287 / 0.0286 | 95.3% (0.7) | 94.9% | 2.1% | 0 |
| Small variances | -0.25 | -0.0006 (0.0005) | 0.0163 / 0.0167 | 95.5% (0.7) | 95.0% | 86.0% | 0 |
| Few patients and visits | -0.25 | -0.0024 (0.0026) | 0.0812 / 0.0794 | 94.2% (0.7) | 94.6% | 71.4% | 0 |
| Noise grows with damage (wrong model) | -0.25 | -0.0007 (0.0010) | 0.0305 / 0.0302 | 95.3% (0.7) | 93.5% | 7.4% | 0 |
| Skewed slopes (wrong model) | -0.25 | -0.0013 (0.0009) | 0.0277 / 0.0286 | 95.4% (0.7) | 94.9% | 2.4% | 0 |

- **Slope recovery meets the criterion.** In the base scenario, bias is
  1.9 Monte Carlo standard errors, inside the limit of 2 but not by
  much. It equals 0.0018 dB/year, which is negligible.
- **Forecasts for new patients behave as the formula says.** M3’s error
  in the base scenario is 1.310 dB, against 1.307 for a forecaster that
  knows the true parameters.
- **Small variances are hard to estimate.** The between-eye slope SD was
  estimated as exactly zero in 77% of studies when it was truly 0.03.
  Intervals for one eye’s *true slope* then cover only 68%, although
  intervals for its next exam stay correct.
- **Noise that grows with damage** lowers forecast interval coverage to
  93.5%.

## Independent implementations

| Quantity | lme4 | nlme | Python | Largest difference, patients | Largest difference, synthetic |
|:---|---:|---:|---:|---:|---:|
| Mean slope (dB/year) | -0.13981 | -0.13981 | -0.13981 | 7.3e-08 | 6.2e-09 |
| Patient slope SD | 0.43271 | 0.43271 | 0.43271 | 1.4e-06 | 1.2e-06 |
| Eye slope SD | 0.18314 | 0.18314 | 0.18314 | 3.6e-07 | 6.9e-07 |
| Residual SD (dB) | 1.81900 | 1.81900 | 1.81900 | 1.0e-06 | 4.1e-07 |
| Its standard error | 0.01648 | 0.01648 | 0.01648 | 2.9e-08 | 4.3e-08 |
| REML log-likelihood | -31681.10000 | -31681.10000 | -31681.10000 | 1.4e-08 | 1.4e-08 |

All three fit the same model by REML. The mean slope agrees far more
closely than the target of 0.01 dB/year. A separate Python calculation
repeated every M2 and M3 forecast from the same parameters. The largest
difference was 3e-14 dB.

## Forecast error

| Model | MAE | RMSE | Bias | CRPS |
|:---|---:|---:|---:|---:|
| M0 mean of history | 1.70 (1.58 to 1.83) | 2.61 (2.37 to 2.86) | 0.49 (0.32 to 0.65) | 1.30 (1.20 to 1.41) |
| M1 line per eye | 2.31 (2.15 to 2.49) | 3.52 (3.21 to 3.83) | 0.21 (-0.01 to 0.43) | 1.77 (1.65 to 1.90) |
| M2 common slope | 1.77 (1.65 to 1.89) | 2.57 (2.35 to 2.81) | -0.04 (-0.21 to 0.12) | 1.32 (1.24 to 1.42) |
| M3 nested mixed model | 1.61 (1.50 to 1.72) | 2.43 (2.21 to 2.68) | 0.08 (-0.08 to 0.24) | 1.24 (1.16 to 1.33) |
| M7 curved time | 1.61 (1.50 to 1.73) | 2.44 (2.21 to 2.68) | 0.10 (-0.05 to 0.26) | 1.24 (1.16 to 1.33) |

752 patients, 1,301 eyes. All values in dB with 95% intervals from
10,000 resamples of patients. Bias is predicted minus observed.
Intervals hold the fitted models fixed.

![](../results/phase2/figures/forecast_error.png)

| M3 compared with | Gain in MAE | SD across patients | Gain in CRPS |
|:---|---:|---:|---:|
| M0 mean of history | 0.096 (0.048 to 0.146) | 0.69 | 0.062 (0.025 to 0.103) |
| M1 line per eye | 0.706 (0.579 to 0.839) | 1.83 | 0.530 (0.434 to 0.633) |
| M2 common slope | 0.157 (0.114 to 0.203) | 0.63 | 0.086 (0.055 to 0.119) |
| M7 curved time | 0.001 (-0.005 to 0.008) | 0.09 | 0.001 (-0.002 to 0.004) |
| M3 without the patient’s history | 3.163 (2.926 to 3.408) | 3.46 | 2.123 (1.944 to 2.305) |

- **Curved time (M7) adds nothing** to these forecasts.
- **The patient’s own history is what matters.** Without it, the error
  is 4.77 dB.
- **The other eye did not help.** Adding its earlier exams changed the
  error by 0.019 dB (gain -0.019 (-0.039 to 0.000)), so if anything it
  hurt. [Assumptions](#assumptions) gives a likely reason.
- **Fold assignment hardly matters.** Across five assignments, the gain
  over M0 ran from 0.095 to 0.097 dB.
- **Suspected repeated people do not drive the result.** With all of
  their record numbers removed (744 patients left), the gain over M0 is
  0.098 (0.050 to 0.148) dB.

## Interval coverage

| Model | 50% | 80% | 95% | Mean 95% width (dB) | 95%, own variance | Median width, own variance (dB) |
|:---|---:|---:|---:|---:|---:|---:|
| M0 mean of history | 59% | 82% | 90.8% | 8.0 | 90.8% | 9.6 |
| M1 line per eye | 64% | 83% | 92.9% | 12.1 | 94.1% | 34.6 |
| M2 common slope | 63% | 86% | 94.5% | 9.7 |  |  |
| M3 nested mixed model | 67% | 87% | 95.1% | 9.4 |  |  |
| M7 curved time | 66% | 87% | 94.9% | 9.4 |  |  |

M3’s middle intervals are too wide: the 50% interval holds 67% of
outcomes. Its 95% interval is right on average because a few very large
errors balance many small ones. These intervals include test noise and
uncertainty about the patient. They treat the population parameters as
known. Adding uncertainty in the fixed effects changes 95% coverage by
0.0 percentage points. Uncertainty in the variances is not included.

“Own variance” uses only the eye’s own scatter. With three exams, that
makes M1’s interval about 35 dB wide, which is of no practical use.

![](../results/phase2/figures/forecast_calibration.png)

## Results by situation

| By                | Group      | Patients | M0 MAE | M1 MAE | M3 MAE | M3 95% coverage |
|:------------------|:-----------|---------:|-------:|-------:|-------:|----------------:|
| horizon (years)   | 1 to 1.5   |      431 |   1.50 |   2.01 |   1.46 |             96% |
| horizon (years)   | 1.5 to 2   |      191 |   1.88 |   2.65 |   1.76 |             93% |
| horizon (years)   | 2 to 3     |      156 |   2.11 |   2.86 |   1.90 |             94% |
| baseline MTD (dB) | -40 to -12 |      168 |   2.47 |   3.21 |   2.21 |             90% |
| baseline MTD (dB) | -12 to -6  |      264 |   2.36 |   3.11 |   2.21 |             90% |
| baseline MTD (dB) | -6 to -2   |      527 |   1.28 |   1.79 |   1.24 |             98% |
| exams in history  | 3          |      724 |   1.71 |   2.28 |   1.61 |             95% |
| exams in history  | 4 or more  |       36 |   1.46 |   3.03 |   1.46 |             97% |
| years of history  | 1 to 2     |      271 |   1.75 |   2.72 |   1.69 |             95% |
| years of history  | 2 to 3     |      283 |   1.50 |   2.25 |   1.50 |             97% |
| years of history  | 3 to 20    |      232 |   1.93 |   1.96 |   1.67 |             94% |

Error grows with the forecast horizon and is much larger when early
damage is worse than −6 dB. A patient can appear in two groups, once for
each eye.

![](../results/phase2/figures/forecast_subgroups.png)

## Does more history help?

These are secondary analyses. The three designs answer different
questions.

| Design | Held fixed | Exams | Patients | Median landmark (years) | Median horizon (years) | M0 | M1 | M3 |
|:---|:---|:---|---:|---:|---:|---:|---:|---:|
| each rule’s own eyes | nothing | at least 3 | 752 | 2.3 | 1.4 | 1.70 | 2.31 | 1.61 |
| each rule’s own eyes | nothing | at least 4 | 548 | 3.5 | 1.2 | 1.57 | 2.02 | 1.48 |
| each rule’s own eyes | nothing | at least 5 | 370 | 4.9 | 1.2 | 1.71 | 1.83 | 1.50 |
| eyes present under all three rules | eyes | at least 3 | 298 | 2.3 | 1.4 | 1.75 | 2.26 | 1.67 |
| eyes present under all three rules | eyes | at least 4 | 298 | 3.3 | 1.3 | 1.57 | 2.16 | 1.53 |
| eyes present under all three rules | eyes | at least 5 | 298 | 4.5 | 1.2 | 1.68 | 1.84 | 1.48 |
| last 3, 4 or 5 exams only | eyes, landmark, target, horizon | last 3 | 370 | 4.9 | 1.2 | 1.58 | 2.61 | 1.47 |
| last 3, 4 or 5 exams only | eyes, landmark, target, horizon | last 4 | 370 | 4.9 | 1.2 | 1.65 | 2.02 | 1.49 |
| last 3, 4 or 5 exams only | eyes, landmark, target, horizon | last 5 | 370 | 4.9 | 1.2 | 1.71 | 1.83 | 1.50 |

- In the first two designs, landmarks, target dates and horizons all
  move, so differences between rows are not the effect of extra exams.
- Only the third design isolates extra exams. Going from the last 3
  exams to the last 5 cut M1’s error by 0.78 (0.44 to 1.27) dB.
- **M3 gained nothing from the older exams:** -0.024 (-0.053 to 0.005)
  dB. If M3 were right, more exams should help. Possible reasons are
  that eyes do not follow one straight line for years, or that errors in
  nearby exams are related. These data do not separate the two.

![](../results/phase2/figures/history_length.png)

## H1 power

H1 needs M3 to beat **both** M0 and M1. It is tested once, on 323
protected patients.

| Quantity                                | Estimate (95% interval) |
|:----------------------------------------|------------------------:|
| SD of loss difference, M0 minus M3 (dB) |     0.69 (0.57 to 0.82) |
| SD of loss difference, M1 minus M3 (dB) |     1.83 (1.59 to 2.08) |
| Correlation                             |  -0.27 (-0.37 to -0.17) |

| Threshold | Method | M3 beats M0 | M3 beats M1 | Both: H1 succeeds |
|:---|:---|---:|---:|---:|
| 0.05, unadjusted | Bivariate normal | 74% | 16% | 9.8% |
| 0.025, second Holm step | Bivariate normal | 64% | 10% | 4.6% |
| 0.0167, strictest Holm step | Bivariate normal | 58% | 8% | 3.0% |
| 0.05, unadjusted | Resampled patients | 77% | 14% | 8.1% |
| 0.025, second Holm step | Resampled patients | 67% | 8% | 3.4% |
| 0.0167, strictest Holm step | Resampled patients | 61% | 5% | 1.9% |

Assuming a true gain of exactly 0.10 dB over each comparator

| Threshold                   | M3 beats M0 | M3 beats M1 | Both: H1 succeeds |
|:----------------------------|------------:|------------:|------------------:|
| 0.05, unadjusted            |         74% |        100% |               74% |
| 0.025, second Holm step     |         62% |        100% |               62% |
| 0.0167, strictest Holm step |         56% |        100% |               56% |

Assuming the gains seen in cross-validation. Optimistic, because these
estimates come from the same data

- The two comparisons are negatively correlated, so joint power is well
  below either single power.
- The M1 comparison is noisy because M1 sometimes misses by many dB. A
  gain of only 0.10 dB over M1 would rarely be detected. The observed
  gain over M1 is about seven times larger, so M0 is the comparison that
  decides H1.
- These figures assume that protected patients resemble development
  patients and that the models are fixed. The test set, the threshold
  and the significance level are unchanged.

![](../results/phase2/figures/loss_differences.png)

## Population parameters

| Parameter                       |   Estimate (95% interval) |
|:--------------------------------|--------------------------:|
| Level at first exam (dB)        | -6.937 (-7.201 to -6.701) |
| Mean slope (dB/year)            | -0.140 (-0.174 to -0.101) |
| Patient level SD (dB)           |    4.020 (3.663 to 4.335) |
| Patient slope SD (dB/year)      |    0.433 (0.364 to 0.513) |
| Patient level-slope correlation |   0.007 (-0.148 to 0.160) |
| Eye level SD (dB)               |    3.627 (3.354 to 3.919) |
| Eye slope SD (dB/year)          |    0.183 (0.121 to 0.245) |
| Eye level-slope correlation     |   0.117 (-0.134 to 0.380) |
| Residual SD (dB)                |    1.819 (1.735 to 1.915) |

M3 fitted to 1,423 development patients. Intervals come from refitting
on 500 resamples of patients. 0 refits failed and 0 were singular.

These describe a clinic population under unrecorded care. **They are not
untreated natural history, and they say nothing about treatment.** The
same numbers, with covariances and visit spacing, are in
`results/phase2/trial_simulation_parameters.json` for later simulation
work.

**Convergence.** 130 cross-validation fits and 3 full fits ran. All
converged at the first attempt with the full structure. None was
singular, simplified or failed.

## How far can one eye’s slope be trusted?

Three different things are compared. *Observed* slopes are least-squares
lines. *Model* slopes come from M3, which pulls uncertain eyes towards
the average. *True* slopes exist only in synthetic data.

| By | Group | Eyes | Observed slope SD | Model slope SD | Typical standard error | Reliability under M3 | Observed below -1 dB/year | Model below -1 dB/year |
|:---|:---|---:|---:|---:|---:|---:|---:|---:|
| Exams | 3 | 752 | 1.73 | 0.29 | 1.11 | 15% | 12.8% | 0.7% |
| Exams | 4 | 553 | 1.30 | 0.39 | 0.70 | 31% | 11.4% | 1.3% |
| Exams | 5 | 361 | 0.77 | 0.37 | 0.52 | 45% | 11.4% | 3.3% |
| Exams | 6-7 | 437 | 0.73 | 0.35 | 0.38 | 61% | 6.6% | 1.6% |
| Exams | 8-10 | 232 | 0.45 | 0.32 | 0.16 | 90% | 3.9% | 2.2% |
| Exams | \>10 | 151 | 0.39 | 0.33 | 0.10 | 95% | 6.0% | 3.3% |
| Years of follow-up | 1-2 | 359 | 2.48 | 0.29 | 1.56 | 8% | 18.7% | 0.8% |
| Years of follow-up | 2-3 | 416 | 1.34 | 0.32 | 1.01 | 18% | 14.7% | 0.5% |
| Years of follow-up | 3-5 | 737 | 0.83 | 0.37 | 0.59 | 39% | 10.3% | 2.0% |
| Years of follow-up | 5-8 | 405 | 0.57 | 0.37 | 0.38 | 60% | 5.7% | 2.2% |
| Years of follow-up | \>8 | 569 | 0.39 | 0.32 | 0.16 | 90% | 3.5% | 2.1% |

- **Agreement between halves.** Slopes from odd and even exams of the
  same eye had a rank correlation of 0.49 (0.42 to 0.55) with 6 or more
  exams, and 0.76 (0.67 to 0.83) with 10 or more. Each half has only
  half of the exams, so this understates the reliability of the full
  series. Shared visit effects could raise it.
- **Pooling reduces error overall but hides the fastest eyes.**
  *Synthetic data:* among the 5% of eyes that truly declined fastest,
  the true mean slope was -0.92 dB/year and M3’s mean was -0.56. With
  skewed slopes the gap was wider: -1.08 against -0.62.
- Reliability assumes M3 is right.
  `results/phase2/slope_reliability_design.csv` shows how it changes
  with exams, follow-up, noise and slope spread.

![](../results/phase2/figures/slope_reliability.png)

## Assumptions

| Pair of residuals | Pairs | Observed | Expected if M3 were true |
|:---|---:|---:|---:|
| two eyes, same day | 5,416 | 0.36 | -0.06 (-0.08 to -0.03) |
| neighbouring exams under 1 year apart, eyes with 6+ exams | 2,379 | -0.05 | -0.20 (-0.23 to -0.16) |
| neighbouring exams 1 to 2 years apart, eyes with 6+ exams | 2,756 | -0.04 | -0.21 (-0.24 to -0.17) |

| Assumption | Finding | Challenged? |
|----|----|----|
| Equal noise at every level | Residual SD is 0.85 dB near normal and 2.34 dB between −24 and −18 dB. It falls again below −24 dB, near the floor of the scale | **Yes** |
| Normal noise | Heavy tails: excess kurtosis 10.8, skewness -0.9 | **Yes** |
| The two eyes’ noise is independent | Same-day residuals correlate at 0.36 | **Yes** |
| Neighbouring exams’ noise is independent | More alike than M3 allows | **Yes** |
| Normal slopes | Observed slopes of well-followed eyes have skewness -1.2, towards fast decline | **Yes**, but noise contributes too |
| Normal levels | Skewed towards severe damage, partly because eyes were selected for abnormal fields | **Yes** |
| No learning | First exams sit 0.17 dB below the fitted line | Possible. Selecting eyes on their first two exams would also cause this |
| Visit timing carries no extra information | See the next section | Possible |

**Why this matters.** If both eyes have a bad day together, M3 mistakes
the shared bad day for information about the patient. That is a likely
reason why adding the other eye did not help. This check was added after
the results were seen, so it is a lead and not a finding. The plan
already covers noise that varies with level, skewed slopes and visit
effects (M4 to M6, R4).

![](../results/phase2/figures/residual_diagnostics.png)

![](../results/phase2/figures/random_effects.png)

## Visit timing

| Known at the exam | Ratio of waiting time (95% interval) |
|:---|---:|
| Last MTD, 5 dB better | 1.07 (1.05 to 1.09) |
| Change since the previous exam, 5 dB better | 1.16 (1.11 to 1.22) |
| Previous wait, 2.7 times longer | 1.40 (1.29 to 1.51) |

8,179 waits, 1,483 patients, standard errors clustered by patient.

- **People with worse or worsening fields came back sooner.** A drop of
  5 dB since the previous exam went with a wait about 14% shorter, and a
  level 5 dB worse with one about 6% shorter.
- **There was no clear link with whether any later exam exists:** -1.6
  percentage points per 5 dB of change (-3.7 to 0.4).
- This is an association. It does not show why people returned sooner.
  Clinicians confirming a suspicious field is one explanation.
- **Consequence.** Under the rule fixed beforehand, visit timing counts
  as possibly informative. M3’s slopes may be biased by it, and
  weighting by visit intensity goes into robustness analysis R3. A
  likelihood model such as M3 remains valid if timing depends only on
  fields already in the data and M3 is otherwise right. The checks above
  show that it is not entirely right.

## Limits

1.  These are development results. H1 is neither confirmed nor rejected.
2.  One clinic, with no diagnosis, treatment, pressure or test strategy
    recorded.
3.  Forecasts are scored only for people who returned 1 to 3 years
    later.
4.  Bootstrap intervals do not include refitting the models.
5.  Suspected repeated people are inferred from identical exams and are
    not confirmed by the dataset’s authors. Others may remain.
6.  No threshold here is clinically validated, and nothing here is for
    clinical use.

## Where the numbers come from

Every number is read from `results/phase2/`. Run: commit 5092eaa, plan
1.0, specification 2.1, split 7cee8496f378, R version 4.6.2
(2026-10-29), lme4 2.1.0, Python 3.13.18. Seeds, data checksums and
package versions are in `results/phase2/manifest.json`.
