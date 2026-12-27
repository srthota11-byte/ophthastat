# Forecasting vision loss and stress-testing glaucoma trial designs


*Independent computational research on open data, for research use only. Not peer reviewed, not clinically validated, and not affiliated with or endorsed by any company.*

**Why it matters.** Glaucoma takes vision slowly, and the standard visual field test is noisy. For the first years most of the apparent change in one eye is measurement error. That makes it hard to forecast vision, to find who is getting worse, and to run a trial of affordable size.

**What was done.** Hierarchical (mixed-effects and Bayesian) models were compared with simple rules on 28,943 real visual field exams from one US clinic. Patients were divided by person into a development group and a protected group. The analysis plan was frozen inside the project first. Three hypotheses were then tested **once** in the protected patients, with correction for multiple testing. Computer-generated data were used to test every method against known answers and to simulate clinical trials with assumed treatment effects.

## Main result: forecasts for patients the model had never seen

| Hypothesis | Result (95% interval) | Adjusted p | Decision |
|:---|:---|---:|:---|
| **H1.** The hierarchical model forecasts better than the average of past exams | 0.161 (0.073 to 0.260) dB less error | 0.0027 | **Supported** |
| **H1.** … and better than a trend line for each eye | 0.875 (0.694 to 1.065) dB less error | same test | **Supported** |
| **H2.** Letting some patients decline much faster improves forecasts | 0.008 (−0.024 to 0.047) dB better score | 0.6636 | Not shown |
| **H3.** Age and two baseline field measures predict later decline | explains 0.045 (0.002 to 0.107) of variance | 0.0814 | Not shown |

Based on 323 patients (H1, H2) and 205 patients (H3). The gain over a trend line is large. The gain over a plain average is smaller, and it is uncertain whether it reaches the 0.10 dB fixed in advance as useful. “Not shown” does not mean “no effect”: power for H3 was limited.

<img src="../results/final/figures/3_confirmatory.png" style="width:80.0%" alt="Confirmatory results in protected patients. Dashed lines mark the size fixed in advance as useful." />

## Simulated trials: fewer patients is not the same as less work

*Every treatment effect here is hypothetical, and the sizes are not enrollment advice.*

- **Selecting likely progressors** with a realistic, weak risk score cut the patients randomized by 33% to 45%. Once screening was counted, total exams *rose* by a factor of 1.05 to 1.28. If the score carries no information, exams rise to 2.30 times.
- **Grouping exams** at the start and end of follow-up needed about 0.70 (0.69 to 0.72) of the patients of an even schedule, if decline is straight.
- **Dropout can create false results.** Under some dropout patterns an inactive drug looked effective in up to 44.8% of trials with a mixed model, and in up to 18.4% with two-stage slopes. No method was safe in every pattern.

<img src="../results/final/figures/6_enrichment.png" style="width:74.0%" alt="Selection of patients in simulated trials: patients randomized (left) and all exams including screening (right), relative to a trial without selection." />

## Retinal imaging: a lead, not a finding

In 128 people with glaucoma from a second open dataset, a thicker retinal nerve fiber layer (RNFL) at baseline went with slower later loss: a difference of +0.178 (+0.063 to +0.307) dB/year for each 10 µm. The estimate depends on how the starting level is handled, the model was statistically unstable, and RNFL was measured once. It is not causal. In a *synthetic* study, adding repeated scans to a model that already pools patients changed the forecast error by only −0.004 (−0.010 to 0.002) dB. Whether repeated scans help real patients was not studied.

## How the work was checked

- **Leakage control.** Both eyes, all visits and 21 suspected repeated people were kept in one group. Forecasts were sealed by checksum before outcomes were opened.
- **Known answers first.** One planned estimator failed its synthetic test and was replaced before it met real outcomes. One Bayesian model failed validation, another could not be fitted reliably, and both were dropped.
- **Robustness.** 24 conclusions were stress-tested by fixed rules: 7 robust, 10 sensitive, 5 reversed in at least one scenario, 2 unresolved.
- **Traceable numbers.** Every result in this brief is inserted from a results file and checked by program.

<img src="../results/final/figures/8_robustness.png" style="width:64.0%" alt="Robustness labels. They describe how far a reading depends on assumptions and do not change the confirmatory decisions." />

**Main limits.** One clinic, no recorded diagnosis or treatment in the main dataset, forecasts scored only in people who returned, no external validation.

**Tools.** Python (pandas, NumPy, SciPy, Matplotlib, pytest), R (`lme4`, testthat), Stan, Quarto, Git, locked environments. All free software on ordinary computers.

**Repository.** `srthota11-byte/ophthastat` on GitHub, private at the time of writing. It holds the code, frozen plan, [full report](FINAL_RESEARCH_REPORT.md), [supplement](SCIENTIFIC_SUPPLEMENT.md) and [claim register](CLAIM_EVIDENCE_REGISTER.md).
