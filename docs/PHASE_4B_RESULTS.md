# Do repeated RNFL scans improve forecasts of the visual field?


> **Synthetic data only.** Nothing here describes real patients, real
> OCT or a treatment. LEI-SFD was built from eyes with a
> structure-function relationship and has independent field and OCT
> noise, which favours the joint model.

The [specification](PHASE_4B_SPECIFICATION.md) was committed before the
production run. **A**: a line for each eye. **B**: pooled model, fields
only. **C**: pooled joint model, fields and scans. The question is C
against B. A positive gain favours the first model named.

## 1. The synthetic data

![](../results/phase4b/figures/01_trajectories.png)

| Quantity | Value | Unit |
|:---|---:|:---|
| People | 114.00 |  |
| People with two eyes | 48.00 |  |
| Eyes | 162.00 |  |
| Visits per eye | 10.00 |  |
| Years between visits | 0.50 | years |
| Years from first to last visit | 4.50 | years |
| True field level at the first visit, mean | -2.58 | dB |
| True field level at the first visit, SD | 4.00 | dB |
| True field level at the first visit, skewness | -1.90 |  |
| True RNFL level at the first visit, mean | 84.94 | um |
| True RNFL level at the first visit, SD | 16.13 | um |
| True RNFL level at the first visit, skewness | -0.14 |  |
| True field rate, mean | -0.26 | dB/year |
| True field rate, SD | 0.33 | dB/year |
| True field rate, skewness | -3.50 |  |
| True RNFL rate, mean | -0.63 | um/year |
| True RNFL rate, SD | 0.85 | um/year |
| True RNFL rate, skewness | -3.25 |  |
| True correlation of field and RNFL rates | 0.42 |  |
| True rank correlation of field and RNFL rates | 0.18 |  |
| True correlation of field and RNFL levels at the first visit | 0.59 |  |
| True rank correlation of field and RNFL levels at the first visit | 0.55 |  |

*Synthetic, not clinical evidence.*

| File | Field error, mean dB | SD, dB | SD within eyes | SD, better half | SD, worse half | Scan error SD, um | Correlation of field and scan errors |
|:---|---:|---:|---:|---:|---:|---:|---:|
| Few field errors | -0.91 | 0.47 | 0.35 | 0.33 | 0.51 | 1.91 | -0.02 |
| Few field errors, one visit shifted by 2 dB | -0.93 | 0.75 | 0.70 | 0.71 | 0.77 | 1.98 | 0.03 |
| More field errors | -0.26 | 0.74 | 0.49 | 0.38 | 0.83 | 2.00 | -0.01 |
| More field errors, one visit shifted by 2 dB | -0.22 | 0.98 | 0.78 | 0.71 | 1.06 | 1.94 | -0.01 |
| Stable, few field errors | -0.87 | 0.50 | 0.36 | 0.32 | 0.56 | 1.92 | -0.06 |
| Stable, few errors, one shifted visit | -0.88 | 0.76 | 0.70 | 0.71 | 0.77 | 2.02 | -0.01 |
| Stable, more field errors | -0.16 | 0.84 | 0.52 | 0.38 | 0.96 | 2.03 | -0.02 |
| Stable, more errors, one shifted visit | -0.16 | 1.00 | 0.76 | 0.72 | 1.05 | 1.94 | -0.07 |

*Synthetic, not clinical evidence.*

All 14 source files match their recorded SHA-256. `nlme` in R, a
separate implementation, gives the same 15 estimates; the largest
difference is 2.8e-04.

## 2. Parameter recovery

![](../results/phase4b/figures/02_rates.png)

Correlation of the two rates in model C, 1000 cohorts per scenario:

| Scenario | Known | Mean estimate | SD of estimates | Coverage of 95% intervals | Median width | Interval excludes 0 | Intervals failed | Verdict |
|:---|---:|---:|---:|---:|---:|---:|---:|:---|
| No link | 0.00 | 0.002 | 0.113 | 94.4% | 0.42 | 5.6% | 0 | met |
| No link, scans on other days | 0.00 | 0.002 | 0.113 | 94.6% | 0.42 | 5.4% | 0 | met |
| No link, skewed rates | 0.00 | 0.003 | 0.113 | 95.2% | 0.43 | 4.8% | 0 | met |
| No link, 500 people | 0.00 | 0.003 | 0.053 | 94.1% | 0.20 | 5.9% | 0 | met |
| No link, shared noise | 0.00 | -0.001 | 0.114 | 94.4% | 0.42 | 5.6% | 0 | met |
| No link, shared lasting noise | 0.00 | 0.175 | 0.086 | 47.5% | 0.33 | 52.5% | 0 | flagged |
| Only levels linked | 0.00 | 0.002 | 0.113 | 94.3% | 0.42 | 5.7% | 0 | met |
| Weak link | 0.20 | 0.202 | 0.110 | 94.2% | 0.41 | 45.6% | 0 | met |
| Moderate link | 0.40 | 0.402 | 0.099 | 94.6% | 0.38 | 96.2% | 0 | met |
| Strong link | 0.70 | 0.699 | 0.071 | 95.5% | 0.28 | 100.0% | 0 | met |
| Moderate link, levels linked too | 0.40 | 0.401 | 0.099 | 94.4% | 0.38 | 96.0% | 0 | met |
| Moderate link, 500 people | 0.40 | 0.403 | 0.047 | 95.1% | 0.18 | 100.0% | 0 | met |
| Shared noise | 0.40 | 0.399 | 0.094 | 94.8% | 0.35 | 96.9% | 0 | met |
| Lasting noise, not shared | 0.40 | 0.257 | 0.083 | 57.5% | 0.32 | 85.2% | 0 | flagged |
| Shared lasting noise | 0.40 | 0.432 | 0.072 | 92.8% | 0.28 | 100.0% | 0 | met |
| Field noise grows with damage | 0.40 | 0.403 | 0.109 | 94.8% | 0.41 | 93.3% | 0 | met |
| RNFL floor at 65 um | 0.40 | 0.362 | 0.103 | 91.4% | 0.39 | 90.2% | 0 | met |
| Skewed rates | 0.40 | 0.402 | 0.121 | 88.5% | 0.38 | 93.3% | 0 | flagged |
| Quiet fields, 0.5 dB | 0.40 | 0.401 | 0.088 | 94.2% | 0.33 | 98.6% | 0 | met |
| Noisy fields, 2 dB | 0.40 | 0.400 | 0.138 | 96.7% | 0.52 | 76.5% | 0 | met |
| Noisy scans, 5 um | 0.40 | 0.396 | 0.150 | 96.4% | 0.57 | 67.5% | 0 | met |
| Unequal follow-up | 0.40 | 0.402 | 0.140 | 96.4% | 0.54 | 74.6% | 0 | met |
| Rates hardly differ | 0.40 | 0.312 | 0.312 | 97.3% | 1.18 | 4.3% | 0 | flagged |
| Scans once a year | 0.40 | 0.405 | 0.111 | 95.7% | 0.42 | 92.0% | 0 | met |
| Fields once a year | 0.40 | 0.400 | 0.113 | 95.8% | 0.44 | 90.3% | 0 | met |

*Synthetic, not clinical evidence.*

Every flagged quantity, models B and C:

| Scenario | Model | Quantity | Known | Bias | Coverage |
|:---|:---|:---|---:|---:|---:|
| No link, skewed rates | B | SD of field rates | 0.350 | -0.005 ± 0.003 | 72.5% |
| No link, skewed rates | C | SD of field rates | 0.350 | -0.005 ± 0.003 | 72.7% |
| No link, skewed rates | C | SD of RNFL rates | 0.850 | -0.009 ± 0.009 | 64.0% |
| No link, shared lasting noise | B | SD of field rates | 0.350 | 0.101 ± 0.002 | 1.5% |
| No link, shared lasting noise | B | Field noise, dB | 1.000 | -0.326 ± 0.001 | 0.0% |
| No link, shared lasting noise | C | SD of field rates | 0.350 | 0.101 ± 0.002 | 1.5% |
| No link, shared lasting noise | C | Field noise, dB | 1.000 | -0.326 ± 0.001 | 0.0% |
| No link, shared lasting noise | C | SD of RNFL rates | 0.850 | 0.172 ± 0.004 | 18.3% |
| No link, shared lasting noise | C | Scan noise, um | 2.000 | -0.653 ± 0.002 | 0.0% |
| No link, shared lasting noise | C | Correlation of rates | 0.000 | 0.175 ± 0.005 | 47.5% |
| No link, shared lasting noise | C | Correlation of noise | 0.500 | -0.001 ± 0.002 | 87.8% |
| Lasting noise, not shared | B | SD of field rates | 0.350 | 0.101 ± 0.002 | 1.5% |
| Lasting noise, not shared | B | Field noise, dB | 1.000 | -0.326 ± 0.001 | 0.0% |
| Lasting noise, not shared | C | SD of field rates | 0.350 | 0.101 ± 0.002 | 1.5% |
| Lasting noise, not shared | C | Field noise, dB | 1.000 | -0.326 ± 0.001 | 0.0% |
| Lasting noise, not shared | C | SD of RNFL rates | 0.850 | 0.173 ± 0.004 | 17.7% |
| Lasting noise, not shared | C | Scan noise, um | 2.000 | -0.653 ± 0.002 | 0.0% |
| Lasting noise, not shared | C | Correlation of rates | 0.400 | -0.143 ± 0.005 | 57.5% |
| Lasting noise, not shared | C | Correlation of noise | 0.000 | -0.001 ± 0.002 | 87.7% |
| Shared lasting noise | B | SD of field rates | 0.350 | 0.101 ± 0.002 | 1.5% |
| Shared lasting noise | B | Field noise, dB | 1.000 | -0.326 ± 0.001 | 0.0% |
| Shared lasting noise | C | SD of field rates | 0.350 | 0.101 ± 0.002 | 1.5% |
| Shared lasting noise | C | Field noise, dB | 1.000 | -0.326 ± 0.001 | 0.0% |
| Shared lasting noise | C | SD of RNFL rates | 0.850 | 0.172 ± 0.004 | 18.1% |
| Shared lasting noise | C | Scan noise, um | 2.000 | -0.653 ± 0.002 | 0.0% |
| Shared lasting noise | C | Correlation of noise | 0.500 | -0.001 ± 0.002 | 87.8% |
| RNFL floor at 65 um | C | Mean RNFL rate, um/year | -0.600 | 0.099 ± 0.005 | 77.1% |
| RNFL floor at 65 um | C | SD of RNFL rates | 0.850 | -0.046 ± 0.004 | 87.9% |
| RNFL floor at 65 um | C | SD of RNFL levels, um | 16.000 | -1.441 ± 0.050 | 64.9% |
| Skewed rates | B | SD of field rates | 0.350 | -0.005 ± 0.003 | 72.5% |
| Skewed rates | C | SD of field rates | 0.350 | -0.005 ± 0.003 | 72.7% |
| Skewed rates | C | SD of RNFL rates | 0.850 | -0.006 ± 0.008 | 71.3% |
| Skewed rates | C | Correlation of rates | 0.400 | 0.002 ± 0.007 | 88.5% |
| Rates hardly differ | C | Correlation of rates | 0.400 | -0.088 ± 0.019 | 97.3% |

*Synthetic, not clinical evidence.*

338 of 372 checks are met. ± is 1.96 Monte Carlo errors.

Fits of model C:

| Scenario | Cohorts | Not converged | Singular covariance | Median steps | Seconds per cohort |
|:---|---:|---:|---:|---:|---:|
| No link | 1000 | 0 | 10.9% | 32.0 | 0.36 |
| No link, scans on other days | 1000 | 0 | 10.9% | 32.0 | 0.27 |
| No link, skewed rates | 1000 | 0 | 22.1% | 33.0 | 0.31 |
| No link, 500 people | 1000 | 1 | 0.0% | 30.0 | 0.34 |
| No link, shared noise | 1000 | 0 | 13.0% | 33.0 | 0.31 |
| No link, shared lasting noise | 1000 | 0 | 24.3% | 35.5 | 0.32 |
| Only levels linked | 1000 | 0 | 13.3% | 35.0 | 0.27 |
| Weak link | 1000 | 0 | 12.1% | 33.0 | 0.28 |
| Moderate link | 1000 | 0 | 16.0% | 34.0 | 0.29 |
| Strong link | 1000 | 0 | 46.7% | 39.0 | 0.31 |
| Moderate link, levels linked too | 1000 | 0 | 19.3% | 40.0 | 0.31 |
| Moderate link, 500 people | 1000 | 1 | 0.1% | 33.0 | 0.36 |
| Shared noise | 1000 | 0 | 10.8% | 35.0 | 0.31 |
| Lasting noise, not shared | 1000 | 0 | 30.9% | 35.0 | 0.33 |
| Shared lasting noise | 1000 | 0 | 23.9% | 37.0 | 0.30 |
| Field noise grows with damage | 1000 | 0 | 32.9% | 37.0 | 0.29 |
| RNFL floor at 65 um | 1000 | 0 | 18.9% | 34.0 | 0.29 |
| Skewed rates | 1000 | 1 | 30.1% | 36.0 | 0.30 |
| Quiet fields, 0.5 dB | 1000 | 0 | 5.8% | 33.0 | 0.27 |
| Noisy fields, 2 dB | 1000 | 1 | 70.2% | 55.0 | 0.33 |
| Noisy scans, 5 um | 1000 | 0 | 62.9% | 33.0 | 0.31 |
| Unequal follow-up | 1000 | 0 | 57.9% | 39.0 | 0.79 |
| Rates hardly differ | 1000 | 0 | 98.1% | 63.0 | 0.37 |
| Scans once a year | 1000 | 0 | 25.3% | 34.0 | 0.28 |
| Fields once a year | 1000 | 0 | 39.0% | 40.0 | 0.30 |

*Synthetic, not clinical evidence.*

LEI-SFD, all synthetic people of a file, model C:

| File | Quantity | Known | Estimate |
|:---|:---|---:|---:|
| Few field errors | Mean field rate, dB/year | -0.261 | -0.232 (-0.285 to -0.180) |
| Few field errors | SD of field rates | 0.327 | 0.309 (0.274 to 0.347) |
| Few field errors | Correlation of rates | 0.418 | 0.368 (0.196 to 0.518) |
| Few field errors | Correlation of noise | 0.000 | 0.001 (-0.053 to 0.055) |
| Few field errors, one visit shifted by 2 dB | Mean field rate, dB/year | -0.261 | -0.227 (-0.283 to -0.172) |
| Few field errors, one visit shifted by 2 dB | SD of field rates | 0.327 | 0.298 (0.259 to 0.343) |
| Few field errors, one visit shifted by 2 dB | Correlation of rates | 0.418 | 0.418 (0.226 to 0.579) |
| Few field errors, one visit shifted by 2 dB | Correlation of noise | 0.000 | 0.004 (-0.050 to 0.059) |
| More field errors | Mean field rate, dB/year | -0.261 | -0.212 (-0.261 to -0.163) |
| More field errors | SD of field rates | 0.327 | 0.276 (0.243 to 0.313) |
| More field errors | Correlation of rates | 0.418 | 0.492 (0.323 to 0.631) |
| More field errors | Correlation of noise | 0.000 | -0.009 (-0.064 to 0.045) |
| More field errors, one visit shifted by 2 dB | Mean field rate, dB/year | -0.261 | -0.239 (-0.296 to -0.182) |
| More field errors, one visit shifted by 2 dB | SD of field rates | 0.327 | 0.302 (0.261 to 0.349) |
| More field errors, one visit shifted by 2 dB | Correlation of rates | 0.418 | 0.386 (0.193 to 0.551) |
| More field errors, one visit shifted by 2 dB | Correlation of noise | 0.000 | -0.016 (-0.070 to 0.039) |
| Stable, few field errors | Mean field rate, dB/year | -0.000 | -0.010 (-0.023 to 0.003) |
| Stable, few field errors | SD of field rates | 0.000 | 0.027 (0.012 to 0.064) |
| Stable, few field errors | Correlation of rates |  | -0.000 (-0.873 to 0.873) |
| Stable, few field errors | Correlation of noise | 0.000 | -0.091 (-0.144 to -0.038) |
| Stable, few errors, one shifted visit | Mean field rate, dB/year | -0.000 | -0.034 (-0.059 to -0.010) |
| Stable, few errors, one shifted visit | SD of field rates | 0.000 | 0.036 (0.011 to 0.119) |
| Stable, few errors, one shifted visit | Correlation of rates |  | 0.753 (-0.794 to 0.995) |
| Stable, few errors, one shifted visit | Correlation of noise | 0.000 | -0.031 (-0.084 to 0.022) |
| Stable, more field errors | Mean field rate, dB/year | -0.000 | 0.016 (-0.003 to 0.035) |
| Stable, more field errors | SD of field rates | 0.000 | 0.048 (0.030 to 0.074) |
| Stable, more field errors | Correlation of rates |  | 0.570 (-0.538 to 0.956) |
| Stable, more field errors | Correlation of noise | 0.000 | -0.033 (-0.086 to 0.019) |
| Stable, more errors, one shifted visit | Mean field rate, dB/year | -0.000 | 0.006 (-0.020 to 0.033) |
| Stable, more errors, one shifted visit | SD of field rates | 0.000 | 0.045 (0.018 to 0.112) |
| Stable, more errors, one shifted visit | Correlation of rates |  | -0.465 (-0.984 to 0.886) |
| Stable, more errors, one shifted visit | Correlation of noise | 0.000 | -0.077 (-0.129 to -0.026) |

*Synthetic, not clinical evidence.*

In the stable files nobody changes, so the two rates have no correlation
to estimate.

## 3. Zero-link controls

| Scenario | Check | Value | Limit | Result |
|:---|:---|---:|---:|:---|
| No link | gain of C over B, MAE, 1.5 years ahead | -0.0029 (-0.0031 to -0.0026) | 0.0000 | met |
| No link | gain of C over B, MAE, last visit | -0.0052 (-0.0057 to -0.0047) | 0.0000 | met |
| No link | gain of C over B, CRPS, 1.5 years ahead | -0.0020 (-0.0021 to -0.0018) | 0.0000 | met |
| No link | gain of C over B, CRPS, last visit | -0.0036 (-0.0039 to -0.0033) | 0.0000 | met |
| No link | false alarms for a rate link, model C | 5.6% | 8.0% | met |
| No link, scans on other days | gain of C over B, MAE, 1.5 years ahead | -0.0025 (-0.0028 to -0.0023) | 0.0000 | met |
| No link, scans on other days | gain of C over B, MAE, last visit | -0.0046 (-0.0051 to -0.0042) | 0.0000 | met |
| No link, scans on other days | gain of C over B, CRPS, 1.5 years ahead | -0.0017 (-0.0019 to -0.0016) | 0.0000 | met |
| No link, scans on other days | gain of C over B, CRPS, last visit | -0.0033 (-0.0036 to -0.0029) | 0.0000 | met |
| No link, scans on other days | false alarms for a rate link, model C | 5.4% | 8.0% | met |
| No link, skewed rates | gain of C over B, MAE, 1.5 years ahead | -0.0025 (-0.0027 to -0.0022) | 0.0000 | met |
| No link, skewed rates | gain of C over B, MAE, last visit | -0.0048 (-0.0052 to -0.0043) | 0.0000 | met |
| No link, skewed rates | gain of C over B, CRPS, 1.5 years ahead | -0.0018 (-0.0019 to -0.0016) | 0.0000 | met |
| No link, skewed rates | gain of C over B, CRPS, last visit | -0.0032 (-0.0035 to -0.0029) | 0.0000 | met |
| No link, skewed rates | false alarms for a rate link, model C | 4.8% | 8.0% | met |
| No link, 500 people | gain of C over B, MAE, 1.5 years ahead | -0.0006 (-0.0007 to -0.0005) | 0.0000 | met |
| No link, 500 people | gain of C over B, MAE, last visit | -0.0012 (-0.0014 to -0.0010) | 0.0000 | met |
| No link, 500 people | gain of C over B, CRPS, 1.5 years ahead | -0.0004 (-0.0005 to -0.0003) | 0.0000 | met |
| No link, 500 people | gain of C over B, CRPS, last visit | -0.0008 (-0.0009 to -0.0007) | 0.0000 | met |
| No link, 500 people | false alarms for a rate link, model C | 5.9% | 8.0% | met |
| No link, shared noise | gain of C over B, MAE, 1.5 years ahead | 0.0021 (0.0017 to 0.0025) | 0.0051 | met |
| No link, shared noise | gain of C over B, MAE, last visit | 0.0025 (0.0018 to 0.0032) | 0.0077 | met |
| No link, shared noise | false alarms for a rate link, model C | 5.6% | 8.0% | met |
| No link, shared lasting noise | gain of C over B, MAE, 1.5 years ahead | 0.0040 (0.0037 to 0.0043) | 0.0049 | met |
| No link, shared lasting noise | gain of C over B, MAE, last visit | 0.0067 (0.0061 to 0.0072) | 0.0085 | met |
| No link, shared lasting noise | false alarms for a rate link, model C | 52.5% | 8.0% | flagged |
| Only levels linked | gain of C over B, MAE, 1.5 years ahead | 0.0031 (0.0027 to 0.0035) | 0.0059 | met |
| Only levels linked | gain of C over B, MAE, last visit | 0.0076 (0.0067 to 0.0084) | 0.0125 | met |
| Only levels linked | false alarms for a rate link, model C | 5.7% | 8.0% | met |

*Synthetic, not clinical evidence.*

False alarms for a link between the rates, with and without a term for
shared noise:

| Scenario                      | Model C | C without the term |
|:------------------------------|--------:|-------------------:|
| No link                       |    5.6% |               5.4% |
| No link, scans on other days  |    5.4% |               5.4% |
| No link, skewed rates         |    4.8% |               5.0% |
| No link, 500 people           |    5.9% |               6.1% |
| No link, shared noise         |    5.6% |              33.2% |
| No link, shared lasting noise |   52.5% |              71.2% |
| Only levels linked            |    5.7% |               5.4% |

*Synthetic, not clinical evidence.*

LEI-SFD with the scans dealt out again among people, 200 deals:

| Measure | Target | Mean gain of C over B | Middle 95% of deals | Result |
|:---|:---|---:|---:|:---|
| MAE, dB | 1.5 years ahead | -0.0010 (-0.0013 to -0.0008) | -0.004 to 0.003 | met |
| MAE, dB | last visit | -0.0014 (-0.0019 to -0.0009) | -0.008 to 0.006 | met |
| CRPS, dB | 1.5 years ahead | -0.0005 (-0.0006 to -0.0003) |  | met |
| CRPS, dB | last visit | -0.0009 (-0.0012 to -0.0006) |  | met |
| Error against the noise-free field, dB | 1.5 years ahead | -0.0002 (-0.0005 to 0.0001) |  | met |
| Error against the noise-free field, dB | last visit | -0.0008 (-0.0013 to -0.0002) |  | met |

*Synthetic, not clinical evidence.*

## 4. Forecasts of the three models

![](../results/phase4b/figures/04_performance.png)

LEI-SFD, held-out people, mean of three landmarks, 1.5 years ahead:

| File | Model | MAE, dB | RMSE, dB | CRPS, dB | Bias, dB | Coverage 50% | 80% | 95% | Width 95%, dB | Rate error (RMSE) | Fastest tenth found |
|:---|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Few field errors | A | 0.618 | 0.814 | 0.439 | 0.066 | 49.0% | 81.3% | 94.6% | 3.04 | 0.331 | 56% |
| Few field errors | B | 0.421 | 0.566 | 0.306 | 0.014 | 55.9% | 85.0% | 96.0% | 2.28 | 0.179 | 63% |
| Few field errors | C | 0.425 | 0.571 | 0.307 | 0.016 | 56.6% | 84.6% | 95.4% | 2.26 | 0.181 | 62% |
| Few field errors, one visit shifted by 2 dB | A | 1.137 | 1.543 | 0.833 | 0.114 | 56.6% | 79.6% | 94.3% | 5.97 | 0.613 | 46% |
| Few field errors, one visit shifted by 2 dB | B | 0.694 | 0.947 | 0.515 | 0.025 | 59.5% | 82.8% | 93.7% | 3.71 | 0.228 | 55% |
| Few field errors, one visit shifted by 2 dB | C | 0.704 | 0.956 | 0.520 | 0.038 | 58.5% | 82.8% | 93.0% | 3.68 | 0.229 | 54% |
| More field errors | A | 0.782 | 1.029 | 0.564 | -0.067 | 53.4% | 82.1% | 95.4% | 4.12 | 0.407 | 52% |
| More field errors | B | 0.516 | 0.705 | 0.379 | -0.038 | 58.1% | 83.6% | 95.2% | 2.77 | 0.208 | 58% |
| More field errors | C | 0.513 | 0.697 | 0.375 | -0.027 | 56.3% | 83.4% | 95.5% | 2.74 | 0.207 | 58% |
| More field errors, one visit shifted by 2 dB | A | 1.294 | 1.702 | 0.919 | 0.054 | 53.7% | 81.0% | 95.8% | 6.60 | 0.694 | 50% |
| More field errors, one visit shifted by 2 dB | B | 0.723 | 0.992 | 0.536 | 0.014 | 61.5% | 85.5% | 94.2% | 4.02 | 0.237 | 55% |
| More field errors, one visit shifted by 2 dB | C | 0.726 | 0.996 | 0.537 | 0.016 | 61.0% | 85.4% | 93.7% | 3.98 | 0.238 | 55% |
| Stable, few field errors | A | 0.627 | 0.843 | 0.446 | -0.042 | 47.3% | 81.8% | 93.9% | 3.02 | 0.340 | 6% |
| Stable, few field errors | B | 0.310 | 0.391 | 0.219 | -0.010 | 51.8% | 82.3% | 95.4% | 1.56 | 0.014 | 12% |
| Stable, few field errors | C | 0.310 | 0.392 | 0.220 | -0.009 | 51.8% | 82.2% | 94.9% | 1.55 | 0.016 | 6% |
| Stable, few errors, one shifted visit | A | 1.113 | 1.512 | 0.816 | -0.003 | 58.6% | 80.3% | 95.6% | 6.00 | 0.584 | 8% |
| Stable, few errors, one shifted visit | B | 0.559 | 0.815 | 0.430 | -0.003 | 65.0% | 86.2% | 90.1% | 3.04 | 0.038 | 7% |
| Stable, few errors, one shifted visit | C | 0.560 | 0.816 | 0.430 | -0.000 | 64.9% | 86.1% | 90.0% | 3.05 | 0.038 | 5% |
| Stable, more field errors | A | 0.766 | 1.034 | 0.558 | 0.001 | 60.2% | 87.0% | 95.7% | 4.40 | 0.431 | 6% |
| Stable, more field errors | B | 0.411 | 0.551 | 0.300 | 0.021 | 57.5% | 84.9% | 94.9% | 2.22 | 0.042 | 8% |
| Stable, more field errors | C | 0.414 | 0.551 | 0.300 | 0.019 | 58.0% | 84.6% | 95.3% | 2.22 | 0.045 | 5% |
| Stable, more errors, one shifted visit | A | 1.214 | 1.630 | 0.882 | -0.013 | 55.8% | 81.5% | 94.6% | 6.47 | 0.645 | 0% |
| Stable, more errors, one shifted visit | B | 0.585 | 0.803 | 0.437 | -0.022 | 60.2% | 85.6% | 92.4% | 3.28 | 0.016 | 13% |
| Stable, more errors, one shifted visit | C | 0.585 | 0.803 | 0.438 | -0.023 | 60.4% | 85.4% | 92.5% | 3.29 | 0.027 | 11% |

*Synthetic, not clinical evidence.*

Gain of C over B on LEI-SFD; intervals resample 114 synthetic people:

| File | Target | MAE, dB | CRPS, dB | Against the noise-free field, dB |
|:---|:---|---:|---:|---:|
| Few field errors | 1.5 years ahead | -0.004 (-0.010 to 0.002) | -0.002 (-0.005 to 0.002) | 0.000 (-0.010 to 0.010) |
| Few field errors | last visit | -0.001 (-0.013 to 0.011) | -0.001 (-0.008 to 0.006) | -0.004 (-0.019 to 0.012) |
| Few field errors, one visit shifted by 2 dB | 1.5 years ahead | -0.010 (-0.023 to 0.003) | -0.004 (-0.011 to 0.002) | 0.009 (-0.008 to 0.026) |
| Few field errors, one visit shifted by 2 dB | last visit | -0.001 (-0.021 to 0.021) | 0.003 (-0.008 to 0.016) | 0.014 (-0.009 to 0.036) |
| More field errors | 1.5 years ahead | 0.003 (-0.008 to 0.014) | 0.004 (-0.001 to 0.010) | 0.010 (-0.004 to 0.025) |
| More field errors | last visit | 0.009 (-0.008 to 0.026) | 0.008 (-0.000 to 0.017) | 0.018 (-0.002 to 0.039) |
| More field errors, one visit shifted by 2 dB | 1.5 years ahead | -0.003 (-0.013 to 0.007) | -0.001 (-0.007 to 0.004) | -0.002 (-0.016 to 0.011) |
| More field errors, one visit shifted by 2 dB | last visit | -0.011 (-0.027 to 0.005) | -0.008 (-0.017 to 0.000) | -0.002 (-0.021 to 0.017) |
| Stable, few field errors | 1.5 years ahead | -0.001 (-0.003 to 0.002) | -0.001 (-0.002 to 0.001) | -0.002 (-0.006 to 0.002) |
| Stable, few field errors | last visit | -0.001 (-0.006 to 0.003) | -0.001 (-0.004 to 0.001) | -0.002 (-0.007 to 0.003) |
| Stable, few errors, one shifted visit | 1.5 years ahead | -0.000 (-0.005 to 0.004) | -0.000 (-0.003 to 0.002) | -0.001 (-0.007 to 0.005) |
| Stable, few errors, one shifted visit | last visit | -0.002 (-0.008 to 0.005) | -0.001 (-0.005 to 0.002) | 0.000 (-0.007 to 0.007) |
| Stable, more field errors | 1.5 years ahead | -0.003 (-0.006 to 0.001) | -0.001 (-0.003 to 0.001) | -0.004 (-0.010 to 0.002) |
| Stable, more field errors | last visit | -0.005 (-0.013 to 0.003) | -0.001 (-0.005 to 0.003) | -0.006 (-0.015 to 0.002) |
| Stable, more errors, one shifted visit | 1.5 years ahead | -0.000 (-0.005 to 0.004) | -0.000 (-0.003 to 0.003) | -0.001 (-0.009 to 0.008) |
| Stable, more errors, one shifted visit | last visit | 0.000 (-0.008 to 0.009) | -0.000 (-0.006 to 0.006) | -0.003 (-0.013 to 0.009) |

*Synthetic, not clinical evidence.*

Invented cohorts, link 0.4, by number of visits in the history, 1.5
years ahead:

| Visits | Model | MAE, dB | RMSE, dB | CRPS, dB | Coverage 95% | Width 95%, dB | Rate error (RMSE) | Rate bias, fastest tenth | Fastest tenth found |
|:---|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | A | 2.444 | 3.061 | 1.728 | 95.0% | 11.97 | 1.416 | 0.001 | 19% |
| 3 | B | 1.060 | 1.329 | 0.750 | 94.9% | 5.18 | 0.312 | 0.470 | 30% |
| 3 | C | 1.061 | 1.329 | 0.750 | 94.8% | 5.16 | 0.312 | 0.462 | 30% |
| 5 | A | 1.533 | 1.923 | 1.084 | 95.0% | 7.54 | 0.633 | -0.000 | 31% |
| 5 | B | 1.046 | 1.309 | 0.739 | 94.9% | 5.11 | 0.280 | 0.378 | 39% |
| 5 | C | 1.041 | 1.304 | 0.736 | 94.8% | 5.06 | 0.276 | 0.361 | 40% |
| 7 | A | 1.245 | 1.560 | 0.880 | 94.9% | 6.11 | 0.379 | -0.002 | 45% |
| 7 | B | 1.030 | 1.291 | 0.729 | 94.8% | 5.03 | 0.237 | 0.272 | 50% |
| 7 | C | 1.023 | 1.283 | 0.724 | 94.7% | 4.97 | 0.232 | 0.257 | 51% |
| all three | A | 1.741 | 2.273 | 1.231 | 95.0% | 8.54 | 0.922 | -0.000 | 31% |
| all three | B | 1.045 | 1.310 | 0.739 | 94.9% | 5.10 | 0.278 | 0.373 | 40% |
| all three | C | 1.042 | 1.305 | 0.736 | 94.7% | 5.06 | 0.275 | 0.360 | 40% |

*Synthetic, not clinical evidence.*

## 5. Strength of the link

![](../results/phase4b/figures/03_link.png)

| Scenario | 1.5 years ahead, dB | Best possible | Last visit, dB | Best possible | Noise-free field, last visit | Squared error of the rate |
|:---|---:|---:|---:|---:|---:|---:|
| Only levels linked | 0.0031 (0.0027 to 0.0035) | 0.0059 | 0.0076 (0.0067 to 0.0084) | 0.0125 | 1.2% | 4.4% |
| Moderate link | 0.0038 (0.0034 to 0.0042) | 0.0063 | 0.0045 (0.0038 to 0.0052) | 0.0093 | 0.8% | 2.0% |
| RNFL floor at 65 um | 0.0025 (0.0021 to 0.0029) |  | 0.0026 (0.0020 to 0.0033) |  | 0.5% | 1.2% |
| Lasting noise, not shared | 0.0047 (0.0044 to 0.0050) | 0.0053 | 0.0077 (0.0071 to 0.0082) | 0.0091 | 0.9% | 2.7% |
| Shared lasting noise | -0.0005 (-0.0007 to -0.0003) | 0.0002 | -0.0013 (-0.0017 to -0.0010) | 0.0003 | -0.1% | -0.1% |
| Moderate link, levels linked too | 0.0091 (0.0085 to 0.0096) | 0.0115 | 0.0158 (0.0149 to 0.0168) | 0.0205 | 2.5% | 7.7% |
| Moderate link, 500 people | 0.0059 (0.0055 to 0.0062) | 0.0063 | 0.0081 (0.0075 to 0.0086) | 0.0093 | 1.4% | 3.4% |
| Noisy fields, 2 dB | 0.0023 (0.0017 to 0.0029) | 0.0061 | 0.0017 (0.0007 to 0.0028) | 0.0086 | 0.4% | 1.2% |
| Noisy scans, 5 um | -0.0006 (-0.0009 to -0.0004) | 0.0016 | -0.0021 (-0.0027 to -0.0016) | 0.0023 | -0.3% | -0.7% |
| Quiet fields, 0.5 dB | 0.0022 (0.0020 to 0.0025) | 0.0036 | 0.0029 (0.0025 to 0.0033) | 0.0057 | 0.5% | 1.1% |
| Field noise grows with damage | 0.0030 (0.0025 to 0.0035) |  | 0.0033 (0.0024 to 0.0041) |  | 0.7% | 1.9% |
| Shared noise | -0.0027 (-0.0029 to -0.0024) | 0.0002 | -0.0049 (-0.0054 to -0.0045) | 0.0003 | -0.7% | -1.8% |
| Skewed rates | 0.0021 (0.0017 to 0.0026) |  | 0.0012 (0.0005 to 0.0019) |  | 0.2% | 2.0% |
| Rates hardly differ | -0.0010 (-0.0011 to -0.0008) | 0.0002 | -0.0020 (-0.0023 to -0.0016) | 0.0003 | -0.8% | -5.4% |
| Unequal follow-up | 0.0019 (0.0014 to 0.0024) | 0.0063 | 0.0012 (0.0004 to 0.0021) | 0.0093 | 0.3% | 0.6% |
| Fields once a year | 0.0032 (0.0027 to 0.0037) | 0.0070 | 0.0033 (0.0025 to 0.0041) | 0.0101 | 0.5% | 1.5% |
| Scans once a year | 0.0028 (0.0024 to 0.0032) | 0.0054 | 0.0031 (0.0025 to 0.0038) | 0.0082 | 0.6% | 1.4% |
| No link | -0.0029 (-0.0031 to -0.0026) | 0.0000 | -0.0052 (-0.0057 to -0.0047) | 0.0000 | -0.7% | -2.0% |
| No link, shared lasting noise | 0.0040 (0.0037 to 0.0043) | 0.0049 | 0.0067 (0.0061 to 0.0072) | 0.0085 | 0.8% | 2.2% |
| No link, 500 people | -0.0006 (-0.0007 to -0.0005) | 0.0000 | -0.0012 (-0.0014 to -0.0010) | 0.0000 | -0.1% | -0.4% |
| No link, scans on other days | -0.0025 (-0.0028 to -0.0023) | 0.0000 | -0.0046 (-0.0051 to -0.0042) | 0.0000 | -0.7% | -1.8% |
| No link, shared noise | 0.0021 (0.0017 to 0.0025) | 0.0051 | 0.0025 (0.0018 to 0.0032) | 0.0077 | 0.5% | 1.1% |
| No link, skewed rates | -0.0025 (-0.0027 to -0.0022) |  | -0.0048 (-0.0052 to -0.0043) |  | -0.8% | -1.8% |
| Strong link | 0.0189 (0.0183 to 0.0195) | 0.0207 | 0.0262 (0.0252 to 0.0273) | 0.0303 | 4.4% | 10.9% |
| Weak link | -0.0012 (-0.0015 to -0.0009) | 0.0015 | -0.0028 (-0.0033 to -0.0023) | 0.0023 | -0.4% | -1.0% |

*Synthetic, not clinical evidence.*

Gain of C over B in MAE, with 95% Monte Carlo intervals. “Best possible”
follows from theory if every parameter were known; it is blank where
theory gives no simple answer. The last two columns are relative
reductions.

## 6. Measurement error

![](../results/phase4b/figures/05_noise.png)

LEI-SFD with extra noise added to the file with few field errors. The
added noise is our assumption:

| Added noise        | Size  | Target          | Gain of C over B in MAE, dB |
|:-------------------|:------|:----------------|----------------------------:|
| independent        | small | 1.5 years ahead |    -0.001 (-0.006 to 0.004) |
| independent        | small | last visit      |    -0.000 (-0.011 to 0.010) |
| independent        | large | 1.5 years ahead |     0.002 (-0.003 to 0.007) |
| independent        | large | last visit      |     0.001 (-0.010 to 0.011) |
| shared             | small | 1.5 years ahead |      0.007 (0.002 to 0.013) |
| shared             | small | last visit      |     0.008 (-0.003 to 0.019) |
| shared             | large | 1.5 years ahead |      0.011 (0.003 to 0.021) |
| shared             | large | last visit      |     0.011 (-0.002 to 0.026) |
| shared and lasting | small | 1.5 years ahead |     0.001 (-0.002 to 0.004) |
| shared and lasting | small | last visit      |     0.001 (-0.005 to 0.007) |
| shared and lasting | large | 1.5 years ahead |      0.007 (0.005 to 0.010) |
| shared and lasting | large | last visit      |      0.009 (0.005 to 0.014) |

*Synthetic, not clinical evidence.*

## 7. Coverage and calibration

![](../results/phase4b/figures/06_calibration.png)

| Scenario | A: coverage | B | C | A: width, dB | B | C |
|:---|---:|---:|---:|---:|---:|---:|
| No link | 95.0% | 94.9% | 94.7% | 8.54 | 5.10 | 5.09 |
| No link, scans on other days | 95.0% | 94.9% | 94.7% | 8.54 | 5.10 | 5.09 |
| No link, skewed rates | 95.0% | 94.7% | 94.6% | 8.55 | 5.09 | 5.08 |
| No link, 500 people | 95.0% | 95.0% | 95.0% | 8.54 | 5.11 | 5.11 |
| No link, shared noise | 95.0% | 94.9% | 94.7% | 8.54 | 5.10 | 5.07 |
| No link, shared lasting noise | 86.8% | 88.1% | 88.1% | 5.76 | 4.10 | 4.08 |
| Only levels linked | 95.0% | 94.9% | 94.7% | 8.54 | 5.10 | 5.06 |
| Weak link | 95.0% | 94.9% | 94.7% | 8.54 | 5.10 | 5.09 |
| Moderate link | 95.0% | 94.9% | 94.7% | 8.54 | 5.10 | 5.06 |
| Strong link | 95.0% | 94.9% | 94.8% | 8.54 | 5.10 | 4.99 |
| Moderate link, levels linked too | 95.0% | 94.9% | 94.7% | 8.54 | 5.10 | 5.04 |
| Moderate link, 500 people | 95.0% | 95.0% | 95.0% | 8.54 | 5.11 | 5.08 |
| Shared noise | 95.0% | 94.9% | 94.7% | 8.54 | 5.10 | 5.09 |
| Lasting noise, not shared | 86.8% | 88.1% | 88.1% | 5.76 | 4.10 | 4.08 |
| Shared lasting noise | 86.8% | 88.1% | 88.0% | 5.76 | 4.10 | 4.09 |
| Field noise grows with damage | 93.9% | 93.6% | 93.5% | 10.82 | 6.19 | 6.15 |
| RNFL floor at 65 um | 95.0% | 94.9% | 94.7% | 8.54 | 5.10 | 5.07 |
| Skewed rates | 95.0% | 94.7% | 94.6% | 8.55 | 5.09 | 5.05 |
| Quiet fields, 0.5 dB | 95.0% | 94.8% | 94.7% | 4.27 | 3.01 | 2.99 |
| Noisy fields, 2 dB | 95.0% | 94.9% | 94.8% | 17.08 | 9.22 | 9.18 |
| Noisy scans, 5 um | 95.0% | 94.9% | 94.8% | 8.54 | 5.10 | 5.09 |
| Unequal follow-up | 94.9% | 94.7% | 94.5% | 8.54 | 5.09 | 5.04 |
| Rates hardly differ | 95.0% | 94.9% | 94.9% | 8.54 | 4.44 | 4.44 |
| Scans once a year | 95.0% | 94.9% | 94.7% | 8.54 | 5.10 | 5.07 |
| Fields once a year | 94.9% | 94.8% | 94.6% | 9.08 | 5.36 | 5.31 |

*Synthetic, not clinical evidence.*

95% forecast intervals, 1.5 years ahead, mean of three landmarks.

## 8. Fewer fields, fewer scans

![](../results/phase4b/figures/07_schedules.png)

| Data | Model | Fields | Scans | MAE, dB | Saved against 7 fields without scans, dB |
|:---|:---|---:|---:|---:|---:|
| Invented: no link | B | 7 | 0 | 1.030 | 0.000 (0.000 to 0.000) |
| Invented: no link | C | 7 | 7 | 1.034 | -0.003 (-0.004 to -0.003) |
| Invented: no link | C | 7 | 4 | 1.033 | -0.003 (-0.004 to -0.003) |
| Invented: no link | C | 7 | 2 | 1.033 | -0.003 (-0.004 to -0.003) |
| Invented: no link | B | 4 | 0 | 1.087 | -0.057 (-0.058 to -0.055) |
| Invented: no link | C | 4 | 7 | 1.091 | -0.061 (-0.062 to -0.059) |
| Invented: no link | C | 4 | 4 | 1.091 | -0.061 (-0.062 to -0.059) |
| Invented: no link | B | 3 | 0 | 1.122 | -0.092 (-0.094 to -0.090) |
| Invented: no link | C | 3 | 7 | 1.126 | -0.096 (-0.098 to -0.094) |
| Invented: no link | B | 2 | 0 | 1.173 | -0.143 (-0.146 to -0.141) |
| Invented: no link | C | 2 | 7 | 1.177 | -0.147 (-0.149 to -0.145) |
| Invented: moderate link | B | 7 | 0 | 1.030 | 0.000 (0.000 to 0.000) |
| Invented: moderate link | C | 7 | 7 | 1.023 | 0.007 (0.006 to 0.008) |
| Invented: moderate link | C | 7 | 4 | 1.025 | 0.005 (0.004 to 0.006) |
| Invented: moderate link | C | 7 | 2 | 1.026 | 0.005 (0.004 to 0.005) |
| Invented: moderate link | B | 4 | 0 | 1.087 | -0.057 (-0.058 to -0.055) |
| Invented: moderate link | C | 4 | 7 | 1.079 | -0.049 (-0.051 to -0.047) |
| Invented: moderate link | C | 4 | 4 | 1.081 | -0.051 (-0.052 to -0.049) |
| Invented: moderate link | B | 3 | 0 | 1.122 | -0.092 (-0.094 to -0.090) |
| Invented: moderate link | C | 3 | 7 | 1.113 | -0.083 (-0.085 to -0.081) |
| Invented: moderate link | B | 2 | 0 | 1.173 | -0.143 (-0.146 to -0.141) |
| Invented: moderate link | C | 2 | 7 | 1.165 | -0.135 (-0.137 to -0.133) |
| Invented: strong link | B | 7 | 0 | 1.030 | 0.000 (0.000 to 0.000) |
| Invented: strong link | C | 7 | 7 | 0.999 | 0.031 (0.030 to 0.033) |
| Invented: strong link | C | 7 | 4 | 1.005 | 0.025 (0.024 to 0.026) |
| Invented: strong link | C | 7 | 2 | 1.007 | 0.023 (0.022 to 0.024) |
| Invented: strong link | B | 4 | 0 | 1.087 | -0.057 (-0.058 to -0.055) |
| Invented: strong link | C | 4 | 7 | 1.050 | -0.020 (-0.022 to -0.018) |
| Invented: strong link | C | 4 | 4 | 1.057 | -0.027 (-0.029 to -0.025) |
| Invented: strong link | B | 3 | 0 | 1.122 | -0.092 (-0.094 to -0.090) |
| Invented: strong link | C | 3 | 7 | 1.083 | -0.053 (-0.055 to -0.051) |
| Invented: strong link | B | 2 | 0 | 1.173 | -0.143 (-0.146 to -0.141) |
| Invented: strong link | C | 2 | 7 | 1.137 | -0.107 (-0.109 to -0.104) |
| LEI-SFD | B | 7 | 0 | 0.409 | 0.000 (0.000 to 0.000) |
| LEI-SFD | C | 7 | 7 | 0.409 | 0.000 (-0.007 to 0.008) |
| LEI-SFD | C | 7 | 4 | 0.409 | 0.000 (-0.007 to 0.007) |
| LEI-SFD | C | 7 | 2 | 0.409 | -0.000 (-0.007 to 0.007) |
| LEI-SFD | B | 4 | 0 | 0.438 | -0.029 (-0.062 to 0.003) |
| LEI-SFD | C | 4 | 7 | 0.439 | -0.030 (-0.065 to 0.004) |
| LEI-SFD | C | 4 | 4 | 0.438 | -0.029 (-0.064 to 0.005) |
| LEI-SFD | B | 3 | 0 | 0.467 | -0.058 (-0.094 to -0.022) |
| LEI-SFD | C | 3 | 7 | 0.467 | -0.057 (-0.093 to -0.020) |
| LEI-SFD | B | 2 | 0 | 0.487 | -0.078 (-0.117 to -0.039) |
| LEI-SFD | C | 2 | 7 | 0.485 | -0.076 (-0.114 to -0.037) |

*Synthetic, not clinical evidence.*

Secondary and exploratory. It says nothing about costs or the size of a
trial.

## 9. The run

1 run at commit 6ba1d4e, seed 20271227, 4 processes, 38 minutes, at most
1968 MB per process. Real patient data read: false. Command:
`uv run ophthastat phase4b`.
