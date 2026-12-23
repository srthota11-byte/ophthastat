# Literature review

Phase 0, 23 December 2026. This is a targeted review, not a systematic one: searches ran in PubMed, Crossref and the web, followed by citation chasing. Records and abstracts come mostly from PubMed. A paper that was not read in full is marked "(not read in full)" where it is cited, and [REFERENCES.md](REFERENCES.md) lists the depth of reading for every paper.

## 1. Short answer

- Linear mixed models of mean deviation (MD) with both eyes nested in patients are the established starting point. The open methodological questions are about the shape of the slope distribution, censoring at the perimetric floor, and early learning effects.
- Adding OCT to visual fields has improved slope estimates in several papers, but the best-known comparison pitted a joint Bayesian model against eye-by-eye regression. It therefore cannot say how much came from structure and how much from pooling.
- Whether a combined OCT and visual field endpoint makes trials smaller is disputed. Two simulation studies give opposite practical answers.
- Prognostic enrichment for glaucoma trials has already been simulated, including on the same open dataset this project would use. OphthaStat should not claim novelty for it.
- What remains useful is a fully open, leakage-controlled, like-for-like evaluation that reports failures and explains the disagreements.

## 2. How fast does glaucoma progress?

Rates are skewed: most eyes change slowly and a minority change fast.

| Setting | Finding | Source |
|---|---|---|
| Untreated patients | Median −0.40 and mean −1.08 dB/year; the gap shows the skew | [Heijl 2009](https://doi.org/10.1016/j.ophtha.2009.06.042) (not read in full) |
| 2,324 patients in routine care | Median −0.05 dB/year | [Chauhan 2014](https://doi.org/10.1167/iovs.14-14643) (not read in full) |
| 461 people with glaucoma in routine care | 12.5% of eyes faster than −1 dB/year by ordinary regression | [Jackson 2023](https://doi.org/10.1016/j.ophtha.2023.01.008) (not read in full) |
| 3,352 eyes with 10 or more fields | Mean "true" rate −0.377 dB/year against an observed mean of −0.283; the authors attribute the gap mainly to learning | [Montesano 2024](https://doi.org/10.1167/tvst.13.4.15) |

The proportion of "fast progressors" counted from observed slopes mixes true speed with measurement error, so it grows as follow-up gets shorter.

Treatment slows progression. In the Early Manifest Glaucoma Trial ([Heijl 2002](https://doi.org/10.1001/archopht.120.10.1268), not read in full) and UKGTS ([Garway-Heath 2015](https://doi.org/10.1016/S0140-6736%2814%2962111-5), not read in full; hazard ratio 0.44 for latanoprost against placebo) lower pressure meant less field loss. Any observational cohort of treated patients therefore describes progression *under unrecorded care*, not natural history.

## 3. Measurement is the central difficulty

- **MD noise.** [Chauhan 2008](https://doi.org/10.1136/bjo.2007.135012) used within-eye standard deviations of 0.5, 1 and 2 dB for low, moderate and high variability. Montesano 2024 found a residual of 1.97 dB in long clinical series against 0.94 dB in test-retest data. This choice changes sample sizes several-fold.
- **Variability depends on sensitivity.** Noise grows as sensitivity falls ([Russell 2012a](https://doi.org/10.1167/iovs.12-10428), [Artes 2002](https://pubmed.ncbi.nlm.nih.gov/12147599/); both not read in full).
- **Floor at 0 dB.** Censored models address this. [Montesano 2021a](https://doi.org/10.1167/tvst.10.12.4) (not read in full) reports that modelling censoring mattered while modelling heteroscedasticity added little.
- **Visit effects.** All locations in one test can move together. [Bryan 2015](https://doi.org/10.1167/iovs.15-16691) (not read in full) models this as a global visit effect. Ignoring it makes pointwise models overconfident.
- **RNFL floor.** Thickness stops falling before vision is gone: about 57 µm on the Cirrus device ([Mwanza 2015](https://doi.org/10.1167/iovs.15-17248), not read in full). GRAPE uses Cirrus.
- **Devices are not interchangeable.** Octopus and Humphrey perimetry agreed only moderately on central defects (kappa 0.47; [Roberti 2017](https://doi.org/10.1371/journal.pone.0186793), not read in full).

## 4. Longitudinal visual field models

| Approach | What it offers | Limitation | Sources |
|---|---|---|---|
| Regression per eye | Simple and transparent | Very imprecise with few visits | Baseline in most papers |
| Pointwise regression with permutation (PoPLR) | Controls false positives within an eye | Tests change; does not forecast | [O'Leary 2012](https://doi.org/10.1167/iovs.12-10049) (not read in full) |
| Gaussian mixed model | Pools across eyes; handles unequal visits | Shrinks the fastest eyes too far | [Laird 1982](https://doi.org/10.2307/2529876), [Swaminathan 2022](https://doi.org/10.1167/tvst.11.2.16) (both not read in full) |
| Mixed model with skewed slopes | Better fit; less underestimation of fast eyes | More assumptions; individual "true" rates may not be identifiable | Swaminathan 2022 (log-gamma), Montesano 2024 (exponential plus Gaussian) |
| Censored, robust or hierarchical pointwise Bayesian | Handles floor and spatial grouping | Expensive; forecast gain may be small | [Bryan 2013](https://doi.org/10.1167/iovs.12-11185), [Bryan 2017](https://doi.org/10.1002/sim.7235), Montesano 2021a (all not read in full) |
| Spatial and spatiotemporal | Borrows strength across locations | Complex; mostly aimed at detection | [Betz-Stablein 2013](https://doi.org/10.1167/iovs.12-11226), [Zhu 2014](https://doi.org/10.1371/journal.pone.0085654), [Berchuck 2019](https://doi.org/10.1080/01621459.2018.1537911) (all not read in full) |

Montesano 2021a found similar prediction error between models even where detection improved. This is why the analysis plan does not assume that a richer model will forecast better.

**Two eyes per patient.** Treating eyes as independent biases standard errors, and dropping an eye wastes information. Mixed or marginal models are recommended ([Ying 2017](https://doi.org/10.1080/09286586.2016.1259636), [Murdoch 1998](https://doi.org/10.1136/bjo.82.8.971); both not read in full).

## 5. Structure and function

The visual field maps to sectors of the optic disc ([Garway-Heath 2000](https://doi.org/10.1016/s0161-6420%2800%2900284-0), not read in full), and structure is roughly linear in *linearised* sensitivity with a residual floor ([Hood 2007](https://doi.org/10.1016/j.preteyeres.2007.08.001), not read in full). A straight line between micrometres and decibels is therefore a poor default.

OCT detects change more often in early disease and visual fields catch up or lead later ([Abe 2016](https://doi.org/10.1167/iovs.15-18940), [Zhang 2017](https://doi.org/10.1016/j.ajo.2017.09.020); both not read in full). RNFL *change* predicts later field loss ([Yu 2016](https://doi.org/10.1016/j.ophtha.2016.02.017), [Swaminathan 2021](https://doi.org/10.1016/j.ajo.2021.03.019); both not read in full). These results rest on **repeated OCT**, which neither proposed dataset contains.

### Does structure improve estimation?

| Study | Reported result | What it does not settle |
|---|---|---|
| [Medeiros 2011](https://doi.org/10.1167/iovs.10-7111) (not read in full) | Combined Bayesian model identified 22.7% of eyes as progressing against 12.8% | More detections are not better without known truth |
| [Medeiros 2012](https://doi.org/10.1016/j.ajo.2011.11.015) | Prediction MSE 5.13 for the joint model against 11.2 | The comparator was least squares for each eye. A field-only hierarchical model was not the comparator, so pooling and structure are confounded |
| [Russell 2012b](https://doi.org/10.1167/iovs.11-7976) (not read in full) | About 0.14 dB gain for short series, reversed for longer ones | The gain is small and conditional |
| [Meira-Freitas 2013](https://doi.org/10.1167/iovs.12-11301) (not read in full) | Joint longitudinal-survival model with combined ganglion cell estimates did better than either measure alone in suspects | 48 events; suspects only |

**Consequence:** a joint model must be compared with a *visual-field-only hierarchical model* that has the same pooling. That contrast is written into the analysis plan.

## 6. Trial endpoints, sample size and schedules

- Slope endpoints need far fewer participants than event endpoints: 277 against 1,924 per group for a 30% effect at 90% power ([Wu 2019a](https://doi.org/10.1016/j.ogla.2019.01.004), not read in full).
- Tests clustered at the start and end beat even spacing. [Wu 2018](https://doi.org/10.1038/s41598-018-23220-w) (not read in full) reports 39 to 40% smaller samples. [Crabb 2012](https://doi.org/10.1167/iovs.12-9476) (not read in full) reports more detections and fewer false positives over two years. This only works if change is linear, because clustering cannot detect curvature.
- MD slope over two years was strongly associated with reaching FDA-type field endpoints ([De Moraes 2023](https://doi.org/10.1038/s41598-023-34009-x)). Association at the eye level is not validation of a surrogate.
- Imaging is not accepted as a validated surrogate for vision ([Medeiros 2017](https://doi.org/10.1167/iovs.17-21987), not read in full; design background in [Weinreb 2011](https://doi.org/10.1167/iovs.11-7895) and [Quigley 2012](https://doi.org/10.1097/ICU.0b013e32834ff490), both not read in full).
- A short, dense design (STAGE) was estimated to need fewer than 300 participants over 18 to 24 months ([Proudfoot 2021](https://doi.org/10.1001/jamaophthalmol.2021.1812), not read in full).

### The combined-endpoint conflict

| | [Wu 2019b](https://doi.org/10.1038/s41598-019-55345-x) | [Montesano 2026](https://doi.org/10.1016/j.ogla.2026.01.010) |
|---|---|---|
| Visual field alone | 276 per group | 292 patients |
| OCT alone | 285 per group | 470 patients |
| Combined | 189 per group (31 to 33% fewer) | 275 patients (marginally fewer) |
| Target | 30% effect, 90% power | 30% effect, 80% power |
| Structure and function | Residuals drawn independently; same proportional effect on both | Correlated progression model from UKGTS; structural floor modelled |

The absolute numbers are not directly comparable because power, populations, devices and noise differ. The disagreement about the *relative* gain is the scientifically interesting part. A simulation that starts from one set of assumptions and changes them one at a time to the other would show which assumption drives the result. This is the project's best-defined opportunity.

### Trials under way

The Glaucoma Nicotinamide Trial ([NCT05275738](https://clinicaltrials.gov/study/NCT05275738)) plans 660 participants with two-year visual field rate as the primary outcome. A nicotinamide and pyruvate trial uses a composite of central field and OCT change over 21 months ([Shukla 2025](https://doi.org/10.1016/j.ogla.2025.12.008), not read in full). An earlier phase 2 trial ([De Moraes 2022](https://doi.org/10.1001/jamaophthalmol.2021.4576), not read in full) followed people for a median of 2.2 months; it found more improving locations but no difference in MD rate. These trials make the design questions relevant. They do not supply a treatment effect for our simulations.

## 7. Enrichment and risk stratification

- [Chen 2022](https://doi.org/10.1016/j.ajo.2022.07.013) **already used UWHVF** to simulate model-based enrichment: 1,656 participants without selection against 636 with it, for a 30% effect over three years. The endpoint was event-based. The first field served as both predictor and baseline, which invites regression to the mean, and the extra people screened were not counted.
- Selecting low-variability patients reduced sample sizes by 38% ([Montesano 2021b](https://doi.org/10.1016/j.ajo.2021.04.008)) and 30 to 38% ([Wang 2024](https://doi.org/10.1016/j.ogla.2024.01.005)); both not read in full.
- Selecting visual field *locations* reduced them by 42% in a preprint that also used UWHVF ([da Costa 2025](https://doi.org/10.1101/2025.08.23.25334286), not read in full, not peer reviewed).
- Selection by observed slope is weak: Montesano 2024 argues that with 4 to 6 tests the selected group's true rates barely differ from everyone else's.
- FDA's [enrichment guidance](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/enrichment-strategies-clinical-trials-support-approval-human-drugs-and-biological-products) (only the landing page was read) separates noise reduction, prognostic enrichment and predictive enrichment. Observational data can inform the first two. Predictive enrichment needs treatment-response data that this project does not have.

Known risk factors include age, pressure, thin corneas, disc measures and exfoliation ([Gordon 2002](https://doi.org/10.1001/archopht.120.6.714), [Leske 2007](https://doi.org/10.1016/j.ophtha.2007.03.016); both not read in full). GRAPE has some of them; UWHVF has only age, sex and the field.

**Published models on GRAPE need care.** The dataset paper ([Huang 2023](https://doi.org/10.1038/s41597-023-02424-4)) reports AUCs of 0.71 to 0.80. A later framework ([Song 2026](https://doi.org/10.1007/978-3-032-16128-4_9)) reports accuracy of 0.947 on the strictest label. Always predicting "no progression" gives the same 0.947 (249 of 263 eyes).

## 8. Methods and reporting standards

| Need | Standard adopted |
|---|---|
| Simulation design | ADEMP structure with Monte Carlo error ([Morris 2019](https://doi.org/10.1002/sim.8086), not read in full) |
| Estimands | ICH E9(R1) attributes ([Kahan 2024](https://doi.org/10.1136/bmj-2023-076316), not read in full) |
| Prediction model reporting | TRIPOD+AI ([Collins 2024](https://doi.org/10.1136/bmj-2023-078378), not read in full; a [correction](https://doi.org/10.1136/bmj.q902) exists) |
| Prediction model size | [Riley 2020](https://doi.org/10.1136/bmj.m441) (not read in full) |
| Calibration and clinical use | [Van Calster 2019](https://doi.org/10.1186/s12916-019-1466-7), [Vickers 2006](https://doi.org/10.1177/0272989X06295361) (both not read in full) |
| Small-sample mixed model inference | [Kenward 1997](https://doi.org/10.2307/2533558) (not read in full) |
| Informative dropout | [Diggle 1994](https://doi.org/10.2307/2986113) (not read in full) |

## 9. Gaps the project can defensibly address

None of these is claimed as novel. A systematic search would be needed before any such claim.

1. **Like-for-like comparison.** Test shrinkage, skewness, censoring and structure one at a time with the same data split and metrics.
2. **Explaining the combined-endpoint conflict** by moving between the two published sets of assumptions.
3. **Honest enrichment accounting.** Report people screened, tests performed and calendar time beside the randomised sample size, with predictors measured separately from the trial baseline.
4. **A reproducible open benchmark** with frozen patient splits, published failures and code that runs on a desktop.

## Coverage

Several items, including Montesano 2026 and Chauhan 2008, were read through an automatic summary of the full text, so check an exact number against the paper before reusing it. The Harvard-GDP paper was read the same way. The review leans on English-language, PubMed-indexed work and may have missed methods papers in statistics and machine learning venues.
