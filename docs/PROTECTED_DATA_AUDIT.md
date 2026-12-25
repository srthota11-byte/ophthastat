# What has been done with protected data so far

25 December 2026. An audit from the code, the Git history, committed files, and scripts and saved output still on the machine. **No old test was run again and no protected table was opened for this audit.**

## 1. The accurate claim

> **Protected measurements were processed for structural verification. Protected predictive performance and confirmatory results were not examined.**

Use this in future reports. "Never read", "unopened" and "sealed" without qualification are wrong.

| Kind of use | Has it happened to protected patients? |
|---|---|
| 1. Structural processing: reading, validating, splitting, building cohorts | **Yes**, every time the data were built. All measurements, including later exams |
| 2. Identifier and duplicate-exam checks | **Yes.** All point values, in the linkage step and in one test |
| 3. Access to predictors | **Yes, in one form:** summaries over *all* patients before the split existed (section 3). Never as model input |
| 4. Modelling of protected outcomes | **No** |
| 5. Scoring of forecasts for protected eyes | **No** |
| 6. Tests of H1, H2 or H3 on protected patients | **No** |

## 2. Tests that read protected tables

Both are marked `real_data`. They ran whenever the full suite ran on a computer with the data, from 23 December 2026 (`97f9c33`).

| | `test_real_partitions_are_disjoint_in_every_table` | `test_no_identical_exam_crosses_the_real_partition` |
|---|---|---|
| Status | Still in use | **Removed** on 24 December (`1fd45e4`) |
| Protected measurements | **None** | **Yes** |
| What it loaded | `eye_id` from all ten protected tables | `eye_id`, `visit`, `location` and `sensitivity_db` of `points.parquet`: every light sensitivity of every kept protected exam, early and late |
| What it calculated | Whether each eye's patient is on the right side | One row per exam, a count of nonzero locations, one hash per exam, and the overlap with development hashes |
| What it produced | Pass or fail | Pass or fail. It passed: no overlap |
| Mean, slope, change, forecast or loss | None | None |

A pass gives one fact: no protected exam equals a development exam. The split was already fixed by then, and no model uses that fact.

A guard now stops any test that asks a protected table for more than eye and patient numbers.

## 3. Other code that processed protected patients

| Code | Loaded | Calculated | Written down |
|---|---|---|---|
| Phase 0 audit, `audit/audit_datasets.py`, before the split existed | Series summary and exam list of **all** patients | Counts; summaries of exams per eye, follow-up, **first-exam age and MTD**; sizes of possible cohorts | `audit/results/dataset_audit.json`. MTD at the first exam: mean −6.53 dB, SD 6.14, quartiles −8.01, −4.51, −2.65 |
| A structure check typed by hand on 23 December, before the split (`peek.py`, never committed) | The whole raw file, **all** patients | Ranges of sensitivity and total deviation, missing values, exam spacing, repeated exams; **spread of PSD, and MTD of exams above +5 dB**, over early and late exams together | Screen only. The [plan](STATISTICAL_ANALYSIS_PLAN.md) discloses it |
| `pipeline.py`, each time the data are built | All raw rows | Validation, links by identical exams, split, cohort tables of both sides | Protected tables, which stay outside Git. In Git: **counts only** of patients, eyes, exams, anomalies |
| The gate's read-only check (`confirm preflight`) | The list of patient numbers and links | The split, again | Nothing |

No other module, R script, report or figure has ever named the protected folder. This was checked for every commit.

## 4. The questions of the review

| Question | Answer |
|---|---|
| Which tests accessed protected measurements? | One: `test_no_identical_exam_crosses_the_real_partition` |
| Could any output have influenced the models? | **The tests: no.** They gave only pass or fail. **The checks before the split: slightly, on eligibility only.** The +5 dB limit for exams, the age limit, the MTD limit of −2 dB and the cohort sizes were chosen with structure and counts of all patients in view. Whether later exams *exist* was part of those counts. No link between a predictor and a later value was seen. Models, priors, predictors and thresholds came from development patients or publications |
| Were summaries of protected outcomes written to logs or files? | **No summary of protected patients as a group exists.** The summaries of section 3 mix all patients. PSD and out-of-range MTD covered all exams, so later exams were among them. None gives a later value by eye, a change or a slope |
| Were protected scores or test statistics calculated? | **No.** No commit before Phase C0 has code that could. In Phase C0, scoring ran on made-up patients only, there is no access log, and `confirm run` has always been refused by a closed gate |
| Did protected outcome statistics influence development? | **No evidence of it.** Nothing here meets the condition to stop |

## 5. Limits of this audit

- Commands typed by hand were not all recorded. The scripts and long outputs left on the machine were searched. They show nothing beyond section 3.
- File access times cannot settle it. They keep only a recent read, and tests cause reads too.
- The raw file is public. No technical control can prove that nobody looked at it.

## 6. Correction to earlier documents

Reports of Phases 1 to 6A, their acceptance tables, the initial research report, the brief and the portfolio summary say that protected outcomes are "unopened", "not opened" or "sealed". They meant that the gate never granted access and that nothing was modelled or scored. **Read those words with the claim in section 1.** The reports keep their text as records of their date, and a notice at the top points here. The initial research report, its PDF, the brief and the summary are generated and accepted files, so their notice is in the README and here only.
