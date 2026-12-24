# Research brief: forecasting vision loss and designing better glaucoma trials


*OphthaStat, an independent computational study on open data. Preliminary, not peer reviewed, and not clinically validated. The [full report](INITIAL_RESEARCH_REPORT.md) has methods, references and limitations.*

## The problem

Glaucoma takes vision slowly, and the standard visual field test is noisy. Over the first few years, most of what looks like change in one eye is measurement error. This makes it hard to tell who is getting worse, to learn whether a retinal scan adds information, and to run a trial of affordable size.

## Why these methods

- **Mixed-effects models** share information across patients and respect the link between a person’s two eyes.
- **Several estimands side by side** show how far an answer depends on adjustment for baseline.
- **Synthetic data with known answers** test each estimator before it meets real outcomes.
- **Monte Carlo trials** show power, false positives and bias under stated assumptions, before any patient is enrolled.

## Three components

| Component | Data | Main result |
|:---|:---|:---|
| **Forecasting** (real data) | UWHVF development patients: 752 scored, trained on 12,992 exams | Error 1.61 dB. Gain 0.096 (0.048 to 0.146) dB over the plain average of an eye’s history and 0.706 (0.579 to 0.839) dB over a line per eye |
| **RNFL association** (real data) | GRAPE: 128 people with open-angle glaucoma, 237 eyes, one baseline OCT | For 10 µm thicker RNFL: +0.178 (+0.063 to +0.307) dB/year at equal true baseline, +0.140 (+0.028 to +0.252) at equal observed baseline, +0.067 (−0.021 to +0.161) without baseline adjustment |
| **Trial design** (simulated, hypothetical effects) | 54 trial designs, 5.47 million statistical analyses | Per arm, for 80% power to detect 30% slowing: 450 with low test noise, 1,515 with high noise, 325 with low noise and exams grouped at both ends |

Brackets are 95% intervals. RNFL is the retinal nerve fiber layer.

<img src="../results/report/figures/7_schedules.png" style="width:75.0%" alt="Exam schedule, enrolment and burden in simulated trials with a hypothetical 30% slowing." />

## How the work was checked

- **Leakage control.** Both eyes and all visits of a person stay together. A test partition of 1,163 record numbers is still sealed.
- **Internal analysis plan,** frozen before outcome models were fitted, with one logged amendment. It is not an external registration.
- **Simulator checks.** 48 of 48 closed-form comparisons and 12 of 12 detectable differences from one published paper were reproduced. Type I error was 4.6% to 5.5% for both slope methods.
- **Traceable numbers.** Every result here is read from a results file and checked automatically.

## What did not work, and what stayed uncertain

- **The first RNFL estimator failed its synthetic check,** with a bias of 16.5 Monte Carlo standard errors. It was amended before real outcomes were fitted.
- **The RNFL result is suggestive, model-dependent and unstable.** 28.6% and 89.5% of bootstrap refits were singular, and the interval covered the truth only 92.4% and 93.2% of the time in two synthetic checks.
- **The plain average was hard to beat.** The gain over it is below the 0.10 dB set as the practical reference.
- **One Type I check missed its band** at 4.39%. A repeat with new trials gave 5.02%.
- **Some published trial sizes could not be reproduced.**
- **The most efficient trial analysis was also the most fragile.** When true fast progressors dropped out more often, the mixed model’s estimate was off by −28.3%.

## Limits

These are internal results from two open datasets. UWHVF records no diagnosis, GRAPE measured RNFL once, and treatment is unknown in both. Nothing here is causal, shows that a treatment works, or is ready for clinical or regulatory use.

## Where it could go next

Bayesian models that stabilise small variances and allow skewed slopes and shared visit effects; correction for RNFL measurement error; trials in which dropout differs between arms; and one confirmatory run on the sealed patients after all models are frozen. None of this has started.
