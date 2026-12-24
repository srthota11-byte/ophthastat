# Can baseline age and visual field predict later progression?


> **What this is.** A regression that predicts how fast an eye’s visual
> field will change later, from age and the first two fields, in people
> seen at one clinic under **unrecorded care**. Prognostic research
> only. H3 is neither confirmed nor rejected here; that needs the
> protected run.

Intervals are 95% intervals from 10,000 resamples of whole patients.
Every score counts patients equally. **R²** is the share of squared
error removed, compared with predicting the training mean for everyone;
the plan calls 0.05 the smallest useful value.

## Main result

![](../results/phase5/figures/performance.png)

| Model             |          Out-of-sample R² |   Gain in MSE, (dB/year)² |
|:------------------|--------------------------:|--------------------------:|
| **H3 regression** | +0.038 (+0.004 to +0.075) | +0.015 (+0.002 to +0.029) |
| MTD only          | +0.004 (-0.007 to +0.014) | +0.001 (-0.003 to +0.005) |
| Ridge with curves | +0.041 (-0.004 to +0.087) | +0.016 (-0.001 to +0.034) |
| Gradient boosting | +0.056 (+0.015 to +0.097) | +0.022 (+0.006 to +0.040) |

| Model | MSE | RMSE | MAE | Bias (predicted − observed) |
|:---|---:|---:|---:|---:|
| Training mean (comparator) | 0.394 (0.300 to 0.505) | 0.628 (0.548 to 0.710) | 0.413 (0.375 to 0.453) | -0.000 (-0.052 to 0.053) |
| **H3 regression** | 0.379 (0.285 to 0.489) | 0.616 (0.534 to 0.699) | 0.397 (0.360 to 0.437) | 0.006 (-0.045 to 0.058) |
| MTD only | 0.393 (0.298 to 0.503) | 0.627 (0.546 to 0.709) | 0.410 (0.372 to 0.450) | 0.008 (-0.044 to 0.060) |
| Ridge with curves | 0.378 (0.284 to 0.488) | 0.615 (0.533 to 0.698) | 0.393 (0.355 to 0.432) | 0.000 (-0.051 to 0.052) |
| Gradient boosting | 0.372 (0.281 to 0.477) | 0.610 (0.530 to 0.691) | 0.393 (0.356 to 0.431) | 0.001 (-0.050 to 0.052) |

**Is H3 better than the others?** R² of H3 minus R² of each, on the same
eyes:

| Model             |       H3 minus this model |
|:------------------|--------------------------:|
| MTD only          | +0.035 (+0.002 to +0.069) |
| Ridge with curves | -0.003 (-0.028 to +0.025) |
| Gradient boosting | -0.018 (-0.044 to +0.010) |

**Five fold assignments** (R² of each; the first is the main result):

| Model             | Folds 1 | Folds 2 | Folds 3 | Folds 4 | Folds 5 |
|:------------------|--------:|--------:|--------:|--------:|--------:|
| **H3 regression** |  +0.038 |  +0.042 |  +0.036 |  +0.038 |  +0.038 |
| MTD only          |  +0.004 |  +0.007 |  +0.005 |  +0.007 |  +0.007 |
| Ridge with curves |  +0.041 |  +0.054 |  +0.047 |  +0.019 |  +0.050 |
| Gradient boosting |  +0.056 |  +0.061 |  +0.043 |  +0.048 |  +0.046 |

## Calibration of the predicted slope

| Model             |  Calibration intercept | Calibration slope (ideal 1) |
|:------------------|-----------------------:|----------------------------:|
| **H3 regression** | -0.03 (-0.13 to +0.07) |      +0.91 (+0.52 to +1.31) |
| MTD only          | -0.06 (-0.40 to +0.30) |      +0.79 (-0.66 to +2.32) |
| Ridge with curves | -0.04 (-0.14 to +0.05) |      +0.84 (+0.45 to +1.22) |
| Gradient boosting | -0.01 (-0.10 to +0.07) |      +0.94 (+0.61 to +1.30) |

![](../results/phase5/figures/calibration.png)

**Prediction intervals.** Share of eyes inside, and width in dB/year:

| Model | 50% interval | 80% | 95% | Width of 95% |
|:---|---:|---:|---:|---:|
| **H3 regression** | 0.681 (0.644 to 0.717) | 0.879 (0.853 to 0.906) | 0.943 (0.923 to 0.962) | 2.370 (2.364 to 2.375) |
| MTD only | 0.686 (0.649 to 0.724) | 0.873 (0.846 to 0.899) | 0.945 (0.927 to 0.963) | 2.413 (2.407 to 2.418) |
| Ridge with curves | 0.696 (0.659 to 0.732) | 0.882 (0.856 to 0.907) | 0.945 (0.927 to 0.964) | 2.406 (2.399 to 2.413) |
| Gradient boosting | 0.682 (0.645 to 0.719) | 0.884 (0.859 to 0.909) | 0.947 (0.929 to 0.965) | 2.403 (2.397 to 2.409) |

## The model

`later slope = intercept + age + MTD + PSD + patient effect + error`,
fitted to all 456 development patients. Units: 10 years (from 60), 5 dB
of MTD (from −6), 3 dB of PSD (from 4).

| Term        | Estimate |    SE |     95% interval | Range over folds |
|:------------|---------:|------:|-----------------:|-----------------:|
| intercept   |   -0.230 | 0.026 | -0.280 to -0.180 | -0.240 to -0.218 |
| age         |   -0.094 | 0.021 | -0.135 to -0.054 | -0.105 to -0.086 |
| mtd         |   -0.018 | 0.033 | -0.083 to +0.048 | -0.032 to +0.023 |
| psd         |   -0.065 | 0.033 | -0.129 to +0.000 | -0.080 to -0.039 |
| patient_sd  |   +0.416 |       |                  | +0.388 to +0.428 |
| residual_sd |   +0.436 |       |                  | +0.375 to +0.451 |

| Data | Model | Fits | Second optimiser | Not converged | Patient variance zero |
|:---|:---|---:|---:|---:|---:|
| Development, all analyses | **H3 regression** | 121 | 0 | 0 | 0 |
| Development, all analyses | MTD only | 121 | 0 | 0 | 0 |
| Shuffled outcomes | **H3 regression** | 11,000 | 0 | 0 | 0 |
| Shuffled outcomes | MTD only | 11,000 | 0 | 0 | 0 |

These are associations under unrecorded care. None shows what would
happen if a predictor changed.

## The outcome

| Quantity | Value |
|:---|---:|
| patients | 456 |
| eyes | 769 |
| patients with two eyes | 313 |
| later exams | 4,857 |
| later exams per eye, median | 5 |
| years from first to last later exam, median | 5.213 |
| mean later slope, patients equal | -0.252 |
| mean later slope, eyes equal | -0.237 |
| SD of later slopes | 0.612 |
| later slope, 5th percentile | -1.166 |
| later slope, 25th percentile | -0.481 |
| later slope, 50th percentile | -0.164 |
| later slope, 75th percentile | 0.029 |
| later slope, 95th percentile | 0.578 |
| excess kurtosis of later slopes | 8.381 |
| correlation between a patient’s two eyes | 0.468 |
| fast eyes (below -1 dB/year) | 60 |
| patients with a fast eye | 53 |
| share fast, patients equal | 0.083 |
| share fast, eyes equal | 0.078 |
| share of comparator loss from the 5% of patients with the largest loss | 0.526 |

SD, kurtosis and percentiles count eyes equally.

## Fast progression (secondary)

An eye counts as fast when its observed later slope is below −1.0
dB/year. The label is as noisy as the slope.

| Model | AUROC | Average precision | Brier score | Brier gain over prevalence |
|:---|---:|---:|---:|---:|
| **H3 regression** | 0.650 (0.563 to 0.732) | 0.177 (0.115 to 0.271) | 0.075 (0.059 to 0.092) | 0.001 (-0.002 to 0.004) |
| MTD only | 0.615 (0.519 to 0.706) | 0.133 (0.090 to 0.199) | 0.077 (0.060 to 0.094) | -0.000 (-0.002 to 0.001) |
| Ridge with curves | 0.668 (0.573 to 0.755) | 0.213 (0.136 to 0.322) | 0.074 (0.059 to 0.091) | 0.002 (-0.002 to 0.007) |
| Gradient boosting | 0.713 (0.632 to 0.786) | 0.209 (0.135 to 0.331) | 0.074 (0.059 to 0.090) | 0.002 (-0.002 to 0.007) |
| Logistic, three predictors | 0.661 (0.576 to 0.739) | 0.194 (0.120 to 0.299) | 0.074 (0.057 to 0.092) | 0.003 (-0.001 to 0.006) |
| Logistic, MTD only | 0.672 (0.589 to 0.748) | 0.145 (0.101 to 0.215) | 0.076 (0.059 to 0.094) | 0.001 (-0.002 to 0.003) |

| Model | Calibration intercept (ideal 0) | Calibration slope (ideal 1) |
|:---|---:|---:|
| **H3 regression** | -0.33 (-0.65 to -0.06) | +1.18 (+0.37 to +2.16) |
| MTD only | -0.31 (-0.64 to -0.04) | +1.99 (-0.41 to +3.89) |
| Ridge with curves | -0.40 (-0.72 to -0.14) | +1.28 (+0.57 to +2.00) |
| Gradient boosting | -0.40 (-0.72 to -0.13) | +1.46 (+0.87 to +2.26) |
| Logistic, three predictors | +0.01 (-0.32 to +0.28) | +0.81 (+0.40 to +1.24) |
| Logistic, MTD only | +0.00 (-0.33 to +0.28) | +0.87 (+0.43 to +1.31) |

Prevalence, patients counted equally: 0.083 (0.061 to 0.106); this is
also the average precision of a useless rule. Brier score of the
training prevalence: 0.0765 (0.0582 to 0.0957).

| Model | Rule | Flagged | Sensitivity | Specificity | PPV | NPV |
|:---|:---|---:|---:|---:|---:|---:|
| **H3 regression** | risk 5% or more | 93% (90% to 95%) | 93% (87% to 99%) | 7% (5% to 10%) | 8% (6% to 11%) | 92% (86% to 98%) |
| **H3 regression** | risk 10% or more | 60% (56% to 64%) | 76% (64% to 87%) | 42% (37% to 46%) | 11% (7% to 14%) | 95% (92% to 97%) |
| **H3 regression** | risk 20% or more | 2% (1% to 3%) | 1% (0% to 5%) | 98% (97% to 99%) | 6% (0% to 18%) | 92% (89% to 94%) |
| **H3 regression** | riskiest quarter | 25% (21% to 28%) | 45% (31% to 59%) | 77% (73% to 81%) | 15% (10% to 21%) | 94% (92% to 96%) |
| Logistic, three predictors | risk 5% or more | 69% (65% to 73%) | 80% (69% to 90%) | 32% (28% to 36%) | 10% (7% to 13%) | 95% (92% to 97%) |
| Logistic, three predictors | risk 10% or more | 24% (20% to 27%) | 43% (29% to 58%) | 78% (74% to 82%) | 15% (10% to 21%) | 94% (91% to 96%) |
| Logistic, three predictors | risk 20% or more | 5% (4% to 7%) | 17% (7% to 28%) | 96% (94% to 97%) | 27% (12% to 42%) | 93% (91% to 95%) |
| Logistic, three predictors | riskiest quarter | 24% (21% to 28%) | 46% (32% to 60%) | 78% (74% to 81%) | 16% (10% to 22%) | 94% (92% to 96%) |
| Gradient boosting | risk 5% or more | 96% (95% to 98%) | 100% (100% to 100%) | 4% (2% to 6%) | 9% (6% to 11%) | 100% (100% to 100%) |
| Gradient boosting | risk 10% or more | 56% (52% to 61%) | 80% (69% to 90%) | 46% (41% to 50%) | 12% (9% to 15%) | 96% (94% to 98%) |
| Gradient boosting | risk 20% or more | 7% (5% to 10%) | 24% (12% to 36%) | 94% (92% to 96%) | 27% (14% to 40%) | 93% (91% to 95%) |
| Gradient boosting | riskiest quarter | 25% (21% to 29%) | 54% (39% to 68%) | 77% (73% to 81%) | 18% (12% to 24%) | 95% (93% to 97%) |

“Riskiest quarter” uses a cut-off from training patients. PPV: share of
flagged eyes that were fast. NPV: share of the others that were not. An
interval of “100% to 100%” only means that no fast eye was missed among
very few unflagged ones; it is not certainty.

## Decision curve (exploratory)

![](../results/phase5/figures/decision_curve.png)

| Threshold risk | Flag everyone | H3 | H3 minus the better default |
|---:|---:|---:|---:|
| 5% | +0.0351 (+0.0120 to +0.0593) | +0.0331 (+0.0107 to +0.0567) | -0.0020 (-0.0071 to +0.0022) |
| 10% | -0.0185 (-0.0429 to +0.0071) | +0.0040 (-0.0171 to +0.0264) | +0.0040 (-0.0171 to +0.0228) |
| 15% | -0.0784 (-0.1042 to -0.0513) | +0.0077 (-0.0072 to +0.0241) | +0.0077 (-0.0072 to +0.0241) |
| 20% | -0.1458 (-0.1732 to -0.1171) | -0.0036 (-0.0066 to -0.0005) | -0.0036 (-0.0066 to -0.0005) |
| 30% | -0.3095 (-0.3409 to -0.2766) | +0.0000 (+0.0000 to +0.0000) | +0.0000 (+0.0000 to +0.0000) |

Action: flag an eye as likely to progress fast, for example for closer
follow-up or trial screening. No agreed threshold or cost is known to
us, and the target is a noisy label. **This supports no clinical
recommendation.**

## Negative control

Whole patients swapped outcomes, and everything was run again, tuning
included.

![](../results/phase5/figures/negative_controls.png)

| Model | Measure | Shuffles | Mean | Monte Carlo SE | Middle 95% | No gain from chance | Real outcomes | Shuffles at or above real |
|:---|:---|---:|---:|---:|---:|---:|---:|---:|
| **H3 regression** | R² | 1,000 | -0.0047 | 0.0002 | -0.014 to 0.006 | passed | 0.038 | 0.0% |
| **H3 regression** | AUROC | 1,000 | 0.4561 | 0.0018 | 0.351 to 0.562 | passed | 0.650 | 0.0% |
| Gradient boosting | R² | 100 | -0.0033 | 0.0005 | -0.013 to 0.004 | passed | 0.056 | 0.0% |
| Gradient boosting | AUROC | 100 | 0.4281 | 0.0045 | 0.360 to 0.529 | passed | 0.713 | 0.0% |
| Logistic, three predictors | AUROC | 100 | 0.4561 | 0.0071 | 0.319 to 0.569 | passed | 0.661 | 0.0% |
| Logistic, MTD only | AUROC | 100 | 0.4267 | 0.0068 | 0.293 to 0.546 | passed | 0.672 | 0.0% |
| Ridge with curves | R² | 100 | -0.0017 | 0.0003 | -0.009 to 0.006 | passed | 0.041 | 0.0% |
| Ridge with curves | AUROC | 100 | 0.4262 | 0.0047 | 0.354 to 0.521 | passed | 0.668 | 0.0% |
| MTD only | R² | 1,000 | -0.0015 | 0.0001 | -0.006 to 0.005 | passed | 0.004 | 5.2% |
| MTD only | AUROC | 1,000 | 0.4336 | 0.0015 | 0.348 to 0.537 | passed | 0.615 | 0.0% |

A little below zero (R²) and below 0.5 (AUROC) is expected: when a fold
holds high values, its training mean is low.

## Synthetic validation

Made-up patients with known effects, on visit patterns like the
cohort’s. **Gate: passed**, before any real outcome was used.

![](../results/phase5/figures/synthetic.png)

| Scenario | Term | Data sets | Truth | Bias | Bias / Monte Carlo SE | Empirical SE | Model SE | Coverage |
|:---|:---|---:|---:|---:|---:|---:|---:|---:|
| No signal | age | 1,000 | -0.000 | -0.0007 | -0.9 | 0.024 | 0.024 | 94.9% |
| No signal | mtd | 1,000 | +0.000 | +0.0006 | +0.6 | 0.035 | 0.034 | 94.3% |
| No signal | psd | 1,000 | +0.000 | -0.0000 | -0.0 | 0.032 | 0.033 | 95.1% |
| Weak (5%) | age | 1,000 | -0.074 | +0.0007 | +0.9 | 0.024 | 0.024 | 94.9% |
| Weak (5%) | mtd | 1,000 | +0.074 | -0.0014 | -1.3 | 0.034 | 0.034 | 95.2% |
| Weak (5%) | psd | 1,000 | +0.037 | -0.0010 | -1.0 | 0.033 | 0.032 | 94.2% |
| Moderate (15%) | age | 1,000 | -0.129 | +0.0002 | +0.3 | 0.023 | 0.023 | 95.7% |
| Moderate (15%) | mtd | 1,000 | +0.129 | +0.0017 | +1.6 | 0.033 | 0.033 | 94.7% |
| Moderate (15%) | psd | 1,000 | +0.064 | +0.0005 | +0.5 | 0.032 | 0.032 | 94.8% |
| Strong (40%) | age | 1,000 | -0.211 | +0.0006 | +0.8 | 0.022 | 0.022 | 94.2% |
| Strong (40%) | mtd | 1,000 | +0.211 | -0.0000 | -0.0 | 0.031 | 0.031 | 95.2% |
| Strong (40%) | psd | 1,000 | +0.105 | +0.0004 | +0.4 | 0.030 | 0.030 | 94.6% |
| Moderate, rare fast progression | age | 1,000 | -0.129 | -0.0013 | -1.7 | 0.023 | 0.023 | 95.7% |
| Moderate, rare fast progression | mtd | 1,000 | +0.129 | -0.0007 | -0.7 | 0.032 | 0.033 | 96.0% |
| Moderate, rare fast progression | psd | 1,000 | +0.064 | +0.0002 | +0.1 | 0.033 | 0.032 | 92.9% |
| Moderate, noise grows with damage | age | 1,000 | -0.129 | -0.0017 | -2.3 | 0.024 | 0.024 | 95.4% |
| Moderate, noise grows with damage | mtd | 1,000 | +0.129 | -0.0009 | -0.5 | 0.061 | 0.035 | 77.1% |
| Moderate, noise grows with damage | psd | 1,000 | +0.064 | +0.0013 | +0.9 | 0.046 | 0.034 | 86.6% |
| Moderate, visits follow change | age | 1,000 | -0.129 | -0.0003 | -0.5 | 0.023 | 0.023 | 95.8% |
| Moderate, visits follow change | mtd | 1,000 | +0.129 | +0.0025 | +2.1 | 0.038 | 0.034 | 92.3% |
| Moderate, visits follow change | psd | 1,000 | +0.064 | +0.0010 | +0.9 | 0.035 | 0.032 | 93.6% |

| Scenario | R², cross-validated | R², 205 new patients | AUROC, cross-validated | Plan’s test significant in new patients | 95% interval coverage | Patient variance zero |
|:---|---:|---:|---:|---:|---:|---:|
| No signal | -0.005 | -0.004 | 0.457 | 0.8% | 94.7% | 0.0% |
| Weak (5%) | +0.018 | +0.020 | 0.558 | 19.4% | 94.7% | 0.0% |
| Moderate (15%) | +0.067 | +0.067 | 0.631 | 51.6% | 94.6% | 0.0% |
| Strong (40%) | +0.185 | +0.187 | 0.726 | 95.2% | 94.5% | 0.0% |
| No signal, eyes alike | -0.004 | -0.004 | 0.461 | 0.6% | 94.7% | 0.0% |
| Moderate, rare fast progression | +0.068 | +0.066 | 0.606 | 51.9% | 94.2% | 0.0% |
| No signal, rare fast progression | -0.005 | -0.005 | 0.453 | 0.6% | 94.2% | 0.0% |
| Moderate, noise grows with damage | +0.057 | +0.057 | 0.652 | 40.6% | 94.8% | 0.0% |
| No signal, noise grows with damage | -0.008 | -0.008 | 0.474 | 0.2% | 94.9% | 0.0% |
| Moderate, visits follow change | +0.067 | +0.067 | 0.641 | 53.2% | 94.6% | 0.0% |
| No signal, visits follow change | -0.005 | -0.004 | 0.462 | 0.8% | 94.6% | 0.0% |
| Moderate, low noise | +0.112 | +0.114 | 0.693 | 75.6% | 94.9% | 0.0% |
| Moderate but curved | +0.033 | +0.035 | 0.565 | 13.0% | 94.7% | 0.0% |

**Benchmarks**, on fewer data sets:

| Scenario | Model | Data sets | R² | AUROC |
|:---|:---|---:|---:|---:|
| No signal | **H3 regression** | 50 | -0.005 ± 0.001 | 0.450 ± 0.017 |
| No signal | Gradient boosting | 50 | -0.003 ± 0.001 | 0.422 ± 0.013 |
| No signal | Logistic, three predictors | 50 |  | 0.461 ± 0.019 |
| No signal | Ridge with curves | 50 | -0.005 ± 0.005 | 0.413 ± 0.012 |
| Moderate (15%) | **H3 regression** | 50 | +0.073 ± 0.006 | 0.636 ± 0.011 |
| Moderate (15%) | Gradient boosting | 50 | +0.048 ± 0.005 | 0.604 ± 0.012 |
| Moderate (15%) | Logistic, three predictors | 50 |  | 0.617 ± 0.014 |
| Moderate (15%) | Ridge with curves | 50 | +0.061 ± 0.006 | 0.623 ± 0.011 |
| Strong (40%) | **H3 regression** | 50 | +0.184 ± 0.009 | 0.723 ± 0.010 |
| Strong (40%) | Gradient boosting | 50 | +0.153 ± 0.010 | 0.703 ± 0.011 |
| Strong (40%) | Logistic, three predictors | 50 |  | 0.714 ± 0.011 |
| Strong (40%) | Ridge with curves | 50 | +0.173 ± 0.010 | 0.719 ± 0.010 |
| Moderate but curved | **H3 regression** | 50 | +0.037 ± 0.007 | 0.567 ± 0.013 |
| Moderate but curved | Gradient boosting | 50 | +0.032 ± 0.006 | 0.542 ± 0.016 |
| Moderate but curved | Logistic, three predictors | 50 |  | 0.553 ± 0.014 |
| Moderate but curved | Ridge with curves | 50 | +0.058 ± 0.012 | 0.558 ± 0.011 |

**What the noise of the outcome does**, where the truth is known:

| Scenario | R² if true slopes were known | R² if true effects were known | R² of H3 | R² of H3 against true slopes | Observed fast | Truly fast | Observed fast that truly are |
|:---|---:|---:|---:|---:|---:|---:|---:|
| No signal | 0.47 | 0.002 | -0.005 | -0.009 | 9.4% | 3.3% | 24% |
| Weak (5%) | 0.48 | 0.025 | +0.018 | +0.040 | 9.4% | 3.4% | 24% |
| Moderate (15%) | 0.48 | 0.073 | +0.067 | +0.142 | 9.5% | 3.4% | 25% |
| Strong (40%) | 0.47 | 0.190 | +0.185 | +0.389 | 9.5% | 3.5% | 25% |
| No signal, eyes alike | 0.48 | 0.002 | -0.004 | -0.009 | 9.4% | 3.4% | 24% |
| Moderate, rare fast progression | 0.48 | 0.074 | +0.068 | +0.142 | 9.8% | 5.2% | 41% |
| No signal, rare fast progression | 0.47 | 0.002 | -0.005 | -0.010 | 9.9% | 5.5% | 43% |
| Moderate, noise grows with damage | 0.43 | 0.067 | +0.057 | +0.132 | 9.7% | 3.4% | 23% |
| No signal, noise grows with damage | 0.43 | 0.002 | -0.008 | -0.020 | 9.7% | 3.3% | 23% |
| Moderate, visits follow change | 0.48 | 0.072 | +0.067 | +0.136 | 10.2% | 3.2% | 21% |
| No signal, visits follow change | 0.48 | 0.001 | -0.005 | -0.010 | 10.3% | 3.3% | 22% |
| Moderate, low noise | 0.77 | 0.118 | +0.112 | +0.145 | 5.4% | 3.4% | 49% |
| Moderate but curved | 0.48 | 0.069 | +0.033 | +0.069 | 9.2% | 3.3% | 25% |

These are properties of made-up data. No real result is divided by them.

## Reliability of the real outcome

![](../results/phase5/figures/reliability.png)

| By | Group | Eyes | SE of a slope, noise 0.94 dB | SE, noise 1.82 dB | Reliability, noise 0.94 dB | Reliability, noise 1.82 dB | SD of observed slopes |
|:---|:---|---:|---:|---:|---:|---:|---:|
| all | all | 769 | 0.22 | 0.43 | 82% | 55% | 0.61 |
| years of later follow-up | 8 to 20 | 305 | 0.08 | 0.16 | 97% | 89% | 0.37 |
| years of later follow-up | 5 to 8 | 90 | 0.20 | 0.39 | 84% | 59% | 0.55 |
| years of later follow-up | 2 to 3 | 94 | 0.45 | 0.88 | 52% | 22% | 0.94 |
| years of later follow-up | 3 to 5 | 280 | 0.32 | 0.63 | 68% | 36% | 0.70 |
| later exams | 5 to 6 | 249 | 0.24 | 0.47 | 79% | 50% | 0.66 |
| later exams | 4 | 232 | 0.39 | 0.76 | 59% | 28% | 0.73 |
| later exams | 7 or more | 288 | 0.08 | 0.16 | 97% | 89% | 0.44 |

| Later exams | Noise (dB) | Truly fast | Observed fast | Observed fast that truly are | Fast again if repeated |
|:---|---:|---:|---:|---:|---:|
| all | 0.940 | 3.4% | 5.6% | 45% | 49% |
| 4 | 0.940 | 3.4% | 8.0% | 29% | 36% |
| 5 to 6 | 0.940 | 3.3% | 5.4% | 46% | 48% |
| 7 or more | 0.940 | 3.4% | 3.9% | 73% | 71% |
| all | 1.819 | 3.4% | 10.1% | 23% | 35% |
| 4 | 1.819 | 3.4% | 16.2% | 13% | 30% |
| 5 to 6 | 1.819 | 3.3% | 10.0% | 22% | 33% |
| 7 or more | 1.819 | 3.4% | 5.3% | 49% | 52% |

Both tables rest on Phase 2’s model: a true slope SD of 0.47 dB/year and
constant noise. They are not measurements of true rates. In eyes
followed for 8 years or more, the observed slopes spread less (SD 0.37)
than that model assumes for true slopes, so their reliability is
overstated here.

**From the data alone:** odd against even later exams of the same eye,
in 209 eyes of 128 patients with 8 or more.

| Measure | Estimate (95% interval) |
|:---|---:|
| correlation of the two slopes | +0.453 (+0.160 to +0.777) |
| mean slope, odd exams, all eyes | -0.283 (-0.392 to -0.182) |
| mean slope, even exams, all eyes | -0.271 (-0.350 to -0.197) |
| mean slope, odd exams, fastest quarter by odd exams | -0.948 (-1.205 to -0.732) |
| mean slope, even exams, the same eyes | -0.687 (-0.874 to -0.510) |
| share fast by odd exams | +0.074 (+0.035 to +0.117) |
| share fast by even exams | +0.082 (+0.043 to +0.129) |
| fast by odd exams that are fast by even exams | +0.421 (+0.143 to +0.760) |

## Sensitivity and subgroups (descriptive)

![](../results/phase5/figures/sensitivity.png)

| Analysis | Patients / eyes | R² | Gain in MSE | MAE | AUROC |
|:---|---:|---:|---:|---:|---:|
| **Main** | 456 / 769 | +0.038 (+0.004 to +0.075) | +0.015 (+0.002 to +0.029) | 0.397 (0.360 to 0.437) | 0.650 (0.563 to 0.732) |
| One random eye per patient | 456 / 456 | +0.054 (+0.006 to +0.101) | +0.021 (+0.002 to +0.040) | 0.394 (0.353 to 0.437) | 0.675 (0.576 to 0.768) |
| Linked record numbers removed | 446 / 751 | +0.043 (+0.007 to +0.080) | +0.017 (+0.003 to +0.032) | 0.398 (0.360 to 0.438) | 0.658 (0.572 to 0.740) |
| Baseline MTD −4 dB or worse | 319 / 473 | +0.009 (-0.025 to +0.045) | +0.005 (-0.013 to +0.023) | 0.477 (0.424 to 0.535) | 0.562 (0.467 to 0.658) |
| Exams above +5 dB kept | 456 / 769 | +0.038 (+0.004 to +0.075) | +0.016 (+0.002 to +0.030) | 0.401 (0.362 to 0.441) | 0.656 (0.570 to 0.737) |
| First exam dropped (learning) | 314 / 522 | +0.041 (-0.006 to +0.087) | +0.017 (-0.002 to +0.035) | 0.401 (0.354 to 0.451) | 0.648 (0.548 to 0.743) |
| Fit weighted by precision | 456 / 769 | +0.038 (+0.007 to +0.072) | +0.015 (+0.002 to +0.028) | 0.398 (0.361 to 0.437) | 0.637 (0.550 to 0.719) |
| Weighted for returning | 456 / 769 | +0.043 (+0.008 to +0.079) | +0.018 (+0.003 to +0.034) | 0.407 (0.366 to 0.450) |  |
| Comparator: mean over eyes | 456 / 769 | +0.039 (+0.004 to +0.075) | +0.015 (+0.001 to +0.029) | 0.397 (0.360 to 0.437) | 0.650 (0.563 to 0.732) |

| By | Group | Patients / eyes | R² | Gain in MSE | MAE | AUROC |
|:---|:---|---:|---:|---:|---:|---:|
| baseline MTD (dB) | -12 to -6 | 155 / 186 | +0.009 (-0.038 to +0.061) | +0.006 (-0.022 to +0.033) | 0.504 (0.420 to 0.600) | 0.550 (0.413 to 0.687) |
| baseline MTD (dB) | -40 to -12 | 94 / 113 | +0.041 (-0.062 to +0.121) | +0.023 (-0.029 to +0.074) | 0.489 (0.387 to 0.607) | 0.632 (0.438 to 0.810) |
| baseline MTD (dB) | -6 to -2 | 318 / 470 | +0.048 (-0.003 to +0.103) | +0.012 (-0.001 to +0.025) | 0.330 (0.296 to 0.367) | 0.631 (0.481 to 0.769) |
| later exams | 4 | 151 / 232 | -0.000 (-0.050 to +0.050) | -0.000 (-0.027 to +0.026) | 0.503 (0.428 to 0.585) | 0.627 (0.458 to 0.781) |
| later exams | 5 to 6 | 160 / 249 | +0.042 (-0.016 to +0.103) | +0.018 (-0.006 to +0.044) | 0.401 (0.336 to 0.477) | 0.556 (0.381 to 0.712) |
| later exams | 7 or more | 176 / 288 | +0.100 (+0.012 to +0.184) | +0.021 (+0.002 to +0.040) | 0.302 (0.263 to 0.345) | 0.708 (0.565 to 0.828) |
| precision of the slope | least precise third | 162 / 256 | +0.015 (-0.029 to +0.057) | +0.010 (-0.018 to +0.038) | 0.559 (0.479 to 0.648) | 0.625 (0.499 to 0.743) |
| precision of the slope | middle | 155 / 256 | +0.061 (-0.014 to +0.140) | +0.020 (-0.005 to +0.045) | 0.370 (0.318 to 0.425) | 0.625 (0.448 to 0.778) |
| precision of the slope | most precise third | 155 / 257 | +0.084 (-0.014 to +0.186) | +0.012 (-0.002 to +0.025) | 0.248 (0.213 to 0.290) | 0.619 (0.359 to 0.844) |
| years of later follow-up | 2 to 3 | 61 / 94 | +0.051 (-0.015 to +0.124) | +0.045 (-0.013 to +0.103) | 0.637 (0.494 to 0.802) | 0.720 (0.530 to 0.875) |
| years of later follow-up | 3 to 5 | 170 / 280 | +0.014 (-0.036 to +0.061) | +0.007 (-0.017 to +0.030) | 0.480 (0.413 to 0.554) | 0.569 (0.429 to 0.700) |
| years of later follow-up | 5 to 8 | 57 / 90 | +0.101 (-0.042 to +0.215) | +0.027 (-0.009 to +0.070) | 0.359 (0.285 to 0.445) | 0.726 (0.483 to 0.941) |
| years of later follow-up | 8 to 20 | 179 / 305 | +0.065 (-0.039 to +0.157) | +0.009 (-0.005 to +0.023) | 0.251 (0.219 to 0.289) | 0.621 (0.396 to 0.791) |

R² in a subgroup compares with the overall training mean, not with the
subgroup’s own mean. No tests were made.

**People who return.** Eligible eyes with and without enough later
exams:

| Predictor | Group | Patients / eyes | Mean | SD | Standardised difference |
|:---|:---|---:|---:|---:|---:|
| baseline_age_years | with a later slope | 456 / 769 | 61.04 | 12.27 | -0.09 |
| baseline_mtd_db | with a later slope | 456 / 769 | -6.70 | 5.06 | +0.13 |
| baseline_psd_db | with a later slope | 456 / 769 | 4.29 | 3.09 | +0.05 |
| baseline_age_years | without | 2,042 / 3,606 | 62.33 | 15.02 | -0.09 |
| baseline_mtd_db | without | 2,042 / 3,606 | -7.41 | 5.90 | +0.13 |
| baseline_psd_db | without | 2,042 / 3,606 | 4.14 | 2.89 | +0.05 |

| Predictor | Group | Eyes | Missing | Median (quartiles) |
|:---|:---|---:|---:|---:|
| baseline_age_years | risk cohort | 769 | 0 | 62.7 (55.0 to 69.4) |
| baseline_age_years | all eyes that meet the baseline rule | 4,375 | 0 | 64.1 (53.6 to 72.9) |
| baseline_mtd_db | risk cohort | 769 | 0 | -4.9 (-8.0 to -3.2) |
| baseline_mtd_db | all eyes that meet the baseline rule | 4,375 | 0 | -5.1 (-8.9 to -3.4) |
| baseline_psd_db | risk cohort | 769 | 0 | 3.0 (1.9 to 6.1) |
| baseline_psd_db | all eyes that meet the baseline rule | 4,375 | 0 | 2.9 (1.9 to 5.8) |

## Inputs for enrichment simulations (Phase 6B, not started)

![](../results/phase5/figures/selection.png)

| Model | Unit | Aim | Selected | Mean predicted slope | Mean observed slope | Difference from all | Fast among selected | Share of all fast captured |
|:---|:---|---:|---:|---:|---:|---:|---:|---:|
| **H3 regression** | patients, faster predicted eye | 10% | 10% (7% to 13%) | -0.47 (-0.48 to -0.46) | -0.62 (-0.81 to -0.45) | -0.37 (-0.55 to -0.20) | 24% (12% to 38%) | 28% (14% to 42%) |
| **H3 regression** | patients, faster predicted eye | 25% | 25% (21% to 29%) | -0.42 (-0.43 to -0.41) | -0.42 (-0.55 to -0.30) | -0.17 (-0.28 to -0.06) | 16% (10% to 23%) | 45% (30% to 61%) |
| **H3 regression** | patients, faster predicted eye | 50% | 51% (46% to 55%) | -0.37 (-0.37 to -0.36) | -0.36 (-0.45 to -0.27) | -0.10 (-0.16 to -0.05) | 12% (8% to 16%) | 70% (55% to 84%) |
| **H3 regression** | patients, faster predicted eye | 75% | 74% (70% to 78%) | -0.32 (-0.33 to -0.31) | -0.31 (-0.38 to -0.25) | -0.06 (-0.09 to -0.03) | 10% (7% to 13%) | 85% (73% to 95%) |
| **H3 regression** | patients, faster predicted eye | 100% | 100% (100% to 100%) | -0.26 (-0.27 to -0.25) | -0.25 (-0.31 to -0.20) | +0.00 (+0.00 to +0.00) | 9% (6% to 11%) | 100% (100% to 100%) |
| **H3 regression** | patients, eye with worse MTD | 10% | 10% (7% to 13%) | -0.46 (-0.48 to -0.45) | -0.54 (-0.72 to -0.38) | -0.30 (-0.47 to -0.14) | 22% (10% to 35%) | 26% (12% to 40%) |
| **H3 regression** | patients, eye with worse MTD | 25% | 25% (21% to 29%) | -0.42 (-0.42 to -0.41) | -0.36 (-0.48 to -0.24) | -0.12 (-0.23 to -0.01) | 14% (8% to 21%) | 41% (26% to 57%) |
| **H3 regression** | patients, eye with worse MTD | 50% | 51% (46% to 55%) | -0.36 (-0.37 to -0.35) | -0.35 (-0.44 to -0.26) | -0.10 (-0.16 to -0.05) | 11% (7% to 15%) | 67% (51% to 81%) |
| **H3 regression** | patients, eye with worse MTD | 75% | 75% (71% to 79%) | -0.32 (-0.32 to -0.31) | -0.30 (-0.36 to -0.23) | -0.05 (-0.09 to -0.02) | 9% (6% to 12%) | 79% (67% to 91%) |
| **H3 regression** | patients, eye with worse MTD | 100% | 100% (100% to 100%) | -0.25 (-0.27 to -0.24) | -0.24 (-0.30 to -0.18) | +0.00 (+0.00 to +0.00) | 9% (6% to 11%) | 100% (100% to 100%) |
| **H3 regression** | eyes, every eye | 10% | 10% (8% to 13%) | -0.45 (-0.47 to -0.44) | -0.57 (-0.74 to -0.40) | -0.31 (-0.47 to -0.16) | 27% (16% to 39%) | 33% (19% to 47%) |
| **H3 regression** | eyes, every eye | 25% | 25% (21% to 28%) | -0.41 (-0.42 to -0.40) | -0.40 (-0.52 to -0.29) | -0.15 (-0.25 to -0.06) | 15% (10% to 21%) | 45% (31% to 59%) |
| **H3 regression** | eyes, every eye | 50% | 50% (46% to 54%) | -0.35 (-0.36 to -0.34) | -0.36 (-0.44 to -0.27) | -0.10 (-0.16 to -0.05) | 11% (8% to 15%) | 68% (55% to 81%) |
| **H3 regression** | eyes, every eye | 75% | 74% (71% to 78%) | -0.31 (-0.32 to -0.30) | -0.31 (-0.37 to -0.25) | -0.06 (-0.09 to -0.03) | 10% (7% to 13%) | 88% (79% to 96%) |
| **H3 regression** | eyes, every eye | 100% | 100% (100% to 100%) | -0.25 (-0.26 to -0.23) | -0.25 (-0.31 to -0.20) | +0.00 (+0.00 to +0.00) | 8% (6% to 11%) | 100% (100% to 100%) |
| MTD only | patients, faster predicted eye | 10% | 10% (8% to 13%) | -0.35 (-0.36 to -0.33) | -0.28 (-0.55 to -0.02) | -0.04 (-0.28 to +0.20) | 19% (9% to 31%) | 23% (11% to 37%) |
| MTD only | patients, faster predicted eye | 25% | 25% (21% to 30%) | -0.31 (-0.32 to -0.30) | -0.33 (-0.46 to -0.19) | -0.08 (-0.20 to +0.03) | 15% (8% to 21%) | 44% (28% to 60%) |
| MTD only | patients, faster predicted eye | 50% | 50% (45% to 54%) | -0.28 (-0.29 to -0.28) | -0.33 (-0.42 to -0.23) | -0.08 (-0.14 to -0.02) | 14% (9% to 18%) | 79% (66% to 92%) |
| MTD only | patients, faster predicted eye | 75% | 75% (71% to 79%) | -0.26 (-0.27 to -0.26) | -0.28 (-0.36 to -0.20) | -0.04 (-0.07 to -0.01) | 11% (8% to 14%) | 95% (87% to 100%) |
| MTD only | patients, faster predicted eye | 100% | 100% (100% to 100%) | -0.25 (-0.26 to -0.25) | -0.24 (-0.30 to -0.18) | +0.00 (+0.00 to +0.00) | 9% (6% to 11%) | 100% (100% to 100%) |

The full export, with uncertainty, is
[`enrichment_inputs.json`](../results/phase5/enrichment_inputs.json). It
describes predictions, not trials. **It does not show that selecting
patients makes a trial smaller.**

## Power of the protected test of H3

| Assumption | R² | SD of patient-level gains | Threshold | Power, formula | Power, resampled |
|:---|---:|---:|:---|---:|---:|
| true R2 equal to 0.05 | +0.050 | 0.149 | unadjusted | 47% | 48% |
| true R2 equal to 0.05 | +0.050 | 0.149 | holm second step | 36% | 37% |
| true R2 equal to 0.05 | +0.050 | 0.149 | holm strictest step | 31% | 32% |
| gain as estimated in development | +0.038 | 0.149 | unadjusted | 30% | 31% |
| gain as estimated in development | +0.038 | 0.149 | holm second step | 21% | 22% |
| gain as estimated in development | +0.038 | 0.149 | holm strictest step | 17% | 17% |

205 protected patients. The second assumption takes the development gain
as true, which is optimistic.

## How it was run

Specification 5.0, plan 1.0. Commit of each stage:

| Stage     | Commit  | Minutes |
|:----------|:--------|--------:|
| controls  | 5d1c340 |     6.0 |
| develop   | 5d1c340 |     0.4 |
| figures   | 6ec4dce |     0.0 |
| inputs    | 970d034 |     0.0 |
| synthetic | 970d034 |    30.3 |
| tables    | 6ec4dce |     1.2 |
| validate  | 970d034 |     2.6 |

| Model             | Penalty | Leaves | Trees | Outer folds that chose it |
|:------------------|--------:|-------:|------:|--------------------------:|
| Gradient boosting |         |      2 |   100 |                        28 |
| Gradient boosting |         |      2 |    50 |                         8 |
| Gradient boosting |         |      4 |    50 |                         6 |
| Gradient boosting |         |      2 |   200 |                         5 |
| Gradient boosting |         |      4 |   200 |                         2 |
| Gradient boosting |         |      4 |   100 |                         1 |
| Ridge with curves |     100 |        |       |                        47 |
| Ridge with curves |       1 |        |       |                         2 |
| Ridge with curves |      10 |        |       |                         1 |
