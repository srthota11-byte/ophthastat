# Simulated glaucoma trials with hypothetical effects


> **Simulated: hypothetical treatment effect.** Every patient below is
> made of random numbers. Sizes are planning approximations under stated
> assumptions, not enrolment requirements.

**How to read this.** *Literature-based* designs use published glaucoma
rates and test noise. *UWHVF-informed* designs use Phase 2 estimates
from an observational clinic population under unrecorded care, without
confirmed diagnoses. They are a sensitivity analysis, not untreated
natural history. MD is mean deviation in dB. The base case is a true
mean decline of 0.377 dB/year, noise SD 0.94 dB, 9 even exams in 24
months, 10% dropout at random, and a hypothetical 30% slowing, which is
a difference of 0.113 dB/year.

## Main findings

- **The simulator passes its checks.** All 48 comparisons with
  closed-form power are within 3 Monte Carlo standard errors, and the
  Python mixed model gives the same answers as `lme4` in all 40
  reference trials.
- **Type I error is 4.6% to 5.5% for both slope methods in every
  design.** Deliberately wrong analyses reach 11.8%.
- **Twelve of twelve published detectable differences from Proudfoot
  2021 are reproduced after rounding.**
- **The base case needs 450 (445 to 460) patients per arm for 80% power
  with the mixed model**, and 625 (615 to 640) with two-stage slopes.
- **Noise matters most.** At 1.97 dB the same trial needs 1,515 (1,485
  to 1,540) per arm.
- **Exams at both ends help.** Nine clustered exams need 325 (320
  to 330) per arm.
- **The mixed model is biased when fast progressors drop out.** With 20%
  such dropout it finds an effect 28% too small. The two-stage method is
  much less biased there, but needs more patients when dropout is
  random.

## Checks before any result

**Settings recovered.** 35 of 36 generated quantities are within 3 Monte
Carlo standard errors (MCSE) of their setting.

| Scenario | Quantity | Setting | Found | MCSE |
|:---|:---|---:|---:|---:|
| missing_observed_20 | dropout by the last visit, control arm | 0.200 | 0.2037 | 0.0012 |

*Simulated: hypothetical treatment effect.*

The exception is a calibration limit. The starting chance for this kind
of dropout was itself set with 20,000 simulated patients, which leaves
an error of about 0.3 points that the MCSE above does not include.

**Closed form.** The formula is exact for normal slopes and an
approximation for exponential ones.

![](../results/phase6a/figures/closed_form.png)

**Mixed model against lme4.** 40 synthetic trials, including 2 with a
slope variance of zero. The largest difference is 1e-07 dB/year in the
estimate and 0 in its standard error, as stored to 6 digits.

## Published design: Proudfoot 2021

Two eyes per patient, all variance inputs printed in the paper
([doi](https://doi.org/10.1001/jamaophthalmol.2021.1812)).

| Endpoint | Quantity | Exams | Months | Per arm | Published | Closed form | Intended power | Simulated power |
|:---|:---|---:|---:|---:|---:|---:|---:|---:|
| MD | detectable difference | 3 | 22.3 | 75 | 0.32 | 0.318 | 80% | 80.2% |
| MD | detectable difference | 9 | 16.3 | 75 | 0.32 | 0.318 | 80% | 80.2% |
| RNFL | detectable difference | 3 | 18.1 | 75 | 0.54 | 0.541 | 80% | 79.5% |
| RNFL | detectable difference | 9 | 13.2 | 75 | 0.54 | 0.541 | 80% | 79.3% |
| MD | detectable difference | 3 | 18.0 | 150 | 0.26 | 0.262 | 80% | 79.1% |
| MD | detectable difference | 5 | 18.0 | 150 | 0.24 | 0.241 | 80% | 79.3% |
| MD | detectable difference | 7 | 18.0 | 150 | 0.22 | 0.224 | 80% | 78.3% |
| MD | detectable difference | 9 | 18.0 | 150 | 0.21 | 0.211 | 80% | 79.4% |
| RNFL | detectable difference | 3 | 18.0 | 150 | 0.38 | 0.384 | 80% | 79.4% |
| RNFL | detectable difference | 5 | 18.0 | 150 | 0.36 | 0.357 | 80% | 80.4% |
| RNFL | detectable difference | 7 | 18.0 | 150 | 0.33 | 0.334 | 80% | 79.1% |
| RNFL | detectable difference | 9 | 18.0 | 150 | 0.32 | 0.316 | 80% | 80.3% |
| MD | patients per arm | 9 | 24.0 | 223 | 223 | 227 | 90% | 89.3% |
| MD | patients per arm | 9 | 24.0 | 125 | 125 | 124 | 90% | 90.2% |
| MD | patients per arm | 9 | 24.0 | 80 | 80 | 78 | 90% | 90.3% |

*Simulated: hypothetical treatment effect.*

The three sample sizes differ by up to 2.7%. The paper does not state
their exam schedule. We used quarterly exams for two years, as its text
implies, and did not search for a schedule that fits better.

## Type I error

10,000 trials with no effect for each design at 400 per arm. The
accepted band is 4.5% to 5.5%.

![](../results/phase6a/figures/type_i_error.png)

![](../results/phase6a/figures/type_i_error_other.png)

| Design | Method | First | Recheck | Verdict |
|:---|:---|---:|---:|:---|
| Noise depends on severity | Event, log-rank | 4.39% | 5.02% | outside once, not confirmed |

*Simulated: hypothetical treatment effect.*

192 checks were made. The base case was also repeated with 40,000
separate trials: 5.17% for the mixed model and 5.03% for two-stage
slopes. Under no effect both arms have the same dropout, so this test
cannot reveal bias. That is shown under *Missing data*.

## Power and sample size

80% and 90% are target powers. Brackets are 95% intervals for simulation
error only. They do not cover uncertainty in the assumptions, which is
much larger.

![](../results/phase6a/figures/power_curves.png)

**Size and form of the effect**

| Design | Mixed, 80% | Mixed, 90% | Two-stage, 80% | Two-stage, 90% |
|:---|---:|---:|---:|---:|
| Base case: 30% slowing | 450 (445 to 460) | 605 (595 to 620) | 625 (615 to 640) | 840 (820 to 860) |
| 20% slowing | 1,060 (1,040 to 1,075) | 1,410 (1,380 to 1,435) | 1,440 (1,415 to 1,465) | 1,930 (1,885 to 1,975) |
| 50% slowing | 155 (155 to 160) | 210 (205 to 215) | 220 (215 to 225) | 295 (290 to 305) |
| 30% of patients fully halted, others unchanged | 490 (480 to 500) | 665 (650 to 675) | 655 (645 to 665) | 880 (860 to 900) |
| 30% slowing after 6 months | 690 (680 to 700) | 920 (900 to 940) | 995 (980 to 1,015) | 1,330 (1,300 to 1,360) |

*Simulated: hypothetical treatment effect.*

![](../results/phase6a/figures/treatment_effect.png)

**Spread of true rates**

| Design | Mixed, 80% | Mixed, 90% | Two-stage, 80% | Two-stage, 90% |
|:---|---:|---:|---:|---:|
| Base case: 30% slowing | 450 (445 to 460) | 605 (595 to 620) | 625 (615 to 640) | 840 (820 to 860) |
| Gaussian slopes, SD 0.416 | 545 (540 to 555) | 730 (715 to 745) | 700 (685 to 710) | 935 (915 to 960) |
| Log-gamma slopes, SD 0.416 | 540 (530 to 550) | 725 (710 to 740) | 700 (690 to 715) | 940 (920 to 965) |
| Gamma slopes, SD half the mean | 350 (340 to 355) | 465 (455 to 475) | 515 (505 to 525) | 695 (680 to 710) |
| Gamma slopes, SD 0.71 of the mean | 390 (385 to 395) | 520 (510 to 530) | 555 (545 to 565) | 735 (720 to 755) |
| Gamma slopes, SD 1.25 of the mean | 525 (515 to 535) | 700 (685 to 710) | 695 (680 to 705) | 925 (905 to 945) |

*Simulated: hypothetical treatment effect.*

**Measurement noise**

| Design | Mixed, 80% | Mixed, 90% | Two-stage, 80% | Two-stage, 90% |
|:---|---:|---:|---:|---:|
| Base case: 30% slowing | 450 (445 to 460) | 605 (595 to 620) | 625 (615 to 640) | 840 (820 to 860) |
| Noise SD 1.50 dB | 940 (925 to 960) | 1,250 (1,225 to 1,280) | 1,380 (1,355 to 1,405) | 1,845 (1,800 to 1,890) |
| Noise SD 1.97 dB | 1,515 (1,485 to 1,540) | 2,065 (2,020 to 2,110) | 2,295 (2,255 to 2,335) | 3,095 (3,025 to 3,165) |
| Noise depends on severity | 465 (455 to 470) | 625 (610 to 635) | 630 (620 to 640) | 840 (820 to 865) |
| Noise depends on severity, worse eyes progress faster | 460 (450 to 465) | 615 (600 to 625) | 620 (610 to 630) | 830 (810 to 845) |
| Heavy-tailed noise, t with 5 df | 455 (445 to 460) | 600 (590 to 615) | 610 (600 to 620) | 815 (800 to 835) |
| Half of the noise persists between visits | 505 (495 to 515) | 680 (665 to 695) | 605 (590 to 615) | 815 (795 to 840) |

*Simulated: hypothetical treatment effect.*

![](../results/phase6a/figures/sample_size_noise.png)

**Independent check.** At the size found for 80% power, 2,000 new trials
were run for each of 44 designs. Power was 77.7% to 83.3%, and 43 of 44
are within 3 MCSE of 80%.

| Design                        | Per arm | Power |
|:------------------------------|--------:|------:|
| 5 exams, clustered, 24 months |     445 | 83.3% |

*Simulated: hypothetical treatment effect.*

**Three results repeated.** After seeing the results we repeated three
of them once, with 40,000 new trials each: the only check outside 3
MCSE, the base case because it is quoted most, and one bias estimate
that was more than 3 MCSE from zero without a reason in its design.
First results stand in all tables.

| Design | Question | Per arm | Expected | First | Repeat | MCSE of repeat |
|:---|:---|---:|---:|---:|---:|---:|
| UWHVF-informed, mean slope at its upper limit | bias, dB/year | 400 | 0.0000 | 0.0024 | 0.0006 | 0.0004 |
| 5 exams, clustered, 24 months | power | 445 | 80.0% | 83.3% | 80.8% | 0.2% |
| Base case: 30% slowing | power | 450 | 80.0% | 77.7% | 79.7% | 0.2% |

*Simulated: hypothetical treatment effect.*

The bias was chance. The size for 5 clustered exams is slightly too
large: the repeat gives 80.8% power, so the size is nearer to 435,
inside its interval.

**Event endpoint.** Progression is a significant negative slope at two
consecutive exams, as published by Wu 2019. It is not a clinically
validated threshold. In the base case it needs 1,275 (1,245 to 1,315)
patients per arm.

## Visit schedules and burden

Mixed model, 80% power, 30% slowing, 10% dropout. Patients screened are
not modelled in this phase.

| Design | Months | Per arm | Total randomised | Exams each | Planned exams | Expected completed | Power at 400 per arm |
|:---|---:|---:|---:|---:|---:|---:|---:|
| 9 exams, even, 24 months (base) | 24 | 450 (445 to 460) | 900 | 9 | 8,100 | 7,695 | 75.5% |
| 9 exams, clustered, 24 months | 24 | 325 (320 to 330) | 650 | 9 | 5,850 | 5,557 | 87.9% |
| 5 exams, even, 24 months | 24 | 610 (600 to 620) | 1,220 | 5 | 6,100 | 5,794 | 61.3% |
| 5 exams, clustered, 24 months | 24 | 445 (435 to 450) | 890 | 5 | 4,450 | 4,227 | 76.1% |
| 9 exams, even, 18 months | 18 | 700 (685 to 710) | 1,400 | 9 | 12,600 | 11,970 | 56.0% |
| 9 exams, clustered, 18 months | 18 | 470 (460 to 480) | 940 | 9 | 8,460 | 8,037 | 73.5% |
| 5 exams, even, 18 months | 18 | 980 (960 to 995) | 1,960 | 5 | 9,800 | 9,311 | 42.7% |
| 5 exams, clustered, 18 months | 18 | 675 (660 to 685) | 1,350 | 5 | 6,750 | 6,412 | 58.4% |
| 16 exams, UKGTS timing, 24 months | 24 | 290 (285 to 295) | 580 | 16 | 9,280 | 8,807 | 91.2% |

*Simulated: hypothetical treatment effect.*

![](../results/phase6a/figures/burden.png)

![](../results/phase6a/figures/schedules.png)

## Missing data

The target is always the difference for **all randomised patients**. At
random means missing completely at random (MCAR). Dropout after
*observed* worsening is missing at random (MAR). Dropout that follows
the *true* rate is missing not at random (MNAR).

| Design | Method | True difference | Bias (%) | Coverage | SE ratio | Power |
|:---|:---|---:|---:|---:|---:|---:|
| No dropout | Mixed model | 0.113 | 0.5 ± 0.7 | 95.0% | 0.999 | 78.5% |
| No dropout | Two-stage slopes | 0.113 | 0.5 ± 0.7 | 95.0% | 0.999 | 78.5% |
| Base case: 30% slowing | Mixed model | 0.113 | 0.5 ± 0.7 | 95.1% | 1.000 | 75.5% |
| Base case: 30% slowing | Two-stage slopes | 0.113 | 0.6 ± 0.9 | 95.2% | 1.003 | 62.4% |
| 20% dropout at random | Mixed model | 0.113 | 0.2 ± 0.8 | 95.4% | 1.004 | 71.3% |
| 20% dropout at random | Two-stage slopes | 0.113 | 0.1 ± 1.0 | 95.3% | 1.005 | 49.4% |
| 20% dropout, more after observed worsening | Mixed model | 0.113 | -4.4 ± 0.8 | 94.8% | 0.993 | 68.6% |
| 20% dropout, more after observed worsening | Two-stage slopes | 0.113 | 3.2 ± 1.1 | 94.8% | 0.989 | 44.0% |
| 10% dropout and 10% of single visits missed | Mixed model | 0.113 | -0.5 ± 0.8 | 95.2% | 1.001 | 71.9% |
| 10% dropout and 10% of single visits missed | Two-stage slopes | 0.113 | -0.7 ± 0.9 | 94.7% | 0.991 | 59.1% |
| 10% dropout, more in true fast progressors | Mixed model | 0.113 | -20.9 ± 0.7 | 90.5% | 0.991 | 59.4% |
| 10% dropout, more in true fast progressors | Two-stage slopes | 0.113 | -6.5 ± 0.8 | 94.6% | 0.997 | 59.4% |
| 20% dropout, more in true fast progressors | Mixed model | 0.113 | -28.3 ± 0.7 | 87.9% | 1.001 | 49.4% |
| 20% dropout, more in true fast progressors | Two-stage slopes | 0.113 | -8.6 ± 1.0 | 94.6% | 0.998 | 46.3% |

*Simulated: hypothetical treatment effect.*

| Design | Exams completed | Patients without a usable slope |
|:---|---:|---:|
| No dropout | 100.0% | 0.0% |
| Base case: 30% slowing | 95.0% | 2.5% |
| 20% dropout at random | 90.0% | 5.0% |
| 20% dropout, more after observed worsening | 91.2% | 2.9% |
| 10% dropout and 10% of single visits missed | 86.6% | 2.8% |
| 10% dropout, more in true fast progressors | 95.8% | 2.1% |
| 20% dropout, more in true fast progressors | 91.2% | 4.4% |

*Simulated: hypothetical treatment effect.*

![](../results/phase6a/figures/dropout.png)

| Design | Mixed, 80% | Mixed, 90% | Two-stage, 80% | Two-stage, 90% |
|:---|---:|---:|---:|---:|
| No dropout | 425 (415 to 430) | 570 (555 to 580) | 425 (415 to 430) | 570 (555 to 580) |
| Base case: 30% slowing | 450 (445 to 460) | 605 (595 to 620) | 625 (615 to 640) | 840 (820 to 860) |
| 20% dropout at random | 490 (480 to 500) | 650 (635 to 660) | 825 (810 to 840) | 1,100 (1,075 to 1,125) |
| 20% dropout, more after observed worsening | 515 (505 to 520) | 690 (675 to 710) | 955 (940 to 975) | 1,290 (1,255 to 1,320) |
| 10% dropout and 10% of single visits missed | 480 (475 to 490) | 650 (635 to 665) | 640 (630 to 650) | 855 (835 to 880) |
| 10% dropout, more in true fast progressors | 650 (635 to 660) | 865 (845 to 890) | 655 (645 to 665) | 880 (860 to 900) |
| 20% dropout, more in true fast progressors | 835 (820 to 850) | 1,120 (1,095 to 1,145) | 910 (895 to 930) | 1,230 (1,195 to 1,260) |

*Simulated: hypothetical treatment effect.*

**Events during the trial.** The treatment-policy target keeps every
exam. The hypothetical target asks what would have happened without the
event, and sets later exams aside.

| Design | Method | True difference | Bias (%) | Coverage | SE ratio | Power |
|:---|:---|---:|---:|---:|---:|---:|
| 15% stop the study drug, stay in follow-up | Mixed model | 0.104 | 0.2 ± 0.8 | 95.0% | 0.998 | 67.8% |
| 15% stop the study drug, stay in follow-up | Two-stage slopes | 0.104 | 0.7 ± 0.9 | 95.2% | 0.996 | 55.6% |
| 15% stop the study drug, stay in follow-up | Mixed model, later exams set aside | 0.113 | -0.3 ± 0.8 | 94.7% | 0.993 | 69.9% |
| Surgery in 10%, more in fast progressors | Mixed model | 0.107 | -0.8 ± 0.8 | 95.2% | 1.005 | 72.2% |
| Surgery in 10%, more in fast progressors | Two-stage slopes | 0.107 | -0.4 ± 0.9 | 95.3% | 1.004 | 58.3% |
| Surgery in 10%, more in fast progressors | Mixed model, later exams set aside | 0.113 | -10.9 ± 0.7 | 94.3% | 1.005 | 65.9% |

*Simulated: hypothetical treatment effect.*

## Bias and coverage in every design

![](../results/phase6a/figures/bias_coverage.png)

An SE ratio of 1 means that reported standard errors are right on
average.

| Method | Lowest SE ratio | Highest SE ratio | Lowest coverage | Highest coverage |
|:---|---:|---:|---:|---:|
| Mixed model | 0.980 | 1.013 | 87.9% | 95.4% |
| Two-stage slopes | 0.985 | 1.016 | 94.3% | 95.5% |

*Simulated: hypothetical treatment effect.*

## Two eyes, combined problems and UWHVF-informed designs

| Design | Mixed, 80% | Mixed, 90% | Two-stage, 80% | Two-stage, 90% |
|:---|---:|---:|---:|---:|
| Base case: 30% slowing | 450 (445 to 460) | 605 (595 to 620) | 625 (615 to 640) | 840 (820 to 860) |
| Two treated eyes, rates correlated 0.50 | 265 (260 to 270) | 350 (345 to 360) | 350 (345 to 355) | 470 (460 to 480) |
| Two treated eyes, rates correlated 0.85 | 285 (280 to 290) | 380 (375 to 390) | 365 (360 to 370) | 490 (475 to 500) |
| Two treated eyes, 44% of noise shared on a day | 360 (355 to 370) | 485 (475 to 495) | 485 (475 to 495) | 655 (640 to 675) |
| Noise 1.50, severity-dependent, 20% latent dropout, 9 even | 1,940 (1,905 to 1,975) | 2,585 (2,525 to 2,650) | 2,160 (2,115 to 2,205) | 2,890 (2,815 to 2,960) |
| The same with clustered exams | 1,405 (1,375 to 1,435) | 1,875 (1,825 to 1,925) | 1,765 (1,720 to 1,815) | above the simulated sizes, 360 to 2205 per arm |
| UWHVF-informed, 9 even exams | 10,635 (10,450 to 10,815) | 14,215 (13,920 to 14,535) | 15,095 (14,825 to 15,370) | 20,250 (19,770 to 20,715) |
| UWHVF-informed, 9 clustered exams | 7,210 (7,095 to 7,330) | 9,630 (9,430 to 9,835) | 11,855 (11,645 to 12,080) | 15,880 (15,540 to 16,255) |

*Simulated: hypothetical treatment effect.*

The UWHVF-informed trials need so many patients because the mean decline
is small (0.140 dB/year) and the noise is large (1.82 dB). That
population had unrecorded treatment. These sizes are not a plan for a
glaucoma trial.

| Design | Method | True difference | Bias (%) | Coverage | SE ratio | Power |
|:---|:---|---:|---:|---:|---:|---:|
| UWHVF-informed, 9 even exams | Mixed model | 0.042 | -1.2 ± 3.7 | 94.6% | 0.987 | 8.8% |
| UWHVF-informed, 9 clustered exams | Mixed model | 0.042 | 1.8 ± 2.9 | 94.9% | 1.002 | 10.6% |
| UWHVF-informed, mean slope at its upper limit | Mixed model | 0.030 | 7.9 ± 5.0 | 94.8% | 0.998 | 7.2% |
| UWHVF-informed, mean slope at its lower limit | Mixed model | 0.052 | 0.3 ± 2.9 | 95.2% | 1.004 | 10.2% |
| UWHVF-informed, severity-dependent and persistent noise | Mixed model | 0.042 | -0.6 ± 3.9 | 94.9% | 0.996 | 8.5% |
| UWHVF-informed, two eyes, 44% of noise shared on a day | Mixed model | 0.042 | 0.6 ± 3.1 | 95.1% | 0.998 | 10.0% |
| UWHVF-informed, yearly exams as in the clinic | Mixed model | 0.042 | -0.1 ± 4.7 | 95.4% | 1.013 | 6.6% |

*Simulated: hypothetical treatment effect.*

## Structure and function

**Entirely synthetic.** No open dataset has repeated OCT with fields. An
RNFL result is not a clinical benefit, and nothing here shows that
combined endpoints improve real trials.

![](../results/phase6a/figures/two_endpoints.png)

| Design | MD | RNFL | At least one | Joint | Both |
|:---|---:|---:|---:|---:|---:|
| Both endpoints slowed 30% | 620 (610 to 630) | 335 (330 to 345) | 325 (315 to 330) | 330 (320 to 335) | 655 (645 to 665) |
| The same, noise correlated 0.30 | 625 (615 to 635) | 340 (330 to 345) | 350 (340 to 355) | 370 (365 to 380) | 655 (640 to 665) |
| Only MD slowed | 630 (615 to 640) | above the simulated sizes, 245 to 1515 per arm | 740 (730 to 755) | 720 (710 to 735) | above the simulated sizes, 245 to 1515 per arm |
| Only RNFL slowed | above the simulated sizes, 245 to 1515 per arm | 340 (335 to 350) | 405 (400 to 415) | 395 (385 to 400) | above the simulated sizes, 245 to 1515 per arm |
| MD slowed 30%, RNFL 15% | 610 (600 to 620) | 1,415 (1,375 to 1,460) | 620 (605 to 625) | 630 (620 to 640) | 1,430 (1,390 to 1,470) |
| Both slowed 30%, RNFL with a floor | 605 (595 to 615) | 570 (560 to 580) | 440 (430 to 445) | 425 (415 to 430) | 770 (760 to 780) |
| Both slowed 30%, rates correlated 0.40 | 620 (610 to 635) | 335 (325 to 340) | 315 (305 to 320) | 300 (290 to 305) | 665 (655 to 675) |
| Both slowed 30%, rates unrelated | 610 (600 to 620) | 335 (330 to 345) | 300 (290 to 305) | 265 (255 to 275) | 660 (650 to 670) |

*Simulated: hypothetical treatment effect.*

**False claims when only one endpoint responds.** With only MD slowed,
Hochberg claims an RNFL effect in 4.0% of trials. With only RNFL slowed,
it claims an MD effect in 4.3%.

**Why two papers disagree.** Wu 2019 reports about 30% fewer patients
with a combined endpoint, and Montesano 2026 about 6%. Neither gives all
inputs. We took each paper’s *single-endpoint* sizes and asked what
combined size follows for a given correlation between the two tests.

| Paper | Power | MD alone | RNFL alone | Published combined | Predicted, r = 0 | r = 0.25 | r = 0.50 |
|:---|---:|---:|---:|---:|---:|---:|---:|
| Wu 2019 | 90% | 276 | 285 | 189 | 192 | 213 | 235 |
| Montesano 2026 | 80% | 292 | 470 | 275 | 256 | 279 | 305 |
| Montesano 2026 | 90% | 386 | 616 | 363 | 331 | 363 | 398 |

*Simulated: hypothetical treatment effect.*

Wu’s figures are what unrelated tests of equal strength would give.
Montesano’s fit a correlation near 0.2 and an RNFL test that is weaker
than MD. So the size of the benefit depends on how related the endpoints
are and how strong each one is. This is an explanation that fits, not a
proof.

## Other published numbers

**Nicotinamide trial, ACTRN12622000414718.** The registry gives 180
patients per group but not how many fields are done at each visit. Our
formula gives 404, 246 or 193 for 1, 2 or 3 fields. We did not choose
one to match.

**Same eyes in both arms.** Two published simulations used the same eyes
in both arms. We tested whether that alone lowers the size.

| Schedule    | Noise SD | Same eyes | Per arm | Type I error | Power | Needed for 90% |
|:------------|---------:|:----------|--------:|-------------:|------:|---------------:|
| 9 even      |     0.94 | no        |     563 |         5.1% | 89.9% |            563 |
| 9 even      |     0.94 | yes       |     563 |         1.7% | 93.3% |            493 |
| 9 even      |     1.97 | no        |    1876 |         4.3% | 90.3% |           1876 |
| 9 even      |     1.97 | yes       |    1876 |         3.7% | 91.2% |           1809 |
| 9 clustered |     0.94 | no        |     399 |         5.0% | 91.0% |            399 |
| 9 clustered |     0.94 | yes       |     399 |         0.7% | 95.0% |            328 |
| 9 clustered |     1.97 | no        |    1156 |         4.5% | 90.3% |           1156 |
| 9 clustered |     1.97 | yes       |    1156 |         3.4% | 92.3% |           1089 |

*Simulated: hypothetical treatment effect.*

It makes the test too cautious and lowers the size needed by 4% to 18%.
It does **not** explain why Wu 2019 needed 277 patients with a mixed
model and 652 by formula.

## Failed fits and run details

5,470,000 analyses were run in the three main stages, counting each
method separately. 0 failed. 4,420 mixed-model fits had a slope variance
on the boundary. They are kept.

| Stage      | Minutes |
|:-----------|--------:|
| validation |     2.4 |
| type_i     |     6.3 |
| estimation |     6.0 |
| power      |    24.1 |
| designs    |     0.1 |
| figures    |     0.1 |

*Simulated: hypothetical treatment effect.*

Code version ce23a0b, seed 20270101, 4 processes, up to 816 MB each. All
tables are in `results/phase6a/`, and settings are in
`config/trial_scenarios.yaml`.
