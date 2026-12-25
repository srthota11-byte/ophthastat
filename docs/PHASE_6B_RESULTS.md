# Enrichment in simulated glaucoma trials


> **Simulated: hypothetical treatment effect.** Every patient is made of
> random numbers. Counts are planning approximations under stated
> assumptions. A larger effect among selected patients is a property of
> the selection, not of a drug.

The [specification](PHASE_6B_SPECIFICATION.md) was committed before the
run. The base case is Phase 6A’s: mean decline 0.377 dB/year, noise SD
0.94 dB, 9 even exams in 24 months, 10% dropout at random, 30% slowing
in proportion to each patient’s own decline. “Risk score, weak” has the
accuracy found in Phase 5. The protected test did not show that accuracy
to be useful, so “no signal” is an equally valid reading.

## Checks before any result

NA of 93 checks are within 3 Monte Carlo standard errors (MCSE). 24 of
24 comparisons with Phase 6A agree.

| Part              | Checks | Within 3 MCSE |
|:------------------|-------:|--------------:|
| closed-form power |     10 |             9 |
| course            |      9 |             9 |
| dropout           |      7 |             7 |
| effect            |      9 |             9 |
| independence      |      4 |             3 |
| negative control  |     26 |            26 |
| randomisation     |      8 |             8 |
| screening         |      4 |             4 |
| selection         |     12 |            12 |
| separation        |      4 |             4 |

*Simulated: hypothetical treatment effect.*

One more row is descriptive and has no pass or fail: with persistent
noise, the last screening exam and the baseline share noise by design.

**The checks that missed.** Each was repeated once with new random
numbers, after the first result was seen.

| Check | Design | Expected | First | Repeat | MCSE of repeat |
|:---|:---|---:|---:|---:|---:|
| 300 per arm | risk_weak_25/none | 0.8896 | 0.9003 | 0.8911 | 0.0016 |
| covariance of true slopes of neighbouring patients | runin_12_25/persistent | -0.0003 | -0.0020 | -0.0004 | 0.0001 |

*Simulated: hypothetical treatment effect.*

**Accuracy of the risk scores.** Observed R² is against noisy later
slopes, as in Phase 5. 45.4% of the variance of those slopes is true
variation.

| Score | Basis | Observed R², target | Observed R², simulated | True R² | AUROC, fast |
|:---|:---|---:|---:|---:|---:|
| none | Negative control |  | 0.000 | 0.000 | 0.50 |
| pessimistic | Phase 5, eyes with baseline MTD -4 dB or worse | 0.009 | 0.009 | 0.020 | 0.55 |
| weak | Phase 5, H3, development cross-validation | 0.038 | 0.039 | 0.085 | 0.60 |
| moderate | Hypothetical |  | 0.114 | 0.249 | 0.67 |
| strong | Hypothetical |  | 0.227 | 0.501 | 0.74 |
| oracle | Theoretical benchmark. True progression can’t be known; not achievable |  | 0.454 | 1.000 | 0.83 |
| weak low | Phase 5, lower limit of the 95% interval | 0.004 | 0.004 | 0.009 | 0.53 |
| weak high | Phase 5, upper limit of the 95% interval | 0.075 | 0.075 | 0.165 | 0.64 |
| weak uncorrected | Phase 5 value used as if it were latent; lower bound on the correction |  | 0.017 | 0.038 | 0.57 |
| protected context | Published aggregate of the protected H3 result. Context only | 0.045 | 0.045 | 0.099 | 0.61 |

*Simulated: hypothetical treatment effect.*

**Selection that knows nothing finds nobody faster.**

| Control                           | Everyone | Enrolled |   MCSE |
|:----------------------------------|---------:|---------:|-------:|
| random_10                         |  -0.3770 |  -0.3757 | 0.0012 |
| random_25                         |  -0.3770 |  -0.3761 | 0.0008 |
| random_50                         |  -0.3770 |  -0.3761 | 0.0005 |
| random_75                         |  -0.3770 |  -0.3765 | 0.0004 |
| random_100                        |  -0.3770 |  -0.3766 | 0.0004 |
| risk_none_10                      |  -0.3770 |  -0.3772 | 0.0012 |
| risk_none_25                      |  -0.3770 |  -0.3769 | 0.0008 |
| risk_none_50                      |  -0.3770 |  -0.3771 | 0.0005 |
| risk_none_75                      |  -0.3770 |  -0.3769 | 0.0004 |
| risk_none_100                     |  -0.3770 |  -0.3766 | 0.0004 |
| severity_10                       |  -0.3770 |  -0.3772 | 0.0012 |
| severity_25                       |  -0.3770 |  -0.3767 | 0.0008 |
| severity_50                       |  -0.3770 |  -0.3766 | 0.0005 |
| severity_75                       |  -0.3770 |  -0.3764 | 0.0004 |
| severity_100                      |  -0.3770 |  -0.3764 | 0.0004 |
| low_variability_10/unequal_noise  |  -0.3770 |  -0.3783 | 0.0012 |
| low_variability_25/unequal_noise  |  -0.3770 |  -0.3780 | 0.0008 |
| low_variability_50/unequal_noise  |  -0.3770 |  -0.3766 | 0.0005 |
| low_variability_75/unequal_noise  |  -0.3770 |  -0.3768 | 0.0004 |
| low_variability_100/unequal_noise |  -0.3770 |  -0.3766 | 0.0004 |
| low_variability_10                |  -0.3770 |  -0.3762 | 0.0012 |
| low_variability_25                |  -0.3770 |  -0.3762 | 0.0008 |
| low_variability_50                |  -0.3770 |  -0.3767 | 0.0005 |
| low_variability_75                |  -0.3770 |  -0.3763 | 0.0004 |
| low_variability_100               |  -0.3770 |  -0.3764 | 0.0004 |
| study eye, no signal              |   0.0000 |  -0.0008 | 0.0005 |

*Simulated: hypothetical treatment effect.*

## Type I error

10,000 trials without an effect for each design. Accepted: 4.5% to 5.5%.

![](../results/phase6b/figures/type_i_error.png)

| Method | FLAGGED: outside the band twice | outside once, not confirmed | passes |
|:---|---:|---:|---:|
| Adjusted for leaving time (exploratory) | 0 | 1 | 23 |
| Mixed model | 4 | 4 | 137 |
| Two-stage slopes | 0 | 0 | 145 |

*Simulated: hypothetical treatment effect.*

| Design                      | Method      |  First | Recheck |
|:----------------------------|:------------|-------:|--------:|
| none/latent_10_30           | Mixed model | 10.92% |  11.06% |
| runin_12_25/latent_10_30    | Mixed model | 13.54% |  13.59% |
| risk_weak_25/latent_10_30   | Mixed model | 12.80% |  12.80% |
| risk_strong_25/latent_10_30 | Mixed model | 10.90% |  10.65% |

*Simulated: hypothetical treatment effect.*

Flagged rows stay in all tables. Their power is not a valid advantage.

**Which way the flagged method errs** (post hoc). The drug does nothing.
More patients leave the treated arm, and mostly true fast progressors,
so those who stay look healthier. A false effect above zero makes the
drug look helpful.

| Design | Method | False effect, dB/year | Claims benefit | Claims harm |
|:---|:---|---:|---:|---:|
| none/latent_10_30 | Two-stage slopes | 0.0076 ± 0.0012 | 3.5% | 1.8% |
| none/latent_10_30 | Mixed model | 0.0312 ± 0.0009 | 10.9% | 0.3% |
| none/latent_10_30 | Adjusted for leaving time (exploratory) | -0.0079 ± 0.0017 | 2.2% | 3.6% |
| risk_strong_25/latent_10_30 | Two-stage slopes | 0.0015 ± 0.0015 | 2.7% | 2.4% |
| risk_strong_25/latent_10_30 | Mixed model | 0.0348 ± 0.0010 | 10.1% | 0.4% |
| risk_strong_25/latent_10_30 | Adjusted for leaving time (exploratory) | -0.0155 ± 0.0022 | 2.0% | 3.2% |
| risk_weak_25/latent_10_30 | Two-stage slopes | 0.0080 ± 0.0013 | 3.1% | 1.8% |
| risk_weak_25/latent_10_30 | Mixed model | 0.0389 ± 0.0009 | 12.2% | 0.3% |
| risk_weak_25/latent_10_30 | Adjusted for leaving time (exploratory) | -0.0108 ± 0.0020 | 1.9% | 3.5% |
| runin_12_25/latent_10_30 | Two-stage slopes | 0.0077 ± 0.0014 | 3.2% | 1.8% |
| runin_12_25/latent_10_30 | Mixed model | 0.0421 ± 0.0010 | 13.3% | 0.3% |
| runin_12_25/latent_10_30 | Adjusted for leaving time (exploratory) | -0.0137 ± 0.0020 | 1.8% | 3.4% |

*Simulated: hypothetical treatment effect.*

## How selection changes the patients

![](../results/phase6b/figures/selection.png)

| Design | Mean true rate, enrolled | Effect in the enrolled | Effect in everyone screened | SD of true rates |
|:---|---:|---:|---:|---:|
| No enrichment | -0.377 | 0.113 | 0.113 | 0.377 |
| Random selection (negative control), 25% | -0.376 | 0.113 | 0.113 | 0.377 |
| Worse baseline MD, 25% | -0.377 | 0.113 | 0.113 | 0.375 |
| Risk score, none, 25% | -0.377 | 0.113 | 0.113 | 0.376 |
| Risk score, pessimistic, 25% | -0.455 | 0.136 | 0.113 | 0.422 |
| Risk score, weak, 50% | -0.480 | 0.144 | 0.113 | 0.426 |
| Risk score, weak, 25% | -0.544 | 0.163 | 0.113 | 0.459 |
| Risk score, weak, 10% | -0.614 | 0.184 | 0.113 | 0.494 |
| Risk score, moderate, 25% | -0.674 | 0.202 | 0.113 | 0.487 |
| Risk score, strong, 25% | -0.804 | 0.241 | 0.113 | 0.480 |
| Risk score, oracle, 25% | -1.020 | 0.306 | 0.113 | 0.395 |
| Observed run-in slope, 12 months, 25% | -0.565 | 0.170 | 0.113 | 0.511 |
| Observed run-in slope, 24 months, 25% | -0.777 | 0.233 | 0.113 | 0.523 |

*Simulated: hypothetical treatment effect.*

## Sample size and total burden

Mixed model, 80% power, 30% proportional slowing. Months are screening
plus trial, per patient. Brackets are simulation error only.

| Design | Screened | Randomised | Per arm | Exams before | Trial exams, planned | Trial exams, completed | Total completed | Months | Type I error |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|:---|
| No enrichment | 910 | 910 | 455 (445 to 460) | 1,820 | 8,190 | 7,780 | 9,600 | 1 + 24 |  |
| Random selection (negative control), 10% | 9,200 | 920 | 460 (455 to 470) | 18,400 | 8,280 | 7,866 | 26,266 | 1 + 24 |  |
| Random selection (negative control), 25% | 3,600 | 900 | 450 (440 to 455) | 7,200 | 8,100 | 7,695 | 14,895 | 1 + 24 |  |
| Random selection (negative control), 50% | 1,820 | 910 | 455 (450 to 465) | 3,640 | 8,190 | 7,780 | 11,420 | 1 + 24 |  |
| Random selection (negative control), 75% | 1,200 | 900 | 450 (445 to 460) | 2,400 | 8,100 | 7,695 | 10,095 | 1 + 24 |  |
| Worse baseline MD, 10% | 9,100 | 910 | 455 (445 to 460) | 18,200 | 8,190 | 7,780 | 25,980 | 1 + 24 |  |
| Worse baseline MD, 25% | 3,640 | 910 | 455 (445 to 460) | 7,280 | 8,190 | 7,781 | 15,061 | 1 + 24 |  |
| Worse baseline MD, 50% | 1,820 | 910 | 455 (445 to 460) | 3,640 | 8,190 | 7,780 | 11,420 | 1 + 24 |  |
| Worse baseline MD, 75% | 1,200 | 900 | 450 (445 to 460) | 2,400 | 8,100 | 7,695 | 10,095 | 1 + 24 |  |
| Worse baseline MD, 100% | 900 | 900 | 450 (440 to 460) | 1,800 | 8,100 | 7,695 | 9,495 | 1 + 24 |  |
| Observed run-in slope, 12 months, 10% | 4,000 | 400 | 200 (195 to 200) | 40,000 | 3,600 | 3,420 | 43,420 | 12 + 24 |  |
| Observed run-in slope, 12 months, 25% | 2,040 | 510 | 255 (250 to 260) | 20,400 | 4,590 | 4,361 | 24,761 | 12 + 24 |  |
| Observed run-in slope, 12 months, 50% | 1,260 | 630 | 315 (310 to 325) | 12,600 | 5,670 | 5,386 | 17,986 | 12 + 24 |  |
| Observed run-in slope, 12 months, 75% | 987 | 740 | 370 (365 to 380) | 9,870 | 6,660 | 6,328 | 16,198 | 12 + 24 |  |
| Observed run-in slope, 12 months, 100% | 880 | 880 | 440 (435 to 450) | 8,800 | 7,920 | 7,524 | 16,324 | 12 + 24 |  |
| Observed run-in slope, 24 months, 10% | 1,600 | 160 | 80 (80 to 80) | 28,800 | 1,440 | 1,368 | 30,168 | 24 + 24 |  |
| Observed run-in slope, 24 months, 25% | 1,120 | 280 | 140 (135 to 140) | 20,160 | 2,520 | 2,394 | 22,554 | 24 + 24 |  |
| Observed run-in slope, 24 months, 50% | 900 | 450 | 225 (220 to 230) | 16,200 | 4,050 | 3,847 | 20,047 | 24 + 24 |  |
| Observed run-in slope, 24 months, 75% | 827 | 620 | 310 (305 to 315) | 14,886 | 5,580 | 5,301 | 20,187 | 24 + 24 |  |
| Observed run-in slope, 24 months, 100% | 850 | 850 | 425 (420 to 435) | 15,300 | 7,650 | 7,268 | 22,568 | 24 + 24 |  |
| Risk score, none, 10% | 9,200 | 920 | 460 (450 to 465) | 18,400 | 8,280 | 7,866 | 26,266 | 1 + 24 |  |
| Risk score, none, 25% | 3,600 | 900 | 450 (440 to 455) | 7,200 | 8,100 | 7,694 | 14,894 | 1 + 24 |  |
| Risk score, none, 50% | 1,840 | 920 | 460 (450 to 465) | 3,680 | 8,280 | 7,866 | 11,546 | 1 + 24 |  |
| Risk score, none, 75% | 1,214 | 910 | 455 (450 to 465) | 2,428 | 8,190 | 7,781 | 10,209 | 1 + 24 |  |
| Risk score, none, 100% | 910 | 910 | 455 (450 to 465) | 1,820 | 8,190 | 7,781 | 9,601 | 1 + 24 |  |
| Risk score, pessimistic, 10% | 6,200 | 620 | 310 (305 to 315) | 12,400 | 5,580 | 5,301 | 17,701 | 1 + 24 |  |
| Risk score, pessimistic, 25% | 2,680 | 670 | 335 (330 to 340) | 5,360 | 6,030 | 5,729 | 11,089 | 1 + 24 |  |
| Risk score, pessimistic, 50% | 1,500 | 750 | 375 (370 to 380) | 3,000 | 6,750 | 6,412 | 9,412 | 1 + 24 |  |
| Risk score, pessimistic, 75% | 1,067 | 800 | 400 (395 to 410) | 2,134 | 7,200 | 6,840 | 8,974 | 1 + 24 |  |
| Risk score, pessimistic, 100% | 890 | 890 | 445 (440 to 455) | 1,780 | 8,010 | 7,609 | 9,389 | 1 + 24 |  |
| Risk score, weak, 10% | 4,200 | 420 | 210 (205 to 210) | 8,400 | 3,780 | 3,591 | 11,991 | 1 + 24 |  |
| Risk score, weak, 25% | 2,000 | 500 | 250 (245 to 255) | 4,000 | 4,500 | 4,275 | 8,275 | 1 + 24 |  |
| Risk score, weak, 50% | 1,220 | 610 | 305 (300 to 310) | 2,440 | 5,490 | 5,215 | 7,655 | 1 + 24 |  |
| Risk score, weak, 75% | 960 | 720 | 360 (355 to 370) | 1,920 | 6,480 | 6,156 | 8,076 | 1 + 24 |  |
| Risk score, weak, 100% | 860 | 860 | 430 (420 to 435) | 1,720 | 7,740 | 7,353 | 9,073 | 1 + 24 |  |
| Risk score, moderate, 10% | 2,600 | 260 | 130 (130 to 130) | 5,200 | 2,340 | 2,223 | 7,423 | 1 + 24 |  |
| Risk score, moderate, 25% | 1,400 | 350 | 175 (170 to 175) | 2,800 | 3,150 | 2,993 | 5,793 | 1 + 24 |  |
| Risk score, moderate, 50% | 960 | 480 | 240 (235 to 240) | 1,920 | 4,320 | 4,104 | 6,024 | 1 + 24 |  |
| Risk score, moderate, 75% | 827 | 620 | 310 (305 to 315) | 1,654 | 5,580 | 5,301 | 6,955 | 1 + 24 |  |
| Risk score, moderate, 100% | 830 | 830 | 415 (405 to 420) | 1,660 | 7,470 | 7,097 | 8,757 | 1 + 24 |  |
| Risk score, strong, 10% | 1,700 | 170 | 85 (80 to 85) | 3,400 | 1,530 | 1,454 | 4,854 | 1 + 24 |  |
| Risk score, strong, 25% | 960 | 240 | 120 (120 to 125) | 1,920 | 2,160 | 2,052 | 3,972 | 1 + 24 |  |
| Risk score, strong, 50% | 740 | 370 | 185 (180 to 190) | 1,480 | 3,330 | 3,164 | 4,644 | 1 + 24 |  |
| Risk score, strong, 75% | 720 | 540 | 270 (265 to 275) | 1,440 | 4,860 | 4,617 | 6,057 | 1 + 24 |  |
| Risk score, strong, 100% | 790 | 790 | 395 (390 to 405) | 1,580 | 7,110 | 6,754 | 8,334 | 1 + 24 |  |
| Risk score, oracle, 10% | 700 | 70 | 35 (35 to 40) | 1,400 | 630 | 599 | 1,999 | 1 + 24 |  |
| Risk score, oracle, 25% | 560 | 140 | 70 (65 to 70) | 1,120 | 1,260 | 1,197 | 2,317 | 1 + 24 |  |
| Risk score, oracle, 50% | 500 | 250 | 125 (125 to 130) | 1,000 | 2,250 | 2,138 | 3,138 | 1 + 24 |  |
| Risk score, oracle, 75% | 560 | 420 | 210 (210 to 215) | 1,120 | 3,780 | 3,591 | 4,711 | 1 + 24 |  |
| Risk score, oracle, 100% | 700 | 700 | 350 (340 to 355) | 1,400 | 6,300 | 5,985 | 7,385 | 1 + 24 |  |
| Risk score, weak low, 25% | 2,960 | 740 | 370 (365 to 375) | 5,920 | 6,660 | 6,327 | 12,247 | 1 + 24 |  |
| Risk score, weak low, 50% | 1,580 | 790 | 395 (390 to 400) | 3,160 | 7,110 | 6,754 | 9,914 | 1 + 24 |  |
| Risk score, weak high, 25% | 1,640 | 410 | 205 (200 to 210) | 3,280 | 3,690 | 3,505 | 6,785 | 1 + 24 |  |
| Risk score, weak high, 50% | 1,060 | 530 | 265 (260 to 270) | 2,120 | 4,770 | 4,532 | 6,652 | 1 + 24 |  |
| Risk score, weak uncorrected, 25% | 2,440 | 610 | 305 (300 to 310) | 4,880 | 5,490 | 5,216 | 10,096 | 1 + 24 |  |
| Risk score, weak uncorrected, 50% | 1,380 | 690 | 345 (340 to 355) | 2,760 | 6,210 | 5,900 | 8,660 | 1 + 24 |  |
| Risk score, protected context, 25% | 1,920 | 480 | 240 (240 to 245) | 3,840 | 4,320 | 4,104 | 7,944 | 1 + 24 |  |
| Risk score, protected context, 50% | 1,180 | 590 | 295 (290 to 300) | 2,360 | 5,310 | 5,044 | 7,404 | 1 + 24 |  |

*Simulated: hypothetical treatment effect.*

**Everything about the designs that the report interprets.** Everyone
eligible is assumed to take part. Bias and coverage come from separate
trials at 400 per arm; power is the independent check at the size shown.

| Design | Screened | Eyes screened | Eligible | Randomised | Per arm | Screening exams | Run-in exams | Trial exams, completed | Total | Screening, months | Follow-up, months | Power | Bias (%) | Coverage |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| No enrichment | 910 | 1,820 | 910 | 910 | 455 | 1,820 | 0 | 7,780 | 9,600 | 1 | 24 | 80.4% | 0.4 | 94.8% |
| Random selection (negative control), 25% | 3,600 | 7,200 | 900 | 900 | 450 | 7,200 | 0 | 7,695 | 14,895 | 1 | 24 | 78.5% | 0.3 | 95.5% |
| Worse baseline MD, 25% | 3,640 | 7,280 | 910 | 910 | 455 | 7,280 | 0 | 7,781 | 15,061 | 1 | 24 | 82.0% | -0.3 | 95.3% |
| Risk score, none, 25% | 3,600 | 7,200 | 900 | 900 | 450 | 7,200 | 0 | 7,694 | 14,894 | 1 | 24 | 79.2% | 0.2 | 95.2% |
| Risk score, none, 50% | 1,840 | 3,680 | 920 | 920 | 460 | 3,680 | 0 | 7,866 | 11,546 | 1 | 24 | 81.6% | -0.2 | 94.9% |
| Risk score, pessimistic, 25% | 2,680 | 5,360 | 670 | 670 | 335 | 5,360 | 0 | 5,729 | 11,089 | 1 | 24 | 80.0% | 0.5 | 95.2% |
| Risk score, pessimistic, 50% | 1,500 | 3,000 | 750 | 750 | 375 | 3,000 | 0 | 6,412 | 9,412 | 1 | 24 | 81.6% | 0.0 | 95.3% |
| Risk score, weak, 10% | 4,200 | 8,400 | 420 | 420 | 210 | 8,400 | 0 | 3,591 | 11,991 | 1 | 24 | 81.8% | 0.3 | 95.2% |
| Risk score, weak, 25% | 2,000 | 4,000 | 500 | 500 | 250 | 4,000 | 0 | 4,275 | 8,275 | 1 | 24 | 80.3% | 0.0 | 94.9% |
| Risk score, weak, 50% | 1,220 | 2,440 | 610 | 610 | 305 | 2,440 | 0 | 5,215 | 7,655 | 1 | 24 | 79.7% | 0.2 | 94.8% |
| Risk score, strong, 25% | 960 | 1,920 | 240 | 240 | 120 | 1,920 | 0 | 2,052 | 3,972 | 1 | 24 | 80.0% | 0.2 | 94.9% |
| Risk score, oracle, 25% | 560 | 1,120 | 140 | 140 | 70 | 1,120 | 0 | 1,197 | 2,317 | 1 | 24 | 83.7% | 0.4 | 94.8% |
| Observed run-in slope, 12 months, 25% | 2,040 | 4,080 | 510 | 510 | 255 | 0 | 20,400 | 4,361 | 24,761 | 12 | 24 | 80.3% | 0.6 | 94.9% |
| Observed run-in slope, 12 months, 50% | 1,260 | 2,520 | 630 | 630 | 315 | 0 | 12,600 | 5,386 | 17,986 | 12 | 24 | 79.2% | -0.1 | 95.2% |
| Observed run-in slope, 24 months, 25% | 1,120 | 2,240 | 280 | 280 | 140 | 0 | 20,160 | 2,394 | 22,554 | 24 | 24 | 79.8% | 0.5 | 95.0% |
| Observed run-in slope, 24 months, 50% | 900 | 1,800 | 450 | 450 | 225 | 0 | 16,200 | 3,847 | 20,047 | 24 | 24 | 79.0% | -0.4 | 94.9% |

*Simulated: hypothetical treatment effect.*

### The second screening field

**Correction, post hoc.** The specification first counted one screening
field per eye for every risk score. The Phase 5 score averages the first
**two** fields, so its accuracy can’t be had from one. The tables above
and below count one field for risk scores unless they say otherwise.
This table counts both. Sample sizes do not change. **For scores with
Phase 5 accuracy, the last column is the one to use.**

| Design | Randomised | Screened | Total exams, one field | Total exams, two fields | Ratio to no enrichment, one field | Ratio, two fields |
|:---|---:|---:|---:|---:|---:|---:|
| Risk score, none, 10% | 920 | 9,200 | 26,266 | 44,666 | 2.74 | 4.65 |
| Risk score, none, 25% | 900 | 3,600 | 14,894 | 22,094 | 1.55 | 2.30 |
| Risk score, none, 50% | 920 | 1,840 | 11,546 | 15,226 | 1.20 | 1.59 |
| Risk score, none, 75% | 910 | 1,214 | 10,209 | 12,637 | 1.06 | 1.32 |
| Risk score, none, 100% | 910 | 910 | 9,601 | 11,421 | 1.00 | 1.19 |
| Risk score, pessimistic, 10% | 620 | 6,200 | 17,701 | 30,101 | 1.84 | 3.14 |
| Risk score, pessimistic, 25% | 670 | 2,680 | 11,089 | 16,449 | 1.16 | 1.71 |
| Risk score, pessimistic, 50% | 750 | 1,500 | 9,412 | 12,412 | 0.98 | 1.29 |
| Risk score, pessimistic, 75% | 800 | 1,067 | 8,974 | 11,108 | 0.93 | 1.16 |
| Risk score, pessimistic, 100% | 890 | 890 | 9,389 | 11,169 | 0.98 | 1.16 |
| Risk score, weak, 10% | 420 | 4,200 | 11,991 | 20,391 | 1.25 | 2.12 |
| Risk score, weak, 25% | 500 | 2,000 | 8,275 | 12,275 | 0.86 | 1.28 |
| Risk score, weak, 50% | 610 | 1,220 | 7,655 | 10,095 | 0.80 | 1.05 |
| Risk score, weak, 75% | 720 | 960 | 8,076 | 9,996 | 0.84 | 1.04 |
| Risk score, weak, 100% | 860 | 860 | 9,073 | 10,793 | 0.95 | 1.12 |
| Risk score, moderate, 10% | 260 | 2,600 | 7,423 | 12,623 | 0.77 | 1.31 |
| Risk score, moderate, 25% | 350 | 1,400 | 5,793 | 8,593 | 0.60 | 0.90 |
| Risk score, moderate, 50% | 480 | 960 | 6,024 | 7,944 | 0.63 | 0.83 |
| Risk score, moderate, 75% | 620 | 827 | 6,955 | 8,609 | 0.72 | 0.90 |
| Risk score, moderate, 100% | 830 | 830 | 8,757 | 10,417 | 0.91 | 1.09 |
| Risk score, strong, 10% | 170 | 1,700 | 4,854 | 8,254 | 0.51 | 0.86 |
| Risk score, strong, 25% | 240 | 960 | 3,972 | 5,892 | 0.41 | 0.61 |
| Risk score, strong, 50% | 370 | 740 | 4,644 | 6,124 | 0.48 | 0.64 |
| Risk score, strong, 75% | 540 | 720 | 6,057 | 7,497 | 0.63 | 0.78 |
| Risk score, strong, 100% | 790 | 790 | 8,334 | 9,914 | 0.87 | 1.03 |
| Risk score, oracle, 10% | 70 | 700 | 1,999 | 3,399 | 0.21 | 0.35 |
| Risk score, oracle, 25% | 140 | 560 | 2,317 | 3,437 | 0.24 | 0.36 |
| Risk score, oracle, 50% | 250 | 500 | 3,138 | 4,138 | 0.33 | 0.43 |
| Risk score, oracle, 75% | 420 | 560 | 4,711 | 5,831 | 0.49 | 0.61 |
| Risk score, oracle, 100% | 700 | 700 | 7,385 | 8,785 | 0.77 | 0.92 |
| Risk score, weak low, 25% | 740 | 2,960 | 12,247 | 18,167 | 1.28 | 1.89 |
| Risk score, weak low, 50% | 790 | 1,580 | 9,914 | 13,074 | 1.03 | 1.36 |
| Risk score, weak high, 25% | 410 | 1,640 | 6,785 | 10,065 | 0.71 | 1.05 |
| Risk score, weak high, 50% | 530 | 1,060 | 6,652 | 8,772 | 0.69 | 0.91 |
| Risk score, weak uncorrected, 25% | 610 | 2,440 | 10,096 | 14,976 | 1.05 | 1.56 |
| Risk score, weak uncorrected, 50% | 690 | 1,380 | 8,660 | 11,420 | 0.90 | 1.19 |
| Risk score, protected context, 25% | 480 | 1,920 | 7,944 | 11,784 | 0.83 | 1.23 |
| Risk score, protected context, 50% | 590 | 1,180 | 7,404 | 9,764 | 0.77 | 1.02 |

*Simulated: hypothetical treatment effect.*

![](../results/phase6b/figures/examinations.png)

![](../results/phase6b/figures/trade_off.png)

**90% power**

| Design | Screened | Randomised | Per arm | Exams before | Trial exams, planned | Trial exams, completed | Total completed | Months | Type I error |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|:---|
| No enrichment | 1,220 | 1,220 | 610 (600 to 625) | 2,440 | 10,980 | 10,430 | 12,870 | 1 + 24 |  |
| Random selection (negative control), 25% | 4,800 | 1,200 | 600 (590 to 615) | 9,600 | 10,800 | 10,260 | 19,860 | 1 + 24 |  |
| Random selection (negative control), 50% | 2,460 | 1,230 | 615 (600 to 630) | 4,920 | 11,070 | 10,516 | 15,436 | 1 + 24 |  |
| Worse baseline MD, 25% | 4,840 | 1,210 | 605 (590 to 615) | 9,680 | 10,890 | 10,346 | 20,026 | 1 + 24 |  |
| Worse baseline MD, 50% | 2,460 | 1,230 | 615 (600 to 625) | 4,920 | 11,070 | 10,516 | 15,436 | 1 + 24 |  |
| Worse baseline MD, 100% | 1,210 | 1,210 | 605 (590 to 620) | 2,420 | 10,890 | 10,345 | 12,765 | 1 + 24 |  |
| Observed run-in slope, 12 months, 25% | 2,720 | 680 | 340 (335 to 345) | 27,200 | 6,120 | 5,815 | 33,015 | 12 + 24 |  |
| Observed run-in slope, 12 months, 50% | 1,700 | 850 | 425 (415 to 435) | 17,000 | 7,650 | 7,267 | 24,267 | 12 + 24 |  |
| Observed run-in slope, 12 months, 100% | 1,180 | 1,180 | 590 (580 to 600) | 11,800 | 10,620 | 10,088 | 21,888 | 12 + 24 |  |
| Observed run-in slope, 24 months, 25% | 1,480 | 370 | 185 (180 to 190) | 26,640 | 3,330 | 3,163 | 29,803 | 24 + 24 |  |
| Observed run-in slope, 24 months, 50% | 1,200 | 600 | 300 (295 to 305) | 21,600 | 5,400 | 5,130 | 26,730 | 24 + 24 |  |
| Observed run-in slope, 24 months, 100% | 1,130 | 1,130 | 565 (555 to 575) | 20,340 | 10,170 | 9,662 | 30,002 | 24 + 24 |  |
| Risk score, none, 25% | 4,760 | 1,190 | 595 (585 to 610) | 9,520 | 10,710 | 10,174 | 19,694 | 1 + 24 |  |
| Risk score, none, 50% | 2,440 | 1,220 | 610 (600 to 625) | 4,880 | 10,980 | 10,431 | 15,311 | 1 + 24 |  |
| Risk score, none, 100% | 1,230 | 1,230 | 615 (600 to 625) | 2,460 | 11,070 | 10,517 | 12,977 | 1 + 24 |  |
| Risk score, pessimistic, 25% | 3,600 | 900 | 450 (440 to 460) | 7,200 | 8,100 | 7,695 | 14,895 | 1 + 24 |  |
| Risk score, pessimistic, 50% | 2,000 | 1,000 | 500 (490 to 510) | 4,000 | 9,000 | 8,550 | 12,550 | 1 + 24 |  |
| Risk score, pessimistic, 100% | 1,180 | 1,180 | 590 (580 to 605) | 2,360 | 10,620 | 10,089 | 12,449 | 1 + 24 |  |
| Risk score, weak, 25% | 2,680 | 670 | 335 (330 to 345) | 5,360 | 6,030 | 5,728 | 11,088 | 1 + 24 |  |
| Risk score, weak, 50% | 1,620 | 810 | 405 (400 to 415) | 3,240 | 7,290 | 6,925 | 10,165 | 1 + 24 |  |
| Risk score, weak, 100% | 1,130 | 1,130 | 565 (555 to 575) | 2,260 | 10,170 | 9,661 | 11,921 | 1 + 24 |  |
| Risk score, moderate, 25% | 1,840 | 460 | 230 (225 to 230) | 3,680 | 4,140 | 3,933 | 7,613 | 1 + 24 |  |
| Risk score, moderate, 50% | 1,260 | 630 | 315 (310 to 325) | 2,520 | 5,670 | 5,387 | 7,907 | 1 + 24 |  |
| Risk score, moderate, 100% | 1,100 | 1,100 | 550 (540 to 560) | 2,200 | 9,900 | 9,406 | 11,606 | 1 + 24 |  |
| Risk score, strong, 25% | 1,280 | 320 | 160 (160 to 165) | 2,560 | 2,880 | 2,736 | 5,296 | 1 + 24 |  |
| Risk score, strong, 50% | 980 | 490 | 245 (240 to 250) | 1,960 | 4,410 | 4,190 | 6,150 | 1 + 24 |  |
| Risk score, strong, 100% | 1,060 | 1,060 | 530 (520 to 545) | 2,120 | 9,540 | 9,062 | 11,182 | 1 + 24 |  |
| Risk score, oracle, 25% | 720 | 180 | 90 (85 to 90) | 1,440 | 1,620 | 1,539 | 2,979 | 1 + 24 |  |
| Risk score, oracle, 50% | 660 | 330 | 165 (165 to 170) | 1,320 | 2,970 | 2,822 | 4,142 | 1 + 24 |  |
| Risk score, oracle, 100% | 920 | 920 | 460 (455 to 470) | 1,840 | 8,280 | 7,866 | 9,706 | 1 + 24 |  |
| Risk score, weak low, 25% | 3,920 | 980 | 490 (480 to 500) | 7,840 | 8,820 | 8,379 | 16,219 | 1 + 24 |  |
| Risk score, weak low, 50% | 2,140 | 1,070 | 535 (520 to 545) | 4,280 | 9,630 | 9,148 | 13,428 | 1 + 24 |  |
| Risk score, weak high, 25% | 2,200 | 550 | 275 (270 to 280) | 4,400 | 4,950 | 4,702 | 9,102 | 1 + 24 |  |
| Risk score, weak high, 50% | 1,400 | 700 | 350 (340 to 355) | 2,800 | 6,300 | 5,985 | 8,785 | 1 + 24 |  |
| Risk score, weak uncorrected, 25% | 3,320 | 830 | 415 (405 to 425) | 6,640 | 7,470 | 7,097 | 13,737 | 1 + 24 |  |
| Risk score, weak uncorrected, 50% | 1,860 | 930 | 465 (455 to 475) | 3,720 | 8,370 | 7,952 | 11,672 | 1 + 24 |  |
| Risk score, protected context, 25% | 2,560 | 640 | 320 (315 to 330) | 5,120 | 5,760 | 5,472 | 10,592 | 1 + 24 |  |
| Risk score, protected context, 50% | 1,580 | 790 | 395 (385 to 405) | 3,160 | 7,110 | 6,754 | 9,914 | 1 + 24 |  |

*Simulated: hypothetical treatment effect.*

**Two-stage slopes, 80% power**

| Design | Screened | Randomised | Per arm | Exams before | Trial exams, planned | Trial exams, completed | Total completed | Months | Type I error |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|:---|
| No enrichment | 1,230 | 1,230 | 615 (605 to 625) | 2,460 | 11,070 | 10,516 | 12,976 | 1 + 24 |  |
| Random selection (negative control), 25% | 4,920 | 1,230 | 615 (605 to 630) | 9,840 | 11,070 | 10,517 | 20,357 | 1 + 24 |  |
| Random selection (negative control), 50% | 2,520 | 1,260 | 630 (615 to 640) | 5,040 | 11,340 | 10,773 | 15,813 | 1 + 24 |  |
| Worse baseline MD, 25% | 4,960 | 1,240 | 620 (610 to 635) | 9,920 | 11,160 | 10,602 | 20,522 | 1 + 24 |  |
| Worse baseline MD, 50% | 2,520 | 1,260 | 630 (620 to 645) | 5,040 | 11,340 | 10,772 | 15,812 | 1 + 24 |  |
| Worse baseline MD, 100% | 1,230 | 1,230 | 615 (605 to 625) | 2,460 | 11,070 | 10,516 | 12,976 | 1 + 24 |  |
| Observed run-in slope, 12 months, 25% | 2,600 | 650 | 325 (320 to 335) | 26,000 | 5,850 | 5,558 | 31,558 | 12 + 24 |  |
| Observed run-in slope, 12 months, 50% | 1,680 | 840 | 420 (415 to 425) | 16,800 | 7,560 | 7,181 | 23,981 | 12 + 24 |  |
| Observed run-in slope, 12 months, 100% | 1,190 | 1,190 | 595 (585 to 605) | 11,900 | 10,710 | 10,174 | 22,074 | 12 + 24 |  |
| Observed run-in slope, 24 months, 25% | 1,400 | 350 | 175 (175 to 180) | 25,200 | 3,150 | 2,992 | 28,192 | 24 + 24 |  |
| Observed run-in slope, 24 months, 50% | 1,160 | 580 | 290 (285 to 295) | 20,880 | 5,220 | 4,959 | 25,839 | 24 + 24 |  |
| Observed run-in slope, 24 months, 100% | 1,130 | 1,130 | 565 (555 to 575) | 20,340 | 10,170 | 9,662 | 30,002 | 24 + 24 |  |
| Risk score, none, 25% | 4,960 | 1,240 | 620 (610 to 630) | 9,920 | 11,160 | 10,601 | 20,521 | 1 + 24 |  |
| Risk score, none, 50% | 2,460 | 1,230 | 615 (605 to 625) | 4,920 | 11,070 | 10,517 | 15,437 | 1 + 24 |  |
| Risk score, none, 100% | 1,220 | 1,220 | 610 (600 to 625) | 2,440 | 10,980 | 10,431 | 12,871 | 1 + 24 |  |
| Risk score, pessimistic, 25% | 3,560 | 890 | 445 (440 to 455) | 7,120 | 8,010 | 7,610 | 14,730 | 1 + 24 |  |
| Risk score, pessimistic, 50% | 2,020 | 1,010 | 505 (495 to 515) | 4,040 | 9,090 | 8,635 | 12,675 | 1 + 24 |  |
| Risk score, pessimistic, 100% | 1,200 | 1,200 | 600 (590 to 610) | 2,400 | 10,800 | 10,260 | 12,660 | 1 + 24 |  |
| Risk score, weak, 25% | 2,640 | 660 | 330 (320 to 335) | 5,280 | 5,940 | 5,643 | 10,923 | 1 + 24 |  |
| Risk score, weak, 50% | 1,600 | 800 | 400 (395 to 410) | 3,200 | 7,200 | 6,840 | 10,040 | 1 + 24 |  |
| Risk score, weak, 100% | 1,160 | 1,160 | 580 (570 to 590) | 2,320 | 10,440 | 9,918 | 12,238 | 1 + 24 |  |
| Risk score, moderate, 25% | 1,800 | 450 | 225 (220 to 230) | 3,600 | 4,050 | 3,848 | 7,448 | 1 + 24 |  |
| Risk score, moderate, 50% | 1,260 | 630 | 315 (310 to 320) | 2,520 | 5,670 | 5,387 | 7,907 | 1 + 24 |  |
| Risk score, moderate, 100% | 1,120 | 1,120 | 560 (555 to 570) | 2,240 | 10,080 | 9,577 | 11,817 | 1 + 24 |  |
| Risk score, strong, 25% | 1,240 | 310 | 155 (155 to 160) | 2,480 | 2,790 | 2,651 | 5,131 | 1 + 24 |  |
| Risk score, strong, 50% | 980 | 490 | 245 (240 to 245) | 1,960 | 4,410 | 4,190 | 6,150 | 1 + 24 |  |
| Risk score, strong, 100% | 1,050 | 1,050 | 525 (515 to 535) | 2,100 | 9,450 | 8,977 | 11,077 | 1 + 24 |  |
| Risk score, oracle, 25% | 720 | 180 | 90 (90 to 90) | 1,440 | 1,620 | 1,539 | 2,979 | 1 + 24 |  |
| Risk score, oracle, 50% | 660 | 330 | 165 (165 to 170) | 1,320 | 2,970 | 2,822 | 4,142 | 1 + 24 |  |
| Risk score, oracle, 100% | 920 | 920 | 460 (455 to 470) | 1,840 | 8,280 | 7,866 | 9,706 | 1 + 24 |  |
| Risk score, weak low, 25% | 3,960 | 990 | 495 (490 to 505) | 7,920 | 8,910 | 8,464 | 16,384 | 1 + 24 |  |
| Risk score, weak low, 50% | 2,160 | 1,080 | 540 (530 to 550) | 4,320 | 9,720 | 9,234 | 13,554 | 1 + 24 |  |
| Risk score, weak high, 25% | 2,120 | 530 | 265 (260 to 270) | 4,240 | 4,770 | 4,531 | 8,771 | 1 + 24 |  |
| Risk score, weak high, 50% | 1,380 | 690 | 345 (340 to 350) | 2,760 | 6,210 | 5,900 | 8,660 | 1 + 24 |  |
| Risk score, weak uncorrected, 25% | 3,200 | 800 | 400 (390 to 405) | 6,400 | 7,200 | 6,841 | 13,241 | 1 + 24 |  |
| Risk score, weak uncorrected, 50% | 1,860 | 930 | 465 (455 to 470) | 3,720 | 8,370 | 7,952 | 11,672 | 1 + 24 |  |
| Risk score, protected context, 25% | 2,480 | 620 | 310 (305 to 315) | 4,960 | 5,580 | 5,301 | 10,261 | 1 + 24 |  |
| Risk score, protected context, 50% | 1,580 | 790 | 395 (385 to 400) | 3,160 | 7,110 | 6,754 | 9,914 | 1 + 24 |  |

*Simulated: hypothetical treatment effect.*

**Independent check.** At each mixed-model size for 80% power, 2,000 new
trials gave 76.8% to 83.7% power. 144 of 150 are within 3 MCSE of 80%.

| Design | Per arm | Power, first check | Power, repeat (post hoc) |
|:---|---:|---:|---:|
| risk_strong_10 | 85 | 82.8% | 82.4% |
| risk_oracle_25 | 70 | 83.7% | 83.7% |
| none/slowing_50 | 160 | 83.2% | 81.0% |
| none/delayed_6 | 695 | 76.8% | 80.2% |
| risk_strong_25/slowing_50 | 45 | 83.7% | 84.0% |
| risk_oracle_25/slowing_50 | 25 | 83.2% | 84.7% |

*Simulated: hypothetical treatment effect.*

| Design | Method | Target | Power seen |
|:---|:---|---:|---:|
| none/latent_20 | Adjusted for leaving time (exploratory) | 90% | 0.245 to 0.854 |

Sizes that could not be bracketed

*Simulated: hypothetical treatment effect.*

### Undominated designs

A design is undominated if no other in the list needs no more patients,
screened people, examinations and months, and less of one. The lists
hold only strategies that could be run today. They are not rankings.
Risk scores are counted with two screening fields.

**If the score is as accurate as in Phase 5 (development data):**

| Design                                | Randomised | Screened | Total exams | Months |
|:--------------------------------------|-----------:|---------:|------------:|-------:|
| Worse baseline MD, 100%               |        900 |      900 |       9,495 |     25 |
| Risk score, weak, 100%                |        860 |      860 |      10,793 |     25 |
| Risk score, weak, 75%                 |        720 |      960 |       9,996 |     25 |
| Observed run-in slope, 24 months, 75% |        620 |      827 |      20,187 |     48 |
| Risk score, weak, 50%                 |        610 |    1,220 |      10,095 |     25 |
| Risk score, weak, 25%                 |        500 |    2,000 |      12,275 |     25 |
| Observed run-in slope, 24 months, 50% |        450 |      900 |      20,047 |     48 |
| Risk score, weak, 10%                 |        420 |    4,200 |      20,391 |     25 |
| Observed run-in slope, 12 months, 10% |        400 |    4,000 |      43,420 |     36 |
| Observed run-in slope, 24 months, 25% |        280 |    1,120 |      22,554 |     48 |
| Observed run-in slope, 24 months, 10% |        160 |    1,600 |      30,168 |     48 |

*Simulated: hypothetical treatment effect.*

**If the score has no signal,** which the protected test does not rule
out:

| Design | Randomised | Screened | Total exams | Months |
|:---|---:|---:|---:|---:|
| Worse baseline MD, 100% | 900 | 900 | 9,495 | 25 |
| Observed run-in slope, 12 months, 100% | 880 | 880 | 16,324 | 36 |
| Observed run-in slope, 12 months, 75% | 740 | 987 | 16,198 | 36 |
| Observed run-in slope, 12 months, 50% | 630 | 1,260 | 17,986 | 36 |
| Observed run-in slope, 24 months, 75% | 620 | 827 | 20,187 | 48 |
| Observed run-in slope, 12 months, 25% | 510 | 2,040 | 24,761 | 36 |
| Observed run-in slope, 24 months, 50% | 450 | 900 | 20,047 | 48 |
| Observed run-in slope, 12 months, 10% | 400 | 4,000 | 43,420 | 36 |
| Observed run-in slope, 24 months, 25% | 280 | 1,120 | 22,554 | 48 |
| Observed run-in slope, 24 months, 10% | 160 | 1,600 | 30,168 | 48 |

*Simulated: hypothetical treatment effect.*

Among designs that differ only by chance in simulated size (Monte Carlo
interval of 10 to 20 patients per arm), small differences decide which
one is listed. `efficiency.csv` also marks the lists named in the
specification, which include the limits of the score’s accuracy and the
hypothetical scores.

### How accurate must a score be?

![](../results/phase6b/figures/accuracy_needed.png)

## The form of the effect decides

![](../results/phase6b/figures/effect_forms.png)

| Effect | Design | Per arm | Randomised, ratio | Screened, ratio | Total exams, ratio | Same, two fields |
|:---|:---|---:|---:|---:|---:|---:|
| 30% proportional slowing (base case) | Risk score, weak, 25% | 250 | 0.55 (0.54 to 0.56) | 2.20 | 0.86 | 1.28 |
| 30% proportional slowing (base case) | Risk score, strong, 25% | 120 | 0.26 (0.26 to 0.27) | 1.05 | 0.41 | 0.61 |
| 20% proportional slowing | Risk score, weak, 25% | 585 | 0.56 (0.55 to 0.58) | 2.25 | 0.88 | 1.31 |
| 50% proportional slowing | Risk score, weak, 25% | 85 | 0.53 (0.52 to 0.54) | 2.12 | 0.83 | 1.24 |
| Same benefit for all, 0.113 dB/year | Risk score, weak, 25% | 590 | 1.18 (1.15 to 1.21) | 4.72 | 1.85 | 2.75 |
| 30% of patients fully halted, unrelated to rate | Risk score, weak, 25% | 285 | 0.56 (0.55 to 0.58) | 2.26 | 0.89 | 1.31 |
| 30% fully halted, response less likely in fast progressors | Risk score, weak, 25% | 1,525 | 0.97 (0.95 to 1.00) | 3.90 | 1.53 | 2.27 |
| 30% slowing after 6 months | Risk score, weak, 25% | 395 | 0.57 (0.55 to 0.58) | 2.27 | 0.89 | 1.32 |
| 20% proportional slowing | Risk score, strong, 25% | 275 | 0.26 (0.26 to 0.27) | 1.06 | 0.41 | 0.62 |
| 50% proportional slowing | Risk score, strong, 25% | 45 | 0.28 (0.26 to 0.30) | 1.12 | 0.44 | 0.65 |
| Same benefit for all, 0.113 dB/year | Risk score, strong, 25% | 610 | 1.22 (1.19 to 1.25) | 4.88 | 1.91 | 2.84 |
| 30% of patients fully halted, unrelated to rate | Risk score, strong, 25% | 150 | 0.30 (0.29 to 0.30) | 1.19 | 0.47 | 0.69 |
| 30% fully halted, response less likely in fast progressors | Risk score, strong, 25% | 1,540 | 0.98 (0.96 to 1.01) | 3.94 | 1.54 | 2.29 |
| 30% slowing after 6 months | Risk score, strong, 25% | 185 | 0.27 (0.26 to 0.27) | 1.06 | 0.42 | 0.62 |

*Simulated: hypothetical treatment effect.*

Ratios compare with the same drug and no enrichment.

## Other populations

| Population | Design | Per arm | Randomised, ratio | Screened, ratio | Total exams, ratio | Same, two fields | Type I error |
|:---|:---|---:|---:|---:|---:|---:|:---|
| Noise differs between patients (SD of log noise 0.35) | No enrichment | 450 | 1.00 | 1.00 | 1.00 |  |  |
| Noise differs between patients (SD of log noise 0.35) | Low test-retest variability, 10% | 305 | 0.68 | 6.78 | 5.69 |  |  |
| Noise differs between patients (SD of log noise 0.35) | Low test-retest variability, 25% | 325 | 0.72 | 2.89 | 2.78 |  |  |
| Noise differs between patients (SD of log noise 0.35) | Low test-retest variability, 50% | 350 | 0.78 | 1.56 | 1.81 |  |  |
| Noise differs between patients (SD of log noise 0.35) | Low test-retest variability, 75% | 385 | 0.86 | 1.14 | 1.56 |  |  |
| Noise differs between patients (SD of log noise 0.35) | Low test-retest variability, 100% | 450 | 1.00 | 1.00 | 1.57 |  |  |
| Noise differs between patients (SD of log noise 0.35) | Worse baseline MD, 25% | 455 | 1.01 | 4.04 | 1.59 |  |  |
| Noise differs between patients (SD of log noise 0.35) | Worse baseline MD, 50% | 455 | 1.01 | 2.02 | 1.20 |  |  |
| Noise differs between patients (SD of log noise 0.35) | Observed run-in slope, 12 months, 25% | 300 | 0.67 | 2.67 | 3.07 |  |  |
| Noise differs between patients (SD of log noise 0.35) | Observed run-in slope, 12 months, 50% | 325 | 0.72 | 1.44 | 1.95 |  |  |
| Noise differs between patients (SD of log noise 0.35) | Risk score, weak, 25% | 255 | 0.57 | 2.27 | 0.89 | 1.32 |  |
| Noise differs between patients (SD of log noise 0.35) | Risk score, weak, 50% | 305 | 0.68 | 1.36 | 0.81 | 1.06 |  |
| Noise grows with damage; damage weakly linked to progression | No enrichment | 470 | 1.00 | 1.00 | 1.00 |  |  |
| Noise grows with damage; damage weakly linked to progression | Worse baseline MD, 25% | 590 | 1.26 | 5.02 | 1.97 |  |  |
| Noise grows with damage; damage weakly linked to progression | Worse baseline MD, 50% | 580 | 1.23 | 2.47 | 1.47 |  |  |
| Noise grows with damage; damage weakly linked to progression | Observed run-in slope, 12 months, 25% | 290 | 0.62 | 2.47 | 2.84 |  |  |
| Noise grows with damage; damage weakly linked to progression | Observed run-in slope, 12 months, 50% | 350 | 0.74 | 1.49 | 2.02 |  |  |
| Noise grows with damage; damage weakly linked to progression | Low test-retest variability, 25% | 410 | 0.87 | 3.49 | 3.35 |  |  |
| Noise grows with damage; damage weakly linked to progression | Low test-retest variability, 50% | 415 | 0.88 | 1.77 | 2.05 |  |  |
| Noise grows with damage; damage weakly linked to progression | Risk score, weak, 25% | 300 | 0.64 | 2.55 | 1.00 | 1.49 |  |
| Noise grows with damage; damage weakly linked to progression | Risk score, weak, 50% | 345 | 0.73 | 1.47 | 0.87 | 1.15 |  |
| Noise grows with damage; damage clearly linked to progression | No enrichment | 470 | 1.00 | 1.00 | 1.00 |  |  |
| Noise grows with damage; damage clearly linked to progression | Worse baseline MD, 25% | 400 | 0.85 | 3.40 | 1.34 |  |  |
| Noise grows with damage; damage clearly linked to progression | Worse baseline MD, 50% | 450 | 0.96 | 1.91 | 1.14 |  |  |
| Noise SD 1.97 dB | No enrichment | 1,520 | 1.00 | 1.00 | 1.00 |  |  |
| Noise SD 1.97 dB | Observed run-in slope, 12 months, 25% | 1,040 | 0.68 | 2.74 | 3.15 |  |  |
| Noise SD 1.97 dB | Observed run-in slope, 12 months, 50% | 1,205 | 0.79 | 1.59 | 2.15 |  |  |
| Noise SD 1.97 dB | Observed run-in slope, 24 months, 25% | 640 | 0.42 | 1.68 | 3.21 |  |  |
| Noise SD 1.97 dB | Observed run-in slope, 24 months, 50% | 915 | 0.60 | 1.20 | 2.54 |  |  |
| Noise SD 1.97 dB | Risk score, weak, 25% | 775 | 0.51 | 2.04 | 0.80 | 1.19 |  |
| Noise SD 1.97 dB | Risk score, weak, 50% | 965 | 0.63 | 1.27 | 0.76 | 1.00 |  |
| Half of the noise persists between visits | No enrichment | 495 | 1.00 | 1.00 | 1.00 |  |  |
| Half of the noise persists between visits | Observed run-in slope, 12 months, 25% | 260 | 0.53 | 2.10 | 2.42 |  |  |
| Half of the noise persists between visits | Observed run-in slope, 24 months, 25% | 170 | 0.34 | 1.37 | 2.62 |  |  |
| Half of the noise persists between visits | Risk score, weak, 25% | 275 | 0.56 | 2.22 | 0.87 | 1.29 |  |
| Noise grows with damage | No enrichment | 470 | 1.00 | 1.00 | 1.00 |  |  |

*Simulated: hypothetical treatment effect.*

**UWHVF-informed trials** (closed-form sizes, then simulated).
Observational population under unrecorded care: not a plan for a
glaucoma trial.

| Design | Per arm | Screened | Total exams | Power, mixed | Power, two-stage |
|:---|---:|---:|---:|---:|---:|
| No enrichment | 2,830 | 5,660 | 59,713 | 79.5% | 64.8% |
| Risk score, weak, 25% | 1,260 | 10,080 | 41,706 | 78.6% | 63.4% |
| Risk score, strong, 25% | 490 | 3,920 | 16,219 | 78.5% | 62.7% |

*Simulated: hypothetical treatment effect.*

## Screening values used again

![](../results/phase6b/figures/regression_to_the_mean.png)

| Design | Effect | Analysis | Control rate, true | Estimated | Error (%) | Effect bias | Trials with p \< 0.05 |
|:---|:---|:---|---:|---:|---:|---:|---:|
| severity_25 | none | Separate baseline | -0.377 | -0.377 | 0 | 0.0003 | 5.0% |
| severity_25 | none | WRONG: screening exam as baseline | -0.377 | -0.299 | 21 | -0.0003 | 5.1% |
| severity_25 | none | WRONG: no control group | -0.377 |  |  |  | 95.8% |
| severity_25 | 30% slowing | Separate baseline | -0.377 | -0.377 | 0 | -0.0006 | 61.3% |
| severity_25 | 30% slowing | WRONG: screening exam as baseline | -0.377 | -0.299 | 20 | -0.0004 | 61.0% |
| severity_25 | 30% slowing | WRONG: no control group | -0.377 |  |  |  | 96.2% |
| severity_25/noise_197 | none | Separate baseline | -0.377 | -0.377 | 0 | -0.0013 | 5.1% |
| severity_25/noise_197 | none | WRONG: screening exam as baseline | -0.377 | -0.016 | 96 | -0.0004 | 5.0% |
| severity_25/noise_197 | none | WRONG: no control group | -0.377 |  |  |  | 100.0% |
| severity_25/noise_197 | 30% slowing | Separate baseline | -0.377 | -0.377 | 0 | 0.0015 | 22.4% |
| severity_25/noise_197 | 30% slowing | WRONG: screening exam as baseline | -0.377 | -0.016 | 96 | 0.0016 | 22.7% |
| severity_25/noise_197 | 30% slowing | WRONG: no control group | -0.377 |  |  |  | 100.0% |
| severity_10/noise_197 | none | Separate baseline | -0.376 | -0.377 | 0 | 0.0002 | 5.0% |
| severity_10/noise_197 | none | WRONG: screening exam as baseline | -0.376 | 0.121 | 132 | -0.0000 | 4.7% |
| severity_10/noise_197 | none | WRONG: no control group | -0.376 |  |  |  | 100.0% |
| severity_10/noise_197 | 30% slowing | Separate baseline | -0.376 | -0.377 | 0 | -0.0005 | 22.2% |
| severity_10/noise_197 | 30% slowing | WRONG: screening exam as baseline | -0.376 | 0.122 | 132 | 0.0002 | 22.7% |
| severity_10/noise_197 | 30% slowing | WRONG: no control group | -0.376 |  |  |  | 100.0% |
| runin_12_25 | none | Separate baseline | -0.565 | -0.566 | 0 | -0.0007 | 5.3% |
| runin_12_25 | none | WRONG: screening exam as baseline | -0.565 | -0.312 | 45 | 0.0002 | 5.0% |
| runin_12_25 | none | WRONG: run-in exams in the slope | -0.565 | -0.701 | -24 | -0.0002 | 5.0% |
| runin_12_25 | none | WRONG: no control group | -0.565 |  |  |  | 100.0% |
| runin_12_25 | 30% slowing | Separate baseline | -0.565 | -0.567 | 0 | -0.0000 | 87.1% |
| runin_12_25 | 30% slowing | WRONG: screening exam as baseline | -0.565 | -0.312 | 45 | 0.0000 | 84.3% |
| runin_12_25 | 30% slowing | WRONG: run-in exams in the slope | -0.565 | -0.701 | -24 | -0.0505 | 83.9% |
| runin_12_25 | 30% slowing | WRONG: no control group | -0.565 |  |  |  | 100.0% |
| runin_12_25/noise_197 | none | Separate baseline | -0.465 | -0.466 | 0 | 0.0001 | 5.2% |
| runin_12_25/noise_197 | none | WRONG: screening exam as baseline | -0.465 | 0.107 | 123 | 0.0011 | 5.3% |
| runin_12_25/noise_197 | none | WRONG: run-in exams in the slope | -0.465 | -0.758 | -63 | -0.0003 | 5.0% |
| runin_12_25/noise_197 | none | WRONG: no control group | -0.465 |  |  |  | 100.0% |
| runin_12_25/noise_197 | 30% slowing | Separate baseline | -0.465 | -0.465 | 0 | -0.0004 | 30.1% |
| runin_12_25/noise_197 | 30% slowing | WRONG: screening exam as baseline | -0.465 | 0.108 | 123 | -0.0005 | 29.8% |
| runin_12_25/noise_197 | 30% slowing | WRONG: run-in exams in the slope | -0.465 | -0.759 | -63 | -0.0409 | 37.3% |
| runin_12_25/noise_197 | 30% slowing | WRONG: no control group | -0.465 |  |  |  | 100.0% |
| runin_12_10/noise_197 | none | Separate baseline | -0.505 | -0.506 | 0 | -0.0011 | 5.0% |
| runin_12_10/noise_197 | none | WRONG: screening exam as baseline | -0.505 | 0.217 | 143 | -0.0004 | 5.2% |
| runin_12_10/noise_197 | none | WRONG: run-in exams in the slope | -0.505 | -0.877 | -74 | -0.0006 | 4.9% |
| runin_12_10/noise_197 | none | WRONG: no control group | -0.505 |  |  |  | 100.0% |
| runin_12_10/noise_197 | 30% slowing | Separate baseline | -0.505 | -0.507 | 0 | 0.0009 | 35.4% |
| runin_12_10/noise_197 | 30% slowing | WRONG: screening exam as baseline | -0.505 | 0.217 | 143 | 0.0012 | 33.1% |
| runin_12_10/noise_197 | 30% slowing | WRONG: run-in exams in the slope | -0.505 | -0.876 | -74 | -0.0439 | 38.4% |
| runin_12_10/noise_197 | 30% slowing | WRONG: no control group | -0.505 |  |  |  | 100.0% |
| runin_24_25/noise_197 | none | Separate baseline | -0.604 | -0.605 | 0 | 0.0015 | 4.7% |
| runin_24_25/noise_197 | none | WRONG: screening exam as baseline | -0.604 | -0.161 | 73 | 0.0018 | 5.2% |
| runin_24_25/noise_197 | none | WRONG: run-in exams in the slope | -0.604 | -0.868 | -44 | -0.0003 | 5.1% |
| runin_24_25/noise_197 | none | WRONG: no control group | -0.604 |  |  |  | 100.0% |
| runin_24_25/noise_197 | 30% slowing | Separate baseline | -0.604 | -0.605 | 0 | 0.0013 | 45.4% |
| runin_24_25/noise_197 | 30% slowing | WRONG: screening exam as baseline | -0.604 | -0.161 | 73 | 0.0011 | 43.7% |
| runin_24_25/noise_197 | 30% slowing | WRONG: run-in exams in the slope | -0.604 | -0.869 | -44 | -0.0947 | 52.7% |
| runin_24_25/noise_197 | 30% slowing | WRONG: no control group | -0.604 |  |  |  | 100.0% |
| runin_12_25/persistent | none | Separate baseline | -0.592 | -0.518 | 12 | -0.0012 | 5.0% |
| runin_12_25/persistent | none | WRONG: screening exam as baseline | -0.592 | -0.377 | 36 | -0.0010 | 5.1% |
| runin_12_25/persistent | none | WRONG: run-in exams in the slope | -0.592 | -0.749 | -27 | -0.0008 | 5.1% |
| runin_12_25/persistent | none | WRONG: no control group | -0.592 |  |  |  | 100.0% |
| runin_12_25/persistent | 30% slowing | Separate baseline | -0.592 | -0.519 | 12 | 0.0007 | 90.2% |
| runin_12_25/persistent | 30% slowing | WRONG: screening exam as baseline | -0.592 | -0.378 | 36 | 0.0007 | 88.3% |
| runin_12_25/persistent | 30% slowing | WRONG: run-in exams in the slope | -0.592 | -0.750 | -27 | -0.0515 | 83.5% |
| runin_12_25/persistent | 30% slowing | WRONG: no control group | -0.592 |  |  |  | 100.0% |

*Simulated: hypothetical treatment effect.*

## Dropout

![](../results/phase6b/figures/dropout.png)

| Design | Dropout | Method | Left, control / treated | Bias (%) | Type I error | Power | Coverage | Effective per arm | Exams completed |
|:---|:---|:---|---:|---:|---:|---:|---:|---:|---:|
| No enrichment | No dropout | Two-stage slopes | 0% / 0% | 0.0 | 5.1% | 78.1% | 95.0% | 400 | 100.0% |
| No enrichment | No dropout | Mixed model | 0% / 0% | 0.0 | 5.1% | 78.1% | 95.0% | 400 | 100.0% |
| No enrichment | No dropout | Adjusted for leaving time (exploratory) | 0% / 0% | 0.0 | 5.1% | 78.0% | 95.0% | 400 | 100.0% |
| No enrichment | 10% at random (base case) | Two-stage slopes | 10% / 10% | 0.2 | 5.0% | 61.7% | 95.0% | 275 | 95.0% |
| No enrichment | 10% at random (base case) | Mixed model | 10% / 10% | 0.4 | 5.0% | 75.3% | 94.8% | 375 | 95.0% |
| No enrichment | 20% at random | Two-stage slopes | 20% / 20% | 0.7 | 4.7% | 49.9% | 94.8% | 202 | 90.0% |
| No enrichment | 20% at random | Mixed model | 20% / 20% | 0.5 | 5.1% | 72.2% | 94.8% | 344 | 90.0% |
| No enrichment | 20% at random | Adjusted for leaving time (exploratory) | 20% / 20% | 0.8 | 4.9% | 28.5% | 94.7% | 97 | 90.0% |
| No enrichment | 20%, more after observed worsening | Two-stage slopes | 20% / 19% | 3.2 | 4.7% | 43.7% | 95.2% | 167 | 91.2% |
| No enrichment | 20%, more after observed worsening | Mixed model | 20% / 19% | -4.7 | 4.8% | 68.8% | 95.0% | 359 | 91.2% |
| No enrichment | 20%, more after observed worsening | Adjusted for leaving time (exploratory) | 20% / 19% | 5.4 | 4.8% | 32.8% | 94.9% | 110 | 91.2% |
| No enrichment | 20%, more in true fast progressors | Two-stage slopes | 20% / 15% | -8.1 | 5.4% | 46.5% | 94.8% | 222 | 91.3% |
| No enrichment | 20%, more in true fast progressors | Mixed model | 20% / 15% | -28.1 | 4.8% | 49.4% | 88.1% | 395 | 91.3% |
| No enrichment | 20%, more in true fast progressors | Adjusted for leaving time (exploratory) | 20% / 15% | 7.3 | 5.6% | 33.0% | 94.5% | 105 | 91.3% |
| No enrichment | At random, 10% control and 30% treated | Two-stage slopes | 10% / 30% | 0.3 | 5.0% | 48.9% | 95.3% | 207 | 90.0% |
| No enrichment | At random, 10% control and 30% treated | Mixed model | 10% / 30% | -0.0 | 4.7% | 70.7% | 95.1% | 345 | 90.0% |
| No enrichment | At random, 10% control and 30% treated | Adjusted for leaving time (exploratory) | 10% / 30% | 0.5 | 5.4% | 27.5% | 95.1% | 101 | 90.0% |
| No enrichment | More in true fast progressors, 10% control and 30% treated | Two-stage slopes | 10% / 24% | -0.9 | 5.4% | 52.3% | 94.8% | 220 | 91.4% |
| No enrichment | More in true fast progressors, 10% control and 30% treated | Mixed model | 10% / 24% | -3.2 | 10.9% | 73.4% | 95.0% | 384 | 91.4% |
| No enrichment | More in true fast progressors, 10% control and 30% treated | Adjusted for leaving time (exploratory) | 10% / 24% | 2.4 | 5.4% | 31.8% | 94.5% | 106 | 91.4% |
| Risk score, weak, 25% | No dropout | Two-stage slopes | 0% / 0% | 0.3 | 5.3% | 95.7% | 94.7% | 400 | 100.0% |
| Risk score, weak, 25% | No dropout | Mixed model | 0% / 0% | 0.3 | 5.3% | 95.7% | 94.7% | 400 | 100.0% |
| Risk score, weak, 25% | No dropout | Adjusted for leaving time (exploratory) | 0% / 0% | 0.3 | 5.2% | 95.7% | 94.8% | 400 | 100.0% |
| Risk score, weak, 25% | 10% at random (base case) | Two-stage slopes | 10% / 10% | 0.0 | 5.0% | 86.7% | 95.0% | 288 | 95.0% |
| Risk score, weak, 25% | 10% at random (base case) | Mixed model | 10% / 10% | -0.0 | 5.4% | 94.2% | 94.9% | 378 | 95.0% |
| Risk score, weak, 25% | 20% at random | Two-stage slopes | 20% / 20% | -0.1 | 4.7% | 76.6% | 94.9% | 222 | 90.0% |
| Risk score, weak, 25% | 20% at random | Mixed model | 20% / 20% | -0.0 | 5.1% | 92.6% | 95.1% | 353 | 90.0% |
| Risk score, weak, 25% | 20% at random | Adjusted for leaving time (exploratory) | 20% / 20% | -0.3 | 5.0% | 48.8% | 95.0% | 110 | 90.0% |
| Risk score, weak, 25% | 20%, more after observed worsening | Two-stage slopes | 22% / 20% | 4.1 | 5.1% | 70.8% | 95.3% | 181 | 90.8% |
| Risk score, weak, 25% | 20%, more after observed worsening | Mixed model | 22% / 20% | -3.9 | 5.1% | 91.7% | 95.0% | 369 | 90.8% |
| Risk score, weak, 25% | 20%, more after observed worsening | Adjusted for leaving time (exploratory) | 22% / 20% | 6.2 | 4.9% | 56.7% | 95.0% | 122 | 90.8% |
| Risk score, weak, 25% | 20%, more in true fast progressors | Two-stage slopes | 27% / 20% | -9.1 | 5.1% | 65.7% | 94.2% | 202 | 88.2% |
| Risk score, weak, 25% | 20%, more in true fast progressors | Mixed model | 27% / 20% | -31.1 | 4.7% | 70.5% | 79.2% | 387 | 88.2% |
| Risk score, weak, 25% | 20%, more in true fast progressors | Adjusted for leaving time (exploratory) | 27% / 20% | 7.2 | 5.3% | 48.1% | 94.8% | 94 | 88.2% |
| Risk score, weak, 25% | At random, 10% control and 30% treated | Two-stage slopes | 10% / 30% | -0.2 | 5.1% | 76.8% | 94.7% | 219 | 90.0% |
| Risk score, weak, 25% | At random, 10% control and 30% treated | Mixed model | 10% / 30% | -0.2 | 5.2% | 92.7% | 95.5% | 362 | 90.0% |
| Risk score, weak, 25% | At random, 10% control and 30% treated | Adjusted for leaving time (exploratory) | 10% / 30% | -0.1 | 5.4% | 49.3% | 94.5% | 107 | 90.0% |
| Risk score, weak, 25% | More in true fast progressors, 10% control and 30% treated | Two-stage slopes | 15% / 30% | -3.4 | 5.1% | 72.6% | 95.2% | 212 | 88.7% |
| Risk score, weak, 25% | More in true fast progressors, 10% control and 30% treated | Mixed model | 15% / 30% | -7.7 | 12.8% | 91.7% | 94.3% | 404 | 88.7% |
| Risk score, weak, 25% | More in true fast progressors, 10% control and 30% treated | Adjusted for leaving time (exploratory) | 15% / 30% | 1.5 | 5.3% | 45.2% | 94.6% | 98 | 88.7% |
| Observed run-in slope, 12 months, 25% | No dropout | Two-stage slopes | 0% / 0% | 0.6 | 4.7% | 95.9% | 95.2% | 400 | 100.0% |
| Observed run-in slope, 12 months, 25% | No dropout | Mixed model | 0% / 0% | 0.6 | 4.7% | 95.9% | 95.2% | 400 | 100.0% |
| Observed run-in slope, 12 months, 25% | No dropout | Adjusted for leaving time (exploratory) | 0% / 0% | 0.6 | 4.7% | 95.9% | 95.2% | 400 | 100.0% |
| Observed run-in slope, 12 months, 25% | 10% at random (base case) | Two-stage slopes | 10% / 10% | 0.4 | 4.8% | 87.4% | 94.9% | 281 | 95.0% |
| Observed run-in slope, 12 months, 25% | 10% at random (base case) | Mixed model | 10% / 10% | 0.6 | 5.0% | 94.1% | 94.9% | 359 | 95.0% |
| Observed run-in slope, 12 months, 25% | 20% at random | Two-stage slopes | 20% / 20% | 0.2 | 5.0% | 77.5% | 94.7% | 211 | 90.0% |
| Observed run-in slope, 12 months, 25% | 20% at random | Mixed model | 20% / 20% | 0.3 | 5.2% | 92.2% | 94.6% | 327 | 90.0% |
| Observed run-in slope, 12 months, 25% | 20% at random | Adjusted for leaving time (exploratory) | 20% / 20% | 0.1 | 5.3% | 50.8% | 94.6% | 108 | 90.0% |
| Observed run-in slope, 12 months, 25% | 20%, more after observed worsening | Two-stage slopes | 22% / 20% | 4.4 | 4.8% | 72.5% | 94.9% | 179 | 90.7% |
| Observed run-in slope, 12 months, 25% | 20%, more after observed worsening | Mixed model | 22% / 20% | -4.8 | 5.3% | 90.8% | 94.6% | 353 | 90.7% |
| Observed run-in slope, 12 months, 25% | 20%, more after observed worsening | Adjusted for leaving time (exploratory) | 22% / 20% | 7.1 | 4.9% | 59.5% | 94.7% | 123 | 90.7% |
| Observed run-in slope, 12 months, 25% | 20%, more in true fast progressors | Two-stage slopes | 29% / 21% | -9.9 | 4.9% | 65.1% | 93.9% | 197 | 87.7% |
| Observed run-in slope, 12 months, 25% | 20%, more in true fast progressors | Mixed model | 29% / 21% | -35.5 | 4.8% | 65.0% | 73.8% | 387 | 87.7% |
| Observed run-in slope, 12 months, 25% | 20%, more in true fast progressors | Adjusted for leaving time (exploratory) | 29% / 21% | 9.3 | 5.0% | 49.1% | 94.2% | 90 | 87.7% |
| Observed run-in slope, 12 months, 25% | At random, 10% control and 30% treated | Two-stage slopes | 10% / 30% | 0.7 | 4.7% | 77.6% | 94.9% | 217 | 90.0% |
| Observed run-in slope, 12 months, 25% | At random, 10% control and 30% treated | Mixed model | 10% / 30% | 0.6 | 4.8% | 92.8% | 95.3% | 342 | 90.0% |
| Observed run-in slope, 12 months, 25% | At random, 10% control and 30% treated | Adjusted for leaving time (exploratory) | 10% / 30% | 0.7 | 5.1% | 51.4% | 95.1% | 110 | 90.0% |
| Observed run-in slope, 12 months, 25% | More in true fast progressors, 10% control and 30% treated | Two-stage slopes | 16% / 31% | -3.9 | 4.8% | 71.4% | 94.8% | 200 | 88.1% |
| Observed run-in slope, 12 months, 25% | More in true fast progressors, 10% control and 30% treated | Mixed model | 16% / 31% | -10.2 | 13.5% | 90.2% | 93.7% | 388 | 88.1% |
| Observed run-in slope, 12 months, 25% | More in true fast progressors, 10% control and 30% treated | Adjusted for leaving time (exploratory) | 16% / 31% | 3.0 | 5.2% | 46.7% | 94.8% | 94 | 88.1% |
| Risk score, strong, 25% | No dropout | Two-stage slopes | 0% / 0% | 0.5 | 5.4% | 100.0% | 95.2% | 400 | 100.0% |
| Risk score, strong, 25% | No dropout | Mixed model | 0% / 0% | 0.5 | 5.4% | 100.0% | 95.2% | 400 | 100.0% |
| Risk score, strong, 25% | No dropout | Adjusted for leaving time (exploratory) | 0% / 0% | 0.5 | 5.4% | 100.0% | 95.2% | 400 | 100.0% |
| Risk score, strong, 25% | 10% at random (base case) | Two-stage slopes | 10% / 10% | 0.2 | 4.8% | 99.4% | 95.1% | 281 | 95.0% |
| Risk score, strong, 25% | 10% at random (base case) | Mixed model | 10% / 10% | 0.2 | 5.0% | 100.0% | 94.9% | 361 | 95.0% |
| Risk score, strong, 25% | 20% at random | Two-stage slopes | 20% / 20% | 0.4 | 4.9% | 97.6% | 94.9% | 212 | 90.0% |
| Risk score, strong, 25% | 20% at random | Mixed model | 20% / 20% | 0.3 | 4.4% | 99.9% | 94.9% | 342 | 90.0% |
| Risk score, strong, 25% | 20% at random | Adjusted for leaving time (exploratory) | 20% / 20% | 0.4 | 5.2% | 79.9% | 94.4% | 105 | 90.0% |
| Risk score, strong, 25% | 20%, more after observed worsening | Two-stage slopes | 24% / 22% | 4.8 | 5.3% | 94.8% | 94.7% | 162 | 90.2% |
| Risk score, strong, 25% | 20%, more after observed worsening | Mixed model | 24% / 22% | -3.2 | 5.0% | 99.8% | 95.3% | 345 | 90.2% |
| Risk score, strong, 25% | 20%, more after observed worsening | Adjusted for leaving time (exploratory) | 24% / 22% | 7.0 | 5.2% | 86.5% | 94.4% | 112 | 90.2% |
| Risk score, strong, 25% | 20%, more in true fast progressors | Two-stage slopes | 40% / 27% | -5.6 | 5.2% | 89.5% | 94.7% | 159 | 83.2% |
| Risk score, strong, 25% | 20%, more in true fast progressors | Mixed model | 40% / 27% | -25.4 | 5.3% | 96.3% | 74.6% | 342 | 83.2% |
| Risk score, strong, 25% | 20%, more in true fast progressors | Adjusted for leaving time (exploratory) | 40% / 27% | 8.0 | 5.2% | 68.6% | 94.3% | 70 | 83.2% |
| Risk score, strong, 25% | At random, 10% control and 30% treated | Two-stage slopes | 10% / 30% | 0.2 | 4.9% | 97.4% | 95.2% | 213 | 90.0% |
| Risk score, strong, 25% | At random, 10% control and 30% treated | Mixed model | 10% / 30% | 0.3 | 5.2% | 99.9% | 95.2% | 341 | 90.0% |
| Risk score, strong, 25% | At random, 10% control and 30% treated | Adjusted for leaving time (exploratory) | 10% / 30% | 0.2 | 5.0% | 79.8% | 94.8% | 106 | 90.0% |
| Risk score, strong, 25% | More in true fast progressors, 10% control and 30% treated | Two-stage slopes | 24% / 40% | -3.5 | 5.2% | 91.2% | 94.8% | 164 | 84.1% |
| Risk score, strong, 25% | More in true fast progressors, 10% control and 30% treated | Mixed model | 24% / 40% | -9.9 | 10.9% | 99.5% | 92.1% | 350 | 84.1% |
| Risk score, strong, 25% | More in true fast progressors, 10% control and 30% treated | Adjusted for leaving time (exploratory) | 24% / 40% | 2.9 | 5.3% | 66.4% | 94.9% | 73 | 84.1% |

*Simulated: hypothetical treatment effect.*

400 per arm. Effective size is measured against the same design without
dropout; it says nothing about bias.

## Two endpoints when one responds

![](../results/phase6b/figures/endpoints.png)

| Truth | Correlation | Hochberg | Holm | Joint, then each | Both required | Joint alone | WRONG: no correction | WRONG: joint as both |
|:---|:---|---:|---:|---:|---:|---:|---:|---:|
| neither | unrelated | 4.9% | 4.9% | 4.6% | 0.2% | 4.9% | 9.5% | 4.9% |
| neither | literature | 4.8% | 4.8% | 4.3% | 0.4% | 4.7% | 9.3% | 4.7% |
| neither | high | 4.2% | 3.9% | 3.4% | 2.0% | 4.9% | 8.0% | 4.9% |
| neither | opposed | 4.9% | 4.7% | 4.2% | 1.1% | 5.3% | 8.8% | 5.3% |
| md only | unrelated | 3.9% | 3.7% | 4.3% | 3.0% | 0.0% | 4.9% | 51.3% |
| md only | literature | 3.8% | 3.6% | 4.2% | 2.9% | 0.0% | 4.7% | 53.1% |
| md only | high | 3.9% | 3.9% | 5.1% | 2.7% | 0.0% | 5.2% | 86.8% |
| md only | opposed | 3.8% | 3.7% | 4.9% | 2.5% | 0.0% | 5.1% | 70.0% |
| md only large | unrelated | 5.0% | 5.0% | 5.0% | 5.0% | 0.0% | 5.0% | 100.0% |
| md only large | literature | 5.0% | 5.0% | 5.0% | 5.0% | 0.0% | 5.0% | 100.0% |
| md only large | high | 5.1% | 5.1% | 5.1% | 5.1% | 0.0% | 5.1% | 100.0% |
| md only large | opposed | 4.7% | 4.7% | 4.7% | 4.7% | 0.0% | 4.7% | 100.0% |
| rnfl only | unrelated | 4.6% | 4.5% | 4.9% | 4.3% | 0.0% | 5.0% | 78.4% |
| rnfl only | literature | 4.5% | 4.3% | 4.8% | 4.1% | 0.0% | 4.9% | 81.0% |
| rnfl only | high | 3.8% | 3.6% | 4.7% | 2.9% | 0.0% | 4.7% | 99.2% |
| rnfl only | opposed | 4.3% | 4.2% | 5.0% | 3.4% | 0.0% | 5.1% | 94.2% |
| rnfl only large | unrelated | 5.4% | 5.4% | 5.4% | 5.4% | 0.0% | 5.4% | 100.0% |
| rnfl only large | literature | 5.1% | 5.1% | 5.1% | 5.1% | 0.0% | 5.1% | 100.0% |
| rnfl only large | high | 5.1% | 5.1% | 5.1% | 5.1% | 0.0% | 5.1% | 100.0% |
| rnfl only large | opposed | 5.0% | 5.0% | 5.0% | 5.0% | 0.0% | 5.0% | 100.0% |

*Simulated: hypothetical treatment effect.*

| Truth | Correlation | Dropout | Per arm | Procedure | First | Recheck | Verdict |
|:---|:---|:---|---:|:---|---:|---:|:---|
| md only large | literature | latent 20 | 400 | Either endpoint, Hochberg | 6.09% | 6.25% | FLAGGED: above 5.5% twice |
| md only large | literature | latent 20 | 400 | Either endpoint, Holm | 6.09% | 6.25% | FLAGGED: above 5.5% twice |
| md only large | literature | latent 20 | 400 | Both endpoints required | 6.09% | 6.25% | FLAGGED: above 5.5% twice |
| md only large | literature | latent 20 | 400 | Joint test first, then each endpoint at 5% | 6.09% | 6.25% | FLAGGED: above 5.5% twice |

*Simulated: hypothetical treatment effect.*

Highest rate over all 84 settings: Hochberg 6.09%, Holm 6.09%, joint
test then each 6.09%, each from 10,000 trials.

**Large-sample calculation**, 90 pairs of correlation and effect:
highest family-wise error 5.00% for Hochberg and 5.00% for Holm.

**When both respond**

| Truth | Correlation | Procedure | Claims MD | Claims RNFL | Trial succeeds |
|:---|:---|:---|---:|---:|---:|
| both | unrelated | Either endpoint, Hochberg | 60.3% | 83.4% | 90.4% |
| both | unrelated | Either endpoint, Holm | 59.7% | 82.7% | 89.8% |
| both | unrelated | Both endpoints required | 0.0% | 0.0% | 53.3% |
| both | unrelated | Joint test first, then each endpoint at 5% | 61.5% | 84.8% | 93.8% |
| both | literature | Either endpoint, Hochberg | 60.5% | 83.0% | 88.2% |
| both | literature | Either endpoint, Holm | 59.7% | 82.1% | 87.4% |
| both | literature | Both endpoints required | 0.0% | 0.0% | 55.3% |
| both | literature | Joint test first, then each endpoint at 5% | 60.9% | 82.9% | 88.5% |
| both | high | Either endpoint, Hochberg | 61.4% | 81.1% | 81.8% |
| both | high | Either endpoint, Holm | 60.7% | 80.3% | 81.0% |
| both | high | Both endpoints required | 0.0% | 0.0% | 60.7% |
| both | high | Joint test first, then each endpoint at 5% | 59.1% | 77.6% | 78.6% |
| both | opposed | Either endpoint, Hochberg | 61.4% | 85.6% | 97.7% |
| both | opposed | Either endpoint, Holm | 60.9% | 85.1% | 97.1% |
| both | opposed | Both endpoints required | 0.0% | 0.0% | 49.4% |
| both | opposed | Joint test first, then each endpoint at 5% | 62.1% | 86.5% | 100.0% |
| unequal | unrelated | Either endpoint, Hochberg | 54.4% | 27.9% | 62.6% |
| unequal | unrelated | Either endpoint, Holm | 53.3% | 26.8% | 61.6% |
| unequal | unrelated | Both endpoints required | 0.0% | 0.0% | 19.6% |
| unequal | unrelated | Joint test first, then each endpoint at 5% | 55.7% | 29.5% | 67.2% |
| unequal | literature | Either endpoint, Hochberg | 54.4% | 27.8% | 60.0% |
| unequal | literature | Either endpoint, Holm | 53.3% | 26.7% | 58.9% |
| unequal | literature | Both endpoints required | 0.0% | 0.0% | 22.2% |
| unequal | literature | Joint test first, then each endpoint at 5% | 53.0% | 28.1% | 59.1% |
| unequal | high | Either endpoint, Hochberg | 52.5% | 29.7% | 53.4% |
| unequal | high | Either endpoint, Holm | 51.6% | 28.8% | 52.5% |
| unequal | high | Both endpoints required | 0.0% | 0.0% | 28.8% |
| unequal | high | Joint test first, then each endpoint at 5% | 49.0% | 27.0% | 51.7% |
| unequal | opposed | Either endpoint, Hochberg | 54.2% | 27.2% | 70.3% |
| unequal | opposed | Either endpoint, Holm | 52.8% | 25.8% | 68.9% |
| unequal | opposed | Both endpoints required | 0.0% | 0.0% | 11.2% |
| unequal | opposed | Joint test first, then each endpoint at 5% | 61.3% | 32.2% | 97.1% |

*Simulated: hypothetical treatment effect.*

## Clustered schedules

![](../results/phase6b/figures/schedules.png)

| Condition | Method | Exams | Even | Clustered | Ratio | Verdict | Type I error |
|:---|:---|---:|---:|---:|---:|:---|:---|
| Phase 6A assumptions | Two-stage slopes | 5 | 660 | 500 | 0.76 (0.74 to 0.77) | beneficial |  |
| Phase 6A assumptions | Two-stage slopes | 9 | 615 | 490 | 0.80 (0.78 to 0.82) | beneficial |  |
| Phase 6A assumptions | Mixed model | 5 | 615 | 440 | 0.72 (0.70 to 0.73) | beneficial |  |
| Phase 6A assumptions | Mixed model | 9 | 455 | 320 | 0.70 (0.69 to 0.72) | beneficial |  |
| Half of the noise persists between visits | Two-stage slopes | 5 | 595 | 515 | 0.87 (0.84 to 0.89) | beneficial |  |
| Half of the noise persists between visits | Two-stage slopes | 9 | 590 | 530 | 0.90 (0.87 to 0.92) | beneficial |  |
| Half of the noise persists between visits | Mixed model | 5 | 575 | 485 | 0.84 (0.82 to 0.87) | beneficial |  |
| Half of the noise persists between visits | Mixed model | 9 | 495 | 425 | 0.86 (0.84 to 0.88) | beneficial |  |
| 30% slowing after 6 months | Two-stage slopes | 5 | 1,065 | 935 | 0.88 (0.86 to 0.90) | beneficial |  |
| 30% slowing after 6 months | Two-stage slopes | 9 | 1,000 | 925 | 0.93 (0.90 to 0.95) | neutral or unclear |  |
| 30% slowing after 6 months | Mixed model | 5 | 975 | 805 | 0.83 (0.81 to 0.85) | beneficial |  |
| 30% slowing after 6 months | Mixed model | 9 | 695 | 575 | 0.83 (0.81 to 0.85) | beneficial |  |
| 20%, more in true fast progressors | Two-stage slopes | 5 | 1,055 | 825 | 0.78 (0.76 to 0.80) | beneficial |  |
| 20%, more in true fast progressors | Two-stage slopes | 9 | 905 | 770 | 0.85 (0.83 to 0.88) | beneficial |  |
| 20%, more in true fast progressors | Mixed model | 5 | 1,240 | 1,000 | 0.81 (0.78 to 0.83) | beneficial |  |
| 20%, more in true fast progressors | Mixed model | 9 | 835 | 650 | 0.78 (0.76 to 0.80) | beneficial |  |
| Noise grows with damage | Two-stage slopes | 5 | 685 | 515 | 0.75 (0.73 to 0.77) | beneficial |  |
| Noise grows with damage | Two-stage slopes | 9 | 635 | 510 | 0.80 (0.78 to 0.82) | beneficial |  |
| Noise grows with damage | Mixed model | 5 | 635 | 455 | 0.72 (0.70 to 0.73) | beneficial |  |
| Noise grows with damage | Mixed model | 9 | 470 | 335 | 0.71 (0.69 to 0.73) | beneficial |  |
| Accelerating decline | Two-stage slopes | 5 | 675 | 525 | 0.78 (0.76 to 0.79) | beneficial |  |
| Accelerating decline | Two-stage slopes | 9 | 660 | 540 | 0.82 (0.80 to 0.84) | beneficial |  |
| Accelerating decline | Mixed model | 5 | 620 | 450 | 0.73 (0.71 to 0.74) | beneficial |  |
| Accelerating decline | Mixed model | 9 | 465 | 335 | 0.72 (0.70 to 0.74) | beneficial |  |
| Decelerating decline | Two-stage slopes | 5 | 670 | 490 | 0.73 (0.72 to 0.75) | beneficial |  |
| Decelerating decline | Two-stage slopes | 9 | 620 | 475 | 0.77 (0.75 to 0.79) | beneficial |  |
| Decelerating decline | Mixed model | 5 | 635 | 435 | 0.69 (0.67 to 0.70) | beneficial |  |
| Decelerating decline | Mixed model | 9 | 480 | 325 | 0.68 (0.66 to 0.69) | beneficial |  |
| One sudden loss at a random time | Two-stage slopes | 5 | 680 | 515 | 0.76 (0.74 to 0.78) | beneficial |  |
| One sudden loss at a random time | Two-stage slopes | 9 | 665 | 525 | 0.79 (0.77 to 0.81) | beneficial |  |
| One sudden loss at a random time | Mixed model | 5 | 635 | 445 | 0.70 (0.68 to 0.72) | beneficial |  |
| One sudden loss at a random time | Mixed model | 9 | 480 | 330 | 0.69 (0.67 to 0.71) | beneficial |  |
| 30% slowing after 12 months | Two-stage slopes | 5 | 2,920 | 2,330 | 0.80 (0.78 to 0.82) | beneficial |  |
| 30% slowing after 12 months | Two-stage slopes | 9 | 2,910 | 2,345 | 0.81 (0.78 to 0.83) | beneficial |  |
| 30% slowing after 12 months | Mixed model | 5 | 2,625 | 1,875 | 0.71 (0.70 to 0.73) | beneficial |  |
| 30% slowing after 12 months | Mixed model | 9 | 1,950 | 1,425 | 0.73 (0.71 to 0.75) | beneficial |  |

*Simulated: hypothetical treatment effect.*

| Design                           |    Bias (%) | Coverage |
|:---------------------------------|------------:|---------:|
| none/delayed_6                   |  -3.7 ± 0.9 |    94.6% |
| none/latent_20                   | -28.1 ± 0.7 |    88.1% |
| none/accelerating                |  -0.8 ± 0.7 |    95.2% |
| none/decelerating                |   3.4 ± 0.8 |    95.2% |
| none/episodic                    |   0.6 ± 0.8 |    95.3% |
| none/clustered_9_24/accelerating |   0.1 ± 0.6 |    95.1% |
| none/clustered_9_24/decelerating |   6.3 ± 0.7 |    94.9% |
| none/clustered_9_24/episodic     |  -0.1 ± 0.6 |    94.9% |
| none/even_5_24/accelerating      |  -1.8 ± 0.9 |    94.7% |
| none/even_5_24/decelerating      |   5.2 ± 0.9 |    94.6% |
| none/even_5_24/episodic          |   0.3 ± 0.9 |    94.7% |
| none/clustered_5_24/accelerating |  -0.3 ± 0.7 |    94.9% |
| none/clustered_5_24/decelerating |   7.4 ± 0.8 |    94.5% |
| none/clustered_5_24/episodic     |   0.3 ± 0.7 |    95.1% |
| none/delayed_6/clustered_9_24    |  -9.6 ± 0.8 |    93.8% |
| none/delayed_6/even_5_24         |  -6.0 ± 1.0 |    95.2% |
| none/delayed_6/clustered_5_24    | -10.8 ± 0.9 |    93.8% |
| none/delayed_12                  |  -1.2 ± 1.5 |    95.0% |
| none/delayed_12/clustered_9_24   |  -1.5 ± 1.3 |    94.8% |
| none/delayed_12/even_5_24        |  -0.8 ± 1.8 |    95.3% |
| none/delayed_12/clustered_5_24   |  -1.4 ± 1.5 |    95.3% |
| none/latent_20/clustered_9_24    | -32.9 ± 0.6 |    81.2% |
| none/latent_20/even_5_24         | -30.5 ± 0.9 |    89.7% |
| none/latent_20/clustered_5_24    | -35.1 ± 0.7 |    83.9% |

*Simulated: hypothetical treatment effect.*

## Uncertainty by source

![](../results/phase6b/figures/uncertainty.png)

| Design | Source | Low | Middle | High |
|:---|:---|---:|---:|---:|
| No enrichment | Monte Carlo (simulation effort only) | 445 | 455 | 460 |
| No enrichment | Model (analysis, noise and population structure; range) | 450 | 602 | 2,285 |
| No enrichment | Inputs: trial population (closed form, central 95%) | 459 | 903 | 1,552 |
| No enrichment | Inputs: accuracy of the score (closed form, central 95%) | 447 | 447 | 447 |
| No enrichment | Inputs: treatment effect (closed form, central 95%) | 252 | 447 | 985 |
| No enrichment | Inputs: all together (closed form, central 95%) | 327 | 916 | 2,600 |
| Risk score, weak, 25% | Monte Carlo (simulation effort only) | 245 | 250 | 255 |
| Risk score, weak, 25% | Model (analysis, noise and population structure; range) | 250 | 325 | 1,125 |
| Risk score, weak, 25% | Inputs: trial population (closed form, central 95%) | 255 | 464 | 785 |
| Risk score, weak, 25% | Inputs: accuracy of the score (closed form, central 95%) | 198 | 241 | 370 |
| Risk score, weak, 25% | Inputs: treatment effect (closed form, central 95%) | 135 | 242 | 536 |
| Risk score, weak, 25% | Inputs: all together (closed form, central 95%) | 178 | 484 | 1,443 |
| Observed run-in slope, 12 months, 25% | Monte Carlo (simulation effort only) | 250 | 255 | 260 |
| Observed run-in slope, 12 months, 25% | Model (analysis, noise and population structure; range) | 255 | 312 | 1,515 |
| Observed run-in slope, 12 months, 25% | Inputs: trial population (closed form, central 95%) | 259 | 568 | 1,072 |
| Observed run-in slope, 12 months, 25% | Inputs: accuracy of the score (closed form, central 95%) | 244 | 244 | 244 |
| Observed run-in slope, 12 months, 25% | Inputs: treatment effect (closed form, central 95%) | 136 | 244 | 543 |
| Observed run-in slope, 12 months, 25% | Inputs: all together (closed form, central 95%) | 184 | 575 | 1,807 |

*Simulated: hypothetical treatment effect.*

| Inputs varied | Strategy | Share | Randomised, ratio | Total exams, ratio | Draws with fewer exams |
|:---|:---|---:|---:|---:|---:|
| trial population | risk | 25% | 0.51 (0.45 to 0.59) | 0.81 (0.70 to 0.93) | 100% |
| trial population | risk | 50% | 0.65 (0.59 to 0.71) | 0.77 (0.71 to 0.85) | 100% |
| trial population | runin_12 | 25% | 0.62 (0.49 to 0.77) | 2.87 (2.29 to 3.60) | 0% |
| trial population | runin_12 | 50% | 0.74 (0.65 to 0.85) | 2.03 (1.78 to 2.33) | 0% |
| trial population | runin_24 | 25% | 0.37 (0.26 to 0.55) | 2.82 (2.02 to 4.22) | 0% |
| trial population | runin_24 | 50% | 0.55 (0.45 to 0.69) | 2.34 (1.94 to 2.97) | 0% |
| accuracy of the score | risk | 25% | 0.54 (0.44 to 0.83) | 0.85 (0.69 to 1.30) | 87% |
| accuracy of the score | risk | 50% | 0.67 (0.58 to 0.88) | 0.80 (0.69 to 1.05) | 96% |
| accuracy of the score | runin_12 | 25% | 0.55 (0.55 to 0.55) | 2.51 (2.51 to 2.51) | 0% |
| accuracy of the score | runin_12 | 50% | 0.69 (0.69 to 0.69) | 1.86 (1.86 to 1.86) | 0% |
| accuracy of the score | runin_24 | 25% | 0.30 (0.30 to 0.30) | 2.31 (2.31 to 2.31) | 0% |
| accuracy of the score | runin_24 | 50% | 0.49 (0.49 to 0.49) | 2.08 (2.08 to 2.08) | 0% |
| treatment effect | risk | 25% | 0.54 (0.54 to 0.54) | 0.85 (0.84 to 0.85) | 100% |
| treatment effect | risk | 50% | 0.67 (0.67 to 0.67) | 0.80 (0.79 to 0.80) | 100% |
| treatment effect | runin_12 | 25% | 0.55 (0.54 to 0.55) | 2.51 (2.48 to 2.54) | 0% |
| treatment effect | runin_12 | 50% | 0.69 (0.69 to 0.69) | 1.87 (1.85 to 1.88) | 0% |
| treatment effect | runin_24 | 25% | 0.30 (0.30 to 0.30) | 2.31 (2.28 to 2.33) | 0% |
| treatment effect | runin_24 | 50% | 0.49 (0.49 to 0.49) | 2.08 (2.06 to 2.09) | 0% |
| all together | risk | 25% | 0.52 (0.39 to 0.81) | 0.82 (0.61 to 1.28) | 86% |
| all together | risk | 50% | 0.66 (0.54 to 0.87) | 0.78 (0.64 to 1.04) | 96% |
| all together | runin_12 | 25% | 0.62 (0.49 to 0.77) | 2.88 (2.26 to 3.59) | 0% |
| all together | runin_12 | 50% | 0.75 (0.65 to 0.85) | 2.03 (1.76 to 2.33) | 0% |
| all together | runin_24 | 25% | 0.37 (0.26 to 0.54) | 2.84 (1.99 to 4.23) | 0% |
| all together | runin_24 | 50% | 0.55 (0.45 to 0.69) | 2.34 (1.92 to 2.97) | 0% |

*Simulated: hypothetical treatment effect.*

**The risk score with its two screening fields** (post hoc correction;
same draws):

| Inputs varied         | Share |  Total exams, ratio | Draws with fewer exams |
|:----------------------|------:|--------------------:|-----------------------:|
| accuracy of the score |   25% | 1.25 (1.03 to 1.93) |                     1% |
| accuracy of the score |   50% | 1.05 (0.92 to 1.38) |                    25% |
| all together          |   25% | 1.22 (0.91 to 1.90) |                    10% |
| all together          |   50% | 1.03 (0.85 to 1.37) |                    38% |

*Simulated: hypothetical treatment effect.*

Patients per arm, 80% power. Ranges for the inputs are our choices, so
these are not confidence intervals, and the share of draws is not a
probability that enrichment works.

## Failed fits and run details

12,920,000 analyses in the three main stages, counting each method. 0
failed. 5,631 mixed-model fits had a slope variance on the boundary and
are kept.

| Stage        | Minutes |
|:-------------|--------:|
| validation   |     1.0 |
| type_i       |    16.1 |
| reuse        |     2.1 |
| estimation   |    16.1 |
| power        |    41.3 |
| multiplicity |     2.6 |
| planning     |     5.6 |
| figures      |     0.1 |

*Simulated: hypothetical treatment effect.*

Code version 234447e, with later post hoc stages listed in
`manifest.json`, seed 20270615, 4 processes, up to 2,913 MB each. All
tables are in `results/phase6b/`, and settings are in
`config/enrichment_scenarios.yaml`.
