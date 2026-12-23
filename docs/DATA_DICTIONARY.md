# Data dictionary

Defined in [`schema.py`](../python/ophthastat/schema.py) and enforced each time data are read. Tables are Parquet files under `data/`, which is not in Git.

## Three kinds of "no value"

| Kind | Meaning | How it is stored |
|---|---|---|
| Missing | The dataset collects it, but not for this record | Empty; status `missing` |
| Not collected | The dataset never has it | Empty; status `not_collected`. Never imputed |
| Censored | Sensitivity at or below the lowest measurable value | 0 dB with status `left_censored` |

## Visits: one row per eye and exam

| Column | Unit | Meaning | UWHVF | GRAPE | LEI-SFD |
|---|---|---|---|---|---|
| `dataset` | | Source | ✓ | ✓ | ✓ |
| `is_synthetic` | | True only for simulated data | False | False | **True** |
| `variant` | | `measured`, or the LEI-SFD simulation variant | ✓ | ✓ | 9 variants |
| `patient_id` | | Dataset prefix and source number, `uwhvf:123` | ✓ | ✓ | ✓ |
| `eye_id` | | Patient and side, `uwhvf:123:R` | ✓ | ✓ | ✓ |
| `laterality` | | `R` or `L` | ✓ | ✓ | ✓ |
| `visit` | | Exam number from the source, from 1 | ✓ | ✓ | ✓ |
| `years` | years | Time since the eye's first recorded exam | ✓ | ✓ | From visit number, 0.5 apart |
| `age_years` | years | Age at the exam | ✓ | Baseline age + `years` | Not collected per visit |
| `sex` | | As recorded: F, M or O | 914 patients missing | ✓ | ✓ |
| `perimeter`, `pattern` | | Device and test grid | Humphrey 24-2 | Octopus 900 G1 | Simulated 24-2 |
| `strategy` | | Test strategy | Not recorded per exam | Not recorded per exam | Simulated |
| `mtd_db` | dB | Mean of 52 total deviations, unweighted | ✓ | Not collected | ✓ computed |
| `md_db` | dB | Manufacturer's weighted mean deviation | Not collected | Not collected | Not collected |
| `ms_db` | dB | Mean sensitivity | 52 locations | 59 locations | 52 locations |
| `psd_db` | dB | Pattern standard deviation | ✓ | Not collected | Not collected |
| `iop_mmhg` | mmHg | Eye pressure at the visit | Not collected | ✓ | Not collected |

`mtd_db`, `md_db` and `ms_db` are separate on purpose. `combine_visits` refuses to stack tables that differ in dataset, device or grid, and `outcome` refuses a metric the dataset does not have.

## Points: one row per exam and location

`eye_id`, `variant`, `visit`, `location`, `sensitivity_db`, `total_deviation_db`, `status`. Status is `observed`, `left_censored`, `blind_spot` or `missing`.

| | UWHVF | GRAPE | LEI-SFD |
|---|---|---|---|
| Location numbers | 1 to 54, all shown as right eyes | 0 to 60, as in the workbook | 1 to 52 |
| Blind spot | 26 and 35, stored empty | 21 and 32, stored empty | None in the file |
| Censored when the source says | 0 | −1 ("not seen") | 0; below 0 in the `true` variant |

LEI-SFD's README refers to a coordinate file, `xys.csv`, that its repository does not contain. Its location order must be confirmed before any spatial use.

## Baseline structure: one row per eye, GRAPE only

`eye_id`, `measured_at_years` (always 0), `category` (OAG or ACG), `cct_um`, `rnfl_mean_um` and four quadrants (`superior`, `nasal`, `inferior`, `temporal`).

It is never a visit column. `attach_baseline` joins it under `baseline_*` names together with `baseline_measured_at_years`, so it cannot pass for repeated OCT.

## Synthetic structure: LEI-SFD only

`eye_id`, `variant`, `visit`, `years`, `sector` (T, TS, NS, N, NI, TI), `rnfl_um`, `is_synthetic` (always true).

## Cohort tables, UWHVF

`t` is years since the first *retained* exam. `position` is the order among retained exams.

| Table | One row per | Main columns |
|---|---|---|
| `rate_eyes` | Eye | `fields`, `years` |
| `rate_exams` | Exam | Visit columns, `position`, `t` |
| `forecast_landmarks` | Eye | `landmark_visit`, `history_fields`, `landmark_t`, `target_t` (time only) |
| `forecast_history` | Exam up to the landmark | Visit columns, `position`, `t` |
| `forecast_targets` | Eye | `visit`, `t`, `target_mtd_db`. **Outcome** |
| `risk_landmarks` | Eye | `landmark_t` |
| `risk_predictors` | Eye and predictor | `predictor`, `value`, `measured_at_t`, `landmark_t` |
| `risk_outcomes` | Later exam | `visit`, `t`, `mtd_db`. **Outcome** |

## Private tables, never in Git

| File | Content |
|---|---|
| `data/private/uwhvf_split.parquet` | Side of each record number |
| `data/private/uwhvf_links.parquet` | Record numbers treated as one person |
| `data/private/exclusion_log.parquet` | Every excluded exam, with cohort and rule |
| `data/private/grape_followup_derived_labels.parquet` | GRAPE's published progression labels, kept apart because they come from follow-up fields |
