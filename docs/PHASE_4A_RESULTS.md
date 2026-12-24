# Baseline RNFL and later visual field change in GRAPE


> **What this is.** The association between **one baseline** RNFL
> measurement and later change of **mean sensitivity** (dB) in 128
> people with open-angle glaucoma. It is not causal. No repeated OCT was
> analysed, because GRAPE has none. Mean sensitivity is not MD.

**Unit of every estimate below:** dB/year of mean sensitivity (Octopus
900, G1, 59 locations) for each 10 µm of thicker baseline RNFL (Cirrus).
**Positive means that eyes with thicker RNFL lose sensitivity more
slowly.** Intervals are 95% percentile intervals from a patient-level
bootstrap.

## Main result: three estimands together

| Estimand | Estimate | 95% interval | Bootstrap SE | Model SE |
|:---|---:|---:|---:|---:|
| Equal **true** baseline (β\*, primary) | +0.178 | +0.063 to +0.307 | 0.063 |  |
| Equal age and IOP only (b3) | +0.067 | -0.021 to +0.161 | 0.046 | 0.050 |
| Later exams, equal **observed** baseline | +0.140 | +0.028 to +0.252 | 0.057 | 0.064 |
| Supplement: no adjustment | +0.066 | -0.013 to +0.151 | 0.042 |  |

128 patients, 237 eyes, 1,021 exams; 10,000 resamples.

![](../results/phase4a/figures/estimands.png)

| Check                                  |                    Result |
|:---------------------------------------|--------------------------:|
| β\* minus the later-exams estimate     | +0.038 (-0.058 to +0.148) |
| SE of β\*                              |                     0.063 |
| Signs differ                           |                        no |
| More than one SE apart                 |                        no |
| **Dependent on the adjustment method** |                        no |

**Stability.** The plan calls an estimate unstable when more than 5% of
refits fail or are singular.

| Analysis | Model | Structure | Estimate singular | Resamples | Failed | Singular | Unstable |
|:---|:---|:---|---:|---:|---:|---:|---:|
| Main | all exams | full | no | 10,000 | 0.00% | 28.6% | yes |
| Main | later exams | full | yes | 10,000 | 0.00% | 89.5% | yes |
| RNFL above 60 µm | all exams | full | yes | 2,000 | 0.00% | 81.0% | yes |
| RNFL above 60 µm | later exams | full | yes | 2,000 | 0.00% | 93.5% | yes |
| Angle closure added | all exams | full | no | 2,000 | 0.00% | 28.1% | yes |
| Angle closure added | later exams | full | yes | 2,000 | 0.00% | 90.3% | yes |
| 10% or fewer unseen | all exams | full | no | 2,000 | 0.00% | 27.9% | yes |
| 10% or fewer unseen | later exams | full | yes | 2,000 | 0.00% | 84.8% | yes |
| Not seen as −5 dB | all exams | full | no | 2,000 | 0.00% | 32.2% | yes |
| Not seen as −5 dB | later exams | full | yes | 2,000 | 0.00% | 89.9% | yes |
| Two-exam baseline | all exams | full | no | 2,000 | 0.00% | 28.5% | yes |
| Two-exam baseline | later exams | full | yes | 2,000 | 0.15% | 68.2% | yes |
| E2, all open-angle eyes | all exams | full | no | 2,000 | 0.00% | 24.3% | yes |
| E2, all open-angle eyes | later exams | full | yes | 2,000 | 0.00% | 89.7% | yes |
| E2, main cohort | all exams | full | no | 2,000 | 0.00% | 22.5% | yes |
| E2, main cohort | later exams | full | yes | 2,000 | 0.00% | 90.5% | yes |

![](../results/phase4a/figures/slope_by_rnfl.png)

### Reading it

- **At equal baseline sensitivity, eyes with thinner RNFL lost
  sensitivity faster.** Both adjusted estimates say so, and their
  intervals exclude zero.
- **Without that adjustment the evidence is inconclusive.** The interval
  for b3 includes zero. That is not evidence of no association.
- **The adjustment carries much of the primary estimate.** β\* = b3 − γ
  × b1 = +0.067 − (-0.058 × +1.90) = +0.178. Eyes with thicker RNFL
  start at a higher sensitivity, and in this model eyes that start
  higher decline faster. Adjusting for that raises the estimate.
- **Precision is low.** The primary interval runs from below to well
  above the reference size of 0.10, so the size of the association is
  not settled.
- **Both adjusted estimates carry the plan’s “unstable” label.**
  Singular refits were expected at this sample size and stay in the
  intervals.

## Cohort

| Step                                                   | Patients | Eyes | Exams |
|:-------------------------------------------------------|---------:|-----:|------:|
| All eyes with follow-up in GRAPE                       |      144 |  263 |       |
| Open-angle category                                    |      139 |  254 | 1,078 |
| of these, no baseline RNFL (left out of E1)            |       11 |   17 |       |
| Main cohort of E1                                      |      128 |  237 | 1,021 |
| Sensitivity: RNFL above 60 um                          |      115 |  201 |   864 |
| Sensitivity: angle-closure eyes added                  |      132 |  244 | 1,052 |
| Sensitivity: 10% or fewer unseen locations at baseline |      118 |  204 |   881 |

| Group | Measure | Mean | SD | Median (quartiles) |
|:---|:---|---:|---:|---:|
| main cohort (128 patients, 237 eyes) | RNFL (um) | 79.7 | 15.9 | 79.0 (68.0 to 92.0) |
| main cohort (128 patients, 237 eyes) | central corneal thickness (um) | 535.2 | 33.3 | 541.0 (517.0 to 555.0) |
| main cohort (128 patients, 237 eyes) | age (years) | 40.8 | 14.8 | 41.0 (28.0 to 52.0) |
| main cohort (128 patients, 237 eyes) | IOP (mmHg) | 17.4 | 4.7 | 17.0 (14.5 to 20.0) |
| main cohort (128 patients, 237 eyes) | mean sensitivity at the first exam (dB) | 20.9 | 5.7 | 22.6 (18.4 to 25.1) |
| main cohort (128 patients, 237 eyes) | unseen locations at the first exam (%) | 4.0 | 10.7 | 0.0 (0.0 to 0.0) |
| main cohort (128 patients, 237 eyes) | exams per eye | 4.3 | 1.3 | 4.0 (3.0 to 5.0) |
| main cohort (128 patients, 237 eyes) | follow-up (years) | 2.6 | 1.0 | 2.4 (1.8 to 3.4) |
| main cohort, RNFL 60 um or less (26 patients, 36 eyes) | RNFL (um) | 55.8 | 3.6 | 57.0 (53.0 to 58.2) |
| main cohort, RNFL 60 um or less (26 patients, 36 eyes) | central corneal thickness (um) | 531.1 | 30.6 | 538.0 (500.0 to 550.5) |
| main cohort, RNFL 60 um or less (26 patients, 36 eyes) | age (years) | 44.5 | 13.2 | 42.0 (37.0 to 57.2) |
| main cohort, RNFL 60 um or less (26 patients, 36 eyes) | IOP (mmHg) | 16.1 | 4.4 | 15.0 (13.5 to 18.5) |
| main cohort, RNFL 60 um or less (26 patients, 36 eyes) | mean sensitivity at the first exam (dB) | 14.8 | 6.3 | 14.4 (10.6 to 19.7) |
| main cohort, RNFL 60 um or less (26 patients, 36 eyes) | unseen locations at the first exam (%) | 14.0 | 19.3 | 5.1 (0.0 to 27.1) |
| main cohort, RNFL 60 um or less (26 patients, 36 eyes) | exams per eye | 4.4 | 1.5 | 4.0 (3.0 to 5.0) |
| main cohort, RNFL 60 um or less (26 patients, 36 eyes) | follow-up (years) | 2.7 | 1.0 | 2.6 (1.9 to 3.3) |
| open-angle, RNFL missing (11 patients, 17 eyes) | central corneal thickness (um) | 531.9 | 21.2 | 538.0 (517.0 to 546.0) |
| open-angle, RNFL missing (11 patients, 17 eyes) | age (years) | 42.4 | 16.6 | 35.0 (29.0 to 54.0) |
| open-angle, RNFL missing (11 patients, 17 eyes) | IOP (mmHg) | 18.9 | 10.6 | 16.5 (12.5 to 20.0) |
| open-angle, RNFL missing (11 patients, 17 eyes) | mean sensitivity at the first exam (dB) | 19.5 | 8.1 | 20.7 (14.0 to 26.2) |
| open-angle, RNFL missing (11 patients, 17 eyes) | unseen locations at the first exam (%) | 7.8 | 17.4 | 0.0 (0.0 to 1.7) |
| open-angle, RNFL missing (11 patients, 17 eyes) | exams per eye | 3.4 | 0.7 | 3.0 (3.0 to 3.0) |
| open-angle, RNFL missing (11 patients, 17 eyes) | follow-up (years) | 1.7 | 0.5 | 1.6 (1.3 to 2.2) |

**Missing, censored and never collected are different things.**

| Item | Status | Extent |
|:---|:---|:---|
| Baseline RNFL | missing | 17 of 254 open-angle eyes |
| Age, IOP, corneal thickness | complete | 0 of 254 eyes missing |
| Locations recorded as not seen | censored | 4.3% of locations at the first exam; counted as 0 dB in the mean |
| Blind-spot locations | excluded by design | 2 of 61 locations |
| RNFL after the first visit | never available | not in the dataset |
| Treatment during follow-up | never available | not in the dataset |

| Measure | Patients with two eyes | Correlation between the eyes |
|:---|---:|---:|
| RNFL | 109 | 0.70 |
| corneal thickness | 109 | 0.99 |
| IOP | 109 | 0.76 |
| mean sensitivity at the first exam | 109 | 0.59 |

![](../results/phase4a/figures/rnfl_distribution.png)

![](../results/phase4a/figures/structure_function.png)

| Baseline measure        | Eyes | Correlation with baseline mean sensitivity |
|:------------------------|-----:|-------------------------------------------:|
| RNFL, one value per eye |  237 |                                      +0.52 |
| age                     |  237 |                                      -0.22 |
| IOP                     |  237 |                                      +0.09 |

## Precision, worked out before fitting

![](../results/phase4a/figures/precision.png)

| Noise (dB) | Slope SD | Shared by the eyes | Follow-up | RNFL spread | SE of b3 | Interval width | 80% power from | Power at 0.10 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1.5 | 0.45 | 50% | ×1 | ×1 | 0.036 | 0.14 | 0.10 | 78% |
| 1.0 | 0.45 | 50% | ×1 | ×1 | 0.029 | 0.12 | 0.08 | 92% |
| 2.0 | 0.45 | 50% | ×1 | ×1 | 0.044 | 0.17 | 0.12 | 63% |
| 1.5 | 0.30 | 50% | ×1 | ×1 | 0.032 | 0.12 | 0.09 | 88% |
| 1.5 | 0.60 | 50% | ×1 | ×1 | 0.042 | 0.16 | 0.12 | 67% |
| 1.5 | 0.45 | 20% | ×1 | ×1 | 0.036 | 0.14 | 0.10 | 80% |
| 1.5 | 0.45 | 80% | ×1 | ×1 | 0.037 | 0.14 | 0.10 | 77% |
| 1.5 | 0.45 | 50% | ×0.5 | ×1 | 0.060 | 0.23 | 0.17 | 39% |
| 1.5 | 0.45 | 50% | ×1.5 | ×1 | 0.029 | 0.12 | 0.08 | 92% |
| 1.5 | 0.45 | 50% | ×2 | ×1 | 0.026 | 0.10 | 0.07 | 97% |
| 1.5 | 0.45 | 50% | ×1 | ×0.75 | 0.049 | 0.19 | 0.14 | 54% |
| 1.5 | 0.45 | 50% | ×1 | ×1.25 | 0.029 | 0.11 | 0.08 | 93% |
| 1.0 | 0.30 | 50% | ×1 | ×1 | 0.024 | 0.10 | 0.07 | 98% |
| 1.0 | 0.60 | 50% | ×1 | ×1 | 0.035 | 0.14 | 0.10 | 81% |
| 2.0 | 0.30 | 50% | ×1 | ×1 | 0.040 | 0.16 | 0.11 | 71% |
| 2.0 | 0.60 | 50% | ×1 | ×1 | 0.049 | 0.19 | 0.14 | 54% |

These are assumptions, not GRAPE estimates. They concern b3; the primary
estimand is less precise.

## Synthetic validation

Outcomes and RNFL are random numbers on GRAPE’s visit times. *Starred
scenarios break the model on purpose.*

![](../results/phase4a/figures/synthetic_recovery.png)

**Primary estimand β\*.**

Full structure, kept even when singular:

| Scenario | Data sets | Truth | Mean | Bias | MCSE | Bias / MCSE | Empirical SE | Failed | Singular |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Confounded (acceptance)** | 2,000 | +0.000 | +0.001 | +0.0011 | 0.0010 | +1.1 | 0.044 | 0 | 28.5% |
| Null | 2,000 | +0.000 | -0.001 | -0.0006 | 0.0010 | -0.6 | 0.045 | 0 | 14.6% |
| Positive | 2,000 | +0.100 | +0.100 | -0.0002 | 0.0010 | -0.2 | 0.045 | 0 | 19.0% |
| Negative | 2,000 | -0.100 | -0.100 | +0.0002 | 0.0010 | +0.2 | 0.046 | 0 | 20.4% |
| Strong structure-function link | 2,000 | +0.000 | +0.000 | +0.0001 | 0.0012 | +0.1 | 0.053 | 0 | 28.3% |
| High noise | 2,000 | +0.000 | +0.003 | +0.0027 | 0.0015 | +1.8 | 0.068 | 0 | 61.7% |
| Small slope variance | 2,000 | +0.000 | +0.003 | +0.0031 | 0.0008 | +4.0 | 0.035 | 0 | 81.9% |
| 1,024 patients | 300 | +0.000 | +0.000 | +0.0001 | 0.0008 | +0.1 | 0.015 | 0 | 0.7% |
| Noise grows with damage\* | 2,000 | +0.000 | -0.005 | -0.0051 | 0.0011 | -4.7 | 0.048 | 0 | 40.0% |
| Skewed slopes\* | 2,000 | +0.000 | +0.000 | +0.0002 | 0.0010 | +0.2 | 0.045 | 0 | 30.8% |
| RNFL floor\* | 2,000 | +0.100 | +0.104 | +0.0044 | 0.0010 | +4.2 | 0.047 | 0 | 27.1% |
| Missing RNFL | 2,000 | +0.100 | +0.101 | +0.0011 | 0.0010 | +1.1 | 0.047 | 0 | 32.0% |

After the plan’s simplification order:

| Scenario | Data sets | Truth | Mean | Bias | MCSE | Bias / MCSE | Empirical SE | Failed | Singular |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Confounded (acceptance)** | 2,000 | +0.000 | +0.019 | +0.0192 | 0.0012 | +16.5 | 0.052 | 0 | 0.0% |
| Null | 2,000 | +0.000 | +0.000 | +0.0000 | 0.0010 | +0.0 | 0.044 | 0 | 0.1% |
| Positive | 2,000 | +0.100 | +0.106 | +0.0065 | 0.0010 | +6.2 | 0.047 | 0 | 0.1% |
| Negative | 2,000 | -0.100 | -0.092 | +0.0078 | 0.0011 | +7.3 | 0.048 | 0 | 0.0% |
| Strong structure-function link | 2,000 | +0.000 | +0.029 | +0.0286 | 0.0016 | +18.0 | 0.071 | 0 | 0.0% |
| High noise | 2,000 | +0.000 | +0.049 | +0.0487 | 0.0016 | +30.9 | 0.071 | 0 | 1.2% |
| Small slope variance | 2,000 | +0.000 | +0.016 | +0.0161 | 0.0007 | +22.7 | 0.032 | 0 | 32.3% |
| 1,024 patients | 300 | +0.000 | +0.001 | +0.0006 | 0.0009 | +0.7 | 0.016 | 0 | 0.0% |
| Noise grows with damage\* | 2,000 | +0.000 | +0.024 | +0.0239 | 0.0013 | +18.3 | 0.058 | 0 | 0.1% |
| Skewed slopes\* | 2,000 | +0.000 | +0.020 | +0.0199 | 0.0012 | +16.3 | 0.054 | 0 | 0.0% |
| RNFL floor\* | 2,000 | +0.100 | +0.123 | +0.0229 | 0.0013 | +18.3 | 0.056 | 0 | 0.0% |
| Missing RNFL | 2,000 | +0.100 | +0.121 | +0.0210 | 0.0012 | +17.3 | 0.054 | 0 | 0.1% |

**b3 and later exams**, full structure, with coverage of ordinary
model-based 95% intervals:

| Scenario | Estimand | Truth | Bias | MCSE | Empirical SE | Mean model SE | Coverage |
|:---|:---|---:|---:|---:|---:|---:|---:|
| **Confounded (acceptance)** | b3 | +0.084 | +0.0018 | 0.0008 | 0.036 | 0.037 | 95.3% |
| **Confounded (acceptance)** | Later exams | +0.010 | +0.0050 | 0.0012 | 0.052 | 0.053 | 95.3% |
| Null | b3 | +0.000 | +0.0002 | 0.0009 | 0.039 | 0.037 | 94.2% |
| Null | Later exams | +0.000 | +0.0036 | 0.0013 | 0.056 | 0.055 | 94.3% |
| Positive | b3 | +0.151 | +0.0003 | 0.0008 | 0.037 | 0.037 | 95.3% |
| Positive | Later exams | +0.106 | +0.0037 | 0.0012 | 0.055 | 0.054 | 94.8% |
| Negative | b3 | -0.049 | +0.0005 | 0.0008 | 0.037 | 0.037 | 94.3% |
| Negative | Later exams | -0.094 | +0.0029 | 0.0012 | 0.055 | 0.054 | 94.8% |
| Strong structure-function link | b3 | +0.141 | +0.0003 | 0.0008 | 0.037 | 0.037 | 94.8% |
| Strong structure-function link | Later exams | +0.017 | +0.0043 | 0.0014 | 0.063 | 0.063 | 94.5% |
| High noise | b3 | +0.084 | +0.0015 | 0.0012 | 0.054 | 0.053 | 94.2% |
| High noise | Later exams | +0.024 | +0.0039 | 0.0018 | 0.079 | 0.079 | 94.8% |
| Small slope variance | b3 | +0.019 | +0.0006 | 0.0007 | 0.029 | 0.029 | 94.6% |
| Small slope variance | Later exams | +0.002 | +0.0004 | 0.0010 | 0.045 | 0.046 | 95.7% |
| 1,024 patients | b3 | +0.084 | +0.0003 | 0.0007 | 0.013 | 0.013 | 95.7% |
| 1,024 patients | Later exams | +0.010 | +0.0045 | 0.0010 | 0.018 | 0.018 | 94.7% |
| Noise grows with damage\* | b3 | +0.084 | -0.0010 | 0.0009 | 0.041 | 0.040 | 93.9% |
| Noise grows with damage\* | Later exams | +0.010 | +0.0021 | 0.0013 | 0.057 | 0.059 | 95.3% |
| Skewed slopes\* | b3 | +0.084 | +0.0002 | 0.0008 | 0.037 | 0.037 | 94.8% |
| Skewed slopes\* | Later exams | +0.010 | +0.0028 | 0.0012 | 0.052 | 0.053 | 94.8% |
| RNFL floor\* | b3 | +0.184 | +0.0093 | 0.0009 | 0.039 | 0.039 | 94.0% |
| RNFL floor\* | Later exams | +0.110 | +0.0073 | 0.0012 | 0.056 | 0.056 | 95.2% |
| Missing RNFL | b3 | +0.184 | -0.0017 | 0.0009 | 0.039 | 0.039 | 94.7% |
| Missing RNFL | Later exams | +0.110 | +0.0040 | 0.0013 | 0.057 | 0.055 | 94.0% |

The truth for later exams is an approximation. No pass rule applies to
it.

**Coverage of the patient-level bootstrap interval:**

| Scenario | Estimand | Data sets | Coverage | Mean width | Singular refits |
|:---|:---|---:|---:|---:|---:|
| Null | β\* | 250 | 93.2% ± 3.1 | 0.17 | 35.7% |
| Null | b3 | 250 | 95.6% ± 2.5 | 0.15 | 35.7% |
| Null | Later exams | 250 | 95.6% ± 2.5 | 0.21 | 72.5% |
| **Confounded (acceptance)** | β\* | 250 | 92.4% ± 3.3 | 0.17 | 51.4% |
| **Confounded (acceptance)** | b3 | 250 | 90.0% ± 3.7 | 0.14 | 51.4% |
| **Confounded (acceptance)** | Later exams | 250 | 96.4% ± 2.3 | 0.20 | 77.6% |

**Imputation**, on the same synthetic data sets with missing RNFL:

| Estimand    | Method         | Data sets |    Bias |   MCSE | Empirical SE |
|:------------|:---------------|----------:|--------:|-------:|-------------:|
| β\*         | Complete cases |       200 | +0.0041 | 0.0032 |        0.046 |
| β\*         | Imputed        |       200 | +0.0036 | 0.0031 |        0.045 |
| b3          | Complete cases |       200 | -0.0004 | 0.0028 |        0.039 |
| b3          | Imputed        |       200 | +0.0019 | 0.0027 |        0.038 |
| Later exams | Complete cases |       200 | +0.0056 | 0.0038 |        0.053 |
| Later exams | Imputed        |       200 | +0.0053 | 0.0036 |        0.051 |

**Post hoc check with settings like the GRAPE fit.** Added after the
results, because the fitted link between baseline level and slope is
negative and slopes vary more than any planned scenario assumed. It
decides nothing.

| Scenario | Estimand | Truth | Mean | Bias | MCSE | Empirical SE | Singular |
|:---|:---|---:|---:|---:|---:|---:|---:|
| Like GRAPE, association 0.18 | β\* | +0.180 | +0.184 | +0.0037 | 0.0018 | 0.057 | 0.1% |
| Like GRAPE, association 0.18 | b3 | +0.069 | +0.071 | +0.0023 | 0.0016 | 0.049 | 0.1% |
| Like GRAPE, association 0.18 | Later exams | +0.170 | +0.185 | +0.0153 | 0.0022 | 0.068 | 24.2% |
| Like GRAPE, no association | β\* | +0.000 | -0.002 | -0.0024 | 0.0019 | 0.061 | 0.3% |
| Like GRAPE, no association | b3 | -0.111 | -0.111 | +0.0000 | 0.0017 | 0.053 | 0.3% |
| Like GRAPE, no association | Later exams | -0.010 | +0.001 | +0.0112 | 0.0023 | 0.074 | 27.2% |
| The same, heavy-tailed noise | β\* | +0.000 | +0.004 | +0.0042 | 0.0019 | 0.060 | 0.2% |
| The same, heavy-tailed noise | b3 | -0.111 | -0.108 | +0.0035 | 0.0017 | 0.052 | 0.2% |
| The same, heavy-tailed noise | Later exams | -0.010 | +0.005 | +0.0150 | 0.0023 | 0.072 | 28.9% |

The method does not create a positive β\* when there is none. For later
exams, the “truth” is the approximate formula, and the estimates sit
about 0.01 to 0.015 above it.

## Sensitivity analyses

**RNFL floor**, limit fixed in the plan:

| Analysis | Patients / eyes | Equal true baseline | Equal age and IOP | Later exams |
|:---|---:|---:|---:|---:|
| All RNFL values | 128 / 237 | +0.178 (+0.063 to +0.307) | +0.067 (-0.021 to +0.161) | +0.140 (+0.028 to +0.252) |
| Above 60 µm | 115 / 201 | +0.172 (+0.037 to +0.285) | +0.071 (-0.071 to +0.172) | +0.176 (+0.034 to +0.309) |

![](../results/phase4a/figures/floor_sensitivity.png)

**Cohort, unseen locations and baseline definition:**

| Analysis | Patients / eyes | Equal true baseline | Equal age and IOP | Later exams |
|:---|---:|---:|---:|---:|
| Main | 128 / 237 | +0.178 (+0.063 to +0.307) | +0.067 (-0.021 to +0.161) | +0.140 (+0.028 to +0.252) |
| Angle-closure eyes added | 132 / 244 | +0.182 (+0.065 to +0.312) | +0.070 (-0.019 to +0.163) | +0.144 (+0.036 to +0.259) |
| Not seen counted as −5 dB | 128 / 237 | +0.183 (+0.062 to +0.331) | +0.071 (-0.022 to +0.182) | +0.140 (+0.029 to +0.256) |
| 10% or fewer unseen at baseline | 118 / 204 | +0.176 (+0.060 to +0.324) | +0.081 (-0.026 to +0.220) | +0.125 (+0.011 to +0.266) |
| Baseline is the mean of two exams | 128 / 237 | +0.178 (+0.064 to +0.310) | +0.067 (-0.019 to +0.167) | +0.144 (+0.020 to +0.338) |

![](../results/phase4a/figures/cohort_sensitivity.png)

**Missing RNFL**, 20 imputed data sets of 254 eyes:

| Estimand | Imputed | Complete cases | Variance from missing data | Failed refits |
|:---|---:|---:|---:|---:|
| Equal **true** baseline (β\*, primary) | +0.179 (+0.054 to +0.305) | +0.178 (+0.063 to +0.307) | 1.8% | 0 |
| Equal age and IOP only (b3) | +0.070 (-0.021 to +0.162) | +0.067 (-0.021 to +0.161) | 1.8% | 0 |
| Later exams, equal **observed** baseline | +0.134 (+0.023 to +0.246) | +0.140 (+0.028 to +0.252) | 1.3% | 0 |

![](../results/phase4a/figures/missing_data.png)

**Every step of the plan’s simplification order.** Steps 1 to 3 remove
part or all of the link between baseline level and slope, so β\* moves
toward b3 by assumption.

| Step | b1 (dB per 10 µm) | γ (per year) | β\* | b3 | Later exams | Singular (all / later) |
|:---|---:|---:|---:|---:|---:|---:|
| 0 full | +1.90 | -0.058 | +0.178 | +0.067 | +0.140 | no / yes |
| 1 no eye correlation | +1.89 | -0.054 | +0.170 | +0.069 | +0.148 | no / no |
| 2 no patient correlation | +1.91 | +0.000 | +0.073 | +0.073 | +0.148 | no / no |
| 3 no eye slope | +1.92 | +0.000 | +0.085 | +0.085 | +0.157 | no / no |

## E2, exploratory: corneal thickness and IOP

Corneal thickness is per 30 µm, IOP per 5 mmHg. No hypothesis is
attached to these numbers, and intervals are not corrected for looking
at several.

| Analysis | Patients / eyes | Equal true baseline | Equal age and IOP | Later exams |
|:---|---:|---:|---:|---:|
| Corneal thickness, all open-angle eyes | 139 / 254 | +0.181 (+0.036 to +0.331) | +0.141 (-0.015 to +0.295) | +0.118 (-0.064 to +0.286) |
| Corneal thickness, main cohort | 128 / 237 | +0.168 (+0.015 to +0.324) | +0.120 (-0.037 to +0.274) | +0.110 (-0.083 to +0.277) |

| Analysis | Patients / eyes | Equal true baseline | Equal age and IOP | Later exams |
|:---|---:|---:|---:|---:|
| IOP, all open-angle eyes | 139 / 254 | -0.133 (-0.262 to +0.074) | -0.126 (-0.261 to +0.084) | -0.113 (-0.302 to +0.048) |
| IOP, main cohort | 128 / 237 | -0.086 (-0.269 to +0.137) | -0.061 (-0.254 to +0.140) | -0.112 (-0.334 to +0.101) |

## Fitted models

| Term                                |       All exams |     Later exams |
|:------------------------------------|----------------:|----------------:|
| Intercept (dB)                      | +20.877 (0.376) | +21.026 (0.184) |
| RNFL, per 10 µm (dB)                |  +1.902 (0.203) |  +0.280 (0.125) |
| Age, per 10 years (dB)              |  -0.866 (0.255) |  -0.243 (0.130) |
| IOP, per 5 mmHg (dB)                |  -0.528 (0.358) |  +0.056 (0.197) |
| Time (dB/year)                      |  -0.143 (0.088) |  -0.177 (0.098) |
| First-exam sensitivity (per dB)     |                 |  +0.870 (0.035) |
| RNFL × time                         |  +0.067 (0.050) |  +0.140 (0.064) |
| Age × time                          |  -0.023 (0.060) |  -0.021 (0.067) |
| IOP × time                          |  -0.034 (0.089) |  -0.102 (0.103) |
| First-exam sensitivity × time       |                 |  -0.044 (0.018) |
| Patient intercept SD                |           3.601 |           1.373 |
| Patient slope SD                    |           0.709 |           0.660 |
| Patient intercept-slope correlation |          -0.384 |          -0.470 |
| Eye intercept SD                    |           2.789 |           0.832 |
| Eye slope SD                        |           0.486 |           0.382 |
| Eye intercept-slope correlation     |          -0.171 |           1.000 |
| Residual SD (dB)                    |           1.461 |           1.411 |

Model-based standard errors in brackets. 16 fits were attempted for the
point estimates; 0 ended with a warning and 9 were singular.

| Analysis                | Model       | Step | Optimiser | Converged | Singular | Messages |
|:------------------------|:------------|:-----|:----------|:----------|:---------|:---------|
| Main                    | all exams   | full | bobyqa    | yes       | no       |          |
| Main                    | later exams | full | bobyqa    | yes       | yes      |          |
| RNFL above 60 µm        | all exams   | full | bobyqa    | yes       | yes      |          |
| RNFL above 60 µm        | later exams | full | bobyqa    | yes       | yes      |          |
| Angle closure added     | all exams   | full | bobyqa    | yes       | no       |          |
| Angle closure added     | later exams | full | bobyqa    | yes       | yes      |          |
| 10% or fewer unseen     | all exams   | full | bobyqa    | yes       | no       |          |
| 10% or fewer unseen     | later exams | full | bobyqa    | yes       | yes      |          |
| Not seen as −5 dB       | all exams   | full | bobyqa    | yes       | no       |          |
| Not seen as −5 dB       | later exams | full | bobyqa    | yes       | yes      |          |
| Two-exam baseline       | all exams   | full | bobyqa    | yes       | no       |          |
| Two-exam baseline       | later exams | full | bobyqa    | yes       | yes      |          |
| E2, all open-angle eyes | all exams   | full | bobyqa    | yes       | no       |          |
| E2, all open-angle eyes | later exams | full | bobyqa    | yes       | yes      |          |
| E2, main cohort         | all exams   | full | bobyqa    | yes       | no       |          |
| E2, main cohort         | later exams | full | bobyqa    | yes       | yes      |          |

## Diagnostics

![](../results/phase4a/figures/diagnostics.png)

| Baseline sensitivity (dB) | Patients | Eyes | Exams | Residual SD (dB) |
|:--------------------------|---------:|-----:|------:|-----------------:|
| 2 to 18.4                 |       45 |   60 |   256 |             1.50 |
| 18.6 to 22.8              |       51 |   61 |   257 |             1.11 |
| 22.9 to 25.1              |       46 |   58 |   254 |             1.00 |
| 25.1 to 29.7              |       39 |   58 |   254 |             1.09 |

| Quantity          |     N |    SD | Skewness | Excess kurtosis |
|:------------------|------:|------:|---------:|----------------:|
| residuals         | 1,021 | 1.192 |    +0.10 |           +5.14 |
| eye intercept     |   237 | 2.067 |    -0.68 |           +1.03 |
| eye slope         |   237 | 0.224 |    -1.68 |          +15.28 |
| patient intercept |   128 | 3.022 |    -0.69 |           +0.31 |
| patient slope     |   128 | 0.500 |    +0.12 |           +3.14 |

| Estimand | Estimate | Range when one patient is left out | Largest shift, in SEs | Patients whose removal changes the sign |
|:---|---:|---:|---:|---:|
| Equal **true** baseline (β\*, primary) | +0.178 | +0.153 to +0.189 | 0.41 | 0 |
| Equal age and IOP only (b3) | +0.067 | +0.053 to +0.079 | 0.30 | 0 |
| Later exams, equal **observed** baseline | +0.140 | +0.117 to +0.160 | 0.41 | 0 |

## Provenance

- Specification 1.1; analysis plan 1.0; structure rule: **full**.
- Gate: scenario confounded. Plan’s version: bias +0.0192, 16.5 MCSE,
  **failed**. Full structure: +0.0011, 1.1 MCSE, passed.
- Code that ran the validation: 8af2bdd (three parts, 165 minutes). Code
  that fitted GRAPE: 38ac6c0 (24 minutes).
- R version 4.6.2 (2026-10-29), lme4 2.1.0, Python 3.13.18.
- Protected UWHVF outcomes: not opened; this phase reads GRAPE only.
