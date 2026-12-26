# How far do the conclusions depend on their assumptions?


The [specification](PHASE_7_SPECIFICATION.md) with all scenarios and
labelling rules was committed before these analyses. The confirmatory
results are unchanged: H1 supported, H2 and H3 not shown. No protected
patient was used here.

> Intervals describe sampling error within one scenario. They do not
> cover the choice of scenario. “Robust” means robust to the scenarios
> listed, nothing more.

## 1. Every earlier conclusion

Of 24 conclusions, 7 are robust, 10 sensitive, 5 reversed and 2
unresolved. The [register](CONCLUSION_ROBUSTNESS_REGISTER.md) explains
each.

![](../results/phase7/figures/10_conclusions.png)

| ID | Phase | Conclusion | Label | Reason | Lowest | Highest | Not counted |
|:---|:---|:---|:---|:---|---:|---:|---:|
| P2-slope | 2 | Mean MTD falls in the development cohort (M3: -0.14 dB/year) | reversed | the sign changes in 4 of 53 scenarios, 4 of them planned | -0.338 | 0.107 | 27 |
| P2-timing | 2 | Exams come sooner after a fall in MTD | reversed | the sign changes in 1 of 2 scenarios, 1 of them planned | -0.022 | 0.078 | 0 |
| P2-gain-m0 | 2, C1 | M3 forecasts better than the mean of earlier exams (development 0.096 dB; protected 0.161 dB) | reversed | the sign changes in 1 of 35 scenarios, 1 of them planned | -0.001 | 0.218 | 11 |
| P2-gain-m1 | 2, C1 | M3 forecasts better than a line per eye | robust | same sign, size and interval above zero in all 35 scenarios | 0.329 | 1.214 | 11 |
| P2-reliability | 2 | Slopes from two to three years of follow-up are mostly noise | robust | holds in all 7 scenarios | 0.055 | 0.135 | 0 |
| P3-skew | 3 | Eye slopes are skewed towards fast loss by more than the noise models studied can produce | sensitive | holds in 6 of 7 scenarios | -0.336 | 0.007 | 0 |
| P3-size | 3 | The size of the mean slope does not depend on the model (M3 -0.140, M4 -0.169, M5 -0.194) | sensitive | holds in 5 of 6 scenarios | -0.169 | -0.131 | 1 |
| P3-h2 | 3, C1 | M4 was not shown to forecast better than M3 | unresolved | 2 needed checks can’t be done | -0.012 | 0.014 | 0 |
| P4-beta-star | 4A | Thicker baseline RNFL goes with slower loss at equal true baseline sensitivity (0.178) | sensitive | same sign in all 27 scenarios; interval includes zero in 1 | 0.105 | 0.371 | 12 |
| P4-b3 | 4A | The association at equal age and pressure alone is inconclusive (0.067) | reversed | a useful gain is shown in 2 of 18 scenarios | 0.047 | 0.279 | 0 |
| P4-later | 4A | The association on later exams at equal observed baseline is positive (0.140) | sensitive | same sign in all 18 scenarios; interval includes zero in 1 | 0.129 | 0.406 | 0 |
| P5-h3 | 5, C1 | Baseline age, MTD and PSD were not shown to predict later slopes usefully (development R2 0.038; protected 0.045) | reversed | a useful gain is shown in 1 of 43 scenarios | -0.046 | 0.145 | 3 |
| P5-damaged | 5 | Prediction almost vanishes in eyes at -4 dB or worse (R2 0.009) | unresolved | a useful gain can’t be excluded in 1 of 3 scenarios | -0.006 | 0.020 | 0 |
| P5-intervals | 5 | Model-based intervals of H3 are too narrow if noise grows with damage | robust | holds in all 3 scenarios | 0.486 | 0.788 | 0 |
| P6A-size | 6A | About 450 patients per arm give 80% power without enrichment (30% slowing, mixed model) | sensitive | holds in 6 of 12 scenarios | 252.000 | 2600.350 | 0 |
| P6A-clustered | 6A, 6B | Exams clustered at the start and end need no more patients than even ones | robust | holds in all 7 scenarios | 0.774 | 0.925 | 0 |
| P6B-fewer | 6B | Selecting on the weak score lowers the number randomised | sensitive | holds in 180 of 216 scenarios | 0.313 | 1.005 | 0 |
| P6B-exams | 6B | Selecting on the weak score does not lower the total number of exams | sensitive | holds in 187 of 216 scenarios | 0.716 | 2.327 | 0 |
| P6B-constant | 6B | If benefit is the same for everyone, enrichment does not reduce the number randomised | robust | holds in all 36 scenarios | 1.031 | 1.374 | 0 |
| P6B-mixed-error | 6B | The mixed model can declare an inactive drug effective if more treated fast progressors leave | robust | holds in all 3 scenarios | 0.108 | 0.448 | 0 |
| P6B-two-stage | 6B | Two-stage slopes keep their false positive rate under the dropout patterns studied | sensitive | holds in 7 of 9 scenarios | 0.048 | 0.184 | 0 |
| P6B-bias | 6B | Dropout that depends on the true rate makes the mixed model understate a real effect | sensitive | holds in 3 of 4 scenarios | -29.018 | 47.794 | 0 |
| P6B-endpoint | 6B | Multiplicity correction cannot repair an endpoint test that is biased by dropout | robust | holds in the only scenario | 0.182 | 0.182 | 1 |
| P6B-gap | 6B | A separate baseline shortly after screening does not remove regression to the mean if noise persists | sensitive | holds in 75 of 80 scenarios | -48.275 | -1.326 | 0 |

*Real development data, not confirmatory.*

Units differ by row and are given in the evidence table,
`results/phase7/conclusion_evidence.csv` (922 rows).

## 2. Validation of the methods

| Check | Method | Truth | Mean | Bias | Coverage | Planned | Result | No convergence |
|:---|:---|---:|---:|---:|---:|:---|:---|---:|
| R4, constant noise | right noise model | -0.140 | -0.144 | -0.004 ± 0.004 | 97% | should hold | recovered | 0 |
| R4, constant noise | SD of true slopes | 0.466 | 0.467 | 0.000 ± 0.004 |  | should hold | described | 0 |
| R4, level noise | right noise model | -0.140 | -0.142 | -0.002 ± 0.004 | 95% | should hold | recovered | 0 |
| R4, level noise | constant noise | -0.140 | -0.143 | -0.003 ± 0.004 | 96% | assumption broken on purpose | recovered | 0 |
| R4, level noise | SD of true slopes | 0.466 | 0.463 | -0.003 ± 0.004 |  | should hold | described | 0 |
| R4, level noise | SD of true slopes, constant noise | 0.466 | 0.462 | -0.005 ± 0.004 |  | assumption broken on purpose | described | 0 |
| R4, level noise | log noise SD at -30 dB against -6 dB | 0.500 | 0.489 | -0.011 ± 0.057 |  | should hold | described | 0 |
| R4, level noise | log noise SD at -18 dB against -6 dB | 0.400 | 0.400 | 0.000 ± 0.008 |  | should hold | described | 0 |
| R4, level noise | log noise SD at 0 dB against -6 dB | -0.300 | -0.286 | 0.014 ± 0.007 |  | should hold | described | 0 |
| R4, heavy tails noise | right noise model | -0.140 | -0.138 | 0.002 ± 0.005 | 90% | should hold | recovered | 0 |
| R4, heavy tails noise | constant noise | -0.140 | -0.138 | 0.002 ± 0.005 | 94% | assumption broken on purpose | recovered | 0 |
| R4, heavy tails noise | SD of true slopes | 0.466 | 0.440 | -0.026 ± 0.004 |  | should hold | described | 0 |
| R4, heavy tails noise | SD of true slopes, constant noise | 0.466 | 0.466 | -0.000 ± 0.004 |  | assumption broken on purpose | described | 0 |
| R4, same day noise | right noise model | -0.140 | -0.141 | -0.001 ± 0.004 | 97% | should hold | recovered | 0 |
| R4, same day noise | constant noise | -0.140 | -0.141 | -0.001 ± 0.004 | 96% | assumption broken on purpose | recovered | 0 |
| R4, same day noise | SD of true slopes | 0.466 | 0.467 | 0.001 ± 0.004 |  | should hold | described | 0 |
| R4, same day noise | SD of true slopes, constant noise | 0.466 | 0.495 | 0.029 ± 0.004 |  | assumption broken on purpose | described | 0 |
| R4, same day noise | same day share | 0.400 | 0.400 | 0.000 ± 0.004 |  | should hold | described | 0 |
| R4, serial noise | right noise model | -0.140 | -0.141 | -0.001 ± 0.004 | 95% | should hold | recovered | 0 |
| R4, serial noise | constant noise | -0.140 | -0.141 | -0.001 ± 0.004 | 92% | assumption broken on purpose | recovered | 0 |
| R4, serial noise | SD of true slopes | 0.466 | 0.462 | -0.004 ± 0.004 |  | should hold | described | 0 |
| R4, serial noise | SD of true slopes, constant noise | 0.466 | 0.504 | 0.038 ± 0.004 |  | assumption broken on purpose | described | 0 |
| R4, serial noise | serial share | 0.500 | 0.513 | 0.013 ± 0.009 |  | should hold | described | 0 |
| R4, serial noise | serial years | 2.000 | 2.482 | 0.482 ± 0.184 |  | should hold | described | 0 |
| R1, unrecorded values shifted by 0 dB | imputed with a shift of 0 dB | -0.137 | -0.139 | -0.002 ± 0.002 | 95% | should hold | recovered | 0 |
| R1, unrecorded values shifted by 0 dB | imputed with a shift of -0.5 dB | -0.137 | -0.187 | -0.050 ± 0.002 | 64% | assumption broken on purpose | not recovered | 0 |
| R1, unrecorded values shifted by 0 dB | recorded values only (M3) | -0.137 | -0.139 | -0.002 ± 0.002 | 94% | should hold | recovered | 0 |
| R1, unrecorded values shifted by -0.5 dB | imputed with a shift of 0 dB | -0.185 | -0.139 | 0.046 ± 0.002 | 68% | assumption broken on purpose | not recovered | 0 |
| R1, unrecorded values shifted by -0.5 dB | imputed with a shift of -0.5 dB | -0.185 | -0.187 | -0.002 ± 0.002 | 95% | should hold | recovered | 0 |
| R1, unrecorded values shifted by -0.5 dB | recorded values only (M3) | -0.185 | -0.139 | 0.046 ± 0.002 | 68% | assumption broken on purpose | not recovered | 0 |
| R3, visits follow the last recorded values, moderate link | M3 | -0.140 | -0.147 | -0.007 ± 0.004 | 96% | should hold | recovered | 0 |
| R3, visits follow the last recorded values, moderate link | population line, unweighted | -0.140 | -0.277 | -0.137 ± 0.012 | 70% | assumption broken on purpose | not recovered | 0 |
| R3, visits follow the last recorded values, moderate link | within eyes, unweighted | -0.140 | -0.192 | -0.052 ± 0.007 | 82% | assumption broken on purpose | not recovered | 0 |
| R3, visits follow the last recorded values, moderate link | population line, weighted | -0.140 | 0.030 | 0.170 ± 0.012 | 46% | should hold | not recovered | 0 |
| R3, visits follow the last recorded values, moderate link | within eyes, weighted | -0.140 | -0.109 | 0.031 ± 0.007 | 89% | should hold | not recovered | 0 |
| R3, visits follow the last recorded values, moderate link | hazard ratio per 5 dB of last change |  | 0.624 | ± |  | should hold | described | 0 |
| R3, visits follow the last recorded values, strong link | M3 | -0.140 | -0.173 | -0.033 ± 0.005 | 77% | should hold | not recovered | 0 |
| R3, visits follow the last recorded values, strong link | population line, unweighted | -0.140 | -0.409 | -0.269 ± 0.016 | 21% | assumption broken on purpose | not recovered | 0 |
| R3, visits follow the last recorded values, strong link | within eyes, unweighted | -0.140 | -0.254 | -0.114 ± 0.008 | 42% | assumption broken on purpose | not recovered | 0 |
| R3, visits follow the last recorded values, strong link | population line, weighted | -0.140 | 0.016 | 0.156 ± 0.012 | 59% | should hold | not recovered | 0 |
| R3, visits follow the last recorded values, strong link | within eyes, weighted | -0.140 | -0.140 | -0.000 ± 0.007 | 92% | should hold | recovered | 0 |
| R3, visits follow the last recorded values, strong link | hazard ratio per 5 dB of last change |  | 0.287 | ± |  | should hold | described | 0 |
| R3, visits follow the unseen true slope | M3 | -0.140 | -0.237 | -0.097 ± 0.005 | 16% | assumption broken on purpose | not recovered | 0 |
| R3, visits follow the unseen true slope | population line, unweighted | -0.140 | -0.412 | -0.272 ± 0.016 | 20% | assumption broken on purpose | not recovered | 0 |
| R3, visits follow the unseen true slope | within eyes, unweighted | -0.140 | -0.394 | -0.254 ± 0.010 | 2% | assumption broken on purpose | not recovered | 0 |
| R3, visits follow the unseen true slope | population line, weighted | -0.140 | -0.249 | -0.109 ± 0.013 | 76% | assumption broken on purpose | not recovered | 0 |
| R3, visits follow the unseen true slope | within eyes, weighted | -0.140 | -0.351 | -0.211 ± 0.009 | 4% | assumption broken on purpose | not recovered | 0 |
| R3, visits follow the unseen true slope | hazard ratio per 5 dB of last change |  | 0.950 | ± |  | assumption broken on purpose | described | 0 |
| R3, return depends on a recorded value | unweighted | 0.100 | 0.136 | 0.036 ± 0.003 | 66% | assumption broken on purpose | not recovered | 0 |
| R3, return depends on a recorded value | weighted | 0.100 | 0.102 | 0.002 ± 0.003 | 96% | should hold | recovered | 0 |
| R3, return depends on an unrecorded value | unweighted | 0.100 | 0.136 | 0.036 ± 0.003 | 64% | assumption broken on purpose | not recovered | 0 |
| R3, return depends on an unrecorded value | weighted | 0.100 | 0.136 | 0.036 ± 0.003 | 63% | assumption broken on purpose | not recovered | 0 |

*Invented outcomes with a known answer.*

200 data sets per check. ± is 1.96 Monte Carlo errors. The Python engine
repeats 18 accepted estimates from R; the largest difference is 4.7e-06.

## 3. R1 to R6: slope and forecasts

![](../results/phase7/figures/01_longitudinal.png)

| name | status | Mean slope (dB/year) | R2 of H3 | MAE gain over M0 (dB) | MAE gain over M1 (dB) | CRPS gain of M4 over M3 (dB) |
|:---|:---|:---|:---|:---|:---|:---|
| Main cohort | sap | -0.140 (-0.172 to -0.107) | 0.038 (0.004 to 0.074) | 0.096 (0.047 to 0.144) | 0.706 (0.573 to 0.842) | 0.003 (-0.010 to 0.018) |
| Baseline MTD -4 dB or worse | sap | -0.150 (-0.197 to -0.103) | 0.009 (-0.027 to 0.046) | 0.131 (0.057 to 0.212) | 0.893 (0.714 to 1.074) | 0.003 (-0.017 to 0.028) |
| Baseline MTD -6 dB or worse | extension | -0.162 (-0.228 to -0.095) | -0.006 (-0.054 to 0.037) | 0.183 (0.080 to 0.301) | 0.905 (0.675 to 1.145) | 0.007 (-0.021 to 0.043) |
| Baseline MTD -1 dB or worse | extension | -0.137 (-0.167 to -0.107) | 0.040 (0.008 to 0.075) | 0.093 (0.046 to 0.140) | 0.707 (0.585 to 0.838) |  |
| Exams above +5 dB kept | sap | -0.134 (-0.167 to -0.101) | 0.038 (0.004 to 0.074) | 0.092 (0.046 to 0.139) | 0.700 (0.567 to 0.837) |  |
| Four history exams | sap |  |  | 0.099 (0.028 to 0.170) | 0.542 (0.443 to 0.643) | 0.014 (0.004 to 0.024) |
| Five history exams | sap |  |  | 0.218 (0.120 to 0.319) | 0.329 (0.233 to 0.432) | -0.012 (-0.034 to 0.009) |
| First exam dropped (learning) | sap | -0.212 (-0.250 to -0.175) | 0.039 (-0.007 to 0.086) | 0.068 (0.010 to 0.127) | 0.948 (0.773 to 1.130) |  |
| First two exams dropped | extension | -0.253 (-0.294 to -0.211) | 0.145 (0.064 to 0.221) | 0.129 (0.055 to 0.202) | 0.894 (0.675 to 1.126) |  |
| All suspected repeated people removed | sap | -0.136 (-0.169 to -0.103) | 0.043 (0.006 to 0.080) | 0.098 (0.048 to 0.148) | 0.708 (0.578 to 0.844) | 0.001 (-0.011 to 0.016) |
| Baseline from three exams | extension | -0.149 (-0.182 to -0.117) | 0.039 (-0.006 to 0.083) | 0.089 (0.037 to 0.139) | 0.711 (0.584 to 0.847) |  |
| Five or more exams | extension | -0.199 (-0.233 to -0.165) | 0.038 (0.004 to 0.074) | 0.079 (0.030 to 0.130) | 0.690 (0.557 to 0.827) | -0.001 (-0.013 to 0.011) |
| Three or more years of follow-up | extension | -0.172 (-0.203 to -0.140) | 0.038 (0.004 to 0.074) | 0.087 (0.038 to 0.137) | 0.698 (0.563 to 0.834) | 0.003 (-0.010 to 0.018) |
| Exams below -30 dB removed | extension | -0.141 (-0.173 to -0.109) | 0.038 (0.003 to 0.074) | 0.091 (0.043 to 0.141) | 0.706 (0.581 to 0.841) |  |
| Follow-up cut at five years | extension | -0.080 (-0.125 to -0.034) | 0.027 (-0.051 to 0.104) | 0.039 (-0.001 to 0.080) | 0.840 (0.695 to 0.986) |  |
| One random eye (R6) | sap | -0.157 (-0.191 to -0.124) | 0.035 (-0.008 to 0.079) | 0.080 (0.027 to 0.134) | 0.702 (0.547 to 0.860) | 0.003 (-0.011 to 0.019) |

*Real development data, not confirmatory.*

Patients / eyes / exams behind each cell:

| name | Mean slope (dB/year) | R2 of H3 | MAE gain over M0 (dB) | MAE gain over M1 (dB) | CRPS gain of M4 over M3 (dB) |
|:---|:---|:---|:---|:---|:---|
| Main cohort | 1,423 / 2,486 / 12,992 | 456 / 769 / 4,857 | 752 / 1,301 / 5,275 | 752 / 1,301 / 5,275 | 752 / 1,301 |
| Baseline MTD -4 dB or worse | 1,036 / 1,613 / 8,289 | 319 / 473 / 2,963 | 534 / 818 / 3,319 | 534 / 818 / 3,319 | 534 / 818 |
| Baseline MTD -6 dB or worse | 725 / 1,029 / 5,329 | 218 / 299 / 1,909 | 381 / 533 / 2,160 | 381 / 533 / 2,160 | 381 / 533 |
| Baseline MTD -1 dB or worse | 1,503 / 2,787 / 14,630 | 485 / 876 / 5,556 | 755 / 1,395 / 5,652 | 755 / 1,395 / 5,652 |  |
| Exams above +5 dB kept | 1,424 / 2,485 / 12,990 | 456 / 769 / 4,858 | 752 / 1,299 / 5,269 | 752 / 1,299 / 5,269 |  |
| Four history exams |  |  | 548 / 934 / 4,683 | 548 / 934 / 4,683 | 548 / 934 |
| Five history exams |  |  | 370 / 623 / 3,741 | 370 / 623 / 3,741 | 370 / 623 |
| First exam dropped (learning) | 971 / 1,691 / 8,846 | 314 / 522 / 3,299 | 520 / 895 / 3,629 | 520 / 895 / 3,629 |  |
| First two exams dropped | 669 / 1,156 / 6,111 | 223 / 369 / 2,351 | 345 / 592 / 2,408 | 345 / 592 / 2,408 |  |
| All suspected repeated people removed | 1,411 / 2,464 / 12,809 | 446 / 751 / 4,724 | 744 / 1,286 / 5,215 | 744 / 1,286 / 5,215 | 744 / 1,286 |
| Baseline from three exams | 1,428 / 2,510 / 13,149 | 315 / 532 / 3,375 | 744 / 1,312 / 5,316 | 744 / 1,312 / 5,316 |  |
| Five or more exams | 690 / 1,181 / 8,524 | 456 / 769 / 4,857 | 752 / 1,301 / 5,275 | 752 / 1,301 / 5,275 | 594 / 1,011 |
| Three or more years of follow-up | 979 / 1,711 / 10,276 | 456 / 769 / 4,857 | 752 / 1,301 / 5,275 | 752 / 1,301 / 5,275 | 707 / 1,227 |
| Exams below -30 dB removed | 1,420 / 2,475 / 12,934 | 456 / 768 / 4,844 | 751 / 1,295 / 5,251 | 751 / 1,295 / 5,251 |  |
| Follow-up cut at five years | 1,288 / 2,242 / 9,137 | 120 / 184 / 870 | 574 / 986 / 4,013 | 574 / 986 / 4,013 |  |

*Real development data, not confirmatory.*

### R1. Values never recorded

![](../results/phase7/figures/02_missing_values.png)

| Completed to year | Assumption | dB or dB/year | Status | Mean slope | Share of exams imputed | Share of variance from missing exams |
|---:|:---|---:|:---|---:|---:|---:|
| 5 | shift | 0.00 | sap | -0.141 (-0.176 to -0.106) | 15% | 31% |
| 5 | shift | -0.25 | sap | -0.165 (-0.200 to -0.130) | 15% | 31% |
| 5 | shift | -0.50 | sap | -0.189 (-0.224 to -0.154) | 15% | 30% |
| 5 | shift | -0.75 | sap | -0.213 (-0.247 to -0.178) | 15% | 30% |
| 5 | shift | -1.00 | sap | -0.237 (-0.272 to -0.202) | 15% | 30% |
| 5 | shift | 2.00 | extension | 0.058 (0.019 to 0.097) | 15% | 30% |
| 5 | shift | 1.00 | extension | -0.043 (-0.080 to -0.007) | 15% | 31% |
| 5 | shift | 0.50 | extension | -0.093 (-0.128 to -0.057) | 15% | 31% |
| 5 | shift | -2.00 | extension | -0.334 (-0.370 to -0.298) | 15% | 29% |
| 5 | shift | -4.00 | extension | -0.538 (-0.581 to -0.496) | 15% | 25% |
| 5 | drift | -0.10 | extension | -0.158 (-0.193 to -0.124) | 15% | 31% |
| 5 | drift | -0.25 | extension | -0.185 (-0.219 to -0.150) | 15% | 30% |
| 5 | drift | -0.50 | extension | -0.228 (-0.263 to -0.193) | 15% | 30% |
| 8 | shift | 0.00 | sap | -0.139 (-0.170 to -0.108) | 36% | 31% |
| 8 | shift | -0.25 | sap | -0.168 (-0.199 to -0.137) | 36% | 31% |
| 8 | shift | -0.50 | sap | -0.197 (-0.228 to -0.166) | 36% | 31% |
| 8 | shift | -0.75 | sap | -0.226 (-0.257 to -0.195) | 36% | 31% |
| 8 | shift | -1.00 | sap | -0.255 (-0.286 to -0.224) | 36% | 31% |
| 8 | shift | 2.00 | extension | 0.092 (0.060 to 0.125) | 36% | 28% |
| 8 | shift | 1.00 | extension | -0.024 (-0.055 to 0.008) | 36% | 30% |
| 8 | shift | 0.50 | extension | -0.081 (-0.113 to -0.050) | 36% | 31% |
| 8 | shift | -2.00 | extension | -0.370 (-0.402 to -0.338) | 36% | 30% |
| 8 | shift | -4.00 | extension | -0.601 (-0.634 to -0.567) | 36% | 27% |
| 8 | drift | -0.10 | extension | -0.179 (-0.210 to -0.148) | 36% | 31% |
| 8 | drift | -0.25 | extension | -0.239 (-0.270 to -0.207) | 36% | 31% |
| 8 | drift | -0.50 | extension | -0.338 (-0.370 to -0.306) | 36% | 30% |

*Real development data, not confirmatory.*

| Completed to year | Assumption | Event | At | Extrapolated |
|---:|:---|:---|---:|:---|
| 5 | shift | mean slope is zero | 1.42 |  |
| 5 | shift | interval includes zero | 1.06 |  |
| 5 | drift | mean slope is zero | 0.81 | yes, beyond the range tried |
| 5 | drift | interval includes zero | 0.61 | yes, beyond the range tried |
| 8 | shift | mean slope is zero | 1.20 |  |
| 8 | shift | interval includes zero | 0.93 |  |
| 8 | drift | mean slope is zero | 0.35 | yes, beyond the range tried |
| 8 | drift | interval includes zero | 0.27 | yes, beyond the range tried |

*Real development data, not confirmatory.*

| Part | Quantity | Centred on | Shift or count | Patients | Result | Note |
|:---|:---|:---|---:|---:|---:|:---|
| H1 | eyes with a target |  | 1,301 |  |  |  |
| H1 | eyes with a landmark and no target |  | 1,185 |  |  |  |
| H1 | patients with any landmark |  | 1,423 |  |  |  |
| H1 | MAE gain over M0 (dB) | M3 | 0 | 1,423 | 0.100 (0.073 to 0.129) |  |
| H1 | MAE gain over M1 (dB) | M3 | 0 | 1,423 | 0.888 (0.787 to 0.992) |  |
| H1 | MAE gain over M0 (dB) | M3 | -0.25 | 1,423 | 0.112 (0.085 to 0.141) |  |
| H1 | MAE gain over M1 (dB) | M3 | -0.25 | 1,423 | 0.897 (0.795 to 1.001) |  |
| H1 | MAE gain over M0 (dB) | M3 | -0.5 | 1,423 | 0.123 (0.096 to 0.153) |  |
| H1 | MAE gain over M1 (dB) | M3 | -0.5 | 1,423 | 0.902 (0.800 to 1.007) |  |
| H1 | MAE gain over M0 (dB) | M3 | -0.75 | 1,423 | 0.134 (0.106 to 0.165) |  |
| H1 | MAE gain over M1 (dB) | M3 | -0.75 | 1,423 | 0.905 (0.802 to 1.011) |  |
| H1 | MAE gain over M0 (dB) | M3 | -1 | 1,423 | 0.144 (0.116 to 0.175) |  |
| H1 | MAE gain over M1 (dB) | M3 | -1 | 1,423 | 0.905 (0.801 to 1.011) |  |
| H1 | MAE gain over M0 (dB) | M3 | 2 | 1,423 | 0.000 (-0.029 to 0.030) |  |
| H1 | MAE gain over M1 (dB) | M3 | 2 | 1,423 | 0.734 (0.639 to 0.835) |  |
| H1 | MAE gain over M0 (dB) | M3 | 1 | 1,423 | 0.049 (0.022 to 0.077) |  |
| H1 | MAE gain over M1 (dB) | M3 | 1 | 1,423 | 0.828 (0.730 to 0.929) |  |
| H1 | MAE gain over M0 (dB) | M3 | 0.5 | 1,423 | 0.075 (0.048 to 0.104) |  |
| H1 | MAE gain over M1 (dB) | M3 | 0.5 | 1,423 | 0.863 (0.764 to 0.966) |  |
| H1 | MAE gain over M0 (dB) | M3 | -2 | 1,423 | 0.175 (0.145 to 0.209) |  |
| H1 | MAE gain over M1 (dB) | M3 | -2 | 1,423 | 0.882 (0.777 to 0.993) |  |
| H1 | MAE gain over M0 (dB) | M3 | -4 | 1,423 | 0.202 (0.168 to 0.240) |  |
| H1 | MAE gain over M1 (dB) | M3 | -4 | 1,423 | 0.775 (0.663 to 0.892) |  |
| H1 | MAE gain over M0 reaches 0 dB | M3 | 2.0008 |  |  |  |
| H1 | MAE gain over M0 reaches 0 dB | M3 |  |  |  | not reached in the range searched |
| H1 | MAE gain over M0 reaches 0.1 dB | M3 |  |  |  | not reached in the range searched |
| H1 | MAE gain over M0 reaches 0.1 dB | M3 | -0.0055789 |  |  |  |
| H1 | MAE gain over M1 reaches 0 dB | M3 |  |  |  | not reached in the range searched |
| H1 | MAE gain over M1 reaches 0 dB | M3 |  |  |  | not reached in the range searched |
| H1 | MAE gain over M0 (dB) | M0 | 0 | 1,423 | -0.001 (-0.030 to 0.028) |  |
| H1 | MAE gain over M1 (dB) | M0 | 0 | 1,423 | 0.978 (0.871 to 1.088) |  |
| H1 | MAE gain over M0 (dB) | M0 | -0.25 | 1,423 | 0.011 (-0.017 to 0.040) |  |
| H1 | MAE gain over M1 (dB) | M0 | -0.25 | 1,423 | 0.988 (0.882 to 1.098) |  |
| H1 | MAE gain over M0 (dB) | M0 | -0.5 | 1,423 | 0.024 (-0.004 to 0.052) |  |
| H1 | MAE gain over M1 (dB) | M0 | -0.5 | 1,423 | 0.997 (0.890 to 1.107) |  |
| H1 | MAE gain over M0 (dB) | M0 | -0.75 | 1,423 | 0.036 (0.009 to 0.065) |  |
| H1 | MAE gain over M1 (dB) | M0 | -0.75 | 1,423 | 1.002 (0.895 to 1.113) |  |
| H1 | MAE gain over M0 (dB) | M0 | -1 | 1,423 | 0.049 (0.021 to 0.078) |  |
| H1 | MAE gain over M1 (dB) | M0 | -1 | 1,423 | 1.004 (0.896 to 1.115) |  |
| H1 | MAE gain over M0 (dB) | M0 | 2 | 1,423 | -0.077 (-0.109 to -0.044) |  |
| H1 | MAE gain over M1 (dB) | M0 | 2 | 1,423 | 0.805 (0.703 to 0.912) |  |
| H1 | MAE gain over M0 (dB) | M0 | 1 | 1,423 | -0.045 (-0.075 to -0.015) |  |
| H1 | MAE gain over M1 (dB) | M0 | 1 | 1,423 | 0.907 (0.803 to 1.016) |  |
| H1 | MAE gain over M0 (dB) | M0 | 0.5 | 1,423 | -0.025 (-0.054 to 0.005) |  |
| H1 | MAE gain over M1 (dB) | M0 | 0.5 | 1,423 | 0.947 (0.842 to 1.056) |  |
| H1 | MAE gain over M0 (dB) | M0 | -2 | 1,423 | 0.098 (0.070 to 0.129) |  |
| H1 | MAE gain over M1 (dB) | M0 | -2 | 1,423 | 0.985 (0.877 to 1.099) |  |
| H1 | MAE gain over M0 (dB) | M0 | -4 | 1,423 | 0.167 (0.135 to 0.200) |  |
| H1 | MAE gain over M1 (dB) | M0 | -4 | 1,423 | 0.868 (0.757 to 0.985) |  |
| H1 | MAE gain over M0 reaches 0 dB | M0 |  |  |  | not reached in the range searched |
| H1 | MAE gain over M0 reaches 0 dB | M0 | -0.027891 |  |  |  |
| H1 | MAE gain over M0 reaches 0.1 dB | M0 |  |  |  | not reached in the range searched |
| H1 | MAE gain over M0 reaches 0.1 dB | M0 | -2.0368 |  |  |  |
| H1 | MAE gain over M1 reaches 0 dB | M0 |  |  |  | not reached in the range searched |
| H1 | MAE gain over M1 reaches 0 dB | M0 |  |  |  | not reached in the range searched |
| H2 | CRPS gain of M4 reaches 0 dB |  | -0.0030364 |  |  | gain needed among patients without any target |
| H2 | CRPS gain of M4 reaches 0.05 dB |  | 0.103 |  |  | gain needed among patients without any target |

*Real development data, not confirmatory.*

| Quantity | Shift or count | Strength | Result | Note |
|:---|---:|---:|---:|:---|
| eyes with a later slope | 769 |  |  |  |
| eyes without a later slope | 3,606 |  |  |  |
| R2 of H3 | -0.5 | 0 | -0.033 |  |
| R2 of H3 | -0.5 | 0.5 | 0.001 |  |
| R2 of H3 | -0.5 | 1 | 0.034 |  |
| R2 of H3 | -0.5 | 1.5 | 0.065 |  |
| R2 of H3 | -0.5 | 2 | 0.092 |  |
| R2 of H3 | -0.25 | 0 | -0.043 |  |
| R2 of H3 | -0.25 | 0.5 | 0.004 |  |
| R2 of H3 | -0.25 | 1 | 0.049 |  |
| R2 of H3 | -0.25 | 1.5 | 0.088 |  |
| R2 of H3 | -0.25 | 2 | 0.122 |  |
| R2 of H3 | -0.1 | 0 | -0.046 |  |
| R2 of H3 | -0.1 | 0.5 | 0.006 |  |
| R2 of H3 | -0.1 | 1 | 0.055 |  |
| R2 of H3 | -0.1 | 1.5 | 0.099 |  |
| R2 of H3 | -0.1 | 2 | 0.135 |  |
| R2 of H3 | 0 | 0 | -0.046 |  |
| R2 of H3 | 0 | 0.5 | 0.007 |  |
| R2 of H3 | 0 | 1 | 0.057 |  |
| R2 of H3 | 0 | 1.5 | 0.101 |  |
| R2 of H3 | 0 | 2 | 0.138 |  |
| R2 of H3 | 0.1 | 0 | -0.045 |  |
| R2 of H3 | 0.1 | 0.5 | 0.008 |  |
| R2 of H3 | 0.1 | 1 | 0.057 |  |
| R2 of H3 | 0.1 | 1.5 | 0.100 |  |
| R2 of H3 | 0.1 | 2 | 0.136 |  |
| R2 reaches 0.05 | 0.92504 |  |  | strength of prediction needed among eyes without a later slope |

*Real development data, not confirmatory.*

### R2. Early and late

| Analysis | Group | Measure | Result | Patients | Eyes |
|:---|:---|:---|---:|---:|---:|
| whole follow-up | 1: under 3.12 years | Mean slope (dB/year) | 0.034 (-0.055 to 0.122) | 486 | 827 |
| whole follow-up | 2: 3.12 to 5.43 years | Mean slope (dB/year) | -0.149 (-0.205 to -0.094) | 483 | 830 |
| whole follow-up | 3: 5.43 years or more | Mean slope (dB/year) | -0.173 (-0.217 to -0.129) | 478 | 829 |
| whole follow-up | average over groups (3 groups) | Mean slope (dB/year) | -0.096 (-0.134 to -0.058) | 1,423 | 2,486 |
| whole follow-up | last minus first group (3 groups) | Mean slope (dB/year) | -0.207 (-0.306 to -0.108) | 1,423 | 2,486 |
| first 3 years only | 1: under 3.12 years | Mean slope (dB/year) | 0.065 (-0.051 to 0.182) | 478 | 815 |
| first 3 years only | 2: 3.12 to 5.43 years | Mean slope (dB/year) | -0.136 (-0.268 to -0.003) | 323 | 542 |
| first 3 years only | 3: 5.43 years or more | Mean slope (dB/year) | -0.016 (-0.176 to 0.145) | 228 | 380 |
| first 3 years only | average over groups (3 groups) | Mean slope (dB/year) | -0.015 (-0.093 to 0.063) | 1,011 | 1,737 |
| first 3 years only | last minus first group (3 groups) | Mean slope (dB/year) | -0.081 (-0.280 to 0.117) | 1,011 | 1,737 |
| whole follow-up | early leaver | Mean slope (dB/year) | 0.090 (-0.004 to 0.184) | 455 | 775 |
| whole follow-up | late leaver | Mean slope (dB/year) | -0.170 (-0.204 to -0.136) | 979 | 1,711 |
| whole follow-up | average over groups (2 groups) | Mean slope (dB/year) | -0.088 (-0.125 to -0.050) | 1,423 | 2,486 |
| whole follow-up | last minus first group (2 groups) | Mean slope (dB/year) | -0.260 (-0.359 to -0.160) | 1,423 | 2,486 |
| first 3 years only | early leaver | Mean slope (dB/year) | 0.107 (-0.012 to 0.227) | 455 | 775 |
| first 3 years only | late leaver | Mean slope (dB/year) | -0.111 (-0.212 to -0.010) | 566 | 962 |
| first 3 years only | average over groups (2 groups) | Mean slope (dB/year) | -0.014 (-0.092 to 0.064) | 1,011 | 1,737 |
| first 3 years only | last minus first group (2 groups) | Mean slope (dB/year) | -0.218 (-0.374 to -0.063) | 1,011 | 1,737 |
| first 3 years only | everyone | Mean slope (dB/year) | -0.020 (-0.098 to 0.058) | 1,011 | 1,737 |
| same eyes, 5 years or more | first half | Least-squares slope (dB/year) | -0.136 (-0.212 to -0.059) | 314 | 526 |
| same eyes, 5 years or more | second half | Least-squares slope (dB/year) | -0.303 (-0.385 to -0.221) | 314 | 526 |
| same eyes, 5 years or more | second minus first half | Least-squares slope (dB/year) | -0.168 (-0.272 to -0.063) | 314 | 526 |
| same eyes, 5 years or more | second minus first half, weighted by precision | Least-squares slope (dB/year) | -0.180 (-0.272 to -0.088) | 314 | 526 |
| forecasts by total follow-up | 0 to 3.12 years | MAE gain over M0 (dB) | 0.061 (-0.019 to 0.144) | 64 | 102 |
| forecasts by total follow-up | 0 to 3.12 years | MAE gain over M1 (dB) | 1.214 (0.657 to 1.815) | 64 | 102 |
| forecasts by total follow-up | 0 to 3.12 years | CRPS gain of M4 over M3 (dB) | -0.005 (-0.024 to 0.011) | 64 | 102 |
| precision by total follow-up | 0 to 3.12 years | Median reliability of a slope | 0.135 (0.090 to 0.196) | 486 | 827 |
| forecasts by total follow-up | 3.12 to 5.43 years | MAE gain over M0 (dB) | 0.045 (-0.004 to 0.093) | 329 | 564 |
| forecasts by total follow-up | 3.12 to 5.43 years | MAE gain over M1 (dB) | 0.797 (0.587 to 1.012) | 329 | 564 |
| forecasts by total follow-up | 3.12 to 5.43 years | CRPS gain of M4 over M3 (dB) | -0.004 (-0.024 to 0.024) | 329 | 564 |
| precision by total follow-up | 3.12 to 5.43 years | Median reliability of a slope | 0.419 (0.346 to 0.499) | 483 | 830 |
| forecasts by total follow-up | 5.43 years or more | MAE gain over M0 (dB) | 0.150 (0.063 to 0.245) | 371 | 635 |
| forecasts by total follow-up | 5.43 years or more | MAE gain over M1 (dB) | 0.524 (0.374 to 0.689) | 371 | 635 |
| forecasts by total follow-up | 5.43 years or more | CRPS gain of M4 over M3 (dB) | 0.010 (-0.006 to 0.029) | 371 | 635 |
| precision by total follow-up | 5.43 years or more | Median reliability of a slope | 0.848 (0.702 to 0.925) | 478 | 829 |

*Real development data, not confirmatory.*

Groups by follow-up hold different people. Their difference is not
acceleration within a patient.

### R3. Visit timing and return

![](../results/phase7/figures/03_weights.png)

| Predictors | Term              | Hazard ratio of the next exam | Waits | Patients |
|:-----------|:------------------|------------------------------:|------:|---------:|
| plan       | last mtd          |        0.916 (0.890 to 0.942) | 8,179 |    1,483 |
| plan       | last change       |        1.022 (0.967 to 1.081) | 8,179 |    1,483 |
| wider      | last mtd          |        0.935 (0.911 to 0.960) | 8,179 |    1,483 |
| wider      | last change       |        0.925 (0.869 to 0.986) | 8,179 |    1,483 |
| wider      | log previous wait |        0.730 (0.683 to 0.780) | 8,179 |    1,483 |
| wider      | exam number       |        1.017 (1.006 to 1.029) | 8,179 |    1,483 |
| wider      | age decades       |        1.012 (0.981 to 1.044) | 8,179 |    1,483 |

*Real development data, not confirmatory.*

| Weights | Predictors | Cut at | Rows | Effective rows | Smallest | Largest | Largest uncut | Smallest chance |
|:---|:---|:---|---:|---:|---:|---:|---:|---:|
| inverse intensity | plan | 1% to 99% | 12,992 | 12,922 | 0.73 | 1.11 | 1.15 |  |
| inverse intensity | plan | 5% to 95% | 12,992 | 12,938 | 0.84 | 1.09 | 1.15 |  |
| inverse intensity | plan | 0% to 100% | 12,992 | 12,919 | 0.65 | 1.15 | 1.15 |  |
| inverse intensity | wider | 1% to 99% | 12,992 | 12,509 | 0.50 | 1.73 | 2.61 |  |
| inverse intensity | wider | 5% to 95% | 12,992 | 12,663 | 0.69 | 1.40 | 2.61 |  |
| inverse intensity | wider | 0% to 100% | 12,992 | 12,445 | 0.17 | 2.61 | 2.61 |  |
| inverse probability: target | plan | 1% to 99% | 1,301 | 1,292 | 0.84 | 1.41 | 2.51 | 0.21 |
| inverse probability: entry | extension | 1% to 99% | 2,486 | 2,484 | 0.95 | 1.11 | 1.22 | 0.47 |

*Real development data, not confirmatory.*

| Estimator       | Predictors | Weights    | Cut at     |                Mean slope |
|:----------------|:-----------|:-----------|:-----------|--------------------------:|
| population line | plan       | unweighted |            |  -0.059 (-0.120 to 0.002) |
| population line | plan       | weighted   | 1% to 99%  |  -0.020 (-0.074 to 0.034) |
| within eyes     | plan       | unweighted |            | -0.181 (-0.211 to -0.151) |
| within eyes     | plan       | weighted   | 1% to 99%  | -0.174 (-0.203 to -0.146) |
| population line | plan       | weighted   | 5% to 95%  |  -0.025 (-0.081 to 0.031) |
| within eyes     | plan       | weighted   | 5% to 95%  | -0.175 (-0.204 to -0.146) |
| population line | plan       | weighted   | 0% to 100% |  -0.019 (-0.072 to 0.035) |
| within eyes     | plan       | weighted   | 0% to 100% | -0.174 (-0.203 to -0.146) |
| population line | wider      | unweighted |            |  -0.059 (-0.120 to 0.002) |
| population line | wider      | weighted   | 1% to 99%  |  -0.012 (-0.066 to 0.042) |
| within eyes     | wider      | unweighted |            | -0.181 (-0.211 to -0.151) |
| within eyes     | wider      | weighted   | 1% to 99%  | -0.171 (-0.199 to -0.142) |
| population line | wider      | weighted   | 5% to 95%  |  -0.019 (-0.074 to 0.035) |
| within eyes     | wider      | weighted   | 5% to 95%  | -0.173 (-0.201 to -0.144) |
| population line | wider      | weighted   | 0% to 100% |  -0.009 (-0.062 to 0.045) |
| within eyes     | wider      | weighted   | 0% to 100% | -0.170 (-0.198 to -0.142) |

*Real development data, not confirmatory.*

| Measure | Weights | Result |
|:---|:---|---:|
| MAE gain over M0 (dB) | unweighted | 0.0955 (0.0482 to 0.1494) |
| MAE gain over M0 (dB) | weighted | 0.0903 (0.0453 to 0.1374) |
| MAE gain over M0 (dB) | weighted minus unweighted | -0.0052 (-0.0166 to 0.0036) |
| MAE gain over M1 (dB) | unweighted | 0.7064 (0.5820 to 0.8309) |
| MAE gain over M1 (dB) | weighted | 0.7357 (0.6069 to 0.8639) |
| MAE gain over M1 (dB) | weighted minus unweighted | 0.0292 (0.0045 to 0.0583) |
| CRPS gain of M4 over M3 (dB) | unweighted | 0.0027 (-0.0104 to 0.0174) |
| CRPS gain of M4 over M3 (dB) | weighted | 0.0014 (-0.0104 to 0.0152) |
| CRPS gain of M4 over M3 (dB) | weighted minus unweighted | -0.0013 (-0.0040 to 0.0009) |
| Mean slope within eyes (dB/year) | unweighted | -0.1810 (-0.2095 to -0.1491) |
| Mean slope within eyes (dB/year) | weighted | -0.1790 (-0.2079 to -0.1477) |
| Mean slope within eyes (dB/year) | weighted minus unweighted | 0.0021 (-0.0017 to 0.0058) |

*Real development data, not confirmatory.*

### R4. Noise

![](../results/phase7/figures/04_noise.png)

| noise | status | Mean slope (dB/year) | MAE gain over M0 (dB) | MAE gain over M1 (dB) | Coverage of 95% forecast intervals | CRPS (dB) | Median reliability of a slope from 2 to 3 years |
|:---|:---|:---|:---|:---|:---|:---|:---|
| constant | sap | -0.140 (-0.172 to -0.107) | 0.096 (0.047 to 0.144) | 0.706 (0.573 to 0.842) | 0.951 (0.939 to 0.963) | 1.239 (1.159 to 1.331) | 0.127 |
| level | sap | -0.131 (-0.155 to -0.107) | 0.066 (0.032 to 0.101) | 0.677 (0.534 to 0.822) | 0.939 (0.924 to 0.954) | 1.220 (1.135 to 1.311) | 0.072 |
| heavy_tails | sap | -0.144 (-0.166 to -0.122) | 0.110 (0.064 to 0.158) | 0.720 (0.578 to 0.865) | 0.921 (0.905 to 0.936) | 1.218 (1.129 to 1.316) | 0.078 |
| same_day | extension | -0.158 (-0.188 to -0.129) | 0.085 (0.040 to 0.131) | 0.696 (0.560 to 0.836) | 0.950 (0.938 to 0.963) | 1.241 (1.160 to 1.332) | 0.093 |
| serial | extension | -0.141 (-0.173 to -0.109) | 0.097 (0.048 to 0.145) | 0.708 (0.574 to 0.844) | 0.952 (0.939 to 0.964) | 1.238 (1.157 to 1.329) | 0.106 |
| level_and_same_day | extension | -0.142 (-0.165 to -0.120) | 0.060 (0.028 to 0.092) | 0.671 (0.527 to 0.817) | 0.938 (0.922 to 0.952) | 1.224 (1.138 to 1.315) | 0.055 |

*Real development data, not confirmatory.*

| Noise | Slope SD, patients | Slope SD, eyes | Residual SD | Noise SD at -2 dB | at -12 dB | at -24 dB | Same-day share | Persistent share | Years | Log likelihood |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| constant | 0.433 | 0.183 | 1.82 |  |  |  |  |  |  | -31681.1 |
| level | 0.311 | 0.095 | 1.85 | 0.90 | 2.60 | 2.27 |  |  |  | -30462.2 |
| heavy tails | 0.298 | 0.113 | 1.25 |  |  |  |  |  |  |  |
| same day | 0.300 | 0.267 | 1.85 |  |  |  | 0.50 |  |  | -31151.4 |
| serial | 0.411 | 0.138 | 2.02 |  |  |  |  | 0.25 | 5 | -31663.4 |
| level and same day | 0.222 | 0.178 | 1.85 | 0.92 | 2.61 | 2.34 | 0.52 |  |  | -29892.8 |

*Real development data, not confirmatory.*

| World | Measure | Observed | Simulated | Data sets as extreme |
|:---|:---|---:|---:|---:|
| normal slopes, constant noise | skewness | -0.711 | 0.006 (-0.182 to 0.201) | 0% |
| normal slopes, constant noise | quantile skewness | -0.223 | 0.002 (-0.065 to 0.064) | 0% |
| normal slopes, constant noise | share fast | 0.064 | 0.071 (0.054 to 0.085) | 82% |
| normal slopes, level noise | skewness | -0.711 | -0.302 (-0.693 to 0.047) | 2% |
| normal slopes, level noise | quantile skewness | -0.223 | -0.076 (-0.145 to -0.004) | 0% |
| normal slopes, level noise | share fast | 0.064 | 0.050 (0.037 to 0.064) | 3% |
| normal slopes, heavy tails noise | skewness | -0.711 | -0.006 (-0.372 to 0.353) | 0% |
| normal slopes, heavy tails noise | quantile skewness | -0.223 | 0.003 (-0.061 to 0.067) | 0% |
| normal slopes, heavy tails noise | share fast | 0.064 | 0.030 (0.020 to 0.040) | 0% |
| normal slopes, same day noise | skewness | -0.711 | 0.006 (-0.201 to 0.249) | 0% |
| normal slopes, same day noise | quantile skewness | -0.223 | 0.001 (-0.065 to 0.059) | 0% |
| normal slopes, same day noise | share fast | 0.064 | 0.059 (0.044 to 0.074) | 25% |
| normal slopes, serial noise | skewness | -0.711 | 0.007 (-0.213 to 0.201) | 0% |
| normal slopes, serial noise | quantile skewness | -0.223 | 0.003 (-0.054 to 0.070) | 0% |
| normal slopes, serial noise | share fast | 0.064 | 0.069 (0.054 to 0.084) | 77% |
| normal slopes, level and same day noise | skewness | -0.711 | -0.336 (-0.805 to 0.116) | 5% |
| normal slopes, level and same day noise | quantile skewness | -0.223 | -0.089 (-0.164 to -0.013) | 0% |
| normal slopes, level and same day noise | share fast | 0.064 | 0.047 (0.034 to 0.061) | 0% |
| normal slopes, residuals of M3 resampled by level | skewness | -0.711 | -0.113 (-0.503 to 0.348) | 1% |
| normal slopes, residuals of M3 resampled by level | quantile skewness | -0.223 | -0.031 (-0.106 to 0.036) | 0% |
| normal slopes, residuals of M3 resampled by level | share fast | 0.064 | 0.077 (0.061 to 0.094) | 94% |
| skewed slopes as in M4, constant noise | skewness | -0.711 | -0.515 (-0.873 to -0.238) | 12% |
| skewed slopes as in M4, constant noise | quantile skewness | -0.223 | -0.132 (-0.205 to -0.068) | 0% |
| skewed slopes as in M4, constant noise | share fast | 0.064 | 0.080 (0.062 to 0.099) | 96% |

*Invented outcomes with a known answer.*

“Observed” comes from real development eyes with at least five exams
over three years.

## 4. RNFL association in GRAPE

An association in one cohort of 128 patients. Not causal and not
replicated. All three estimands belong together.

![](../results/phase7/figures/05_rnfl.png)

| Estimand | Interval | Nominal level | dB/year per 10 µm |
|:---|:---|---:|---:|
| Equal true baseline (primary) | as reported | 95.0% | 0.178 (0.063 to 0.307) |
| Equal true baseline (primary) | widened to 95% coverage in synthetic data | 97.5% | 0.178 (0.048 to 0.327) |
| Equal age and pressure only | as reported | 95.0% | 0.067 (-0.021 to 0.161) |
| Equal age and pressure only | widened to 95% coverage in synthetic data | 98.5% | 0.067 (-0.046 to 0.184) |
| Later exams, equal observed baseline | as reported | 95.0% | 0.140 (0.028 to 0.252) |
| Later exams, equal observed baseline | widened to 95% coverage in synthetic data | 96.0% | 0.140 (0.022 to 0.258) |

*Real development data, not confirmatory.*

| name | 90.0% | 95.0% | 96.0% | 97.0% | 97.5% | 98.0% | 98.5% | 99.0% | 99.5% |
|:---|:---|:---|:---|:---|:---|:---|:---|:---|:---|
| Equal age and pressure only | 86.7% ± 4.3% | 92.5% ± 3.3% | 93.8% ± 3.1% | 93.8% ± 3.1% | 94.2% ± 3.0% | 94.2% ± 3.0% | 95.0% ± 2.8% | 95.4% ± 2.6% | 97.5% ± 2.0% |
| Equal true baseline (primary) | 89.2% ± 3.9% | 92.5% ± 3.3% | 92.9% ± 3.2% | 94.2% ± 3.0% | 95.0% ± 2.8% | 95.4% ± 2.6% | 95.4% ± 2.6% | 96.2% ± 2.4% | 96.2% ± 2.4% |
| Later exams, equal observed baseline | 88.3% ± 4.1% | 93.8% ± 3.1% | 95.0% ± 2.8% | 95.0% ± 2.8% | 95.4% ± 2.6% | 95.4% ± 2.6% | 96.7% ± 2.3% | 97.1% ± 2.1% | 99.2% ± 1.2% |

*Invented outcomes with a known answer.*

| Check | Status | Case | Estimand | Result |
|:---|:---|:---|:---|---:|
| R4 | sap | level | Equal true baseline (primary) | 0.143 (0.045 to 0.231) |
| R4 | sap | level | Equal age and pressure only | 0.067 (-0.018 to 0.143) |
| R4 | sap | level | Later exams, equal observed baseline | 0.184 (0.057 to 0.300) |
| R4 | sap | heavy tails | Equal true baseline (primary) | 0.113 (0.014 to 0.209) |
| R4 | sap | heavy tails | Equal age and pressure only | 0.065 (-0.021 to 0.151) |
| R4 | sap | heavy tails | Later exams, equal observed baseline | 0.157 (0.040 to 0.307) |
| R4 | extension | serial | Equal true baseline (primary) | 0.171 (0.067 to 0.291) |
| R4 | extension | serial | Equal age and pressure only | 0.066 (-0.017 to 0.158) |
| R4 | extension | serial | Later exams, equal observed baseline | 0.140 (0.042 to 0.260) |
| R6 | sap | one random eye | Equal true baseline (primary) | 0.136 (-0.031 to 0.303) |
| R6 | sap | one random eye | Equal age and pressure only | 0.047 (-0.074 to 0.169) |
| R6 | sap | one random eye | Later exams, equal observed baseline | 0.129 (-0.031 to 0.288) |
| R1 | sap | shift 0 dB | Equal true baseline (primary) | 0.167 (0.029 to 0.306) |
| R1 | sap | shift 0 dB | Equal age and pressure only | 0.066 (-0.027 to 0.158) |
| R1 | sap | shift 0 dB | Later exams, equal observed baseline | 0.147 (0.029 to 0.265) |
| R1 | sap | shift -0.25 dB | Equal true baseline (primary) | 0.167 (0.028 to 0.306) |
| R1 | sap | shift -0.25 dB | Equal age and pressure only | 0.066 (-0.027 to 0.159) |
| R1 | sap | shift -0.25 dB | Later exams, equal observed baseline | 0.147 (0.030 to 0.265) |
| R1 | sap | shift -0.5 dB | Equal true baseline (primary) | 0.167 (0.028 to 0.305) |
| R1 | sap | shift -0.5 dB | Equal age and pressure only | 0.066 (-0.027 to 0.159) |
| R1 | sap | shift -0.5 dB | Later exams, equal observed baseline | 0.147 (0.030 to 0.265) |
| R1 | sap | shift -0.75 dB | Equal true baseline (primary) | 0.166 (0.028 to 0.305) |
| R1 | sap | shift -0.75 dB | Equal age and pressure only | 0.066 (-0.026 to 0.159) |
| R1 | sap | shift -0.75 dB | Later exams, equal observed baseline | 0.148 (0.030 to 0.265) |
| R1 | sap | shift -1 dB | Equal true baseline (primary) | 0.166 (0.027 to 0.305) |
| R1 | sap | shift -1 dB | Equal age and pressure only | 0.067 (-0.026 to 0.160) |
| R1 | sap | shift -1 dB | Later exams, equal observed baseline | 0.148 (0.031 to 0.265) |
| R1 | extension | shift per 10 um thinner -0.25 dB | Equal true baseline (primary) | 0.218 (0.080 to 0.357) |
| R1 | extension | shift per 10 um thinner -0.25 dB | Equal age and pressure only | 0.119 (0.026 to 0.212) |
| R1 | extension | shift per 10 um thinner -0.25 dB | Later exams, equal observed baseline | 0.212 (0.094 to 0.330) |
| R1 | extension | shift per 10 um thinner -0.5 dB | Equal true baseline (primary) | 0.269 (0.131 to 0.407) |
| R1 | extension | shift per 10 um thinner -0.5 dB | Equal age and pressure only | 0.172 (0.079 to 0.266) |
| R1 | extension | shift per 10 um thinner -0.5 dB | Later exams, equal observed baseline | 0.276 (0.158 to 0.395) |
| R1 | extension | shift per 10 um thinner -0.75 dB | Equal true baseline (primary) | 0.320 (0.183 to 0.458) |
| R1 | extension | shift per 10 um thinner -0.75 dB | Equal age and pressure only | 0.226 (0.132 to 0.319) |
| R1 | extension | shift per 10 um thinner -0.75 dB | Later exams, equal observed baseline | 0.341 (0.223 to 0.460) |
| R1 | extension | shift per 10 um thinner -1 dB | Equal true baseline (primary) | 0.371 (0.233 to 0.508) |
| R1 | extension | shift per 10 um thinner -1 dB | Equal age and pressure only | 0.279 (0.185 to 0.373) |
| R1 | extension | shift per 10 um thinner -1 dB | Later exams, equal observed baseline | 0.406 (0.287 to 0.525) |

*Real development data, not confirmatory.*

| RNFL error SD, µm (assumed) | Estimand | Uncorrected | Corrected |
|---:|:---|---:|---:|
| 1.7 | Equal true baseline (primary) | 0.178 | 0.179 (0.063 to 0.294) |
| 1.7 | Equal age and pressure only | 0.067 | 0.065 (-0.027 to 0.177) |
| 1.7 | Later exams, equal observed baseline | 0.140 | 0.140 (0.030 to 0.253) |
| 2.5 | Equal true baseline (primary) | 0.178 | 0.190 (0.075 to 0.291) |
| 2.5 | Equal age and pressure only | 0.067 | 0.073 (-0.030 to 0.143) |
| 2.5 | Later exams, equal observed baseline | 0.140 | 0.147 (0.020 to 0.250) |
| 5.0 | Equal true baseline (primary) | 0.178 | 0.205 (0.048 to 0.334) |
| 5.0 | Equal age and pressure only | 0.067 | 0.070 (-0.057 to 0.163) |
| 5.0 | Later exams, equal observed baseline | 0.140 | 0.157 (0.015 to 0.294) |

*Real development data, not confirmatory.*

| Error SD, µm | Estimand | Truth | Bias uncorrected | Bias corrected |
|---:|:---|---:|---:|---:|
| 2.5 | Equal true baseline (primary) | 0.180 | -0.004 | 0.005 ± 0.009 |
| 2.5 | Equal age and pressure only | 0.069 | 0.000 | 0.003 ± 0.007 |
| 2.5 | Later exams, equal observed baseline | 0.170 | 0.012 | 0.021 ± 0.010 |
| 5.0 | Equal true baseline (primary) | 0.180 | -0.027 | 0.001 ± 0.008 |
| 5.0 | Equal age and pressure only | 0.069 | -0.006 | 0.002 ± 0.008 |
| 5.0 | Later exams, equal observed baseline | 0.170 | -0.014 | 0.016 ± 0.011 |

*Invented outcomes with a known answer.*

| Assumed link, 1/year |          Primary estimate |
|---------------------:|--------------------------:|
|                -0.10 |    0.257 (0.168 to 0.343) |
|                -0.09 |    0.238 (0.150 to 0.324) |
|                -0.08 |    0.219 (0.132 to 0.304) |
|                -0.07 |    0.200 (0.114 to 0.286) |
|                -0.06 |    0.181 (0.096 to 0.267) |
|                -0.05 |    0.162 (0.077 to 0.249) |
|                -0.04 |    0.143 (0.058 to 0.231) |
|                -0.03 |    0.124 (0.039 to 0.214) |
|                -0.02 |    0.105 (0.019 to 0.196) |
|                -0.01 |   0.086 (-0.001 to 0.178) |
|                -0.00 |   0.067 (-0.021 to 0.161) |
|                 0.01 |   0.048 (-0.042 to 0.143) |
|                 0.02 |   0.029 (-0.063 to 0.125) |
|                 0.03 |   0.010 (-0.083 to 0.108) |
|                 0.04 |  -0.009 (-0.104 to 0.092) |
|                 0.05 |  -0.028 (-0.124 to 0.075) |
|                 0.06 |  -0.047 (-0.146 to 0.059) |
|                 0.07 |  -0.066 (-0.167 to 0.043) |
|                 0.08 |  -0.085 (-0.189 to 0.028) |
|                 0.09 |  -0.104 (-0.211 to 0.012) |
|                 0.10 | -0.123 (-0.233 to -0.004) |

*Real development data, not confirmatory.*

The estimated link is -0.058 (-0.109 to -0.019) per year. The primary
estimate would be zero at a link of 0.035; 0.1% of patient resamples
have an estimate at or below zero.

| Scenario | Estimand | Truth | Bias | Spread between data sets | Coverage, model-based | Wrong sign | No convergence |
|:---|:---|---:|---:|---:|---:|---:|---:|
| grape like | Equal true baseline (primary) | 0.180 | -0.004 ± 0.004 | 0.062 |  | 0.1% | 2 |
| grape like | Equal age and pressure only | 0.069 | -0.002 ± 0.004 | 0.052 | 94.1% | 9.9% | 2 |
| grape like | Later exams, equal observed baseline | 0.170 | 0.008 ± 0.005 | 0.071 | 94.4% | 0.5% | 2 |
| no association | Equal true baseline (primary) | 0.000 | 0.001 ± 0.004 | 0.059 |  |  | 1 |
| no association | Equal age and pressure only | -0.111 | 0.002 ± 0.003 | 0.049 | 96.2% | 0.6% | 1 |
| no association | Later exams, equal observed baseline | -0.010 | 0.012 ± 0.005 | 0.071 | 93.5% | 50.5% | 1 |
| no association positive link | Equal true baseline (primary) | 0.000 | -0.002 ± 0.004 | 0.063 |  |  | 3 |
| no association positive link | Equal age and pressure only | 0.111 | -0.001 ± 0.003 | 0.050 | 95.5% | 1.1% | 3 |
| no association positive link | Later exams, equal observed baseline | 0.010 | 0.013 ± 0.005 | 0.071 | 92.9% | 38.2% | 3 |
| heavy tails | Equal true baseline (primary) | 0.180 | 0.001 ± 0.004 | 0.061 |  | 0.4% | 3 |
| heavy tails | Equal age and pressure only | 0.069 | 0.001 ± 0.004 | 0.051 | 95.1% | 9.1% | 3 |
| heavy tails | Later exams, equal observed baseline | 0.170 | 0.014 ± 0.005 | 0.071 | 94.1% | 0.5% | 3 |
| noise grows | Equal true baseline (primary) | 0.180 | -0.002 ± 0.004 | 0.064 |  | 0.5% | 3 |
| noise grows | Equal age and pressure only | 0.069 | 0.002 ± 0.004 | 0.055 | 95.0% | 10.2% | 3 |
| noise grows | Later exams, equal observed baseline | 0.170 | 0.009 ± 0.005 | 0.077 | 93.2% | 1.4% | 3 |
| serial noise | Equal true baseline (primary) | 0.180 | 0.013 ± 0.004 | 0.058 |  | 0.0% | 8 |
| serial noise | Equal age and pressure only | 0.069 | 0.001 ± 0.003 | 0.050 | 94.2% | 8.5% | 8 |
| serial noise | Later exams, equal observed baseline | 0.170 | 0.031 ± 0.004 | 0.064 | 93.4% | 0.0% | 8 |
| rnfl error 2.5 | Equal true baseline (primary) | 0.180 | -0.011 ± 0.004 | 0.057 |  | 0.0% | 3 |
| rnfl error 2.5 | Equal age and pressure only | 0.069 | -0.002 ± 0.003 | 0.048 | 95.6% | 8.1% | 3 |
| rnfl error 2.5 | Later exams, equal observed baseline | 0.170 | 0.002 ± 0.005 | 0.067 | 94.9% | 0.5% | 3 |
| rnfl error 5 | Equal true baseline (primary) | 0.180 | -0.029 ± 0.004 | 0.056 |  | 0.2% | 3 |
| rnfl error 5 | Equal age and pressure only | 0.069 | -0.008 ± 0.003 | 0.050 | 93.9% | 11.4% | 3 |
| rnfl error 5 | Later exams, equal observed baseline | 0.170 | -0.020 ± 0.005 | 0.067 | 92.1% | 1.5% | 3 |
| null error 5 | Equal true baseline (primary) | 0.000 | -0.002 ± 0.004 | 0.057 |  |  | 2 |
| null error 5 | Equal age and pressure only | -0.111 | 0.016 ± 0.003 | 0.050 | 93.1% | 2.2% | 2 |
| null error 5 | Later exams, equal observed baseline | -0.010 | 0.013 ± 0.005 | 0.067 | 93.6% | 51.9% | 2 |
| half followup | Equal true baseline (primary) | 0.180 | 0.006 ± 0.006 | 0.087 |  | 1.9% | 3 |
| half followup | Equal age and pressure only | 0.069 | 0.006 ± 0.005 | 0.075 | 94.5% | 16.2% | 3 |
| half followup | Later exams, equal observed baseline | 0.170 | 0.018 ± 0.008 | 0.115 | 92.4% | 5.2% | 3 |
| double followup | Equal true baseline (primary) | 0.180 | 0.001 ± 0.003 | 0.048 |  | 0.0% | 3 |
| double followup | Equal age and pressure only | 0.069 | 0.001 ± 0.003 | 0.041 | 94.4% | 5.1% | 3 |
| double followup | Later exams, equal observed baseline | 0.170 | 0.010 ± 0.004 | 0.053 | 93.4% | 0.0% | 3 |
| fast leave | Equal true baseline (primary) | 0.180 | -0.013 ± 0.005 | 0.069 |  | 0.2% | 3 |
| fast leave | Equal age and pressure only | 0.069 | -0.003 ± 0.004 | 0.059 | 93.6% | 13.5% | 3 |
| fast leave | Later exams, equal observed baseline | 0.170 | -0.005 ± 0.006 | 0.084 | 93.1% | 1.9% | 3 |
| null fast leave | Equal true baseline (primary) | 0.000 | 0.001 ± 0.005 | 0.067 |  |  | 2 |
| null fast leave | Equal age and pressure only | -0.111 | 0.012 ± 0.004 | 0.058 | 92.4% | 4.5% | 2 |
| null fast leave | Later exams, equal observed baseline | -0.010 | 0.016 ± 0.006 | 0.084 | 93.6% | 53.4% | 2 |
| rnfl floor | Equal true baseline (primary) | 0.180 | 0.005 ± 0.004 | 0.061 |  | 0.0% | 0 |
| rnfl floor | Equal age and pressure only | 0.069 | 0.003 ± 0.004 | 0.055 | 93.8% | 9.9% | 0 |
| rnfl floor | Later exams, equal observed baseline | 0.170 | 0.015 ± 0.005 | 0.075 | 94.0% | 0.5% | 0 |

*Invented outcomes with a known answer.*

## 5. Risk prediction

![](../results/phase7/figures/06_risk.png)

| Term      | Interval          |               Coefficient |     SE |
|:----------|:------------------|--------------------------:|-------:|
| intercept | model             | -0.230 (-0.280 to -0.180) | 0.0256 |
| intercept | patient sandwich  | -0.230 (-0.278 to -0.182) | 0.0245 |
| intercept | patient bootstrap | -0.230 (-0.277 to -0.180) | 0.0253 |
| age       | model             | -0.094 (-0.135 to -0.054) | 0.0208 |
| age       | patient sandwich  | -0.094 (-0.137 to -0.052) | 0.0216 |
| age       | patient bootstrap | -0.094 (-0.138 to -0.052) | 0.0216 |
| mtd       | model             |  -0.018 (-0.083 to 0.048) | 0.0335 |
| mtd       | patient sandwich  |  -0.018 (-0.100 to 0.065) | 0.0422 |
| mtd       | patient bootstrap |  -0.018 (-0.105 to 0.069) | 0.0428 |
| psd       | model             |  -0.065 (-0.129 to 0.000) | 0.0330 |
| psd       | patient sandwich  |  -0.065 (-0.136 to 0.007) | 0.0364 |
| psd       | patient bootstrap |  -0.065 (-0.140 to 0.010) | 0.0369 |

*Real development data, not confirmatory.*

| Analysis | Share of squared error | Patients | Eyes | R² |
|:---|---:|---:|---:|---:|
| all patients | 100% | 456 | 769 | 0.038 (0.004 to 0.074) |
| without the 1% of patients with the largest errors | 26% | 451 | 762 | 0.048 (0.006 to 0.090) |
| without the 5% of patients with the largest errors | 53% | 433 | 734 | 0.045 (-0.008 to 0.098) |
| without the 10% of patients with the largest errors | 67% | 410 | 693 | 0.048 (-0.015 to 0.109) |
| slopes winsorised at the 1st and 99th percentile |  | 456 | 769 | 0.047 (0.008 to 0.084) |
| later follow-up 2 to 3 years |  | 61 | 94 | 0.051 (-0.011 to 0.125) |
| later follow-up 3 to 5 years |  | 170 | 280 | 0.014 (-0.034 to 0.060) |
| later follow-up over 5 years |  | 233 | 395 | 0.079 (-0.001 to 0.153) |
| baseline MTD above -4 dB |  | 227 | 296 | 0.084 (0.008 to 0.157) |
| baseline MTD -4 dB or worse |  | 319 | 473 | 0.020 (-0.018 to 0.059) |

*Real development data, not confirmatory.*

| scenario              | term | model | patient sandwich | patient bootstrap |
|:----------------------|:-----|:------|:-----------------|:------------------|
| weak                  | age  | 94.0% | 93.5%            | 94.7%             |
| weak                  | mtd  | 95.3% | 94.7%            | 95.3%             |
| weak                  | psd  | 94.5% | 94.0%            | 96.3%             |
| noise_grows           | age  | 96.0% | 94.8%            | 93.7%             |
| noise_grows           | mtd  | 76.6% | 94.0%            | 94.0%             |
| noise_grows           | psd  | 86.1% | 93.4%            | 94.3%             |
| noise_grows_fast      | age  | 95.2% | 95.4%            | 94.3%             |
| noise_grows_fast      | mtd  | 48.6% | 95.3%            | 94.0%             |
| noise_grows_fast      | psd  | 68.8% | 94.9%            | 95.3%             |
| rare_fast             | age  | 95.3% | 94.6%            | 96.0%             |
| rare_fast             | mtd  | 95.8% | 94.9%            | 97.0%             |
| rare_fast             | psd  | 95.7% | 95.8%            | 98.3%             |
| rare_fast_noise_grows | age  | 95.3% | 94.4%            | 96.3%             |
| rare_fast_noise_grows | mtd  | 78.8% | 94.1%            | 96.0%             |
| rare_fast_noise_grows | psd  | 85.6% | 94.3%            | 96.7%             |
| informative_visits    | age  | 94.9% | 94.8%            | 94.7%             |
| informative_visits    | mtd  | 91.9% | 94.2%            | 93.3%             |
| informative_visits    | psd  | 93.5% | 94.5%            | 95.7%             |

*Invented outcomes with a known answer.*

| Scenario              | Measure                 |   Mean | Spread |
|:----------------------|:------------------------|-------:|-------:|
| weak                  | R2 against noisy slopes |  0.018 |  0.021 |
| weak                  | R2 against true slopes  |  0.040 |  0.031 |
| noise grows           | R2 against noisy slopes |  0.012 |  0.028 |
| noise grows           | R2 against true slopes  |  0.030 |  0.041 |
| noise grows fast      | R2 against noisy slopes | -0.097 |  0.640 |
| noise grows fast      | R2 against true slopes  | -0.346 |  1.989 |
| rare fast             | R2 against noisy slopes |  0.020 |  0.021 |
| rare fast             | R2 against true slopes  |  0.042 |  0.032 |
| rare fast noise grows | R2 against noisy slopes |  0.014 |  0.027 |
| rare fast noise grows | R2 against true slopes  |  0.034 |  0.040 |
| informative visits    | R2 against noisy slopes |  0.019 |  0.022 |
| informative visits    | R2 against true slopes  |  0.038 |  0.033 |

*Invented outcomes with a known answer.*

| Spread of true slopes | SD | Growth of noise per dB | Median reliability | Largest possible R² |
|:---|---:|---:|---:|---:|
| cohort like | 0.47 | 0.00 | 0.55 | 0.44 |
| cohort like | 0.47 | 0.05 | 0.56 | 0.39 |
| cohort like | 0.47 | 0.10 | 0.60 | 0.24 |
| less spread | 0.30 | 0.00 | 0.34 | 0.24 |
| less spread | 0.30 | 0.05 | 0.34 | 0.21 |
| less spread | 0.30 | 0.10 | 0.38 | 0.11 |
| more spread | 0.70 | 0.00 | 0.73 | 0.64 |
| more spread | 0.70 | 0.05 | 0.74 | 0.58 |
| more spread | 0.70 | 0.10 | 0.77 | 0.41 |

*Invented outcomes with a known answer.*

## 6. Trials in which patients leave

![](../results/phase7/figures/07_trial_dropout.png)

| pattern | Two-stage slopes | Mixed model | Adjusted for leaving time | Inverse probability weights |
|:---|:---|:---|:---|:---|
| none | 5.0% | 5.0% | 4.9% | 5.0% |
| random_20 | 5.2% | 4.9% | 5.3% | 5.1% |
| random_10_30 | 4.8% | 4.6% | 5.3% | 4.8% |
| observed_20 | 5.3% | 5.0% | 5.1% | 5.1% |
| observed_10_30 | 17.8% | 5.2% | 23.2% | 4.8% |
| latent_20 | 4.8% | 5.0% | 5.1% | 4.9% |
| latent_10_30 | 5.0% | 10.8% | 5.4% | 8.0% |
| latent_opposed | 7.4% | 45.4% | 5.2% | 30.2% |
| latent_strong | 4.9% | 16.9% | 5.1% | 11.9% |

*Simulated: hypothetical treatment effect.*

False positive rate of a drug that does nothing. Repeats with 40,000 new
data sets where the first value left the band of 4.5% to 5.5%:

| Pattern | Method | False positives | False effect, dB/year |
|:---|:---|---:|---:|
| observed 10 30 | Two-stage slopes | 18.43% ± 0.38% | -0.0714 |
| observed 10 30 | Mixed model | 5.20% ± 0.22% | 0.0016 |
| observed 10 30 | Adjusted for leaving time | 24.04% ± 0.42% | -0.1017 |
| observed 10 30 | Inverse probability weights | 4.99% ± 0.21% | 0.0068 |
| latent 10 30 | Two-stage slopes | 5.38% ± 0.22% | 0.0076 |
| latent 10 30 | Mixed model | 10.78% ± 0.30% | 0.0310 |
| latent 10 30 | Adjusted for leaving time | 5.42% ± 0.22% | -0.0078 |
| latent 10 30 | Inverse probability weights | 8.53% ± 0.27% | 0.0448 |
| latent opposed | Two-stage slopes | 7.14% ± 0.25% | 0.0258 |
| latent opposed | Mixed model | 44.82% ± 0.49% | 0.0839 |
| latent opposed | Adjusted for leaving time | 5.85% ± 0.23% | -0.0217 |
| latent opposed | Inverse probability weights | 30.11% ± 0.45% | 0.1170 |
| latent strong | Two-stage slopes | 5.34% ± 0.22% | 0.0091 |
| latent strong | Mixed model | 16.77% ± 0.37% | 0.0424 |
| latent strong | Adjusted for leaving time | 5.44% ± 0.22% | -0.0120 |
| latent strong | Inverse probability weights | 12.01% ± 0.32% | 0.0630 |

*Simulated: hypothetical treatment effect.*

| Pattern | Method | Left, control / treated | Bias of a 30% slowing | Coverage | Power | Effective share of exams | Failed |
|:---|:---|---:|---:|---:|---:|---:|---:|
| none | Two-stage slopes | 0% / 0% | -0.3% | 94.9% | 78.0% |  | 0 |
| none | Mixed model | 0% / 0% | -0.3% | 94.9% | 78.0% |  | 0 |
| none | Adjusted for leaving time | 0% / 0% | -0.3% | 94.9% | 78.0% |  | 0 |
| none | Inverse probability weights | 0% / 0% | -0.3% | 94.9% | 78.0% | 100% | 0 |
| random 20 | Two-stage slopes | 20% / 20% | -0.4% | 94.8% | 48.8% |  | 0 |
| random 20 | Mixed model | 20% / 20% | -0.1% | 95.0% | 71.1% |  | 0 |
| random 20 | Adjusted for leaving time | 20% / 20% | -0.7% | 94.6% | 28.0% |  | 0 |
| random 20 | Inverse probability weights | 20% / 20% | -0.7% | 95.2% | 28.5% | 100% | 0 |
| random 10 30 | Two-stage slopes | 10% / 30% | 0.3% | 94.9% | 49.2% |  | 0 |
| random 10 30 | Mixed model | 10% / 30% | 0.4% | 94.8% | 71.2% |  | 0 |
| random 10 30 | Adjusted for leaving time | 10% / 30% | 0.3% | 94.6% | 28.9% |  | 0 |
| random 10 30 | Inverse probability weights | 10% / 30% | 1.2% | 94.9% | 28.2% | 100% | 0 |
| observed 20 | Two-stage slopes | 20% / 19% | 4.4% | 94.6% | 44.6% |  | 0 |
| observed 20 | Mixed model | 20% / 19% | -3.3% | 94.5% | 69.3% |  | 0 |
| observed 20 | Adjusted for leaving time | 20% / 19% | 6.5% | 94.5% | 34.2% |  | 0 |
| observed 20 | Inverse probability weights | 20% / 19% | -2.1% | 94.8% | 26.9% | 100% | 0 |
| observed 10 30 | Two-stage slopes | 10% / 29% | -57.1% | 83.6% | 12.0% |  | 0 |
| observed 10 30 | Mixed model | 10% / 29% | -2.5% | 95.2% | 70.2% |  | 0 |
| observed 10 30 | Adjusted for leaving time | 10% / 29% | -80.8% | 79.1% | 6.2% |  | 0 |
| observed 10 30 | Inverse probability weights | 10% / 29% | 1.2% | 95.4% | 27.1% | 100% | 0 |
| latent 20 | Two-stage slopes | 20% / 15% | -8.7% | 94.7% | 45.4% |  | 0 |
| latent 20 | Mixed model | 20% / 15% | -29.0% | 87.4% | 48.3% |  | 0 |
| latent 20 | Adjusted for leaving time | 20% / 15% | 6.8% | 94.9% | 32.8% |  | 0 |
| latent 20 | Inverse probability weights | 20% / 15% | -37.8% | 91.5% | 15.7% | 100% | 0 |
| latent 10 30 | Two-stage slopes | 10% / 24% | -2.0% | 94.7% | 51.9% |  | 0 |
| latent 10 30 | Mixed model | 10% / 24% | -4.1% | 95.1% | 72.5% |  | 0 |
| latent 10 30 | Adjusted for leaving time | 10% / 24% | 1.1% | 94.6% | 30.9% |  | 0 |
| latent 10 30 | Inverse probability weights | 10% / 24% | -3.0% | 94.8% | 31.5% | 100% | 0 |
| latent opposed | Two-stage slopes | 20% / 15% | 14.7% | 93.6% | 63.7% |  | 0 |
| latent opposed | Mixed model | 20% / 15% | 47.8% | 76.7% | 96.5% |  | 0 |
| latent opposed | Adjusted for leaving time | 20% / 15% | -12.1% | 94.2% | 25.0% |  | 0 |
| latent opposed | Inverse probability weights | 20% / 15% | 66.0% | 83.2% | 68.9% | 100% | 0 |
| latent strong | Two-stage slopes | 10% / 21% | -3.3% | 95.0% | 52.2% |  | 0 |
| latent strong | Mixed model | 10% / 21% | -6.3% | 94.9% | 73.6% |  | 0 |
| latent strong | Adjusted for leaving time | 10% / 21% | 0.8% | 94.5% | 32.2% |  | 0 |
| latent strong | Inverse probability weights | 10% / 21% | -4.5% | 94.8% | 32.7% | 100% | 0 |

*Simulated: hypothetical treatment effect.*

| pattern | 0.00 | -0.05 | -0.10 | -0.20 | -0.30 | -0.40 | -0.60 |
|:---|:---|:---|:---|:---|:---|:---|:---|
| none | 0.000; 5.0% | 0.000; 5.0% | 0.000; 5.0% | 0.000; 5.0% | 0.000; 5.0% | 0.000; 5.0% | 0.000; 5.0% |
| random_20 | -0.001; 4.9% | -0.006; 5.2% | -0.012; 6.0% | -0.023; 8.2% | -0.034; 11.7% | -0.046; 16.5% | -0.068; 29.9% |
| random_10_30 | -0.001; 4.6% | -0.009; 5.2% | -0.018; 6.6% | -0.035; 10.8% | -0.051; 18.5% | -0.068; 30.1% | -0.102; 56.2% |
| observed_20 | -0.000; 5.0% | -0.005; 5.3% | -0.010; 5.7% | -0.020; 7.7% | -0.030; 10.5% | -0.040; 14.2% | -0.061; 25.8% |
| observed_10_30 | 0.002; 5.2% | -0.005; 5.4% | -0.013; 6.2% | -0.029; 9.6% | -0.044; 15.6% | -0.059; 24.7% | -0.090; 48.5% |
| latent_20 | -0.000; 5.0% | -0.006; 5.2% | -0.011; 5.7% | -0.023; 8.0% | -0.034; 11.9% | -0.045; 17.7% | -0.068; 32.9% |
| latent_10_30 | 0.031; 10.8% | 0.023; 8.0% | 0.014; 6.2% | -0.003; 5.2% | -0.020; 7.4% | -0.036; 13.0% | -0.070; 34.2% |
| latent_opposed | 0.084; 45.4% | 0.079; 40.3% | 0.073; 35.5% | 0.062; 26.8% | 0.050; 19.7% | 0.039; 13.5% | 0.017; 6.0% |
| latent_strong | 0.042; 16.9% | 0.034; 12.7% | 0.025; 9.4% | 0.009; 5.5% | -0.008; 5.4% | -0.025; 8.9% | -0.059; 27.3% |

*Simulated: hypothetical treatment effect.*

The last table shows the bias in dB/year and the false positive rate if
treated patients are assumed to decline faster by the stated amount
after leaving. A trial can’t show which column is right.

| Dropout | Endpoint | True effect | Method | Bias | Coverage | Rejected |
|:---|:---|---:|:---|---:|---:|---:|
| base | MD | 0.377 | Two-stage slopes | -0.0008 | 94.8% | 100.00% ± 0.00% |
| base | MD | 0.377 | Mixed model | -0.0005 | 94.8% | 100.00% ± 0.00% |
| base | MD | 0.377 | Adjusted for leaving time | -0.0012 | 94.2% | 99.96% ± 0.04% |
| base | MD | 0.377 | Inverse probability weights | -0.0009 | 94.7% | 100.00% ± 0.00% |
| base | RNFL | 0.000 | Two-stage slopes | 0.0008 | 94.9% | 5.11% ± 0.43% |
| base | RNFL | 0.000 | Mixed model | 0.0012 | 94.7% | 5.31% ± 0.44% |
| base | RNFL | 0.000 | Adjusted for leaving time | 0.0004 | 94.7% | 5.33% ± 0.44% |
| base | RNFL | 0.000 | Inverse probability weights | 0.0020 | 94.6% | 5.36% ± 0.44% |
| latent 20 | MD | 0.377 | Two-stage slopes | -0.0162 | 93.5% | 100.00% ± 0.00% |
| latent 20 | MD | 0.377 | Mixed model | -0.0572 | 69.0% | 100.00% ± 0.00% |
| latent 20 | MD | 0.377 | Adjusted for leaving time | 0.0148 | 94.1% | 99.93% ± 0.05% |
| latent 20 | MD | 0.377 | Inverse probability weights | -0.0737 | 80.8% | 99.28% ± 0.17% |
| latent 20 | RNFL | 0.000 | Two-stage slopes | -0.0293 | 94.1% | 5.87% ± 0.46% |
| latent 20 | RNFL | 0.000 | Mixed model | -0.0891 | 81.8% | 18.21% ± 0.76% |
| latent 20 | RNFL | 0.000 | Adjusted for leaving time | 0.0261 | 94.7% | 5.35% ± 0.44% |
| latent 20 | RNFL | 0.000 | Inverse probability weights | -0.1275 | 92.3% | 7.65% ± 0.52% |

*Simulated: hypothetical treatment effect.*

## 7. Enrichment and the accuracy nobody observed

![](../results/phase7/figures/08_enrichment.png)

| Accuracy | Observed R² | Assumed reliability | True R² | Enrolled | Per arm | Screened | Patients, ratio | Exams, ratio |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| main, constant benefit | 0.038 | 0.250 | 15.3% | 25% | 596 | 4,768 | 1.22 | 2.83 |
| main, constant benefit | 0.038 | 0.350 | 10.9% | 25% | 585 | 4,680 | 1.19 | 2.78 |
| main, constant benefit | 0.038 | 0.454 | 8.4% | 25% | 576 | 4,608 | 1.18 | 2.74 |
| main, constant benefit | 0.038 | 0.600 | 6.4% | 25% | 567 | 4,536 | 1.16 | 2.69 |
| main, constant benefit | 0.038 | 0.800 | 4.8% | 25% | 558 | 4,464 | 1.14 | 2.65 |
| main, constant benefit | 0.038 | 1.000 | 3.8% | 25% | 552 | 4,416 | 1.13 | 2.62 |
| none | 0.000 | 0.250 | 0.0% | 25% | 446 | 3,568 | 1.00 | 2.33 |
| none | 0.000 | 0.350 | 0.0% | 25% | 446 | 3,568 | 1.00 | 2.33 |
| none | 0.000 | 0.454 | 0.0% | 25% | 446 | 3,568 | 1.00 | 2.33 |
| none | 0.000 | 0.600 | 0.0% | 25% | 446 | 3,568 | 1.00 | 2.33 |
| none | 0.000 | 0.800 | 0.0% | 25% | 446 | 3,568 | 1.00 | 2.33 |
| none | 0.000 | 1.000 | 0.0% | 25% | 446 | 3,568 | 1.00 | 2.33 |
| damaged | 0.009 | 0.250 | 3.6% | 25% | 299 | 2,392 | 0.67 | 1.56 |
| damaged | 0.009 | 0.350 | 2.6% | 25% | 318 | 2,544 | 0.71 | 1.66 |
| damaged | 0.009 | 0.454 | 2.0% | 25% | 330 | 2,640 | 0.74 | 1.72 |
| damaged | 0.009 | 0.600 | 1.5% | 25% | 343 | 2,744 | 0.77 | 1.79 |
| damaged | 0.009 | 0.800 | 1.1% | 25% | 355 | 2,840 | 0.79 | 1.85 |
| damaged | 0.009 | 1.000 | 0.9% | 25% | 363 | 2,904 | 0.81 | 1.89 |
| lower | 0.004 | 0.250 | 1.7% | 25% | 338 | 2,704 | 0.76 | 1.76 |
| lower | 0.004 | 0.350 | 1.2% | 25% | 353 | 2,824 | 0.79 | 1.84 |
| lower | 0.004 | 0.454 | 0.9% | 25% | 362 | 2,896 | 0.81 | 1.89 |
| lower | 0.004 | 0.600 | 0.7% | 25% | 372 | 2,976 | 0.83 | 1.94 |
| lower | 0.004 | 0.800 | 0.5% | 25% | 380 | 3,040 | 0.85 | 1.98 |
| lower | 0.004 | 1.000 | 0.4% | 25% | 387 | 3,096 | 0.87 | 2.02 |
| main | 0.038 | 0.250 | 15.3% | 25% | 205 | 1,640 | 0.46 | 1.07 |
| main | 0.038 | 0.350 | 10.9% | 25% | 228 | 1,824 | 0.51 | 1.19 |
| main | 0.038 | 0.454 | 8.4% | 25% | 246 | 1,968 | 0.55 | 1.28 |
| main | 0.038 | 0.600 | 6.4% | 25% | 265 | 2,120 | 0.59 | 1.38 |
| main | 0.038 | 0.800 | 4.8% | 25% | 283 | 2,264 | 0.63 | 1.48 |
| main | 0.038 | 1.000 | 3.8% | 25% | 296 | 2,368 | 0.66 | 1.54 |
| protected context | 0.045 | 0.250 | 18.0% | 25% | 193 | 1,544 | 0.43 | 1.01 |
| protected context | 0.045 | 0.350 | 12.9% | 25% | 217 | 1,736 | 0.49 | 1.13 |
| protected context | 0.045 | 0.454 | 9.9% | 25% | 235 | 1,880 | 0.53 | 1.23 |
| protected context | 0.045 | 0.600 | 7.5% | 25% | 254 | 2,032 | 0.57 | 1.33 |
| protected context | 0.045 | 0.800 | 5.6% | 25% | 273 | 2,184 | 0.61 | 1.42 |
| protected context | 0.045 | 1.000 | 4.5% | 25% | 287 | 2,296 | 0.64 | 1.50 |
| upper | 0.075 | 0.250 | 29.9% | 25% | 155 | 1,240 | 0.35 | 0.81 |
| upper | 0.075 | 0.350 | 21.4% | 25% | 180 | 1,440 | 0.40 | 0.94 |
| upper | 0.075 | 0.454 | 16.5% | 25% | 199 | 1,592 | 0.45 | 1.04 |
| upper | 0.075 | 0.600 | 12.5% | 25% | 219 | 1,752 | 0.49 | 1.14 |
| upper | 0.075 | 0.800 | 9.3% | 25% | 239 | 1,912 | 0.54 | 1.25 |
| upper | 0.075 | 1.000 | 7.5% | 25% | 255 | 2,040 | 0.57 | 1.33 |
| break-even: total exams |  |  | 18.3% | 25% |  |  |  |  |
| main, constant benefit | 0.038 | 0.250 | 15.3% | 50% | 549 | 2,196 | 1.12 | 1.76 |
| main, constant benefit | 0.038 | 0.350 | 10.9% | 50% | 544 | 2,176 | 1.11 | 1.74 |
| main, constant benefit | 0.038 | 0.454 | 8.4% | 50% | 539 | 2,156 | 1.10 | 1.73 |
| main, constant benefit | 0.038 | 0.600 | 6.4% | 50% | 535 | 2,140 | 1.09 | 1.71 |
| main, constant benefit | 0.038 | 0.800 | 4.8% | 50% | 530 | 2,120 | 1.08 | 1.70 |
| main, constant benefit | 0.038 | 1.000 | 3.8% | 50% | 526 | 2,104 | 1.07 | 1.68 |
| none | 0.000 | 0.250 | 0.0% | 50% | 448 | 1,792 | 1.00 | 1.58 |
| none | 0.000 | 0.350 | 0.0% | 50% | 448 | 1,792 | 1.00 | 1.58 |
| none | 0.000 | 0.454 | 0.0% | 50% | 448 | 1,792 | 1.00 | 1.58 |
| none | 0.000 | 0.600 | 0.0% | 50% | 448 | 1,792 | 1.00 | 1.58 |
| none | 0.000 | 0.800 | 0.0% | 50% | 448 | 1,792 | 1.00 | 1.58 |
| none | 0.000 | 1.000 | 0.0% | 50% | 448 | 1,792 | 1.00 | 1.58 |
| damaged | 0.009 | 0.250 | 3.6% | 50% | 341 | 1,364 | 0.77 | 1.20 |
| damaged | 0.009 | 0.350 | 2.6% | 50% | 356 | 1,424 | 0.80 | 1.25 |
| damaged | 0.009 | 0.454 | 2.0% | 50% | 366 | 1,464 | 0.82 | 1.29 |
| damaged | 0.009 | 0.600 | 1.5% | 50% | 375 | 1,500 | 0.84 | 1.32 |
| damaged | 0.009 | 0.800 | 1.1% | 50% | 384 | 1,536 | 0.86 | 1.35 |
| damaged | 0.009 | 1.000 | 0.9% | 50% | 390 | 1,560 | 0.87 | 1.37 |
| lower | 0.004 | 0.250 | 1.7% | 50% | 372 | 1,488 | 0.83 | 1.31 |
| lower | 0.004 | 0.350 | 1.2% | 50% | 382 | 1,528 | 0.86 | 1.34 |
| lower | 0.004 | 0.454 | 0.9% | 50% | 390 | 1,560 | 0.87 | 1.37 |
| lower | 0.004 | 0.600 | 0.7% | 50% | 396 | 1,584 | 0.89 | 1.39 |
| lower | 0.004 | 0.800 | 0.5% | 50% | 403 | 1,612 | 0.90 | 1.42 |
| lower | 0.004 | 1.000 | 0.4% | 50% | 407 | 1,628 | 0.91 | 1.43 |
| main | 0.038 | 0.250 | 15.3% | 50% | 264 | 1,056 | 0.59 | 0.93 |
| main | 0.038 | 0.350 | 10.9% | 50% | 284 | 1,136 | 0.64 | 1.00 |
| main | 0.038 | 0.454 | 8.4% | 50% | 299 | 1,196 | 0.67 | 1.05 |
| main | 0.038 | 0.600 | 6.4% | 50% | 315 | 1,260 | 0.71 | 1.11 |
| main | 0.038 | 0.800 | 4.8% | 50% | 329 | 1,316 | 0.74 | 1.16 |
| main | 0.038 | 1.000 | 3.8% | 50% | 339 | 1,356 | 0.76 | 1.19 |
| protected context | 0.045 | 0.250 | 18.0% | 50% | 253 | 1,012 | 0.57 | 0.89 |
| protected context | 0.045 | 0.350 | 12.9% | 50% | 275 | 1,100 | 0.62 | 0.97 |
| protected context | 0.045 | 0.454 | 9.9% | 50% | 290 | 1,160 | 0.65 | 1.02 |
| protected context | 0.045 | 0.600 | 7.5% | 50% | 306 | 1,224 | 0.69 | 1.08 |
| protected context | 0.045 | 0.800 | 5.6% | 50% | 321 | 1,284 | 0.72 | 1.13 |
| protected context | 0.045 | 1.000 | 4.5% | 50% | 332 | 1,328 | 0.74 | 1.17 |
| upper | 0.075 | 0.250 | 29.9% | 50% | 218 | 872 | 0.49 | 0.77 |
| upper | 0.075 | 0.350 | 21.4% | 50% | 242 | 968 | 0.54 | 0.85 |
| upper | 0.075 | 0.454 | 16.5% | 50% | 259 | 1,036 | 0.58 | 0.91 |
| upper | 0.075 | 0.600 | 12.5% | 50% | 277 | 1,108 | 0.62 | 0.97 |
| upper | 0.075 | 0.800 | 9.3% | 50% | 293 | 1,172 | 0.66 | 1.03 |
| upper | 0.075 | 1.000 | 7.5% | 50% | 306 | 1,224 | 0.69 | 1.08 |
| break-even: total exams |  |  | 10.9% | 50% |  |  |  |  |

*Simulated: hypothetical treatment effect.*

| True slopes | AUROC | Implied true R² | Observed R² it would give |
|:------------|------:|----------------:|--------------------------:|
| gaussian    | 0.563 |            3.2% |                      1.4% |
| gaussian    | 0.650 |           18.6% |                      8.4% |
| gaussian    | 0.732 |           46.9% |                     21.3% |
| gaussian    | 0.602 |            8.4% |                      3.8% |
| skewed      | 0.563 |            1.9% |                      0.9% |
| skewed      | 0.650 |           11.4% |                      5.2% |
| skewed      | 0.732 |           28.7% |                     13.0% |
| skewed      | 0.630 |            8.4% |                      3.8% |

*Invented outcomes with a known answer.*

| Accuracy | Reliability | Per arm | Method           | Aim                |        Found |
|:---------|------------:|--------:|:-----------------|:-------------------|-------------:|
| main     |       0.454 |     246 | Two-stage slopes | 80% power          | 68.2% ± 2.0% |
| main     |       0.454 |     246 | Mixed model      | 80% power          | 78.5% ± 1.8% |
| main     |       0.454 |     246 | Two-stage slopes | 5% false positives |  4.2% ± 0.9% |
| main     |       0.454 |     246 | Mixed model      | 5% false positives |  5.1% ± 1.0% |
| main     |       0.250 |     205 | Two-stage slopes | 80% power          | 70.5% ± 2.0% |
| main     |       0.250 |     205 | Mixed model      | 80% power          | 82.2% ± 1.7% |
| main     |       0.250 |     205 | Two-stage slopes | 5% false positives |  4.7% ± 0.9% |
| main     |       0.250 |     205 | Mixed model      | 5% false positives |  4.5% ± 0.9% |
| damaged  |       0.454 |     330 | Two-stage slopes | 80% power          | 68.1% ± 2.0% |
| damaged  |       0.454 |     330 | Mixed model      | 80% power          | 79.5% ± 1.8% |
| damaged  |       0.454 |     330 | Two-stage slopes | 5% false positives |  4.7% ± 0.9% |
| damaged  |       0.454 |     330 | Mixed model      | 5% false positives |  4.5% ± 0.9% |
| none     |       1.000 |     446 | Two-stage slopes | 80% power          | 67.7% ± 2.0% |
| none     |       1.000 |     446 | Mixed model      | 80% power          | 79.1% ± 1.8% |
| none     |       1.000 |     446 | Two-stage slopes | 5% false positives |  4.5% ± 0.9% |
| none     |       1.000 |     446 | Mixed model      | 5% false positives |  4.9% ± 0.9% |

*Simulated: hypothetical treatment effect.*

## 8. From screening to the trial baseline

![](../results/phase7/figures/09_screening_gap.png)

| strategy | serial_share | serial_years | noise_sd | 1 months | 3 months | 6 months | 12 months |
|:---|---:|---:|---:|:---|:---|:---|:---|
| severity | 0.25 | 0.5 |  | -7.4% | -5.2% | -3.5% | -1.3% |
| severity | 0.50 | 2.0 | 1.97 | -47.5% | -44.2% | -38.9% | -30.5% |
| runin_12 | 0.50 | 2.0 | 1.97 | -34.8% | -31.6% | -28.1% | -22.1% |

*Simulated: hypothetical treatment effect.*

Bias of the controls’ rate; negative means too slow. Largest bias of the
treatment effect in any setting: 0.0034 dB/year. False positive rates
range from 4.3% to 6.1% with a Monte Carlo error of about 0.38%. No
interval is recommended.

| strategy | serial_share | serial_years | noise_sd | separate_baseline | screening_exam_as_baseline |
|:---|---:|---:|---:|:---|:---|
| severity | 0.25 | 0.5 |  | -7.4% | -23.2% |
| severity | 0.50 | 2.0 | 1.97 | -47.5% | -95.9% |
| runin_12 | 0.50 | 2.0 | 1.97 | -34.8% | -103.7% |

*Simulated: hypothetical treatment effect.*

## 9. Added after the results

Three rows of the tables above were surprising, so this table was added
after they were seen. It is post hoc and decides no label.

| Question | Analysis | Measure | Result | Patients | Eyes |
|:---|:---|:---|---:|---:|---:|
| visit timing | 5 dB fall, same last MTD | Hazard ratio of the next exam | 0.978 (0.925 to 1.035) | 1,483 |  |
| visit timing | 5 dB fall, same previous MTD | Hazard ratio of the next exam | 1.068 (1.009 to 1.132) | 1,483 |  |
| slope, first 1 dropped | same eyes, all their exams | Mean slope (dB/year) | -0.179 (-0.214 to -0.144) | 940 | 1,603 |
| slope, first 1 dropped | same eyes, without the first 1 | Mean slope (dB/year) | -0.214 (-0.253 to -0.175) | 940 | 1,603 |
| H3, first 1 dropped | same patients, planned baseline | R2 of H3 | 0.049 (-0.005 to 0.103) | 303 | 524 |
| H3, first 1 dropped | same patients, planned baseline, without the 5% who gain most | R2 of H3 | -0.032 (-0.101 to 0.035) | 288 | 500 |
| H3, first 1 dropped | same patients, planned baseline | Coefficient, age, 10 years | -0.110 (-0.163 to -0.057) | 303 | 524 |
| H3, first 1 dropped | same patients, planned baseline | Coefficient, MTD, 5 dB | -0.045 (-0.140 to 0.050) | 303 | 524 |
| H3, first 1 dropped | same patients, planned baseline | Coefficient, PSD, 3 dB | -0.056 (-0.131 to 0.019) | 303 | 524 |
| H3, first 1 dropped | same patients, baseline after 1 dropped | R2 of H3 | 0.046 (-0.004 to 0.096) | 303 | 508 |
| H3, first 1 dropped | same patients, baseline after 1 dropped, without the 5% who gain most | R2 of H3 | -0.029 (-0.093 to 0.031) | 288 | 485 |
| H3, first 1 dropped | same patients, baseline after 1 dropped | Coefficient, age, 10 years | -0.120 (-0.172 to -0.068) | 303 | 508 |
| H3, first 1 dropped | same patients, baseline after 1 dropped | Coefficient, MTD, 5 dB | -0.024 (-0.094 to 0.046) | 303 | 508 |
| H3, first 1 dropped | same patients, baseline after 1 dropped | Coefficient, PSD, 3 dB | -0.049 (-0.114 to 0.016) | 303 | 508 |
| slope, first 2 dropped | same eyes, all their exams | Mean slope (dB/year) | -0.212 (-0.247 to -0.177) | 641 | 1,067 |
| slope, first 2 dropped | same eyes, without the first 2 | Mean slope (dB/year) | -0.263 (-0.306 to -0.219) | 641 | 1,067 |
| H3, first 2 dropped | same patients, planned baseline | R2 of H3 | 0.084 (-0.018 to 0.164) | 213 | 372 |
| H3, first 2 dropped | same patients, planned baseline, without the 5% who gain most | R2 of H3 | -0.024 (-0.152 to 0.086) | 202 | 353 |
| H3, first 2 dropped | same patients, planned baseline | Coefficient, age, 10 years | -0.124 (-0.184 to -0.064) | 213 | 372 |
| H3, first 2 dropped | same patients, planned baseline | Coefficient, MTD, 5 dB | -0.017 (-0.076 to 0.043) | 213 | 372 |
| H3, first 2 dropped | same patients, planned baseline | Coefficient, PSD, 3 dB | -0.038 (-0.095 to 0.020) | 213 | 372 |
| H3, first 2 dropped | same patients, baseline after 2 dropped | R2 of H3 | 0.146 (0.061 to 0.222) | 213 | 355 |
| H3, first 2 dropped | same patients, baseline after 2 dropped, without the 5% who gain most | R2 of H3 | 0.022 (-0.107 to 0.137) | 202 | 340 |
| H3, first 2 dropped | same patients, baseline after 2 dropped | Coefficient, age, 10 years | -0.206 (-0.277 to -0.135) | 213 | 355 |
| H3, first 2 dropped | same patients, baseline after 2 dropped | Coefficient, MTD, 5 dB | -0.035 (-0.139 to 0.069) | 213 | 355 |
| H3, first 2 dropped | same patients, baseline after 2 dropped | Coefficient, PSD, 3 dB | -0.085 (-0.173 to 0.004) | 213 | 355 |

*Real development data, not confirmatory.*

“Without the 5% who gain most” removes people by their outcome, so it
biases R² downwards. It shows only how much rests on a few people.

## 10. Run details

| Stages                        | Code version | Minutes | Memory per process, MB |
|:------------------------------|:-------------|--------:|-----------------------:|
| agreement, validation, r2, r6 | 6c0f3bc      |    25.7 |                    477 |
| conclusions, figures          | fe3e5da      |     0.1 |                    395 |
| posthoc                       | f251ac4      |     0.1 |                    358 |
| r1, r3, r4, r5                | 6c0f3bc      |    10.1 |                    400 |
| risk, trials, enrichment, gap | f251ac4      |    19.9 |                    803 |
| rnfl                          | f251ac4      |    86.9 |                    337 |

*Real development data, not confirmatory.*

Seed 20271201, 4 processes. The number of processes does not change a
result.
