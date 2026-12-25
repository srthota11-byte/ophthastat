# Leakage prevention

**Protected measurements were processed for structural verification. Protected predictive performance and confirmatory results were not examined.** The gate has never granted access. The [audit](PROTECTED_DATA_AUDIT.md) lists every use. Rules are in sections 7 to 9 of the [analysis plan](STATISTICAL_ANALYSIS_PLAN.md).

## Routes for leakage and what blocks them

| Route | Control | Where | Test file |
|---|---|---|---|
| Patient on both sides | One assignment for all cohorts; a changed list stops the run by hash | `split.py` | `test_split_and_access.py` |
| Same person under two numbers | Shared exams link the numbers before splitting | `linkage.py` | `test_split_and_access.py`, `test_pipeline.py` |
| Eyes or visits separated | The unit of assignment is the person | `split.py` | `test_split_and_access.py` |
| Protected rows read by habit | Stored in a separate folder. `load` has no option for them and checks every table it returns, in Python and R | `access.py`, `access.R` | `test_split_and_access.py`, `test-access.R` |
| Protected outcomes opened early or twice | The gate below | `protected_gate.py` | `test_protected_gate.py` |
| Two runs started at the same moment, or from two working copies | A lock and a list of opened runs in the shared Git folder | `single_run.py` | `test_single_run.py` |
| Protected outcomes reaching the protected predictions | Inputs and outcomes are opened in two steps. Predictions are written and checksummed first | `protected_gate.py`, `confirmatory.py` | `test_protected_gate.py`, `test_rehearsal_run.py` |
| Future exam in the history | `ForecastTask.build` rejects anything after the landmark | `forecasting.py` | `test_forecasting.py` |
| Target value reaching a model | The task has no field for it; extra columns are rejected | `forecasting.py` | `test_forecasting.py` |
| Population parameters learned from the people predicted | Parameters carry their training patients; overlap is refused | `forecasting.py` | `test_forecasting.py` |
| Predictor measured after the landmark | Each predictor has a time, checked against the landmark | `forecasting.py`, `cohorts.py` | `test_forecasting.py`, `test_cohorts.py` |
| Baseline OCT treated as repeated | Separate table and `baseline_` names | `schema.py` | `test_readers_and_schema.py` |
| Published labels or slopes used as inputs | Slope files are not downloaded; GRAPE labels sit in a private file no loader offers | `datasets.yaml`, `readers.py` | `test_acquire.py`, `test_readers_and_schema.py` |
| Target value reaching the R models | Targets are written to a separate file. R receives dates only and refuses a target column | `forecast_inputs.py`, `forecast.R` | `test_phase2_inputs.py`, `test-leakage.R` |
| Validation patients influencing a fit | Folds are by patient, and simplification is chosen inside each training fold | `crossval.R`, `population.R` | `test-leakage.R` |
| Other eye's later exams | Only exams dated on or before the landmark are allowed | `forecast_inputs.py` | `test_phase2_inputs.py` |
| Exploration seeing protected data | It uses only `load`. Deleting the protected folder leaves every output identical | `explore.py` | `test_pipeline.py` |

The tests plant each fault and pass only if the code refuses it.

## The gate

`open_protected` grants access only if all 14 checks pass. They cover the written approval, the three frozen commits, no earlier opening, a clean working tree, the tags `sap-v1.0` and `confirm-v1`, and checksums of the plan, frozen files, code, patient split and models. They also require a passed rehearsal with the same code and software. The [specification](PROTECTED_EVALUATION_SPECIFICATION.md) lists them in section 6. `ophthastat confirm preflight` shows them and changes nothing.

Every attempt is added to `governance/protected_access_log.jsonl`, whether granted or refused. That file does not exist yet, because nobody has tried on this project. Tests and rehearsals use made-up patients in throwaway repositories, with their own approval, tag and log. A synthetic approval opens nothing real.

## What touches protected rows

Reading, validation, splitting and cohort building run on the whole dataset, because the rules must be the same on both sides. Those steps publish **counts only**: patients, eyes, exams and anomalies. They publish no distribution of a protected outcome.

Two exceptions came earlier. Before the split existed, the Phase 0 audit summarised age and MTD at the first exam for all patients, and structural checks printed the spread of PSD and the out-of-range MTD values for all exams. Until Phase C0, one test also hashed protected point values to compare exams. The [audit](PROTECTED_DATA_AUDIT.md) has the details.

## Limits

- The raw data are public, and the seed and rule are committed. Anyone could rebuild the split and read protected rows from the raw file. These controls stop accidents and leave a record. They do not stop intent.
- Someone who edits the log or the code can defeat the gate. Git history is the only trace.
- Some repeated people may be undetected (see the [data quality report](DATA_QUALITY_REPORT.md)).
- Papers on UWHVF may have used patients who are protected here.

## Phase 6A

The trial simulator reads no patient file. It uses published values, assumed values, and aggregate Phase 2 estimates from **development** patients. One optional step, the noise calibration, reads the development visit pattern and stores only aggregate correlations. No simulated patient is a copy or a resample of a real one, and no protected distribution was used.

## Phase 4A

This phase estimates associations and makes no predictions, so there is no training and test split. GRAPE has no protected part. These controls apply:

- **No UWHVF table is read**, neither development nor protected.
- **Predictors come from the first visit only.** The run stops if RNFL was measured at any other time or if an eye has two values.
- **The synthetic validation receives patients, eyes and visit times, and nothing else.**
- **The code refuses to fit GRAPE outcomes** until the chosen estimator has passed that validation.
- **Patients are resampled whole.** Both eyes and all visits stay together, and each copy counts as a new patient.
- **Imputation uses later outcomes on purpose.** It must match the analysis model, or it would pull the association toward zero. It would be leakage in a forecasting study.

## Phase 5

- **Predictors end at the landmark.** The later slope uses only exams after it. Code refuses other predictors, later measurements, and any precomputed slope.
- **Held-out outcomes are blanked** before a model sees the data, and `predict_risk` refuses patients it was trained on.
- **Everything learned comes from training patients:** comparator, prevalence, scaling, cut-offs, and tuning by inner folds of patients.
- **Shuffled outcomes** went through the same code 1,000 times (100 for the benchmarks) and gave no gain.
- **Real outcomes stayed locked** until the synthetic validation had passed.
