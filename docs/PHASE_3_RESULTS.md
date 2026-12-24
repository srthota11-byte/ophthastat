# Bayesian longitudinal models of visual field change


> **How to read this.** Real results come from UWHVF **development
> patients** in internal cross-validation or in fits to all of them.
> UWHVF does not record diagnosis or treatment. **H2 is neither
> confirmed nor rejected here.** Brackets on parameters are 95%
> **posterior credible intervals**; brackets on forecast scores are 95%
> **bootstrap confidence intervals** over patients. The two are not the
> same thing.

Generated from `results/phase3/`. Models and rules:
[specification](PHASE_3_SPECIFICATION.md) 3.3. Findings in words:
[report](PHASE_3_REPORT.md).

## Rules fixed in advance

| Rule | Result | Limit | Met |
|:---|:---|:---|:---|
| M3: calibration in simulation | smallest Holm p 1, 0.0% failed | Holm p at least 0.01, at most 5% failed | yes |
| M4: calibration in simulation | smallest Holm p 1, 0.1% failed | Holm p at least 0.01, at most 5% failed | yes |
| M5: calibration in simulation | smallest Holm p 0.597, 14.5% failed | Holm p at least 0.01, at most 5% failed | **no** |
| M4: bias of the mean slope, skewed data | -0.0040 (SE 0.0038) | within 2 Monte Carlo SEs or below 0.01 | yes |
| M4: coverage of the mean slope, skewed data | 93% | 90% to 99% | yes |
| M4: coverage of the skew parameter, skewed data | 96% | 90% to 99% | yes |
| M3: Stan and lme4 mean slopes agree | -0.0001 dB/year | within 0.02 | yes |
| M3: convergence, all development patients | R-hat 1.0013, ESS 2585, 0 divergences | R-hat below 1.01, ESS above 400, none | yes |
| M4: convergence, all development patients | R-hat 1.0030, ESS 1630, 0 divergences | R-hat below 1.01, ESS above 400, none | yes |
| M5: convergence, all development patients | R-hat 1.0062, ESS 445, 0 divergences | R-hat below 1.01, ESS above 400, none | yes |
| M3: core posterior predictive checks | 5 of 5 | all | yes |
| M4: core posterior predictive checks | 5 of 5 | all | yes |
| M5: core posterior predictive checks | 4 of 5 | all | **no** |
| M5_tails: core posterior predictive checks | 5 of 5 | all | yes |
| M5_visit: core posterior predictive checks | 3 of 5 | all | **no** |

## 1. Synthetic checks

### Prior predictive

![](../results/phase3/figures/prior_predictive.png)

| Model | Quantity | Median | Middle half | 95% range |
|:---|:---|---:|---:|---:|
| M3 | Mean first exam, dB | -6.95 | -10.12 to -3.63 | -16.67 to 3.04 |
| M3 | SD of first exams, dB | 6.27 | 4.27 to 8.40 | 1.83 to 13.58 |
| M3 | Mean slope, dB/year | -0.29 | -0.64 to 0.03 | -1.31 to 0.73 |
| M3 | SD of slopes, dB/year | 0.58 | 0.36 to 0.82 | 0.10 to 1.32 |
| M3 | Share faster than −3 dB/year | 0.00 | 0.00 to 0.00 | 0.00 to 0.04 |
| M3 | Share improving more than 2 dB/year | 0.00 | 0.00 to 0.00 | 0.00 to 0.08 |
| M3 | Share of exams outside −35 to 5 dB | 0.04 | 0.01 to 0.13 | 0.00 to 0.39 |
| M4 | Mean first exam, dB | -7.21 | -10.43 to -3.70 | -17.01 to 3.56 |
| M4 | SD of first exams, dB | 6.21 | 4.33 to 8.60 | 1.97 to 13.49 |
| M4 | Mean slope, dB/year | -0.30 | -0.64 to 0.05 | -1.27 to 0.72 |
| M4 | SD of slopes, dB/year | 0.75 | 0.54 to 1.00 | 0.24 to 1.51 |
| M4 | Share faster than −3 dB/year | 0.00 | 0.00 to 0.01 | 0.00 to 0.07 |
| M4 | Share improving more than 2 dB/year | 0.00 | 0.00 to 0.01 | 0.00 to 0.09 |
| M4 | Share of exams outside −35 to 5 dB | 0.04 | 0.01 to 0.13 | 0.00 to 0.39 |
| M5 | Mean first exam, dB | -7.12 | -10.66 to -3.77 | -17.18 to 3.18 |
| M5 | SD of first exams, dB | 6.49 | 4.40 to 9.01 | 1.56 to 16.27 |
| M5 | Mean slope, dB/year | -0.27 | -0.63 to 0.08 | -1.31 to 0.69 |
| M5 | SD of slopes, dB/year | 0.77 | 0.55 to 1.01 | 0.22 to 1.54 |
| M5 | Share faster than −3 dB/year | 0.00 | 0.00 to 0.01 | 0.00 to 0.07 |
| M5 | Share improving more than 2 dB/year | 0.00 | 0.00 to 0.01 | 0.00 to 0.10 |
| M5 | Share of exams outside −35 to 5 dB | 0.05 | 0.01 to 0.13 | 0.00 to 0.36 |

### Simulation-based calibration

Parameters are drawn from the priors, data are made from them, and the
model is fitted. If the computation is right, the rank of the true value
is uniform. This checks the computation over the whole prior; the next
section checks accuracy at fixed values.

![](../results/phase3/figures/sbc_ranks.png)

| Model | Parameter | Data sets | Failed fits | p, chi-squared | p, Holm | Largest gap | 95% limit of gap | Median ESS | Material departure |
|:---|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| M3 | level | 1,000 | 0 | 0.530 | 1.000 | 0.020 | 0.043 | 939 | no |
| M3 | rate | 1,000 | 0 | 0.584 | 1.000 | 0.026 | 0.043 | 955 | no |
| M3 | tau_patient1 | 1,000 | 0 | 0.343 | 1.000 | 0.028 | 0.043 | 705 | no |
| M3 | tau_patient2 | 1,000 | 0 | 0.142 | 1.000 | 0.036 | 0.043 | 563 | no |
| M3 | tau_eye1 | 1,000 | 0 | 0.858 | 1.000 | 0.016 | 0.043 | 731 | no |
| M3 | tau_eye2 | 1,000 | 0 | 0.198 | 1.000 | 0.023 | 0.043 | 577 | no |
| M3 | rho_patient | 1,000 | 0 | 0.478 | 1.000 | 0.020 | 0.043 | 793 | no |
| M3 | rho_eye | 1,000 | 0 | 0.965 | 1.000 | 0.017 | 0.043 | 784 | no |
| M3 | sigma | 1,000 | 0 | 0.241 | 1.000 | 0.027 | 0.043 | 1,006 | no |
| M4 | level | 1,000 | 1 | 0.981 | 1.000 | 0.009 | 0.043 | 969 | no |
| M4 | rate | 1,000 | 1 | 0.948 | 1.000 | 0.014 | 0.043 | 920 | no |
| M4 | tau_patient1 | 1,000 | 1 | 0.199 | 1.000 | 0.033 | 0.043 | 737 | no |
| M4 | tau_patient2 | 1,000 | 1 | 0.343 | 1.000 | 0.038 | 0.043 | 489 | no |
| M4 | tau_eye1 | 1,000 | 1 | 0.894 | 1.000 | 0.018 | 0.043 | 732 | no |
| M4 | tau_eye2 | 1,000 | 1 | 0.880 | 1.000 | 0.022 | 0.043 | 666 | no |
| M4 | rho_patient | 1,000 | 1 | 0.467 | 1.000 | 0.015 | 0.043 | 779 | no |
| M4 | rho_eye | 1,000 | 1 | 0.536 | 1.000 | 0.015 | 0.043 | 785 | no |
| M4 | sigma | 1,000 | 1 | 0.193 | 1.000 | 0.043 | 0.043 | 998 | no |
| M4 | lambda | 1,000 | 1 | 0.138 | 1.000 | 0.020 | 0.043 | 503 | no |
| M5 | level | 200 | 29 | 0.701 | 1.000 | 0.060 | 0.097 | 1,284 | **yes** |
| M5 | rate | 200 | 29 | 0.180 | 1.000 | 0.078 | 0.097 | 843 | **yes** |
| M5 | tau_patient1 | 200 | 29 | 0.512 | 1.000 | 0.038 | 0.097 | 789 | **yes** |
| M5 | tau_patient2 | 200 | 29 | 0.195 | 1.000 | 0.055 | 0.097 | 211 | **yes** |
| M5 | tau_eye1 | 200 | 29 | 0.360 | 1.000 | 0.041 | 0.097 | 806 | **yes** |
| M5 | tau_eye2 | 200 | 29 | 0.246 | 1.000 | 0.072 | 0.097 | 512 | **yes** |
| M5 | rho_patient | 200 | 29 | 0.237 | 1.000 | 0.065 | 0.097 | 772 | **yes** |
| M5 | rho_eye | 200 | 29 | 0.890 | 1.000 | 0.044 | 0.097 | 825 | **yes** |
| M5 | sigma | 200 | 29 | 0.752 | 1.000 | 0.064 | 0.097 | 877 | **yes** |
| M5 | lambda | 200 | 29 | 0.752 | 1.000 | 0.066 | 0.097 | 171 | **yes** |
| M5 | delta | 200 | 29 | 0.539 | 1.000 | 0.045 | 0.097 | 655 | **yes** |
| M5 | kappa1 | 200 | 29 | 0.648 | 1.000 | 0.035 | 0.097 | 714 | **yes** |
| M5 | kappa2 | 200 | 29 | 0.046 | 0.597 | 0.063 | 0.097 | 654 | **yes** |

### Recovery of known values

![](../results/phase3/figures/recovery.png)

| Scenario | Model | Quantity | Truth | Bias | Monte Carlo SE | Coverage of 95% interval | Flagged fits |
|:---|:---|:---|---:|---:|---:|---:|---:|
| gaussian | M3 | Mean slope b1, dB/year | -0.300 | -0.001 | 0.004 | 96% | 0 |
| gaussian | M3 | SD of eye slopes, dB/year | 0.447 | -0.000 | 0.004 | 95% | 0 |
| gaussian | M3 | Share of eyes faster than −1 dB/year | 0.059 | +0.002 | 0.002 | 93% | 0 |
| gaussian | M4 | Mean slope b1, dB/year | -0.300 | -0.003 | 0.004 | 95% | 0 |
| gaussian | M4 | SD of eye slopes, dB/year | 0.447 | +0.007 | 0.004 | 97% | 0 |
| gaussian | M4 | λ, dB/year | 0.000 | +0.168 | 0.005 | 0% | 0 |
| gaussian | M4 | Share of eyes faster than −1 dB/year | 0.059 | +0.007 | 0.002 | 97% | 0 |
| skewed | M3 | Mean slope b1, dB/year | -0.300 | -0.001 | 0.004 | 96% | 0 |
| skewed | M3 | SD of eye slopes, dB/year | 0.472 | -0.001 | 0.005 | 85% | 0 |
| skewed | M3 | Share of eyes faster than −1 dB/year | 0.078 | -0.007 | 0.003 | 81% | 0 |
| skewed | M4 | Mean slope b1, dB/year | -0.300 | -0.004 | 0.004 | 93% | 0 |
| skewed | M4 | SD of eye slopes, dB/year | 0.472 | +0.005 | 0.004 | 93% | 0 |
| skewed | M4 | λ, dB/year | 0.400 | -0.011 | 0.006 | 96% | 0 |
| skewed | M4 | Share of eyes faster than −1 dB/year | 0.078 | +0.002 | 0.002 | 93% | 0 |
| small variances | M3 | Mean slope b1, dB/year | -0.300 | +0.002 | 0.002 | 94% | 0 |
| small variances | M3 | SD of eye slopes, dB/year | 0.058 | +0.021 | 0.002 | 96% | 0 |
| small variances | M3 | Share of eyes faster than −1 dB/year | 0.000 | +0.000 | 0.000 | 56% | 0 |
| small variances | M4 | Mean slope b1, dB/year | -0.300 | +0.001 | 0.002 | 95% | 0 |
| small variances | M4 | SD of eye slopes, dB/year | 0.058 | +0.036 | 0.002 | 91% | 0 |
| small variances | M4 | λ, dB/year | 0.000 | +0.049 | 0.001 | 0% | 0 |
| small variances | M4 | Share of eyes faster than −1 dB/year | 0.000 | +0.000 | 0.000 | 0% | 0 |
| strong correlation | M3 | Mean slope b1, dB/year | -0.300 | +0.000 | 0.003 | 97% | 0 |
| strong correlation | M3 | SD of eye slopes, dB/year | 0.447 | +0.007 | 0.003 | 94% | 0 |
| strong correlation | M3 | Share of eyes faster than −1 dB/year | 0.059 | +0.004 | 0.002 | 93% | 0 |
| strong correlation | M4 | Mean slope b1, dB/year | -0.300 | -0.001 | 0.003 | 96% | 0 |
| strong correlation | M4 | SD of eye slopes, dB/year | 0.447 | +0.010 | 0.003 | 91% | 0 |
| strong correlation | M4 | λ, dB/year | 0.000 | +0.100 | 0.003 | 0% | 0 |
| strong correlation | M4 | Share of eyes faster than −1 dB/year | 0.059 | +0.007 | 0.002 | 93% | 0 |
| negative correlation | M3 | Mean slope b1, dB/year | -0.300 | +0.000 | 0.004 | 96% | 0 |
| negative correlation | M3 | SD of eye slopes, dB/year | 0.447 | -0.004 | 0.003 | 95% | 0 |
| negative correlation | M3 | Share of eyes faster than −1 dB/year | 0.059 | +0.000 | 0.002 | 95% | 0 |
| negative correlation | M4 | Mean slope b1, dB/year | -0.300 | -0.001 | 0.003 | 96% | 0 |
| negative correlation | M4 | SD of eye slopes, dB/year | 0.447 | +0.000 | 0.003 | 96% | 0 |
| negative correlation | M4 | λ, dB/year | 0.000 | +0.131 | 0.004 | 0% | 0 |
| negative correlation | M4 | Share of eyes faster than −1 dB/year | 0.059 | +0.003 | 0.002 | 98% | 0 |
| few exams | M3 | Mean slope b1, dB/year | -0.300 | +0.009 | 0.012 | 90% | 0 |
| few exams | M3 | SD of eye slopes, dB/year | 0.447 | +0.008 | 0.010 | 97% | 0 |
| few exams | M3 | Share of eyes faster than −1 dB/year | 0.059 | +0.016 | 0.005 | 94% | 0 |
| few exams | M4 | Mean slope b1, dB/year | -0.300 | +0.000 | 0.012 | 93% | 0 |
| few exams | M4 | SD of eye slopes, dB/year | 0.447 | +0.053 | 0.009 | 95% | 0 |
| few exams | M4 | λ, dB/year | 0.000 | +0.263 | 0.008 | 0% | 0 |
| few exams | M4 | Share of eyes faster than −1 dB/year | 0.059 | +0.032 | 0.004 | 92% | 0 |
| low noise | M3 | Mean slope b1, dB/year | -0.300 | -0.001 | 0.004 | 94% | 0 |
| low noise | M3 | SD of eye slopes, dB/year | 0.472 | +0.004 | 0.004 | 84% | 0 |
| low noise | M3 | Share of eyes faster than −1 dB/year | 0.078 | -0.006 | 0.002 | 81% | 0 |
| low noise | M4 | Mean slope b1, dB/year | -0.300 | -0.003 | 0.004 | 92% | 0 |
| low noise | M4 | SD of eye slopes, dB/year | 0.472 | +0.009 | 0.004 | 95% | 0 |
| low noise | M4 | λ, dB/year | 0.400 | +0.001 | 0.005 | 97% | 0 |
| low noise | M4 | Share of eyes faster than −1 dB/year | 0.078 | +0.003 | 0.002 | 96% | 0 |
| high noise | M3 | Mean slope b1, dB/year | -0.300 | +0.005 | 0.004 | 95% | 1 |
| high noise | M3 | SD of eye slopes, dB/year | 0.472 | -0.001 | 0.006 | 89% | 1 |
| high noise | M3 | Share of eyes faster than −1 dB/year | 0.078 | -0.008 | 0.003 | 87% | 1 |
| high noise | M4 | Mean slope b1, dB/year | -0.300 | +0.002 | 0.004 | 96% | 0 |
| high noise | M4 | SD of eye slopes, dB/year | 0.472 | +0.004 | 0.006 | 93% | 0 |
| high noise | M4 | λ, dB/year | 0.400 | -0.039 | 0.009 | 94% | 0 |
| high noise | M4 | Share of eyes faster than −1 dB/year | 0.078 | -0.000 | 0.002 | 92% | 0 |
| extreme rates | M3 | Mean slope b1, dB/year | -1.000 | +0.013 | 0.008 | 96% | 0 |
| extreme rates | M3 | SD of eye slopes, dB/year | 1.039 | -0.003 | 0.009 | 77% | 0 |
| extreme rates | M3 | Share of eyes faster than −1 dB/year | 0.383 | +0.111 | 0.003 | 3% | 0 |
| extreme rates | M4 | Mean slope b1, dB/year | -1.000 | +0.022 | 0.008 | 95% | 0 |
| extreme rates | M4 | SD of eye slopes, dB/year | 1.039 | -0.028 | 0.007 | 94% | 0 |
| extreme rates | M4 | λ, dB/year | 1.000 | -0.037 | 0.008 | 95% | 0 |
| extreme rates | M4 | Share of eyes faster than −1 dB/year | 0.383 | -0.005 | 0.003 | 92% | 0 |
| eye level skew wrong | M3 | Mean slope b1, dB/year | -0.300 | -0.002 | 0.003 | 94% | 0 |
| eye level skew wrong | M3 | SD of eye slopes, dB/year | 0.472 | +0.004 | 0.004 | 88% | 0 |
| eye level skew wrong | M3 | Share of eyes faster than −1 dB/year | 0.078 | -0.005 | 0.002 | 87% | 0 |
| eye level skew wrong | M4 | Mean slope b1, dB/year | -0.300 | -0.004 | 0.003 | 95% | 0 |
| eye level skew wrong | M4 | SD of eye slopes, dB/year | 0.472 | +0.006 | 0.004 | 92% | 0 |
| eye level skew wrong | M4 | λ, dB/year | 0.000 | +0.216 | 0.007 | 0% | 0 |
| eye level skew wrong | M4 | Share of eyes faster than −1 dB/year | 0.078 | -0.002 | 0.002 | 92% | 0 |
| level noise wrong | M3 | Mean slope b1, dB/year | -0.300 | -0.005 | 0.004 | 94% | 0 |
| level noise wrong | M3 | SD of eye slopes, dB/year | 0.472 | +0.001 | 0.005 | 87% | 0 |
| level noise wrong | M3 | Share of eyes faster than −1 dB/year | 0.078 | -0.005 | 0.003 | 82% | 0 |
| level noise wrong | M4 | Mean slope b1, dB/year | -0.300 | -0.008 | 0.004 | 93% | 0 |
| level noise wrong | M4 | SD of eye slopes, dB/year | 0.472 | +0.008 | 0.005 | 94% | 0 |
| level noise wrong | M4 | λ, dB/year | 0.400 | +0.002 | 0.006 | 94% | 0 |
| level noise wrong | M4 | Share of eyes faster than −1 dB/year | 0.078 | +0.004 | 0.002 | 95% | 0 |
| heavy tails wrong | M3 | Mean slope b1, dB/year | -0.300 | -0.002 | 0.004 | 96% | 0 |
| heavy tails wrong | M3 | SD of eye slopes, dB/year | 0.472 | -0.000 | 0.005 | 86% | 0 |
| heavy tails wrong | M3 | Share of eyes faster than −1 dB/year | 0.078 | -0.006 | 0.003 | 83% | 0 |
| heavy tails wrong | M4 | Mean slope b1, dB/year | -0.300 | -0.004 | 0.004 | 97% | 0 |
| heavy tails wrong | M4 | SD of eye slopes, dB/year | 0.472 | +0.007 | 0.004 | 96% | 0 |
| heavy tails wrong | M4 | λ, dB/year | 0.400 | -0.015 | 0.007 | 98% | 0 |
| heavy tails wrong | M4 | Share of eyes faster than −1 dB/year | 0.078 | +0.002 | 0.002 | 97% | 0 |

`λ` cannot be negative, so where the truth is 0 its 95% interval can
never contain it. Coverage of 0% there is expected and says nothing
about the computation. The same holds for the fast share in the
small-variances scenario.

| Scenario | CRPS, dB | MAE, dB | RMSE of slopes, dB/year |
|:---|---:|---:|---:|
| extreme rates | +0.0300 ± 0.0026 | +0.0409 ± 0.0040 | +0.0327 ± 0.0023 |
| eye level skew wrong | +0.0048 ± 0.0012 | +0.0045 ± 0.0022 | +0.0045 ± 0.0005 |
| few exams | +0.0009 ± 0.0013 | +0.0028 ± 0.0023 | +0.0003 ± 0.0007 |
| gaussian | -0.0007 ± 0.0009 | +0.0011 ± 0.0019 | +0.0000 ± 0.0003 |
| heavy tails wrong | +0.0086 ± 0.0018 | +0.0105 ± 0.0029 | +0.0038 ± 0.0024 |
| high noise | +0.0091 ± 0.0020 | +0.0108 ± 0.0034 | +0.0083 ± 0.0009 |
| level noise wrong | +0.0067 ± 0.0018 | +0.0047 ± 0.0027 | +0.0038 ± 0.0013 |
| low noise | +0.0076 ± 0.0010 | +0.0111 ± 0.0016 | +0.0075 ± 0.0008 |
| negative correlation | -0.0004 ± 0.0011 | -0.0030 ± 0.0019 | +0.0005 ± 0.0003 |
| skewed | +0.0114 ± 0.0014 | +0.0133 ± 0.0024 | +0.0105 ± 0.0011 |
| small variances | -0.0001 ± 0.0008 | -0.0010 ± 0.0016 | -0.0008 ± 0.0001 |
| strong correlation | -0.0002 ± 0.0011 | +0.0014 ± 0.0018 | -0.0002 ± 0.0002 |

Gain of M4 over M3 on new synthetic patients (positive: M4 better), with
Monte Carlo standard errors

### Individual slopes against the truth

![](../results/phase3/figures/slope_recovery.png)

| Scenario | Method | Eyes | Bias | RMSE | Estimate per unit of truth | Coverage | Median width |
|:---|:---|:---|---:|---:|---:|---:|---:|
| gaussian | Line per eye | all eyes (5,257) | +0.006 | 0.632 | 1.00 | 94.9% | 1.69 |
| gaussian | Line per eye | fastest 5% (262) | +0.027 | 0.594 | 1.28 | 93.9% | 1.62 |
| gaussian | Line per eye | 3 or 4 exams (1,871) | +0.010 | 0.914 | 1.03 | 94.9% | 2.75 |
| gaussian | M3, lme4 | all eyes (5,257) | -0.007 | 0.314 | 0.51 | 94.6% | 1.19 |
| gaussian | M3, lme4 | fastest 5% (262) | +0.448 | 0.539 | 0.70 | 71.4% | 1.17 |
| gaussian | M3, lme4 | 3 or 4 exams (1,871) | -0.014 | 0.373 | 0.30 | 94.7% | 1.45 |
| gaussian | M3, Stan | all eyes (5,257) | -0.007 | 0.314 | 0.51 | 94.1% | 1.18 |
| gaussian | M3, Stan | fastest 5% (262) | +0.449 | 0.540 | 0.71 | 69.5% | 1.14 |
| gaussian | M3, Stan | 3 or 4 exams (1,871) | -0.014 | 0.373 | 0.30 | 93.9% | 1.44 |
| gaussian | M4, Stan | all eyes (5,257) | -0.007 | 0.314 | 0.51 | 94.4% | 1.18 |
| gaussian | M4, Stan | fastest 5% (262) | +0.443 | 0.537 | 0.72 | 71.0% | 1.18 |
| gaussian | M4, Stan | 3 or 4 exams (1,871) | -0.014 | 0.373 | 0.31 | 94.9% | 1.44 |
| skewed | Line per eye | all eyes (5,299) | -0.008 | 0.610 | 0.97 | 94.5% | 1.69 |
| skewed | Line per eye | fastest 5% (264) | +0.004 | 0.602 | 1.08 | 92.4% | 1.63 |
| skewed | Line per eye | 3 or 4 exams (1,906) | -0.023 | 0.873 | 0.90 | 95.2% | 2.77 |
| skewed | M3, lme4 | all eyes (5,299) | +0.004 | 0.323 | 0.49 | 94.1% | 1.19 |
| skewed | M3, lme4 | fastest 5% (264) | +0.630 | 0.743 | 0.49 | 47.3% | 1.17 |
| skewed | M3, lme4 | 3 or 4 exams (1,906) | +0.001 | 0.391 | 0.27 | 93.8% | 1.45 |
| skewed | M3, Stan | all eyes (5,299) | +0.004 | 0.323 | 0.49 | 93.8% | 1.18 |
| skewed | M3, Stan | fastest 5% (264) | +0.631 | 0.744 | 0.49 | 47.7% | 1.16 |
| skewed | M3, Stan | 3 or 4 exams (1,906) | +0.001 | 0.391 | 0.28 | 93.7% | 1.43 |
| skewed | M4, Stan | all eyes (5,299) | +0.003 | 0.315 | 0.53 | 94.3% | 1.11 |
| skewed | M4, Stan | fastest 5% (264) | +0.510 | 0.676 | 0.80 | 72.3% | 1.39 |
| skewed | M4, Stan | 3 or 4 exams (1,906) | +0.002 | 0.384 | 0.30 | 93.4% | 1.36 |
| extreme rates | Line per eye | all eyes (5,273) | -0.014 | 0.648 | 1.02 | 94.4% | 1.67 |
| extreme rates | Line per eye | fastest 5% (263) | -0.092 | 0.708 | 1.00 | 95.1% | 1.70 |
| extreme rates | Line per eye | 3 or 4 exams (1,814) | -0.020 | 0.961 | 1.06 | 94.4% | 2.73 |
| extreme rates | M3, lme4 | all eyes (5,273) | -0.010 | 0.461 | 0.80 | 94.2% | 1.49 |
| extreme rates | M3, lme4 | fastest 5% (263) | +0.604 | 0.924 | 0.74 | 77.6% | 1.52 |
| extreme rates | M3, lme4 | 3 or 4 exams (1,814) | -0.004 | 0.619 | 0.66 | 94.3% | 2.19 |
| extreme rates | M3, Stan | all eyes (5,273) | -0.009 | 0.462 | 0.80 | 94.1% | 1.47 |
| extreme rates | M3, Stan | fastest 5% (263) | +0.607 | 0.927 | 0.73 | 76.0% | 1.52 |
| extreme rates | M3, Stan | 3 or 4 exams (1,814) | -0.003 | 0.619 | 0.66 | 94.2% | 2.17 |
| extreme rates | M4, Stan | all eyes (5,273) | -0.018 | 0.425 | 0.84 | 93.3% | 1.29 |
| extreme rates | M4, Stan | fastest 5% (263) | +0.281 | 0.720 | 0.94 | 92.4% | 1.65 |
| extreme rates | M4, Stan | 3 or 4 exams (1,814) | -0.024 | 0.564 | 0.73 | 93.1% | 1.83 |

| Scenario | Method | Truly faster than −1 | Estimated faster than −1 | Mean probability | AUC | Brier | Sensitivity at 50% | PPV at 50% |
|:---|:---|---:|---:|---:|---:|---:|---:|---:|
| gaussian | Line per eye | 6.3% | 14.7% | 19.2% | 0.878 | 0.0916 | 62.6% | 26.6% |
| gaussian | M3, lme4 | 6.3% | 1.8% | 6.2% | 0.887 | 0.0430 | 21.9% | 74.2% |
| gaussian | M3, Stan | 6.3% | 1.9% | 6.2% | 0.885 | 0.0432 | 23.1% | 73.8% |
| gaussian | M4, Stan | 6.3% | 2.0% | 6.3% | 0.886 | 0.0430 | 23.1% | 71.7% |
| skewed | Line per eye | 7.3% | 14.8% | 18.8% | 0.915 | 0.0802 | 75.0% | 37.0% |
| skewed | M3, lme4 | 7.3% | 2.6% | 5.8% | 0.924 | 0.0423 | 30.2% | 86.0% |
| skewed | M3, Stan | 7.3% | 2.6% | 5.8% | 0.922 | 0.0425 | 30.2% | 85.4% |
| skewed | M4, Stan | 7.3% | 3.6% | 6.6% | 0.923 | 0.0412 | 37.4% | 77.5% |
| extreme rates | Line per eye | 37.1% | 41.2% | 43.6% | 0.937 | 0.1044 | 85.4% | 76.8% |
| extreme rates | M3, lme4 | 37.1% | 41.1% | 43.8% | 0.939 | 0.1018 | 85.9% | 77.4% |
| extreme rates | M3, Stan | 37.1% | 41.0% | 43.8% | 0.939 | 0.1019 | 85.8% | 77.3% |
| extreme rates | M4, Stan | 37.1% | 35.9% | 38.2% | 0.939 | 0.0929 | 79.4% | 84.5% |

Finding fast eyes (synthetic)

## 2. Running times

| Data | Patients | Eyes | Exams | Model | Cores | Warmup, s | Sampling, s | Total, s | Lowest ESS | ESS per s | Peak memory of all chains, MB | Meets the rule |
|:---|---:|---:|---:|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| synthetic | 50 | 86 | 454 | M3, effects integrated out | 4 | 1.3 | 0.8 | 2.3 | 1,557 | 688.5 | 29 | yes |
| synthetic | 50 | 86 | 454 | M4, effects integrated out | 4 | 1.5 | 1.5 | 3.3 | 1,416 | 425.5 | 30 | yes |
| synthetic | 50 | 86 | 454 | M3, centred effects | 4 | 19.0 | 18.0 | 34.7 | 36 | 1.0 | 30 | **no** |
| synthetic | 50 | 86 | 454 | M3, non-centred effects | 4 | 11.4 | 8.5 | 19.1 | 813 | 42.7 | 30 | yes |
| synthetic | 50 | 86 | 454 | M4, effects sampled, adapted coordinates | 4 | 4.7 | 2.8 | 7.9 | 1,315 | 166.4 | 34 | yes |
| synthetic | 50 | 86 | 454 | M5, effects sampled, adapted coordinates | 4 | 12.3 | 4.9 | 17.6 | 1,119 | 63.6 | 35 | yes |
| synthetic | 200 | 348 | 1,855 | M3, effects integrated out | 4 | 3.8 | 2.6 | 5.9 | 1,339 | 227.0 | 32 | yes |
| synthetic | 200 | 348 | 1,855 | M4, effects integrated out | 4 | 8.0 | 7.2 | 13.9 | 1,405 | 101.0 | 34 | yes |
| synthetic | 200 | 348 | 1,855 | M3, centred effects | 4 | 52.5 | 62.3 | 115.2 | 12 | 0.1 | 34 | **no** |
| synthetic | 200 | 348 | 1,855 | M3, non-centred effects | 4 | 61.3 | 49.6 | 105.4 | 328 | 3.1 | 35 | **no** |
| synthetic | 200 | 348 | 1,855 | M4, effects sampled, adapted coordinates | 4 | 43.5 | 29.0 | 70.9 | 470 | 6.6 | 45 | yes |
| synthetic | 200 | 348 | 1,855 | M5, effects sampled, adapted coordinates | 4 | 58.0 | 41.4 | 98.1 | 211 | 2.2 | 50 | **no** |
| synthetic | 1,400 | 2,456 | 12,789 | M3, effects integrated out | 4 | 17.6 | 12.1 | 30.1 | 1,943 | 64.5 | 56 | yes |
| synthetic | 1,400 | 2,456 | 12,789 | M4, effects integrated out | 4 | 75.2 | 58.7 | 134.3 | 1,666 | 12.4 | 74 | yes |
| development subset | 300 | 526 | 2,798 | M3, effects integrated out | 4 | 3.9 | 2.9 | 7.1 | 1,613 | 227.5 | 35 | yes |
| development subset | 300 | 526 | 2,798 | M4, effects integrated out | 4 | 9.6 | 6.2 | 15.0 | 652 | 43.6 | 38 | **no** |
| development subset | 300 | 526 | 2,798 | M5, effects sampled, adapted coordinates | 4 | 130.8 | 69.5 | 191.0 | 393 | 2.1 | 61 | **no** |
| all development patients | 1,423 | 2,486 | 12,992 | M3, effects integrated out | 4 | 17.5 | 11.7 | 28.3 | 1,872 | 66.2 | 56 | yes |
| all development patients | 1,423 | 2,486 | 12,992 | M4, effects integrated out | 4 | 48.1 | 25.4 | 67.3 | 1,510 | 22.4 | 74 | yes |
| all development patients | 1,423 | 2,486 | 12,992 | M3, effects integrated out | 1 | 18.6 | 11.8 | 111.2 | 1,872 | 16.8 | 14 | yes |

## 3. Fits to all development patients

| Model | Attempt | Iterations | Highest R-hat | Lowest bulk ESS | Lowest tail ESS | Divergences | Tree depth hits | Lowest E-BFMI | Seconds | Meets the rule |
|:---|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| M3 Gaussian slopes | 1 | 4 × (1,000 + 1,000) | 1.0013 | 3,929 | 2,585 | 0 | 0 | 1.02 | 31 | yes |
| M4 skewed slopes | 1 | 4 × (1,000 + 1,000) | 1.0030 | 2,236 | 1,630 | 0 | 0 | 0.98 | 74 | yes |
| M5 learning, uneven noise | 1 | 4 × (1,000 + 1,000) | 1.0260 | 218 | 206 | 0 | 0 | 0.77 | 2,600 | **no** |
| M5 learning, uneven noise | 2 | 4 × (2,000 + 2,000) | 1.0062 | 445 | 799 | 0 | 0 | 0.79 | 6,685 | yes |

### M3 in Stan against M3 in lme4

![](../results/phase3/figures/agreement.png)

| Quantity | lme4 | lme4 SE | Stan mean | Stan 95% credible interval | Difference |
|:---|---:|---:|---:|---:|---:|
| intercept db | -6.9374 | 0.1330 | -6.9399 | -7.194 to -6.674 | -0.0025 |
| slope db per year | -0.1398 | 0.0165 | -0.1399 | -0.173 to -0.108 | -0.0001 |
| patient intercept sd | 4.0197 |  | 4.0166 | 3.772 to 4.267 | -0.0031 |
| patient slope sd | 0.4327 |  | 0.4320 | 0.394 to 0.469 | -0.0007 |
| patient correlation | 0.0075 |  | 0.0096 | -0.085 to 0.111 | +0.0022 |
| eye intercept sd | 3.6266 |  | 3.6333 | 3.456 to 3.811 | +0.0067 |
| eye slope sd | 0.1831 |  | 0.1837 | 0.158 to 0.210 | +0.0006 |
| eye correlation | 0.1170 |  | 0.1160 | -0.037 to 0.268 | -0.0011 |
| residual sd | 1.8190 |  | 1.8196 | 1.792 to 1.847 | +0.0006 |

| Eyes | Mean shift of forecasts, dB | Largest shift, dB | Stan SD / lme4 SD, median (range) | MAE lme4 / Stan | CRPS lme4 / Stan |
|---:|---:|---:|---:|---:|---:|
| 1,301 | 0.0014 | 0.012 | 1.001 (1.000 to 1.008) | 1.6081 / 1.6082 | 1.2392 / 1.2392 |

### Posterior distributions

![](../results/phase3/figures/posterior_parameters.png)

| Model | Parameter | Mean | SD | 95% credible interval | R-hat | Bulk ESS | Tail ESS |
|:---|:---|---:|---:|---:|---:|---:|---:|
| M3 | Mean level b0, dB | -6.940 | 0.130 | -7.194 to -6.674 | 1.0005 | 4,554 | 3,404 |
| M3 | Mean slope b1, dB/year | -0.140 | 0.016 | -0.173 to -0.108 | 1.0013 | 4,665 | 2,585 |
| M3 | Patient level SD, dB | 4.017 | 0.126 | 3.772 to 4.267 | 1.0003 | 4,419 | 2,698 |
| M3 | Patient slope SD, Gaussian part, dB/year | 0.432 | 0.019 | 0.394 to 0.469 | 1.0002 | 4,036 | 2,606 |
| M3 | Eye level SD, dB | 3.633 | 0.091 | 3.456 to 3.811 | 1.0006 | 4,002 | 3,089 |
| M3 | Eye slope SD, dB/year | 0.184 | 0.014 | 0.158 to 0.210 | 1.0004 | 4,033 | 3,244 |
| M3 | Patient correlation | 0.010 | 0.050 | -0.085 to 0.111 | 0.9997 | 4,228 | 3,392 |
| M3 | Eye correlation | 0.116 | 0.078 | -0.037 to 0.268 | 0.9999 | 3,929 | 3,272 |
| M3 | Noise SD, dB | 1.820 | 0.014 | 1.792 to 1.847 | 0.9999 | 5,442 | 3,132 |
| M3 | Patient slope SD, all, dB/year | 0.432 | 0.019 | 0.394 to 0.469 | 1.0002 | 4,036 | 2,606 |
| M3 | SD of eye slopes, dB/year | 0.470 | 0.018 | 0.435 to 0.503 | 0.9998 | 4,476 | 2,957 |
| M4 | Mean level b0, dB | -6.905 | 0.124 | -7.153 to -6.660 | 1.0013 | 5,060 | 3,257 |
| M4 | Mean slope b1, dB/year | -0.169 | 0.016 | -0.201 to -0.136 | 0.9999 | 4,329 | 3,159 |
| M4 | Patient level SD, dB | 4.003 | 0.125 | 3.764 to 4.245 | 1.0030 | 4,685 | 2,895 |
| M4 | Patient slope SD, Gaussian part, dB/year | 0.177 | 0.044 | 0.088 to 0.258 | 1.0005 | 2,410 | 1,718 |
| M4 | Eye level SD, dB | 3.637 | 0.088 | 3.470 to 3.814 | 0.9999 | 4,338 | 2,959 |
| M4 | Eye slope SD, dB/year | 0.178 | 0.013 | 0.152 to 0.205 | 1.0000 | 4,510 | 3,014 |
| M4 | Patient correlation | -0.318 | 0.163 | -0.691 to -0.049 | 1.0002 | 2,236 | 1,630 |
| M4 | Eye correlation | 0.110 | 0.077 | -0.043 to 0.264 | 1.0000 | 4,341 | 2,756 |
| M4 | Noise SD, dB | 1.829 | 0.015 | 1.800 to 1.858 | 1.0011 | 5,132 | 3,134 |
| M4 | λ, dB/year | 0.376 | 0.024 | 0.326 to 0.423 | 1.0020 | 3,758 | 3,249 |
| M4 | Patient slope SD, all, dB/year | 0.418 | 0.023 | 0.374 to 0.462 | 1.0005 | 4,882 | 3,089 |
| M4 | SD of eye slopes, dB/year | 0.455 | 0.021 | 0.415 to 0.496 | 1.0004 | 4,991 | 3,189 |
| M4 | Skewness of eye slopes | -1.140 | 0.168 | -1.443 to -0.788 | 1.0004 | 2,517 | 2,168 |
| M5 | Mean level b0, dB | -6.796 | 0.132 | -7.049 to -6.538 | 1.0003 | 10,154 | 6,148 |
| M5 | Mean slope b1, dB/year | -0.194 | 0.014 | -0.222 to -0.166 | 1.0002 | 3,424 | 5,002 |
| M5 | Patient level SD, dB | 3.954 | 0.122 | 3.715 to 4.192 | 1.0001 | 8,705 | 6,399 |
| M5 | Patient slope SD, Gaussian part, dB/year | 0.124 | 0.028 | 0.066 to 0.175 | 1.0053 | 445 | 799 |
| M5 | Eye level SD, dB | 3.434 | 0.087 | 3.264 to 3.606 | 1.0004 | 7,977 | 5,543 |
| M5 | Eye slope SD, dB/year | 0.094 | 0.012 | 0.071 to 0.119 | 1.0010 | 2,272 | 4,082 |
| M5 | Patient correlation | 0.109 | 0.133 | -0.170 to 0.353 | 1.0015 | 2,918 | 3,308 |
| M5 | Eye correlation | 0.563 | 0.112 | 0.323 to 0.765 | 1.0001 | 2,448 | 3,721 |
| M5 | Noise SD, dB | 1.874 | 0.017 | 1.841 to 1.907 | 0.9998 | 4,950 | 5,491 |
| M5 | λ, dB/year | 0.280 | 0.021 | 0.239 to 0.321 | 1.0050 | 743 | 1,580 |
| M5 | δ, learning, dB | 0.393 | 0.038 | 0.319 to 0.466 | 1.0010 | 4,738 | 6,229 |
| M5 | κ1, noise trend per 10 dB | 1.332 | 0.024 | 1.283 to 1.379 | 1.0016 | 3,182 | 4,423 |
| M5 | κ2, noise curve | -0.730 | 0.019 | -0.768 to -0.691 | 1.0009 | 2,990 | 4,163 |
| M5 | Patient slope SD, all, dB/year | 0.308 | 0.016 | 0.277 to 0.340 | 1.0016 | 2,315 | 4,758 |
| M5 | SD of eye slopes, dB/year | 0.322 | 0.015 | 0.293 to 0.353 | 1.0016 | 2,240 | 4,723 |
| M5 | Skewness of eye slopes | -1.317 | 0.171 | -1.623 to -0.953 | 1.0062 | 448 | 882 |
| M5_tails | Mean level b0, dB | -6.917 | 0.299 | -7.508 to -6.326 | 0.9999 | 9,976 | 6,104 |
| M5_tails | Mean slope b1, dB/year | -0.163 | 0.028 | -0.219 to -0.108 | 1.0013 | 2,657 | 4,619 |
| M5_tails | Patient level SD, dB | 4.143 | 0.280 | 3.602 to 4.697 | 1.0003 | 8,518 | 6,023 |
| M5_tails | Patient slope SD, Gaussian part, dB/year | 0.152 | 0.079 | 0.011 to 0.298 | 1.0170 | 179 | 433 |
| M5_tails | Eye level SD, dB | 3.805 | 0.192 | 3.450 to 4.204 | 1.0005 | 8,534 | 6,193 |
| M5_tails | Eye slope SD, dB/year | 0.103 | 0.021 | 0.064 to 0.146 | 1.0010 | 2,349 | 3,447 |
| M5_tails | Patient correlation | -0.009 | 0.259 | -0.604 to 0.477 | 1.0027 | 2,334 | 1,902 |
| M5_tails | Eye correlation | 0.505 | 0.184 | 0.097 to 0.812 | 1.0002 | 4,060 | 4,438 |
| M5_tails | Noise SD, dB | 1.091 | 0.040 | 1.012 to 1.171 | 1.0023 | 1,416 | 3,269 |
| M5_tails | λ, dB/year | 0.222 | 0.072 | 0.034 to 0.331 | 1.0127 | 210 | 252 |
| M5_tails | δ, learning, dB | 0.282 | 0.077 | 0.130 to 0.437 | 1.0005 | 4,543 | 5,573 |
| M5_tails | κ1, noise trend per 10 dB | 0.772 | 0.066 | 0.642 to 0.902 | 1.0007 | 4,536 | 6,029 |
| M5_tails | κ2, noise curve | -0.392 | 0.050 | -0.490 to -0.293 | 1.0004 | 4,090 | 5,247 |
| M5_tails | ν, tail weight | 3.029 | 0.239 | 2.606 to 3.547 | 1.0039 | 775 | 1,319 |
| M5_tails | Patient slope SD, all, dB/year | 0.287 | 0.032 | 0.228 to 0.353 | 1.0008 | 3,829 | 6,234 |
| M5_tails | SD of eye slopes, dB/year | 0.306 | 0.030 | 0.251 to 0.369 | 1.0010 | 4,086 | 6,328 |
| M5_tails | Skewness of eye slopes | -0.933 | 0.524 | -1.756 to -0.003 | 1.0181 | 169 | 256 |
| M5_visit | Mean level b0, dB | -6.927 | 0.297 | -7.514 to -6.350 | 1.0019 | 8,475 | 3,060 |
| M5_visit | Mean slope b1, dB/year | -0.193 | 0.031 | -0.256 to -0.135 | 1.0000 | 3,218 | 2,928 |
| M5_visit | Patient level SD, dB | 4.073 | 0.282 | 3.526 to 4.618 | 1.0026 | 8,692 | 3,040 |
| M5_visit | Patient slope SD, Gaussian part, dB/year | 0.055 | 0.040 | 0.002 to 0.149 | 1.0036 | 1,037 | 1,169 |
| M5_visit | Eye level SD, dB | 3.779 | 0.193 | 3.425 to 4.175 | 1.0000 | 6,479 | 3,197 |
| M5_visit | Eye slope SD, dB/year | 0.113 | 0.020 | 0.075 to 0.154 | 1.0013 | 2,554 | 2,753 |
| M5_visit | Patient correlation | -0.089 | 0.401 | -0.815 to 0.713 | 0.9996 | 4,653 | 2,478 |
| M5_visit | Eye correlation | 0.354 | 0.191 | -0.046 to 0.692 | 1.0002 | 3,425 | 2,749 |
| M5_visit | Noise SD, dB | 1.376 | 0.040 | 1.298 to 1.458 | 1.0002 | 4,122 | 3,696 |
| M5_visit | λ, dB/year | 0.275 | 0.039 | 0.201 to 0.354 | 1.0024 | 1,119 | 2,240 |
| M5_visit | δ, learning, dB | 0.393 | 0.102 | 0.194 to 0.594 | 1.0003 | 4,015 | 3,104 |
| M5_visit | κ1, noise trend per 10 dB | 1.477 | 0.072 | 1.340 to 1.620 | 1.0002 | 3,205 | 3,277 |
| M5_visit | κ2, noise curve | -0.743 | 0.055 | -0.851 to -0.636 | 1.0017 | 3,524 | 3,298 |
| M5_visit | Visit SD, dB | 0.928 | 0.044 | 0.843 to 1.013 | 1.0012 | 3,493 | 3,147 |
| M5_visit | Patient slope SD, all, dB/year | 0.283 | 0.038 | 0.213 to 0.360 | 1.0019 | 1,555 | 2,442 |
| M5_visit | SD of eye slopes, dB/year | 0.306 | 0.035 | 0.243 to 0.379 | 1.0010 | 1,812 | 2,730 |
| M5_visit | Skewness of eye slopes | -1.451 | 0.228 | -1.782 to -0.907 | 1.0037 | 738 | 1,301 |

![](../results/phase3/figures/slope_distribution.png)

### Posterior predictive checks

![](../results/phase3/figures/predictive_checks.png)

| Model | Quantity | Kind | Observed | Replicated median | 99% range | Reproduced |
|:---|:---|:---|---:|---:|---:|---:|
| M3 | level mean | core | -7.443 | -7.341 | -7.812 to -6.872 | yes |
| M3 | level sd | core | 5.645 | 5.785 | 5.483 to 6.076 | yes |
| M3 | slope mean | core | -0.161 | -0.138 | -0.206 to -0.078 | yes |
| M3 | slope sd | core | 0.653 | 0.655 | 0.612 to 0.699 | yes |
| M3 | residual sd | core | 1.771 | 1.820 | 1.768 to 1.870 | yes |
| M3 | level skewness | shape | -1.621 | -0.015 | -0.156 to 0.104 | **no** |
| M3 | slope skewness | shape | -0.423 | 0.006 | -0.243 to 0.232 | **no** |
| M3 | slope p01 | shape | -2.173 | -1.723 | -1.929 to -1.552 | **no** |
| M3 | slope p05 | shape | -1.154 | -1.204 | -1.308 to -1.089 | yes |
| M3 | slope p95 | shape | 0.677 | 0.931 | 0.802 to 1.051 | **no** |
| M3 | residual sd mild | shape | 1.263 | 1.820 | 1.756 to 1.889 | **no** |
| M3 | residual sd moderate | shape | 2.208 | 1.820 | 1.756 to 1.882 | **no** |
| M3 | residual sd damaged | shape | 2.233 | 1.823 | 1.737 to 1.911 | **no** |
| M3 | residual kurtosis | shape | 8.258 | 0.120 | -0.032 to 0.303 | **no** |
| M3 | same day correlation | shape | 0.448 | -0.000 | -0.043 to 0.041 | **no** |
| M4 | level mean | core | -7.443 | -7.399 | -7.893 to -6.876 | yes |
| M4 | level sd | core | 5.645 | 5.663 | 5.340 to 5.952 | yes |
| M4 | slope mean | core | -0.161 | -0.170 | -0.237 to -0.099 | yes |
| M4 | slope sd | core | 0.653 | 0.647 | 0.593 to 0.703 | yes |
| M4 | residual sd | core | 1.771 | 1.828 | 1.779 to 1.885 | yes |
| M4 | level skewness | shape | -1.621 | -0.060 | -0.286 to 0.101 | **no** |
| M4 | slope skewness | shape | -0.423 | -0.379 | -0.812 to -0.069 | yes |
| M4 | slope p01 | shape | -2.173 | -1.937 | -2.316 to -1.661 | yes |
| M4 | slope p05 | shape | -1.154 | -1.288 | -1.473 to -1.139 | yes |
| M4 | slope p95 | shape | 0.677 | 0.813 | 0.706 to 0.923 | **no** |
| M4 | residual sd mild | shape | 1.263 | 1.827 | 1.773 to 1.899 | **no** |
| M4 | residual sd moderate | shape | 2.208 | 1.828 | 1.761 to 1.896 | **no** |
| M4 | residual sd damaged | shape | 2.233 | 1.829 | 1.749 to 1.915 | **no** |
| M4 | residual kurtosis | shape | 8.258 | 0.120 | -0.032 to 0.303 | **no** |
| M4 | same day correlation | shape | 0.448 | -0.000 | -0.043 to 0.041 | **no** |
| M5 | level mean | core | -7.443 | -7.452 | -7.909 to -6.982 | yes |
| M5 | level sd | core | 5.645 | 5.597 | 5.260 to 5.950 | yes |
| M5 | slope mean | core | -0.161 | -0.138 | -0.194 to -0.088 | yes |
| M5 | slope sd | core | 0.653 | 0.630 | 0.577 to 0.684 | yes |
| M5 | residual sd | core | 1.771 | 2.204 | 2.089 to 2.319 | **no** |
| M5 | level skewness | shape | -1.621 | -0.114 | -0.304 to 0.028 | **no** |
| M5 | slope skewness | shape | -0.423 | -0.309 | -0.810 to 0.229 | yes |
| M5 | slope p01 | shape | -2.173 | -1.969 | -2.303 to -1.683 | yes |
| M5 | slope p05 | shape | -1.154 | -1.207 | -1.354 to -1.064 | yes |
| M5 | slope p95 | shape | 0.677 | 0.793 | 0.671 to 0.926 | yes |
| M5 | residual sd mild | shape | 1.263 | 1.049 | 0.977 to 1.119 | **no** |
| M5 | residual sd moderate | shape | 2.208 | 2.378 | 2.268 to 2.509 | **no** |
| M5 | residual sd damaged | shape | 2.233 | 3.182 | 3.027 to 3.359 | **no** |
| M5 | residual kurtosis | shape | 8.258 | 2.067 | 1.622 to 2.660 | **no** |
| M5 | same day correlation | shape | 0.448 | 0.009 | -0.040 to 0.057 | **no** |
| M5_tails | level mean | core | -7.618 | -7.451 | -8.505 to -6.415 | yes |
| M5_tails | level sd | core | 5.879 | 5.889 | 5.194 to 6.685 | yes |
| M5_tails | slope mean | core | -0.135 | -0.127 | -0.238 to -0.021 | yes |
| M5_tails | slope sd | core | 0.765 | 0.552 | 0.431 to 0.924 | yes |
| M5_tails | residual sd | core | 1.701 | 1.935 | 1.650 to 3.051 | yes |
| M5_tails | level skewness | shape | -1.784 | -0.062 | -0.410 to 0.245 | **no** |
| M5_tails | slope skewness | shape | -0.072 | -0.279 | -6.466 to 9.057 | yes |
| M5_tails | slope p01 | shape | -2.500 | -1.625 | -2.593 to -1.093 | yes |
| M5_tails | slope p05 | shape | -0.972 | -1.001 | -1.345 to -0.723 | yes |
| M5_tails | slope p95 | shape | 0.641 | 0.643 | 0.435 to 0.908 | yes |
| M5_tails | residual sd mild | shape | 1.296 | 1.253 | 0.978 to 3.320 | yes |
| M5_tails | residual sd moderate | shape | 2.036 | 2.005 | 1.701 to 3.036 | yes |
| M5_tails | residual sd damaged | shape | 1.978 | 2.533 | 1.986 to 4.956 | **no** |
| M5_tails | residual kurtosis | shape | 15.231 | 12.639 | 3.566 to 400.806 | yes |
| M5_tails | same day correlation | shape | 0.432 | 0.006 | -0.075 to 0.096 | **no** |
| M5_visit | level mean | core | -7.618 | -7.559 | -8.551 to -6.661 | yes |
| M5_visit | level sd | core | 5.879 | 5.829 | 5.110 to 6.628 | yes |
| M5_visit | slope mean | core | -0.135 | -0.136 | -0.250 to -0.001 | yes |
| M5_visit | slope sd | core | 0.765 | 0.566 | 0.474 to 0.668 | **no** |
| M5_visit | residual sd | core | 1.701 | 1.984 | 1.827 to 2.184 | **no** |
| M5_visit | level skewness | shape | -1.784 | -0.073 | -0.389 to 0.174 | **no** |
| M5_visit | slope skewness | shape | -0.072 | -0.245 | -1.264 to 0.854 | yes |
| M5_visit | slope p01 | shape | -2.500 | -1.693 | -2.300 to -1.185 | **no** |
| M5_visit | slope p05 | shape | -0.972 | -1.089 | -1.404 to -0.792 | yes |
| M5_visit | slope p95 | shape | 0.641 | 0.712 | 0.504 to 0.994 | yes |
| M5_visit | residual sd mild | shape | 1.296 | 1.181 | 1.046 to 1.316 | yes |
| M5_visit | residual sd moderate | shape | 2.036 | 2.043 | 1.857 to 2.264 | yes |
| M5_visit | residual sd damaged | shape | 1.978 | 2.779 | 2.508 to 3.127 | **no** |
| M5_visit | residual kurtosis | shape | 15.231 | 1.493 | 0.848 to 2.519 | **no** |
| M5_visit | same day correlation | shape | 0.432 | 0.268 | 0.144 to 0.383 | **no** |

### Sampling quality of every fit

![](../results/phase3/figures/diagnostics.png)

| Run | Model | Fits | Highest R-hat | Lowest ESS | Divergences | Lowest E-BFMI | Attempts below the rule |
|:---|:---|---:|---:|---:|---:|---:|---:|
| GRAPE | GRAPE | 16 | 1.0069 | 561 | 0 | 0.86 | 0 |
| all development patients | M3 | 1 | 1.0013 | 2,585 | 0 | 1.02 | 0 |
| cross-validation | M3 | 30 | 1.0042 | 2,453 | 0 | 0.97 | 0 |
| cross-validation, all scales x0 5 | M3 | 10 | 1.0032 | 2,517 | 0 | 1.00 | 0 |
| cross-validation, all scales x2 | M3 | 10 | 1.0039 | 2,614 | 0 | 1.00 | 0 |
| prior sensitivity | M3 | 11 | 1.0037 | 2,618 | 0 | 0.98 | 0 |
| synthetic slope comparison | M3 | 3 | 1.0024 | 2,174 | 0 | 1.02 | 0 |
| all development patients | M4 | 1 | 1.0030 | 1,630 | 0 | 0.98 | 0 |
| cross-validation | M4 | 30 | 1.0041 | 810 | 0 | 0.88 | 0 |
| cross-validation, all scales x0 5 | M4 | 10 | 1.0037 | 815 | 0 | 0.92 | 0 |
| cross-validation, all scales x2 | M4 | 10 | 1.0045 | 1,003 | 0 | 0.91 | 0 |
| cross-validation, subset | M4 | 10 | 1.0059 | 576 | 0 | 0.87 | 0 |
| prior sensitivity | M4 | 13 | 1.0042 | 853 | 0 | 0.87 | 0 |
| synthetic slope comparison | M4 | 3 | 1.0045 | 1,046 | 0 | 0.96 | 0 |
| all development patients | M5 | 2 | 1.0260 | 206 | 0 | 0.77 | 1 |
| cross-validation, subset | M5 | 15 | 1.0229 | 193 | 0 | 0.70 | 6 |
| prior sensitivity, M5 | M5 | 8 | 1.0167 | 275 | 0 | 0.76 | 4 |
| 300 development patients | M5_tails | 2 | 1.1015 | 33 | 0 | 0.45 | 2 |
| 300 development patients | M5_visit | 1 | 1.0037 | 738 | 0 | 0.82 | 0 |

## 4. Forecasts (internal cross-validation)

![](../results/phase3/figures/forecast_performance.png)

| Task | Model | History | Patients / eyes | CRPS | MAE | RMSE | Bias | 50 / 80 / 95% coverage | 95% width | Below 5th percentile | 99th pct of error |
|:---|:---|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| min3 | M3 Gaussian slopes | own eye | 752 / 1,301 | 1.239 (1.157 to 1.329) | 1.608 | 2.434 | +0.077 | 67.2% / 86.8% / 95.1% | 9.45 | 5.0% | 8.42 |
| min3 | M3 Gaussian slopes | both eyes | 752 / 1,301 | 1.248 (1.165 to 1.340) | 1.627 | 2.448 | +0.077 | 65.8% / 86.2% / 94.5% | 9.33 | 5.1% | 8.48 |
| min4 | M3 Gaussian slopes | own eye | 548 / 934 | 1.143 (1.070 to 1.223) | 1.476 | 2.130 | +0.192 | 68.3% / 86.5% / 95.2% | 9.33 | 5.3% | 6.70 |
| min5 | M3 Gaussian slopes | own eye | 370 / 623 | 1.159 (1.060 to 1.265) | 1.497 | 2.194 | +0.323 | 68.0% / 87.2% / 94.7% | 9.18 | 5.3% | 7.60 |
| min3 | M4 skewed slopes | own eye | 752 / 1,301 | 1.237 (1.154 to 1.326) | 1.623 | 2.438 | +0.041 | 65.2% / 86.7% / 95.3% | 9.36 | 4.7% | 8.40 |
| min3 | M4 skewed slopes | both eyes | 752 / 1,301 | 1.259 (1.172 to 1.351) | 1.650 | 2.489 | +0.026 | 64.6% / 86.7% / 94.3% | 9.26 | 5.1% | 9.39 |
| min4 | M4 skewed slopes | own eye | 548 / 934 | 1.129 (1.056 to 1.208) | 1.471 | 2.117 | +0.167 | 68.1% / 87.2% / 95.8% | 9.19 | 5.4% | 6.88 |
| min5 | M4 skewed slopes | own eye | 370 / 623 | 1.171 (1.070 to 1.280) | 1.516 | 2.237 | +0.291 | 65.8% / 86.9% / 94.3% | 9.08 | 5.5% | 7.84 |

| Task | Model        | Against | Score      | Gain, dB | 95% confidence interval |
|:-----|:-------------|:--------|:-----------|---------:|------------------------:|
| min3 | M4           | M3      | CRPS       |  +0.0027 |      -0.0094 to +0.0172 |
| min3 | M4           | M3      | MAE        |  -0.0143 |      -0.0313 to +0.0051 |
| min3 | M4           | M3      | pinball 5% |  +0.0055 |      +0.0000 to +0.0128 |
| min3 | M3 both eyes | M3      | CRPS       |  -0.0090 |      -0.0223 to +0.0035 |
| min3 | M3 both eyes | M3      | MAE        |  -0.0190 |      -0.0393 to +0.0001 |
| min3 | M3 both eyes | M3      | pinball 5% |  -0.0055 |      -0.0119 to -0.0001 |
| min3 | M4 both eyes | M4      | CRPS       |  -0.0222 |      -0.0437 to -0.0033 |
| min3 | M4 both eyes | M4      | MAE        |  -0.0279 |      -0.0557 to -0.0031 |
| min3 | M4 both eyes | M4      | pinball 5% |  -0.0061 |      -0.0126 to -0.0002 |
| min4 | M4           | M3      | CRPS       |  +0.0137 |      +0.0039 to +0.0237 |
| min4 | M4           | M3      | MAE        |  +0.0047 |      -0.0111 to +0.0206 |
| min4 | M4           | M3      | pinball 5% |  +0.0054 |      -0.0002 to +0.0121 |
| min5 | M4           | M3      | CRPS       |  -0.0115 |      -0.0348 to +0.0084 |
| min5 | M4           | M3      | MAE        |  -0.0187 |      -0.0531 to +0.0112 |
| min5 | M4           | M3      | pinball 5% |  +0.0056 |      -0.0034 to +0.0179 |

Gain of the first model (positive: better), same eyes

### Calibration by group

![](../results/phase3/figures/calibration.png)

![](../results/phase3/figures/severity_calibration.png)

| By | Group | Model | Patients / eyes | CRPS | MAE | Bias | 80% coverage | 95% coverage | 95% width |
|:---|:---|:---|---:|---:|---:|---:|---:|---:|---:|
| baseline MTD | -12 dB or worse | M3 | 168 / 208 | 1.669 | 2.205 | +0.002 | 75.6% | 90.2% (85.7% to 94.3%) | 9.44 |
| baseline MTD | -12 dB or worse | M4 | 168 / 208 | 1.707 | 2.268 | +0.074 | 75.9% | 89.6% (85.1% to 93.8%) | 9.55 |
| baseline MTD | -12 to -6 dB | M3 | 264 / 325 | 1.633 | 2.213 | +0.548 | 76.9% | 90.2% (86.6% to 93.6%) | 9.40 |
| baseline MTD | -12 to -6 dB | M4 | 264 / 325 | 1.602 | 2.183 | +0.500 | 76.1% | 91.3% (87.7% to 94.5%) | 9.43 |
| baseline MTD | -6 to -2 dB | M3 | 527 / 768 | 0.988 | 1.240 | +0.011 | 93.3% | 98.0% (96.9% to 99.0%) | 9.46 |
| baseline MTD | -6 to -2 dB | M4 | 527 / 768 | 0.985 | 1.258 | -0.048 | 93.3% | 98.0% (96.9% to 99.0%) | 9.28 |
| horizon | 1 to 1.5 years | M3 | 431 / 731 | 1.120 | 1.458 | +0.013 | 88.5% | 96.3% (94.8% to 97.7%) | 9.15 |
| horizon | 1 to 1.5 years | M4 | 431 / 731 | 1.123 | 1.480 | -0.015 | 88.6% | 96.5% (95.0% to 97.8%) | 9.07 |
| horizon | 1.5 to 2 years | M3 | 191 / 323 | 1.363 | 1.764 | +0.163 | 84.6% | 93.5% (90.3% to 96.3%) | 9.62 |
| horizon | 1.5 to 2 years | M4 | 191 / 323 | 1.329 | 1.732 | +0.096 | 84.6% | 93.5% (90.3% to 96.3%) | 9.51 |
| horizon | 2 to 3 years | M3 | 156 / 247 | 1.459 | 1.896 | +0.214 | 83.0% | 93.6% (90.1% to 96.8%) | 10.08 |
| horizon | 2 to 3 years | M4 | 156 / 247 | 1.479 | 1.946 | +0.197 | 82.4% | 93.6% (90.1% to 96.8%) | 10.01 |
| exams in history | 3 | M3 | 724 / 1,243 | 1.241 | 1.609 | +0.079 | 87.1% | 95.1% (93.8% to 96.3%) | 9.46 |
| exams in history | 3 | M4 | 724 / 1,243 | 1.239 | 1.625 | +0.043 | 87.1% | 95.3% (94.0% to 96.5%) | 9.38 |
| exams in history | 4 | M3 | 30 / 48 | 1.062 | 1.351 | +0.149 | 86.7% | 96.7% (91.7% to 100.0%) | 9.21 |
| exams in history | 4 | M4 | 30 / 48 | 1.040 | 1.333 | +0.109 | 86.7% | 95.0% (88.3% to 100.0%) | 9.11 |
| years of history | 1 to 2 years | M3 | 271 / 441 | 1.274 | 1.685 | +0.130 | 84.9% | 94.6% (92.1% to 96.9%) | 9.22 |
| years of history | 1 to 2 years | M4 | 271 / 441 | 1.286 | 1.711 | +0.104 | 84.1% | 94.6% (92.1% to 96.9%) | 9.16 |
| years of history | 2 to 3 years | M3 | 283 / 468 | 1.144 | 1.497 | +0.058 | 87.5% | 97.0% (95.2% to 98.6%) | 9.40 |
| years of history | 2 to 3 years | M4 | 283 / 468 | 1.143 | 1.519 | +0.014 | 87.1% | 97.2% (95.4% to 98.6%) | 9.36 |
| years of history | over 3 years | M3 | 232 / 392 | 1.323 | 1.673 | +0.054 | 87.3% | 93.5% (90.9% to 95.9%) | 9.75 |
| years of history | over 3 years | M4 | 232 / 392 | 1.304 | 1.669 | +0.017 | 88.4% | 93.8% (90.9% to 96.1%) | 9.59 |

### Stability, and the planned H2 test

| Fold assignment | Priors | Gain of M4 in CRPS, dB | 95% confidence interval |
|:---|:---|---:|---:|
| 1 | main | +0.0027 | -0.0094 to +0.0172 |
| 2 | main | +0.0022 | -0.0104 to +0.0169 |
| 3 | main | +0.0032 | -0.0100 to +0.0188 |
| 1 | all scales x2 | +0.0026 | -0.0096 to +0.0171 |
| 1 | all scales x0.5 | +0.0027 | -0.0094 to +0.0172 |

| True gain | Protected patients | SD of the difference | Test | Power |
|:---|---:|---:|:---|---:|
| 0.0500 dB, the practical threshold | 323 | 0.182 | unadjusted, α = 0.0500 | 99.8% |
| 0.0500 dB, the practical threshold | 323 | 0.182 | strictest Holm step, α = 0.0167 | 99.4% |
| 0.0027 dB, the gain seen in development | 323 | 0.182 | unadjusted, α = 0.0500 | 4.5% |
| 0.0027 dB, the gain seen in development | 323 | 0.182 | strictest Holm step, α = 0.0167 | 1.7% |

Projected power of H2. It uses development differences only.

### Uncertainty of individual slopes

![](../results/phase3/figures/slope_uncertainty.png)

| Model | Years of history | Eyes | Median posterior SD | Median 95% width | Interval includes zero | Mean probability of faster than −1 | Probability above half |
|:---|:---|---:|---:|---:|---:|---:|---:|
| M3 | all | 1,301 | 0.426 | 1.66 | 98.0% | 3.1% | 0.46% |
| M3 | 1 to 2 | 441 | 0.452 | 1.76 | 100.0% | 3.3% | 0.00% |
| M3 | 2 to 3 | 468 | 0.430 | 1.68 | 99.8% | 3.3% | 0.21% |
| M3 | over 3 | 392 | 0.356 | 1.39 | 93.6% | 2.8% | 1.28% |
| M4 | all | 1,301 | 0.387 | 1.52 | 98.1% | 4.5% | 0.85% |
| M4 | 1 to 2 | 441 | 0.416 | 1.64 | 99.8% | 4.8% | 0.23% |
| M4 | 2 to 3 | 468 | 0.393 | 1.55 | 99.8% | 4.8% | 0.64% |
| M4 | over 3 | 392 | 0.314 | 1.24 | 94.1% | 3.8% | 1.79% |

dB/year. True rates of these eyes are unknown.

### M5 beside M4, both trained on 300 patients per fold (subset analysis)

![](../results/phase3/figures/m5_forecasts.png)

| Group | Model | Patients / eyes | CRPS | MAE | RMSE | 50 / 80 / 95% coverage | 95% width | 99th pct of error |
|:---|:---|---:|---:|---:|---:|---:|---:|---:|
| all | M4 | 752 / 1,301 | 1.237 | 1.630 | 2.441 | 65.2% / 86.1% / 95.1% | 9.33 | 8.92 |
| all | M5 | 752 / 1,301 | 1.224 | 1.661 | 2.475 | 56.2% / 83.8% / 93.6% | 8.76 | 8.64 |
| all | M4 all patients | 752 / 1,301 | 1.237 | 1.623 | 2.438 | 65.2% / 86.7% / 95.3% | 9.36 | 8.40 |
| -12 dB or worse | M4 | 168 / 208 | 1.710 | 2.289 | 3.304 | 49.1% / 76.2% / 90.2% | 9.62 | 11.17 |
| -12 dB or worse | M5 | 168 / 208 | 1.760 | 2.370 | 3.286 | 61.6% / 86.9% / 95.8% | 13.97 | 11.73 |
| -12 to -6 dB | M4 | 264 / 325 | 1.609 | 2.201 | 3.093 | 51.5% / 76.5% / 90.5% | 9.39 | 10.47 |
| -12 to -6 dB | M5 | 264 / 325 | 1.654 | 2.276 | 3.172 | 53.2% / 81.8% / 93.4% | 11.01 | 10.58 |
| -6 to -2 dB | M4 | 527 / 768 | 0.984 | 1.257 | 1.837 | 74.5% / 92.2% / 97.9% | 9.24 | 7.10 |
| -6 to -2 dB | M5 | 527 / 768 | 0.928 | 1.256 | 1.851 | 55.5% / 84.0% / 93.1% | 6.55 | 7.14 |

Every row uses the same eyes for both models. M4 all patients is the
main analysis above.

| Group | Model | Against | Score | Gain, dB | 95% confidence interval |
|:---|:---|:---|:---|---:|---:|
| all | M5 | M4 | CRPS | +0.0136 | -0.0125 to +0.0387 |
| all | M5 | M4 | MAE | -0.0302 | -0.0632 to +0.0036 |
| all | M5 | M4 | pinball 5% | +0.0175 | +0.0019 to +0.0335 |
| all | M4 | M4 all patients | CRPS | -0.0009 | -0.0090 to +0.0074 |
| all | M4 | M4 all patients | MAE | -0.0078 | -0.0203 to +0.0043 |
| all | M4 | M4 all patients | pinball 5% | +0.0006 | -0.0026 to +0.0040 |
| -12 dB or worse | M5 | M4 | CRPS | -0.0497 | -0.1366 to +0.0474 |
| -12 dB or worse | M5 | M4 | MAE | -0.0815 | -0.1968 to +0.0424 |
| -12 dB or worse | M5 | M4 | pinball 5% | +0.0220 | -0.0370 to +0.0973 |
| -12 to -6 dB | M5 | M4 | CRPS | -0.0441 | -0.1232 to +0.0294 |
| -12 to -6 dB | M5 | M4 | MAE | -0.0753 | -0.1777 to +0.0177 |
| -12 to -6 dB | M5 | M4 | pinball 5% | +0.0280 | -0.0152 to +0.0782 |
| -6 to -2 dB | M5 | M4 | CRPS | +0.0559 | +0.0369 to +0.0744 |
| -6 to -2 dB | M5 | M4 | MAE | +0.0014 | -0.0208 to +0.0236 |
| -6 to -2 dB | M5 | M4 | pinball 5% | +0.0200 | +0.0052 to +0.0330 |

## 5. Prior sensitivity

![](../results/phase3/figures/prior_sensitivity.png)

| Priors | Model | Mean slope | SD of eye slopes | λ | Share faster than −1 | Noise SD |
|:---|:---|---:|---:|---:|---:|---:|
| main | M3 | -0.140 (-0.172 to -0.109) | 0.470 (0.435 to 0.506) |  | 0.034 (0.024 to 0.046) | 1.819 (1.792 to 1.847) |
| main | M4 | -0.169 (-0.201 to -0.136) | 0.455 (0.415 to 0.496) | 0.376 (0.326 to 0.423) | 0.051 (0.039 to 0.064) | 1.829 (1.800 to 1.858) |
| slope prior SD x2 | M3 | -0.140 (-0.173 to -0.106) | 0.470 (0.436 to 0.506) |  | 0.034 (0.024 to 0.046) | 1.819 (1.792 to 1.846) |
| slope prior SD x2 | M4 | -0.169 (-0.201 to -0.137) | 0.455 (0.415 to 0.497) | 0.376 (0.324 to 0.423) | 0.051 (0.039 to 0.064) | 1.829 (1.802 to 1.857) |
| slope prior SD x0.5 | M3 | -0.140 (-0.172 to -0.108) | 0.470 (0.436 to 0.504) |  | 0.034 (0.024 to 0.045) | 1.820 (1.793 to 1.846) |
| slope prior SD x0.5 | M4 | -0.169 (-0.202 to -0.136) | 0.455 (0.416 to 0.498) | 0.377 (0.328 to 0.424) | 0.051 (0.039 to 0.065) | 1.829 (1.799 to 1.858) |
| residual scale x2 | M3 | -0.140 (-0.172 to -0.108) | 0.470 (0.436 to 0.505) |  | 0.034 (0.024 to 0.045) | 1.820 (1.791 to 1.848) |
| residual scale x2 | M4 | -0.169 (-0.202 to -0.139) | 0.454 (0.414 to 0.496) | 0.376 (0.329 to 0.421) | 0.051 (0.039 to 0.063) | 1.829 (1.801 to 1.858) |
| residual scale x0.5 | M3 | -0.140 (-0.173 to -0.108) | 0.470 (0.436 to 0.507) |  | 0.034 (0.024 to 0.046) | 1.819 (1.792 to 1.847) |
| residual scale x0.5 | M4 | -0.169 (-0.201 to -0.138) | 0.455 (0.416 to 0.496) | 0.376 (0.329 to 0.423) | 0.051 (0.039 to 0.064) | 1.829 (1.801 to 1.857) |
| slope SD scale x2 | M3 | -0.140 (-0.172 to -0.109) | 0.471 (0.436 to 0.506) |  | 0.034 (0.024 to 0.046) | 1.820 (1.793 to 1.847) |
| slope SD scale x2 | M4 | -0.169 (-0.202 to -0.137) | 0.455 (0.414 to 0.497) | 0.376 (0.325 to 0.424) | 0.051 (0.039 to 0.065) | 1.829 (1.801 to 1.858) |
| slope SD scale x0.5 | M3 | -0.140 (-0.172 to -0.107) | 0.468 (0.435 to 0.504) |  | 0.033 (0.024 to 0.045) | 1.820 (1.792 to 1.848) |
| slope SD scale x0.5 | M4 | -0.169 (-0.201 to -0.137) | 0.454 (0.414 to 0.494) | 0.376 (0.330 to 0.423) | 0.051 (0.039 to 0.064) | 1.829 (1.801 to 1.858) |
| intercept SD scale x2 | M3 | -0.140 (-0.173 to -0.107) | 0.470 (0.437 to 0.505) |  | 0.034 (0.024 to 0.046) | 1.820 (1.792 to 1.848) |
| intercept SD scale x2 | M4 | -0.169 (-0.202 to -0.137) | 0.455 (0.414 to 0.498) | 0.376 (0.327 to 0.425) | 0.051 (0.039 to 0.065) | 1.829 (1.800 to 1.859) |
| intercept SD scale x0.5 | M3 | -0.140 (-0.173 to -0.107) | 0.470 (0.437 to 0.505) |  | 0.034 (0.024 to 0.046) | 1.819 (1.793 to 1.848) |
| intercept SD scale x0.5 | M4 | -0.169 (-0.201 to -0.137) | 0.455 (0.414 to 0.497) | 0.376 (0.329 to 0.424) | 0.051 (0.039 to 0.064) | 1.829 (1.802 to 1.857) |
| skew scale x2 | M4 | -0.169 (-0.201 to -0.136) | 0.455 (0.414 to 0.498) | 0.376 (0.330 to 0.425) | 0.051 (0.039 to 0.065) | 1.829 (1.801 to 1.856) |
| skew scale x0.5 | M4 | -0.169 (-0.200 to -0.138) | 0.454 (0.414 to 0.496) | 0.374 (0.326 to 0.418) | 0.051 (0.039 to 0.063) | 1.829 (1.800 to 1.858) |
| correlation uniform | M3 | -0.140 (-0.172 to -0.107) | 0.470 (0.436 to 0.505) |  | 0.034 (0.024 to 0.046) | 1.820 (1.793 to 1.847) |
| correlation uniform | M4 | -0.170 (-0.203 to -0.138) | 0.454 (0.413 to 0.496) | 0.378 (0.329 to 0.425) | 0.051 (0.039 to 0.065) | 1.830 (1.801 to 1.859) |
| correlation shape 4 | M3 | -0.140 (-0.172 to -0.107) | 0.470 (0.435 to 0.506) |  | 0.034 (0.024 to 0.045) | 1.819 (1.792 to 1.847) |
| correlation shape 4 | M4 | -0.169 (-0.202 to -0.137) | 0.455 (0.416 to 0.498) | 0.374 (0.328 to 0.421) | 0.051 (0.039 to 0.064) | 1.828 (1.800 to 1.858) |
| main | M5 | -0.184 (-0.245 to -0.126) | 0.321 (0.257 to 0.395) | 0.290 (0.211 to 0.369) | 0.025 (0.009 to 0.048) | 1.767 (1.701 to 1.835) |
| learning scale x2 | M5 | -0.184 (-0.248 to -0.124) | 0.322 (0.258 to 0.393) | 0.290 (0.212 to 0.368) | 0.025 (0.009 to 0.048) | 1.767 (1.703 to 1.834) |
| learning scale x0.5 | M5 | -0.184 (-0.246 to -0.126) | 0.324 (0.259 to 0.397) | 0.293 (0.219 to 0.374) | 0.026 (0.010 to 0.049) | 1.766 (1.704 to 1.834) |
| noise trend scale x2 | M5 | -0.182 (-0.244 to -0.123) | 0.319 (0.255 to 0.392) | 0.286 (0.205 to 0.368) | 0.025 (0.008 to 0.047) | 1.777 (1.710 to 1.846) |
| noise trend scale x0.5 | M5 | -0.189 (-0.250 to -0.129) | 0.328 (0.262 to 0.404) | 0.299 (0.222 to 0.383) | 0.028 (0.010 to 0.052) | 1.737 (1.674 to 1.803) |

| Priors | δ | κ1 | κ2 |
|:---|---:|---:|---:|
| main | 0.375 (0.208 to 0.546) | 1.084 (0.984 to 1.185) | -0.552 (-0.631 to -0.472) |
| learning scale x2 | 0.376 (0.202 to 0.545) | 1.085 (0.985 to 1.187) | -0.552 (-0.627 to -0.474) |
| learning scale x0.5 | 0.371 (0.200 to 0.533) | 1.083 (0.984 to 1.180) | -0.552 (-0.626 to -0.475) |
| noise trend scale x2 | 0.371 (0.204 to 0.539) | 1.112 (1.010 to 1.212) | -0.575 (-0.652 to -0.496) |
| noise trend scale x0.5 | 0.384 (0.205 to 0.557) | 0.994 (0.897 to 1.091) | -0.474 (-0.549 to -0.394) |

M5

## 6. M6, pointwise censored model (feasibility)

| Data | Model | Patients / eyes / exams | Values | At 0 dB | Minutes | Highest R-hat | Lowest ESS | Divergences | Meets the rule |
|:---|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| synthetic | M6 | 60 / 104 / 613 | 31,876 | 2.8% | 5.0 | 1.014 | 299 | 0 | **no** |
| synthetic | M6 without censoring | 60 / 104 / 613 | 31,876 | 2.8% | 4.7 | 1.015 | 536 | 0 | **no** |
| development | M6 | 60 / 104 / 756 | 39,312 | 9.1% | 7.7 | 1.035 | 110 | 0 | **no** |
| development | M6 without censoring | 60 / 104 / 756 | 39,312 | 9.1% | 6.8 | 1.012 | 265 | 0 | **no** |

| Data | Model | Parameter | Truth | Mean | 95% credible interval |
|:---|:---|:---|---:|---:|---:|
| synthetic | M6 | level | 18.00 | 17.988 | 16.564 to 19.489 |
| synthetic | M6 | rate | -0.40 | -0.349 | -0.466 to -0.226 |
| synthetic | M6 | tau patient\[1\] | 4.00 | 4.781 | 3.254 to 6.391 |
| synthetic | M6 | tau patient\[2\] | 0.40 | 0.373 | 0.236 to 0.489 |
| synthetic | M6 | tau eye\[1\] | 4.00 | 4.501 | 3.649 to 5.598 |
| synthetic | M6 | tau eye\[2\] | 0.30 | 0.307 | 0.219 to 0.419 |
| synthetic | M6 | tau region | 2.00 | 1.994 | 1.601 to 2.495 |
| synthetic | M6 | tau location | 6.00 | 5.976 | 5.857 to 6.097 |
| synthetic | M6 | tau visit | 0.80 | 0.733 | 0.673 to 0.797 |
| synthetic | M6 | sigma | 2.50 | 2.495 | 2.473 to 2.517 |
| synthetic | M6 without censoring | level | 18.00 | 18.055 | 16.568 to 19.525 |
| synthetic | M6 without censoring | rate | -0.40 | -0.338 | -0.457 to -0.222 |
| synthetic | M6 without censoring | tau patient\[1\] | 4.00 | 4.650 | 3.156 to 6.156 |
| synthetic | M6 without censoring | tau patient\[2\] | 0.40 | 0.367 | 0.248 to 0.488 |
| synthetic | M6 without censoring | tau eye\[1\] | 4.00 | 4.386 | 3.522 to 5.593 |
| synthetic | M6 without censoring | tau eye\[2\] | 0.30 | 0.296 | 0.207 to 0.405 |
| synthetic | M6 without censoring | tau region | 2.00 | 1.935 | 1.575 to 2.412 |
| synthetic | M6 without censoring | tau location | 6.00 | 5.841 | 5.725 to 5.961 |
| synthetic | M6 without censoring | tau visit | 0.80 | 0.714 | 0.659 to 0.776 |
| synthetic | M6 without censoring | sigma | 2.50 | 2.458 | 2.436 to 2.479 |
| development | M6 | level |  | 23.260 | 21.476 to 25.069 |
| development | M6 | rate |  | -0.271 | -0.398 to -0.145 |
| development | M6 | tau patient\[1\] |  | 6.105 | 4.614 to 7.687 |
| development | M6 | tau patient\[2\] |  | 0.351 | 0.211 to 0.491 |
| development | M6 | tau eye\[1\] |  | 4.240 | 3.382 to 5.332 |
| development | M6 | tau eye\[2\] |  | 0.221 | 0.028 to 0.368 |
| development | M6 | tau region |  | 2.352 | 1.924 to 2.916 |
| development | M6 | tau location |  | 5.362 | 5.252 to 5.474 |
| development | M6 | tau visit |  | 1.990 | 1.861 to 2.122 |
| development | M6 | sigma |  | 3.391 | 3.366 to 3.419 |
| development | M6 without censoring | level |  | 23.681 | 22.089 to 25.246 |
| development | M6 without censoring | rate |  | -0.239 | -0.352 to -0.129 |
| development | M6 without censoring | tau patient\[1\] |  | 5.481 | 4.217 to 6.919 |
| development | M6 without censoring | tau patient\[2\] |  | 0.282 | 0.135 to 0.410 |
| development | M6 without censoring | tau eye\[1\] |  | 3.811 | 3.064 to 4.776 |
| development | M6 without censoring | tau eye\[2\] |  | 0.246 | 0.109 to 0.375 |
| development | M6 without censoring | tau region |  | 2.217 | 1.811 to 2.717 |
| development | M6 without censoring | tau location |  | 4.727 | 4.630 to 4.827 |
| development | M6 without censoring | tau visit |  | 1.765 | 1.652 to 1.881 |
| development | M6 without censoring | sigma |  | 3.233 | 3.209 to 3.256 |

## 7. GRAPE with priors on the covariance (exploratory)

![](../results/phase3/figures/grape.png)

| Estimand | Priors | Bayesian mean | 95% credible interval | Phase 4A (lme4) | 95% confidence interval |
|:---|:---|---:|---:|---:|---:|
| Equal **true** baseline (β\*) | main | +0.165 | +0.055 to +0.276 | +0.178 | +0.063 to +0.307 |
| Equal age and IOP only (b3) | main | +0.068 | -0.028 to +0.161 | +0.067 | -0.021 to +0.161 |
| Equal **true** baseline (β\*) | priors alone, no data | +0.027 | -1.102 to +1.213 | +0.178 | +0.063 to +0.307 |
| Equal age and IOP only (b3) | priors alone, no data | +0.012 | -0.959 to +0.997 | +0.067 | -0.021 to +0.161 |
| Later exams, equal **observed** baseline | main | +0.140 | +0.010 to +0.263 | +0.140 | +0.028 to +0.252 |
| Later exams, equal **observed** baseline | priors alone, no data | +0.011 | -0.979 to +1.039 | +0.140 | +0.028 to +0.252 |
| Equal **true** baseline (β\*) | slope SD scale x2 | +0.168 | +0.056 to +0.285 | +0.178 | +0.063 to +0.307 |
| Equal age and IOP only (b3) | slope SD scale x2 | +0.068 | -0.031 to +0.168 | +0.067 | -0.021 to +0.161 |
| Later exams, equal **observed** baseline | slope SD scale x2 | +0.143 | +0.019 to +0.268 | +0.140 | +0.028 to +0.252 |
| Equal **true** baseline (β\*) | slope SD scale x0.5 | +0.154 | +0.049 to +0.259 | +0.178 | +0.063 to +0.307 |
| Equal age and IOP only (b3) | slope SD scale x0.5 | +0.069 | -0.022 to +0.161 | +0.067 | -0.021 to +0.161 |
| Later exams, equal **observed** baseline | slope SD scale x0.5 | +0.139 | +0.022 to +0.252 | +0.140 | +0.028 to +0.252 |
| Equal **true** baseline (β\*) | correlation uniform | +0.168 | +0.057 to +0.280 | +0.178 | +0.063 to +0.307 |
| Equal age and IOP only (b3) | correlation uniform | +0.068 | -0.031 to +0.166 | +0.067 | -0.021 to +0.161 |
| Later exams, equal **observed** baseline | correlation uniform | +0.137 | +0.015 to +0.268 | +0.140 | +0.028 to +0.252 |
| Equal **true** baseline (β\*) | correlation shape 4 | +0.160 | +0.049 to +0.268 | +0.178 | +0.063 to +0.307 |
| Equal age and IOP only (b3) | correlation shape 4 | +0.069 | -0.028 to +0.167 | +0.067 | -0.021 to +0.161 |
| Later exams, equal **observed** baseline | correlation shape 4 | +0.141 | +0.020 to +0.263 | +0.140 | +0.028 to +0.252 |
| Equal **true** baseline (β\*) | effect on rate SD x0.5 | +0.163 | +0.052 to +0.275 | +0.178 | +0.063 to +0.307 |
| Equal age and IOP only (b3) | effect on rate SD x0.5 | +0.067 | -0.026 to +0.160 | +0.067 | -0.021 to +0.161 |
| Later exams, equal **observed** baseline | effect on rate SD x0.5 | +0.132 | +0.009 to +0.253 | +0.140 | +0.028 to +0.252 |
| Equal **true** baseline (β\*) | effect on rate SD x2 | +0.166 | +0.050 to +0.281 | +0.178 | +0.063 to +0.307 |
| Equal age and IOP only (b3) | effect on rate SD x2 | +0.070 | -0.031 to +0.167 | +0.067 | -0.021 to +0.161 |
| Later exams, equal **observed** baseline | effect on rate SD x2 | +0.140 | +0.018 to +0.264 | +0.140 | +0.028 to +0.252 |

dB/year of mean sensitivity per 10 µm of thicker baseline RNFL.
Associations, not causal effects.

| Model | Parameter | Mean | 95% credible interval | Posterior SD / prior SD |
|:---|:---|---:|---:|---:|
| all exams | tau patient\[1\] | 3.582 | 2.937 to 4.288 | 0.11 |
| all exams | tau patient\[2\] | 0.678 | 0.460 to 0.885 | 0.36 |
| all exams | tau eye\[1\] | 2.833 | 2.415 to 3.319 | 0.07 |
| all exams | tau eye\[2\] | 0.472 | 0.242 to 0.691 | 0.37 |
| all exams | rho patient | -0.356 | -0.616 to -0.043 | 0.33 |
| all exams | rho eye | -0.136 | -0.453 to 0.223 | 0.39 |
| all exams | sigma | 1.474 | 1.391 to 1.565 | 0.04 |
| all exams | gamma | -0.051 | -0.087 to -0.015 | 0.19 |
| later exams | tau patient\[1\] | 1.232 | 0.634 to 1.710 | 0.09 |
| later exams | tau patient\[2\] | 0.526 | 0.095 to 0.820 | 0.59 |
| later exams | tau eye\[1\] | 0.902 | 0.410 to 1.427 | 0.09 |
| later exams | tau eye\[2\] | 0.466 | 0.203 to 0.731 | 0.45 |
| later exams | rho patient | -0.251 | -0.681 to 0.453 | 0.64 |
| later exams | rho eye | 0.506 | -0.073 to 0.930 | 0.62 |
| later exams | sigma | 1.434 | 1.336 to 1.535 | 0.04 |
| later exams | gamma | 0.005 | -0.158 to 0.184 | 0.77 |

Synthetic GRAPE data with known baseline confounding

| Estimand | Method | Data sets | Truth | Bias | RMSE | Coverage |
|:---|:---|---:|---:|---:|---:|---:|
| Equal **true** baseline (β\*) | Bayesian | 500 | 0.000 | +0.0125 ± 0.0018 | 0.0417 | 95.2% |
| Equal **true** baseline (β\*) | lme4 | 500 | 0.000 | -0.0011 ± 0.0019 | 0.0418 |  |
| Equal age and IOP only (b3) | Bayesian | 500 | 0.084 | -0.0023 ± 0.0016 | 0.0363 | 96.2% |
| Equal age and IOP only (b3) | lme4 | 500 | 0.084 | -0.0018 ± 0.0016 | 0.0367 |  |
| Later exams, equal **observed** baseline | Bayesian | 500 | 0.010 | +0.0003 ± 0.0022 | 0.0493 | 96.0% |
| Later exams, equal **observed** baseline | lme4 | 500 | 0.010 | +0.0001 ± 0.0022 | 0.0501 |  |

## Where the numbers come from

| Step           | Minutes | Made by commit | Uncommitted code |
|:---------------|--------:|:---------------|:-----------------|
| benchmark      |    19.1 | 4e427c8        | yes              |
| crossval       |    58.9 | 0e9d919        | yes              |
| crossval_m5    |   104.4 | 21ac36a        | yes              |
| figures        |     0.1 | 21ac36a        | yes              |
| fit            |     2.5 | 0e9d919        | yes              |
| fit_extensions |    19.8 | 21ac36a        | yes              |
| fit_m5         |   155.8 | 0e9d919        | yes              |
| grape          |    25.3 | 0e9d919        | yes              |
| inputs         |     0.1 | 21ac36a        | yes              |
| pointwise      |    25.4 | 0e9d919        | yes              |
| prior          |     0.2 | 152c125        | yes              |
| recovery       |    66.1 | 152c125        | yes              |
| sbc            |    87.5 | 152c125        | yes              |
| sensitivity    |    53.8 | 0e9d919        | yes              |
| sensitivity_m5 |    56.4 | 21ac36a        | yes              |
| slopes         |     5.8 | 152c125        | yes              |
| tables         |     6.2 | 21ac36a        | yes              |
| versions       |     1.8 | 152c125        | yes              |

| Software  | Version                                     |
|:----------|:--------------------------------------------|
| CmdStan   | 2.39.0                                      |
| Matrix    | 1.7.8                                       |
| R         | R version 4.6.2 (2026-10-29)                |
| arrow     | 26.0.1                                      |
| cmdstanr  | 1.0.0                                       |
| compiler  | g++ (Ubuntu 13.3.0-6ubuntu2~24.04.2) 13.3.0 |
| lme4      | 2.1.0                                       |
| posterior | 1.8.1                                       |
