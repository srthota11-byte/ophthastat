# Development-only exploration


**What this covers.** UWHVF tables describe *development* patients only.
Protected patients appear only inside counts. GRAPE has no protected
part. LEI-SFD is **simulated** and is labelled so everywhere.

**What this leaves out on purpose.** No rate of change was calculated.
No predictor was compared with a later value.

**Who the UWHVF patients are.** People who had visual field tests in one
academic eye department. Their diagnosis is not recorded, so they are
not described as glaucoma patients.

## Main points

- The UWHVF rate cohort has 2,486 development eyes from 1,423 patients.
  Half of the eyes have four exams or fewer, about a year apart, so many
  single-eye trends will be imprecise.
- In the forecast cohort, the median landmark has 3 earlier exams
  spanning 2.3 years.
- GRAPE has a baseline RNFL value for 244 of 263 eyes. In 38 of them the
  mean is 60 µm or less, where thickness can barely fall further and
  carries little information.
- Some UWHVF people appear under two record numbers. They were linked
  before the split. See [Anomalies](#anomalies).

## Sample sizes for the planned analyses

| cohort    | partition   | patients |  eyes |  exams |
|:----------|:------------|---------:|------:|-------:|
| rate      | development |    1,423 | 2,486 | 12,992 |
| rate      | protected   |      630 | 1,107 |  5,756 |
| forecast  | development |      752 | 1,301 |  5,275 |
| forecast  | protected   |      323 |   556 |  2,287 |
| risk      | development |      456 |   769 |  6,395 |
| risk      | protected   |      205 |   337 |  2,822 |
| all exams | development |    2,708 | 5,193 | 20,072 |
| all exams | protected   |    1,163 | 2,235 |  8,871 |

Cohorts overlap. A patient is on the same side in all of them.

| cohort   |  rate | forecast |  risk |
|:---------|------:|---------:|------:|
| rate     | 3,593 |    1,857 | 1,106 |
| forecast | 1,857 |    1,857 |   964 |
| risk     | 1,106 |      964 | 1,106 |

Eyes shared between UWHVF cohorts, both sides

## Cohort flow

Counts left after each rule, both sides of the split together. What each
rule removed is in `results/cohort_flow.csv`.

**UWHVF rate**

| Rule | Patients | Eyes | Exams | Exams removed |
|:---|---:|---:|---:|---:|
| All recorded exams | 3,871 | 7,428 | 28,943 | 0 |
| One record number per person (the one with most exams) | 3,850 | 7,388 | 28,827 | 116 |
| Patient aged 18 or over at first recorded exam | 3,820 | 7,332 | 28,599 | 228 |
| Exam MTD not above +5 dB (exam removed, eye kept) | 3,820 | 7,331 | 28,544 | 55 |
| Not a same-day repeat (lowest exam number kept) | 3,820 | 7,331 | 28,544 | 0 |
| Eye has 2 or more retained fields | 3,800 | 7,287 | 28,500 | 44 |
| Mean MTD of first 2 fields at or below -2 dB | 3,501 | 6,226 | 24,232 | 4,268 |
| 3 or more fields | 2,137 | 3,736 | 19,252 | 4,980 |
| Follow-up of 1 year or more | 2,053 | 3,593 | 18,748 | 504 |

**UWHVF forecast (H1, H2)**

| Rule | Patients | Eyes | Exams | Exams removed |
|:---|---:|---:|---:|---:|
| All recorded exams | 3,871 | 7,428 | 28,943 | 0 |
| One record number per person (the one with most exams) | 3,850 | 7,388 | 28,827 | 116 |
| Patient aged 18 or over at first recorded exam | 3,820 | 7,332 | 28,599 | 228 |
| Exam MTD not above +5 dB (exam removed, eye kept) | 3,820 | 7,331 | 28,544 | 55 |
| Not a same-day repeat (lowest exam number kept) | 3,820 | 7,331 | 28,544 | 0 |
| Eye has 2 or more retained fields | 3,800 | 7,287 | 28,500 | 44 |
| Mean MTD of first 2 fields at or below -2 dB | 3,501 | 6,226 | 24,232 | 4,268 |
| Landmark exists: 3 or more fields spanning 1 year or more | 2,053 | 3,593 | 18,748 | 5,484 |
| A field 1 to 3 years after the landmark | 1,075 | 1,857 | 12,143 | 6,605 |
| Exam is history or target (others unused) | 1,075 | 1,857 | 7,562 | 4,581 |

**UWHVF risk (H3)**

| Rule | Patients | Eyes | Exams | Exams removed |
|:---|---:|---:|---:|---:|
| All recorded exams | 3,871 | 7,428 | 28,943 | 0 |
| One record number per person (the one with most exams) | 3,850 | 7,388 | 28,827 | 116 |
| Patient aged 18 or over at first recorded exam | 3,820 | 7,332 | 28,599 | 228 |
| Exam MTD not above +5 dB (exam removed, eye kept) | 3,820 | 7,331 | 28,544 | 55 |
| Not a same-day repeat (lowest exam number kept) | 3,820 | 7,331 | 28,544 | 0 |
| Eye has 2 or more retained fields | 3,800 | 7,287 | 28,500 | 44 |
| Mean MTD of first 2 fields at or below -2 dB | 3,501 | 6,226 | 24,232 | 4,268 |
| 4 or more fields after the 2 baseline fields | 716 | 1,193 | 9,791 | 14,441 |
| Those later fields span 2 years or more | 661 | 1,106 | 9,217 | 574 |

**GRAPE association (E1)**

| Rule                                      | Patients | Eyes | Exams | Exams removed |
|:------------------------------------------|---------:|-----:|------:|--------------:|
| All recorded exams                        |      144 |  263 | 1,115 |             0 |
| Open-angle glaucoma                       |      139 |  254 | 1,078 |            37 |
| Baseline mean RNFL recorded               |      128 |  237 | 1,021 |            57 |
| Sensitivity cohort: mean RNFL above 60 um |      115 |  201 |   864 |           157 |

## Characteristics

| measure | UWHVF, all development exams | UWHVF, development rate cohort | GRAPE, all eyes | SYNTHETIC LEI-SFD, reliable variant |
|:---|---:|---:|---:|---:|
| patients | 2,708 | 1,423 | 144 | 114 |
| eyes | 5,193 | 2,486 | 263 | 162 |
| exams | 20,072 | 12,992 | 1,115 | 1,620 |
| patients with both eyes | 2,485 | 1,063 | 119 | 48 |
| sex F | 1,102 | 605 | 69 | 59 |
| sex M | 961 | 526 | 75 | 55 |
| sex other or not recorded | 645 | 292 | 0 | 0 |
| age at first exam (years): median | 63.90 | 64.42 | 42 |  |
| age at first exam (years): q1 | 53.55 | 54.57 | 30 |  |
| age at first exam (years): q3 | 72.37 | 72.57 | 54.25 |  |
| visits per eye: median | 3 | 4 | 4 | 10 |
| visits per eye: q1 | 2 | 3 | 3 | 10 |
| visits per eye: q3 | 5 | 6 | 5 | 10 |
| follow-up per eye (years): median | 2.38 | 4.16 | 2.34 | 4.50 |
| follow-up per eye (years): q1 | 1.09 | 2.57 | 1.75 | 4.50 |
| follow-up per eye (years): q3 | 4.94 | 7.05 | 3.29 | 4.50 |
| interval between visits (years): median | 1.03 | 1.03 | 0.62 | 0.50 |
| interval between visits (years): q1 | 0.84 | 0.87 | 0.52 | 0.50 |
| interval between visits (years): q3 | 1.43 | 1.38 | 0.95 | 0.50 |
| first mtd db: median | -4.50 | -5.13 |  | -2.26 |
| first mtd db: q1 | -7.84 | -8.74 |  | -4.07 |
| first mtd db: q3 | -2.65 | -3.32 |  | -1.16 |
| first ms db: median |  |  | 22.56 |  |
| first ms db: q1 |  |  | 18.40 |  |
| first ms db: q3 |  |  | 25.13 |  |

Sex counts under 10 would be shown as “\<10”. For GRAPE the first field
value is mean sensitivity, because the dataset has no mean deviation.

![UWHVF rate cohort. Dashed lines mark
medians.](../results/figures/uwhvf_rate_cohort.png)

![GRAPE baseline and follow-up. Orange bars mark RNFL of 60 µm or
less.](../results/figures/grape_baseline.png)

## Clustering

1,063 of the 1,423 development patients in the rate cohort contribute
both eyes, and 119 of 144 do in GRAPE. Eyes of one person are not
independent, so models and intervals must work at the patient level.

## Measurements by source

| source | measure | n | minimum | q1 | median | q3 | maximum |
|:---|:---|---:|---:|---:|---:|---:|---:|
| UWHVF development, Humphrey 24-2 | mtd_db | 20,072 | -32.9 | -8.6 | -4.6 | -2.7 | 18.1 |
| UWHVF development, Humphrey 24-2 | ms_db | 20,072 | 0.0 | 23.0 | 27.1 | 29.2 | 49.4 |
| UWHVF development, Humphrey 24-2 | psd_db | 20,072 | 0.8 | 1.8 | 2.6 | 5.9 | 16.3 |
| GRAPE, Octopus G1 | ms_db | 1,115 | 1.4 | 18.0 | 22.6 | 25.1 | 29.7 |
| GRAPE, Octopus G1 | iop_mmhg | 1,115 | 7.0 | 13.5 | 16.5 | 19.4 | 55.0 |
| GRAPE, baseline only | cct_um | 263 | 424.0 | 517.0 | 540.0 | 554.5 | 610.0 |
| GRAPE, baseline only | rnfl_mean_um | 244 | 46.0 | 68.0 | 80.0 | 92.0 | 119.0 |
| GRAPE, baseline only | rnfl_superior_um | 244 | 46.0 | 75.8 | 92.0 | 108.0 | 157.0 |
| GRAPE, baseline only | rnfl_nasal_um | 244 | 38.0 | 62.0 | 68.0 | 77.0 | 117.0 |
| GRAPE, baseline only | rnfl_inferior_um | 244 | 41.0 | 67.8 | 87.0 | 108.2 | 174.0 |
| GRAPE, baseline only | rnfl_temporal_um | 244 | 29.0 | 51.0 | 65.0 | 78.0 | 133.0 |
| SYNTHETIC LEI-SFD, reliable variant | mtd_db | 1,620 | -21.8 | -4.9 | -2.6 | -1.4 | 1.0 |
| SYNTHETIC LEI-SFD, reliable variant | ms_db | 1,620 | 7.8 | 24.5 | 26.9 | 28.3 | 31.1 |

![Each source and metric shown
separately.](../results/figures/metrics_by_source.png)

UWHVF comes from a Humphrey 24-2 grid and reports mean total deviation.
GRAPE comes from an Octopus G1 grid and reports only sensitivity. Their
decibel scales and test points differ, so the code refuses to stack
them. UWHVF mixes test strategies and does not say which was used for
each exam, so that difference cannot be adjusted for.

## Values at the measurement limit

| Source | Location values | At the limit | Missing | At the limit (%) |
|:---|---:|---:|---:|---:|
| UWHVF development | 1,043,744 | 53,743 | 0 | 5.1 |
| GRAPE | 65,785 | 2,734 | 0 | 4.2 |
| SYNTHETIC LEI-SFD, reliable variant | 84,240 | 1,393 | 0 | 1.7 |

These are stored as censored: the true sensitivity is at or below the
lowest measurable value.

## Baseline RNFL in GRAPE

| group                                             | patients | eyes | exams |
|:--------------------------------------------------|---------:|-----:|------:|
| All eyes                                          |      144 |  263 | 1,115 |
| Open-angle glaucoma                               |      139 |  254 | 1,078 |
| Angle-closure glaucoma                            |        5 |    9 |    37 |
| Baseline RNFL recorded                            |      132 |  244 | 1,052 |
| Baseline RNFL missing                             |       12 |   19 |    63 |
| RNFL at or below 60 um (possible floor)           |       27 |   38 |   169 |
| Open-angle with RNFL (E1 cohort)                  |      128 |  237 | 1,021 |
| Open-angle with RNFL above 60 um (E1 sensitivity) |      115 |  201 |   864 |

## What each dataset records

| dataset | variable     | unit                | observed | missing | status        |
|:--------|:-------------|:--------------------|---------:|--------:|:--------------|
| uwhvf   | age_years    | exam                |   28,943 |       0 | collected     |
| uwhvf   | sex          | exam                |   23,414 |   5,529 | collected     |
| uwhvf   | mtd_db       | exam                |   28,943 |       0 | collected     |
| uwhvf   | md_db        |                     |        0 |       0 | not_collected |
| uwhvf   | ms_db        | exam                |   28,943 |       0 | collected     |
| uwhvf   | psd_db       | exam                |   28,943 |       0 | collected     |
| uwhvf   | iop_mmhg     |                     |        0 |       0 | not_collected |
| uwhvf   | cct_um       |                     |        0 |       0 | not_collected |
| uwhvf   | rnfl_mean_um |                     |        0 |       0 | not_collected |
| grape   | age_years    | exam                |    1,115 |       0 | collected     |
| grape   | sex          | exam                |    1,115 |       0 | collected     |
| grape   | mtd_db       |                     |        0 |       0 | not_collected |
| grape   | md_db        |                     |        0 |       0 | not_collected |
| grape   | ms_db        | exam                |    1,115 |       0 | collected     |
| grape   | psd_db       |                     |        0 |       0 | not_collected |
| grape   | iop_mmhg     | exam                |    1,115 |       0 | collected     |
| grape   | cct_um       | eye (baseline only) |      263 |       0 | collected     |
| grape   | rnfl_mean_um | eye (baseline only) |      244 |      19 | collected     |
| lei_sfd | age_years    |                     |        0 |       0 | not_collected |
| lei_sfd | sex          | exam                |   14,580 |       0 | collected     |
| lei_sfd | mtd_db       | exam                |   14,580 |       0 | collected     |
| lei_sfd | md_db        |                     |        0 |       0 | not_collected |
| lei_sfd | ms_db        | exam                |   14,580 |       0 | collected     |
| lei_sfd | psd_db       |                     |        0 |       0 | not_collected |
| lei_sfd | iop_mmhg     |                     |        0 |       0 | not_collected |
| lei_sfd | cct_um       |                     |        0 |       0 | not_collected |
| lei_sfd | rnfl_mean_um |                     |        0 |       0 | not_collected |

“Not collected” means the dataset never has the variable. It is never
imputed. The LEI-SFD age has no stated visit, so no age per visit is
derived.

## Anomalies

These counts cover whole datasets, because they check data integrity and
describe no outcome.

| dataset | check | records | eyes | patients | action |
|:---|:---|---:|---:|---:|:---|
| uwhvf | Patient first recorded before age 18 | 228 | 56 | 30 | Patient excluded from cohorts |
| uwhvf | Patient first recorded before age 5 | 20 | 5 | 3 | Included in the row above |
| uwhvf | Exam MTD above +5 dB | 56 | 49 | 40 | Exam excluded, eye kept |
| uwhvf | Same-day repeat of the same eye | 0 | 0 | 0 | First exam kept |
| uwhvf | Exam within 7 days of the previous one | 42 | 29 | 19 | Kept as a separate exam |
| uwhvf | Sex not recorded | 5,529 | 1,734 | 914 | Kept as missing |
| uwhvf | Every location at the 0 dB limit | 11 | 11 | 10 | Kept as censored |
| uwhvf | Identical to another exam, 20 or more locations above 0 dB | 110 | 78 | 42 | Record numbers linked as one person |
| uwhvf | Identical to another exam, 1 to 19 locations above 0 dB | 4 | 2 | 2 | Kept; can happen by chance in very damaged eyes |
| uwhvf | Record number linked to another | 432 | 81 | 42 | Same side of the split |
| uwhvf | Second record number of a linked person | 116 | 40 | 21 | Excluded from cohorts |
| grape | Two eyes of a patient have different ages | 6 | 6 | 3 | Each eye keeps its recorded age |
| grape | Baseline RNFL missing | 19 | 19 | 12 | Excluded from the RNFL association |
| grape | Baseline mean RNFL at or below 60 um | 38 | 38 | 27 | Kept; sensitivity analysis |
| grape | Baseline mean RNFL at or below 57 um | 21 | 21 | 17 | Included in the row above |
| grape | IOP above 40 mmHg | 10 | 6 | 5 | Kept; plausible in glaucoma but influential |
| grape | Eye photographed on more than one camera | 152 | 152 | 83 | Images are not used |
| lei_sfd | SYNTHETIC: true sensitivity below 0 dB | 1,659 | 39 | 31 | Stored at the 0 dB limit as censored |
| lei_sfd | SYNTHETIC: age has no stated visit | 162 | 162 | 114 | No age per visit is derived |

Details are in the [data quality report](DATA_QUALITY_REPORT.md).
