# Portfolio summary


For applications and interviews. Every result comes from the claims table of the [report](INITIAL_RESEARCH_REPORT.md). The [last section](#claim-to-evidence-table) links each number in the resume bullets to its result file.

**Before you use this:** claim only what you can explain. Say that an AI coding assistant helped to write the code and text if you are asked how the work was done.

## Project description

OphthaStat is an independent, reproducible study of glaucoma progression and trial design. It forecasts visual fields with nested mixed models, estimates how baseline retinal nerve fiber layer (RNFL) thickness is associated with later loss of sensitivity, and simulates trials with hypothetical effects. It uses open data and free software, and it is preliminary.

## Resume bullets: biostatistics

1.  Compared nested mixed-effects models with simple forecasting rules for 752 patients in patient-grouped cross-validation, lowering mean absolute error by 0.71 dB against per-eye regression and 0.096 dB against the historical mean (internal development data).
2.  Estimated the association between baseline RNFL and visual field change in 128 people with open-angle glaucoma (237 eyes) under three estimands with a patient-clustered bootstrap, and reported the result as suggestive and unstable after 28.6% of primary-model refits were singular.
3.  Built a Monte Carlo trial simulator covering 54 hypothetical designs, held Type I error at 4.6% to 5.5% for two slope analyses, and reproduced 12 of 12 detectable differences from one published paper.
4.  Found through synthetic data that a pre-planned estimator was biased by 16.5 Monte Carlo standard errors, and documented a plan amendment before fitting real outcomes.

## Resume bullets: computational biology

1.  Built a reproducible Python and R pipeline that validated 28,943 visual fields from open data, with checksums, schema checks and patient-level splits that keep both eyes together.
2.  Detected 21 suspected repeated people from identical exams and kept each pair in one partition, which prevents leakage between development and sealed test data.
3.  Wrote a batched mixed-model solver that matched `lme4` in 40 of 40 test trials, and used it for a simulation study with 5.47 million statistical analyses.
4.  Automated a research report in which every result is read from versioned result files and checked against them, with tests on Linux, Windows and macOS.

## 30-second explanation

“Glaucoma progresses slowly and visual field tests are noisy, so it is hard to tell who is getting worse or to run an affordable trial. I used open data to compare forecasting models, to ask whether a baseline retinal scan is associated with later decline, and to simulate trial designs. Pooling patients clearly beat fitting each eye alone, but a simple average was hard to beat. The scan result was suggestive but unstable. In simulation, test noise changed trial size about threefold.”

## Two-minute technical explanation

“The project has three parts, and I keep their evidence separate.

The first part is forecasting, with open visual fields from one US clinic. I fitted a nested linear mixed model in which level and slope vary between patients and between eyes within patients, and I scored it by cross-validation grouped by patient. Its error was 1.61 decibels. That is 0.71 better than a separate line for each eye, but only 0.096 better than the average of the eye’s history. Slopes from two to three years of tests had a reliability of about 18%, which explains why individual lines do so badly. A test partition is still sealed, so this is an internal result.

The second part is an association in 128 people with open-angle glaucoma. I asked whether thicker baseline RNFL goes with slower loss. The answer depends on whether baseline sensitivity is held fixed. With adjustment the estimate was +0.178 decibels a year for ten micrometres, and without it the interval included zero. Many bootstrap refits were singular, so I call the result suggestive and unstable. My first planned estimator failed on synthetic data. I amended the plan before I fitted real outcomes.

The third part simulates trials with hypothetical effects. I checked false positives first, then power. For a 30% slowing, the mixed model needed 450 patients per arm with low noise and 1,515 with high noise. It was also the analysis that suffered most when fast progressors dropped out, with a bias of −28.3%.

What I take from it is that the comparator, the estimand and the missing data matter at least as much as the model.”

## Key ideas in plain words

**Mixed-effects model.** A regression with an average line for everyone and a personal departure from it for each patient and each eye. Departures are assumed to come from a common distribution, so an eye with few or noisy tests is pulled towards the average. This lowers error overall but understates the fastest decline.

**Power.** The chance that a trial finds an effect of a stated size, if that effect is real. It depends on the effect, the noise, the number of patients and the analysis. In this project the effect is always assumed.

**Type I error.** The chance of declaring an effect when there is none. I simulated trials with no effect and counted how often each test rejected at the 5% level. Counting two eyes as two patients raised it to 7.8% and 11.8% in two such designs.

**Missing data.** What matters is why data are missing. If dropout is random, a mixed model stays accurate. If it depends on results already seen, a correctly specified likelihood model is protected, though ours was slightly biased because slopes were not normal. If it depends on an unseen true rate, estimates can be biased, and the data alone cannot reveal it.

**Bootstrap uncertainty.** Draw patients again with replacement, refit, and use the spread of the estimates as the interval. Whole patients are drawn, because two eyes and repeated visits are not independent. In synthetic checks my 95% intervals for the primary estimate covered the truth 92.4% and 93.2% of the time, so they are slightly too narrow.

**Baseline confounding.** Eyes with thicker RNFL also started with better sensitivity, and better-starting eyes declined faster in this dataset. Comparing eyes without fixing the baseline mixes the two patterns. Fixing the *measured* baseline brings in its noise, so I also estimated the association at equal *true* baseline.

## Likely interview questions

| Question | Short answer |
|:---|:---|
| Why not machine learning? | With few noisy tests per eye, noise limits accuracy more than flexibility does. A curved model did not improve on the straight one |
| Why was the historical mean so good? | Most eyes changed slowly, so an average of recent tests is already close. It would do worse over longer horizons |
| Is your forecasting result confirmed? | No. It is internal cross-validation. The sealed test is unopened, and its power to show a gain of 0.10 dB over both comparators is only 8% to 10% |
| Does thin RNFL cause progression? | This study cannot say. It is observational, treatment is unknown, and RNFL was measured once |
| Why report three estimates? | They answer different questions. Showing only the largest would hide that the unadjusted one is inconclusive |
| What is a singular fit? | A variance or correlation is estimated at the edge of its range. The data cannot support every part of the model |
| Why did you change the analysis plan? | The planned estimator failed a synthetic check. I logged the reason and the change before fitting real outcomes, and kept the failed result |
| How do you know the simulator is right? | It matched closed forms, `lme4` and one paper’s table. Some other published sizes could not be reproduced, and I report that |
| What does “5.47 million” mean? | Statistical analyses of simulated trials. Not patients, and not distinct trials, because several methods analyse the same trial |
| Which analysis would you plan for a real trial? | A mixed model with two-stage slopes as a sensitivity analysis, continued follow-up after stopping treatment, and explicit analyses of informative dropout |
| What would you do next? | Bayesian models for the unstable variances, then the sealed test once all models are frozen |

## Not to be claimed

These are **not** done: Bayesian models, patient enrichment, the protected evaluation, and joint modelling of repeated OCT and visual fields in patients. Do not say that RNFL predicts or causes progression, that a treatment effect was found, or that the work is clinically validated.

## Claim-to-evidence table

| Bullet | Value | Meaning | Result file | Selection |
|:---|:---|:---|:---|:---|
| biostatistics 1 | 752 | Patients with a scored forecast | [phase2/cohorts.csv](../results/phase2/cohorts.csv) | data = min3 |
| biostatistics 1 | 0.71 | Gain of M3 over M1 (dB), point estimate | [phase2/cv_differences.csv](../results/phase2/cv_differences.csv) | task = min3, model = M3 own_eye, comparator = M1 own_eye, loss = MAE |
| biostatistics 1 | 0.096 | Gain of M3 over M0 (dB), point estimate | [phase2/cv_differences.csv](../results/phase2/cv_differences.csv) | task = min3, model = M3 own_eye, comparator = M0 own_eye, loss = MAE |
| biostatistics 2 | 128 | Patients in the main RNFL analysis | [phase4a/estimates.csv](../results/phase4a/estimates.csv) | analysis = main, predictor = rnfl, estimand = beta_star |
| biostatistics 2 | 237 | Eyes in the main RNFL analysis | [phase4a/estimates.csv](../results/phase4a/estimates.csv) | analysis = main, predictor = rnfl, estimand = beta_star |
| biostatistics 2 | 28.6% | Singular bootstrap refits, primary estimate | [phase4a/bootstrap_stability.csv](../results/phase4a/bootstrap_stability.csv) | analysis = main, model = all exams, singular |
| biostatistics 3 | 54 | Trial designs simulated | [phase6a/scenarios.csv](../results/phase6a/scenarios.csv) | number of scenarios |
| biostatistics 3 | 4.6% to 5.5% | Type I error of both slope methods over all designs | [phase6a/type_i_error.csv](../results/phase6a/type_i_error.csv) | methods two_stage and mixed, smallest and largest type_i_error |
| biostatistics 3 | 12 of 12 | Published detectable differences reproduced (one publication) | [phase6a/published_proudfoot.csv](../results/phase6a/published_proudfoot.csv) | what = detectable difference, agrees_after_rounding |
| biostatistics 4 | 16.5 | Bias of the original estimator in the acceptance scenario, in Monte Carlo standard errors | [phase4a/validation_recovery.csv](../results/phase4a/validation_recovery.csv) | scenario = confounded, estimand = beta_star, structure = plan |
| computational biology 1 | 28,943 | UWHVF exams | [counts.csv](../results/counts.csv) | dataset = uwhvf, exams |
| computational biology 2 | 21 | Suspected repeated people in UWHVF | [cohort_flow.csv](../results/cohort_flow.csv) | cohort = rate, step = 1 |
| computational biology 3 | 40 of 40 | Synthetic trials in which the batched mixed model equals lme4 | [phase6a/mixed_model_reference.csv](../results/phase6a/mixed_model_reference.csv) | agrees |
| computational biology 3 | 5.47 million | Statistical analyses of simulated trials (not patients, and not distinct trials) | [phase6a/manifest.json](../results/phase6a/manifest.json) | fits, replicates summed over three stages |

Statements without a number rest on these files:

| Statement | Evidence |
|:---|:---|
| Checksums and schema checks | [provenance.json](../results/provenance.json), [data quality](../results/data_quality.csv) |
| Both eyes and suspected repeats stay together | [split.json](../results/split.json), [leakage tests](../tests/python/test_split_and_access.py) |
| Plan amended before real outcomes were fitted | [amendment log](STATISTICAL_ANALYSIS_PLAN.md#17-amendment-log), [Phase 4A report](PHASE_4A_REPORT.md#3-repository-commits-and-ci) |
| Report numbers are checked automatically | [evidence.py](../python/ophthastat/evidence.py), [report tests](../tests/python/test_report.py) |
| Tests on three operating systems | [checks.yml](../.github/workflows/checks.yml) |
