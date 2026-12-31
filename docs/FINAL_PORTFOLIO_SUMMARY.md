# Portfolio summary: OphthaStat
Suhas Thota

Four versions of the same project for four kinds of role: [biostatistics](#biostatistics-and-clinical-development), [computational biology](#computational-biology-and-bioinformatics), [AI and machine learning](#ai-and-machine-learning) and [software engineering](#general-software-engineering). Use one, not all four.

**Links:** [code and documents](https://github.com/srthota11-byte/ophthastat), [interactive results website](https://ophthastat.vercel.app).

**Before you use this**

- Every number is inserted from a results file and listed in the [claim register](CLAIM_EVIDENCE_REGISTER.md).
- Use a bullet only if you can explain it without notes. Change any verb that does not describe your own part. If you are asked how the work was done, describe it plainly and completely.
- Keep the two hypotheses that were not shown. They are the first thing a careful interviewer will ask about.
- “Statistical analyses” are not trials. Several methods analyze the same simulated trial. No patient was enrolled, and no treatment was studied.
- **Never say:** clinically validated, regulatory grade, peer reviewed, published, preregistered, “predicts glaucoma”, “proves that RNFL causes progression”, “OCT improves forecasting in patients”, or that any company was involved.

------------------------------------------------------------------------

## Biostatistics and clinical development

**Resume bullets**

1.  Tested three prespecified hypotheses once in protected patients with Holm correction: a nested mixed model lowered forecast error by 0.875 dB against per-eye regression and 0.161 dB against the historical mean (323 patients, 556 eyes, adjusted p = 0.0027); the other two hypotheses were not supported.
2.  Simulated two-arm glaucoma trials with hypothetical effects and showed that weak prognostic enrichment randomized 33% to 45% fewer patients but needed 1.05 to 1.28 times the exams once screening was counted.
3.  Compared trial analyses under informative dropout and found false-positive rates up to 44.8% for mixed models and 18.4% for two-stage slopes, each in a different dropout pattern.
4.  Ran about 18.4 million statistical analyses of simulated trials across the two core simulation phases to study power, sample size and enrichment. Several analyses share one simulated trial.
5.  Detected that a planned estimator was biased by 16.5 Monte Carlo standard errors on synthetic data and amended the analysis plan before fitting real outcomes.

**Project description.** A biostatistics study of visual field progression on open data: a frozen analysis plan, hierarchical longitudinal models, one protected confirmatory evaluation, three estimands for a retinal biomarker, and trial simulations of enrichment, schedules and dropout.

**30 seconds.** “Glaucoma trials are slow because the main vision test is noisy. I compared hierarchical models with simple rules on open data, wrote the analysis plan first, and tested three hypotheses once in patients I had set aside. One held up and two did not. Then I simulated trials. Enrichment with a weak risk score saved patients but not exams, and which analysis was safe depended on why patients dropped out.”

**Two minutes.** “The study has one confirmatory part and several exploratory ones. For the confirmatory part I split patients once, by person, and fitted models on the development group only. The primary model is a mixed model with level and slope varying between patients and between eyes. H1 needed it to beat both the historical mean and a regression per eye. In 323 protected patients it did, by 0.161 and 0.875 dB. The first gain has an interval that crosses my 0.10 dB practical threshold, so I say that its size is uncertain. H2, skewed slopes, and H3, baseline predictors, were not shown. H3 had a raw p-value of 0.0407 and 0.0814 after Holm, and I report it as not shown.

For the trial work I used the ADEMP structure and checked Type I error before power. With a hypothetical 30% slowing, the unenriched trial needed 910 patients. Selecting the best quarter on a weak score needed 500, but 2,000 people had to be screened. If the benefit is the same for everyone in decibels, enrichment makes the trial larger. With dropout, the mixed model failed when leaving depended on the unseen true rate, and two-stage slopes failed when more treated patients left after an observed loss. So I would plan a primary analysis together with explicit missing-data sensitivity analyses.”

**Interview questions**

| Question | Answer |
|:---|:---|
| Why Holm and not no correction? | Three hypotheses were tested together. Holm controls the chance of any false claim and is never less powerful than Bonferroni |
| H3 had a raw p below 0.05. Why “not shown”? | The rule was fixed first and uses the adjusted value, 0.0814. Changing it afterwards would defeat its purpose |
| Is H2 evidence that the models are equal? | No. No equivalence margin or test was planned, and power at the development gain was 4.5% |
| What is an estimand, and why three for RNFL? | The exact quantity to be estimated. Holding true baseline, observed baseline or neither fixed asks three different questions. The estimates were +0.178, +0.140 and an inconclusive one |
| Why did you amend the plan? | The planned estimator dropped random effects when a fit was singular, and that removed a term of the estimand. Synthetic data showed the bias before real outcomes were fitted |
| How did you choose sample size? | By simulated power on a grid with 2,000 trials per point, a fitted curve and fresh trials to confirm. The interval shows Monte Carlo error only |
| Which analysis is robust to dropout? | None of those I tested in every pattern. Assumptions about missing data have to be stated and varied |
| What is regression to the mean here? | People selected for a bad screening result tend to look better next time. Reusing screening as baseline distorted the control decline by 21% |
| Was this preregistered? | Not externally. The plan was frozen in version control, and its history can be checked |
| What would a real trial need that this lacks? | Validated endpoints, a justified effect, recruitment and cost data, intercurrent events, and clinical and regulatory input |

------------------------------------------------------------------------

## Computational biology and bioinformatics

**Resume bullets**

1.  Built a reproducible Python and R pipeline over three open ophthalmic datasets (28,943 visual fields in the largest), with pinned versions, checksums and schema validation.
2.  Found 21 suspected repeated people from identical exams and kept linked records, both eyes and all visits in one partition to prevent leakage.
3.  Estimated the association of baseline RNFL thickness with later visual field change in 128 patients under three estimands, and reported it as suggestive and unstable after 28.6% of bootstrap refits were singular.
4.  Checked the pipeline on Linux and in a fresh copy on Windows: 362,744 of 362,781 compared values agreed within tolerances fixed beforehand, and the 37 others are listed.
5.  Showed on synthetic structure-function data that adding repeated scans to a pooled model changed forecast error by only −0.004 (−0.010 to 0.002) dB, although comparison with per-eye regression suggested a gain of 0.193 (0.146 to 0.239) dB.

**Project description.** A leakage-controlled analysis of longitudinal visual fields and retinal thickness from open datasets, with synthetic ground truth used to test each method before it was applied to patients.

**30 seconds.** “I worked with longitudinal eye data: noisy visual fields over years, and one retinal scan per eye. I built the pipeline, found records that look like repeated people, and modeled how vision changes. Sharing information across patients clearly improved forecasts in held-out patients. The retinal scan was associated with later change, but the estimate was unstable, so I describe it as a lead and not a biomarker.”

**Two minutes.** “The first problem was the data. Record numbers in the main dataset are not verified people, and I found identical exams under different numbers. I linked those and split by person. I also avoided pooling datasets, because their instruments report different quantities.

For the biomarker I used a second dataset with 237 eyes and one scan per eye. Thicker RNFL went with slower loss at equal true baseline, +0.178 (+0.063 to +0.307) dB a year for ten micrometres. Without baseline adjustment it was inconclusive. That is not a contradiction: eyes with thicker RNFL also start better, and in this dataset better-starting eyes declined faster. Many bootstrap refits were singular, so the variance structure is weakly identified.

Real repeated scans were not available, so I studied the joint model on synthetic data where the truth is known. The right comparison is the joint model against a model that already pools fields. That gain was close to zero. If you compare against per-eye regression, you credit the scans with what pooling did. I also showed that shared measurement noise can look like shared biology: false links appeared in 52.5% of cohorts when the noise lasted between visits.”

**Interview questions**

| Question | Answer |
|:---|:---|
| How did you find duplicate people? | By identical exams under different record numbers. They are suspected repeats only. I did not try to identify anyone |
| How do you prevent leakage? | One split by person, both eyes and all visits together, population values from other people, and tests that fail if a rule is broken |
| Is RNFL a biomarker of progression here? | It was associated with later change in one small dataset. That is not validation and not causation |
| Why does adjustment change the answer? | It changes the question. RNFL is related to baseline sensitivity, and baseline is related to the rate |
| What is a singular fit? | A variance or correlation estimated at the edge of its range, a sign that the data cannot support every term |
| Did scans improve forecasts? | Not in the synthetic dataset, and only slightly with a strong assumed link. In patients it was not studied |
| Why use synthetic data? | Real records never contain the true rate. Known truth is the only way to measure bias and coverage |
| How did you treat missing scans? | Main analysis without them, and multiple imputation as a sensitivity analysis: +0.179 (+0.054 to +0.305) |
| Why not pool the datasets? | Different instruments and outcomes. Mean total deviation and mean sensitivity are not the same quantity |
| What data would you want next? | Repeated scans and fields in the same patients, with treatment, from several clinics |

------------------------------------------------------------------------

## AI and machine learning

**Resume bullets**

1.  Evaluated forecasting models for sparse, noisy time series on 323 protected patients with sealed predictions, where a hierarchical model reduced error by 0.875 dB against per-series regression and 0.161 dB against a mean baseline.
2.  Benchmarked regularized regression and gradient boosting against a three-variable model for later decline; the best cross-validated R² was 0.056 (0.015 to 0.097), and the prespecified model was not confirmed in protected data.
3.  Validated Bayesian models in Stan by simulation-based calibration, passing two models on 1,000 synthetic datasets each and rejecting a third after 14.5% of its fits failed.
4.  Stress-tested 24 conclusions with fixed rules and reported that 7 were robust and 5 changed direction in at least one scenario.

**Project description.** Probabilistic forecasting for short, noisy medical time series, with strong simple baselines, grouped validation, calibration checks, and one sealed test evaluation.

**30 seconds.** “I forecast noisy medical time series with only a few points per series. The interesting result is about baselines. A hierarchical model beat a regression per eye by a wide margin, but a plain average was hard to beat. I tested it once on sealed patients, and it held. Adding complexity, such as skewed slopes or boosting on baseline features, was not shown to help.”

**Two minutes.** “Each eye has a handful of tests, and one test has noise of one to two decibels while a typical eye changes by a tenth of a decibel a year. So the signal in one series is tiny. A hierarchical model learns a population distribution of levels and slopes and shrinks each eye toward it.

I validated with folds grouped by patient, then ran one evaluation on protected patients. Predictions were hashed before the outcomes were opened. The gain was 0.875 dB against a regression per eye and 0.161 against the historical mean. Distributional forecasts were scored with CRPS. The 95% intervals covered 95%, but 50% intervals covered 67%, so the center of the distribution is too wide.

I also tried to predict who will decline fast from baseline features. Boosting reached an R² of 0.056 (0.015 to 0.097) in cross-validation. The labels are themselves noisy slopes, so I estimated that even a perfect predictor would reach only 0.24 to 0.44. The simple model had an R² of 0.045 on protected data, which did not pass the corrected test.”

**Interview questions**

| Question | Answer |
|:---|:---|
| Why not deep learning? | A few points per series and one summary value leave little to learn beyond level and slope. Boosting did not clearly beat three variables: the difference was −0.018 (−0.044 to 0.010) |
| Why is the mean such a strong baseline? | Most eyes change slowly compared with test noise, so averaging removes noise at little cost |
| What is partial pooling? | Each eye’s estimate is a weighted average of its own data and the population. Noisy eyes move more |
| What is CRPS? | A score for a whole predictive distribution. For a point forecast it equals absolute error |
| How was the test set protected? | A gate required approval, frozen file checksums and clean code. Predictions were sealed first. It ran once |
| Was the test set ever touched before? | Its measurements were read for validation and cohort building, and pooled summaries informed eligibility rules. No prediction or score was computed on it |
| What does simulation-based calibration check? | That the sampler and model code recover parameters drawn from the prior. It does not show that the model fits patients |
| What happened to the failed model? | It was reported and not used. I did not keep tuning until it passed |
| What did AUROC show for fast decline? | 0.65 (0.56 to 0.73) in development, for a noisy label with a prevalence of 8.3%. It is weak discrimination |
| What would improve the forecast most? | Less noisy measurements or more of them. Model changes moved error far less than the noise in the target itself |

------------------------------------------------------------------------

## General software engineering

**Resume bullets**

1.  Designed a command-line research pipeline in Python, R and Stan with locked environments, schema and checksum validation, and an automated test suite that runs without patient data.
2.  Built an audited one-time evaluation workflow with an approval gate, sealed predictions, an access log and atomic release of results, and rehearsed it on 31 of 31 synthetic scenarios.
3.  Wrote a batched mixed-model solver that matched the reference library in 40 of 40 test cases and used it for 12.9 million statistical analyses of simulated data with no failed fits.
4.  Automated report generation so that every reported number is inserted from a versioned results file and checked for rounding (411 verified numerical claims).
5.  Built a static results website in React and TypeScript with an explorer of 577 precomputed design-analysis combinations, exported by program from checksummed files and tested in five screen sizes.

**Project description.** A reproducible scientific pipeline with strict separation of test and production output, deterministic random streams, tamper-evident evaluation, and documents generated from data.

**30 seconds.** “I built the software for a statistical study. It downloads open datasets, verifies them, splits patients, fits models in three languages, runs millions of simulated analyses, and writes the reports. The part I like most is the one-time evaluation: a gate that refuses to run without approval, seals predictions by hash, and only then opens the outcomes.”

**Two minutes.** “There is one command-line program with a step for each phase. Settings are versioned files, and each result carries the code version and seeds that made it. Every simulation gets its own random stream derived from a key, so the number of worker processes cannot change a result.

Quick trial runs write to a scratch folder. That rule was added after a review showed that a short run could overwrite production results. For the protected evaluation I wrote a gate that checks approval, code version, checksums and an access log. Predictions are written and hashed before outcomes are opened, and results are released in one atomic move. I first rehearsed failures, such as altered files and a model that does not converge, on made-up data.

Reports are templates. Numbers come from one table that records source file, stored value and rounding, and a check recomputes everything and compares it with the finished documents. Hosted CI did not start for a long time because of an account billing limit, so I verified locally on Linux and in a fresh copy on a Windows computer. When it ran again after the public release, it found two faults in the test setup that my own computers had hidden, and I say so in the documentation.”

**Interview questions**

| Question | Answer |
|:---|:---|
| Why three languages? | Python for pipeline and simulation, R because `lme4` is the reference for mixed models, Stan for Bayesian models. They exchange files with checked schemas |
| How do you make simulation deterministic in parallel? | One random stream per scenario and replicate, derived from a hashed key, and fixed work blocks |
| How do you test numerical code? | Closed forms, an independent library, synthetic data with known truth, and deliberately wrong versions that must fail |
| What does the gate protect against? | Accidental or repeated use of the test set, changed models, and uncommitted code. A determined owner could still bypass it, which is why the log and commit history matter |
| How do you stop quick runs from harming results? | Shortened runs go to another folder, and production runs refuse uncommitted code or settings |
| Did CI pass? | Not at first. For the later phases no job started because of a billing limit, so I tested locally. The first hosted run after the release failed two tests: the copy on GitHub’s computer had no Git history, and some figure copies are not in Git. Both were faults of the test setup, not of the results. One more test failed on macOS only. The program tries several starting points for a fit, and it threw away a later one that met the convergence limit. That was a fault in the code. It was corrected without relaxing the limit, and the jobs now pass on Linux, Windows and macOS |
| What would you change? | Fewer documents, and a smaller core with plugins for each phase. The repository grew with the study |
| How do you handle sensitive data? | Patient-level data stay outside version control, tests check that, and only aggregates are committed |
| How fast is your solver? | It analyzes many simulated trials at once from per-patient sums and avoids refitting them one by one. I quote agreement with `lme4`, not a speed benchmark |
| What was the hardest bug? | A counting error: one screening exam per eye where the score needs two. It made enrichment look cheaper by 14% to 20%. I corrected it, kept the wrong table and recorded the change |

## Evidence for statements without a number

| Statement | Evidence |
|:---|:---|
| Checksums and schema checks | [provenance](../results/provenance.json), [data quality](../results/data_quality.csv) |
| People stay in one partition | [split](../results/split.json), [leakage tests](../tests/python/test_split_and_access.py) |
| Plan amended before real outcomes | [amendment log](STATISTICAL_ANALYSIS_PLAN.md#17-amendment-log) |
| Gate, sealing and single run | [specification](PROTECTED_EVALUATION_SPECIFICATION.md), [closure](PHASE_C1_CLOSURE.md) |
| Rehearsed failures | [rehearsal report](PROTECTED_REHEARSAL_REPORT.md) |
| Checks on Windows and hosted CI status | [reproducibility audit](REPRODUCIBILITY_AUDIT.md), [Phase 10 report](PHASE_10_REPORT.md) |
| Numbers checked by program | [final_report.py](../python/ophthastat/final_report.py), [tests](../tests/python/test_final_report.py) |
