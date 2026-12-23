# Data quality report

Phase 1, 23 December 2026. Counts come from `results/data_quality.csv`, `results/counts.csv` and the raw files. **No value was changed or deleted in the harmonised tables.** Exclusions happen only when cohorts are built, and each one is logged.

## Main finding: some people appear twice in UWHVF

42 record numbers share at least one exam with another number: the same 52 sensitivities, location by location. They form 21 pairs.

- In 55 matches, 20 or more of the 52 locations are above 0 dB. Such a match cannot plausibly be chance.
- In all but one pair, the two record numbers give almost the same age at the shared exam, within 0.3 years. In 19 pairs, one number has a recorded sex and the other has none.
- One pair agrees on sex and exams but differs in age by a constant 18.8 years, which suggests a wrong birth date in one record.

**Why it matters.** With a plain split by record number, some of these people would have been in both the development and protected sets.

**What was done**

1. Linked numbers count as one person and always go to the same side of the split.
2. Cohorts keep the number with more exams. The other 21 numbers (40 eyes, 116 exams) are excluded and logged.
3. The records were *not* merged, because that would mean inventing a joint timeline.
4. A test confirms that no such exam appears on both sides.

**What remains unknown.** People whose two numbers share no exam cannot be found. This finding comes from this project's own check. It was not seen in the dataset's documentation, and the authors have not confirmed it.

The link rule uses exam identity only. It has no privacy purpose and links nobody to outside data.

## Counts against published descriptions

The verified raw-file counts are used throughout.

| Source | Says | Raw files | Used |
|---|---|---|---|
| UWHVF paper, abstract | 7,248 eyes | 7,428 | 7,428, probably a misprint in the paper |
| UWHVF README, later section | 26,353 fields, 3,895 patients, 7,463 eyes | 28,943 / 3,871 / 7,428 | Raw files, which match the README's header |
| LEI-SFD datasheet | 118 people | 114 | 114 |
| LEI-SFD README | Coordinate file `xys.csv` | Absent | Location order marked as unconfirmed |
| GRAPE | 263 eyes, 144 patients | 263 eyes, 144 patients, 1,115 visits | Same |

## Anomalies and what was done

| Dataset | Anomaly | Records | Patients | Action |
|---|---|---|---|---|
| UWHVF | First recorded before age 18 (3 before age 5) | 228 exams | 30 | Patient excluded from cohorts |
| UWHVF | MTD above +5 dB (highest 18.1) | 56 exams | 40 | Exam excluded, eye kept; sensitivity R5 keeps them |
| UWHVF | Every location at 0 dB | 11 exams | 10 | Kept as censored |
| UWHVF | Exam within 7 days of the last | 42 exams | 19 | Kept as separate exams; none on the same day |
| UWHVF | Identical exams with 1 to 19 locations above 0 dB | 4 exams | 2 | Kept; possible by chance in very damaged eyes |
| UWHVF | Sex missing | 5,529 exams | 914 | Kept as missing |
| UWHVF | Raw sensitivities present at the blind spot | Every exam | All | Stored as `blind_spot` with no value |
| GRAPE | The two eyes have ages a year apart | 6 eyes | 3 | Each keeps its recorded age |
| GRAPE | Baseline RNFL missing | 19 eyes | 12 | Excluded from E1 only |
| GRAPE | Mean RNFL 60 µm or less | 38 eyes | 27 | Kept; excluded in a sensitivity analysis |
| GRAPE | IOP above 40 mmHg (highest 55) | 10 visits | 5 | Kept as plausible; may be influential |
| GRAPE | More than one fundus camera | 152 eyes | 83 | No effect; images are not used |
| LEI-SFD, **synthetic** | True sensitivity below 0 dB | 1,659 values | 31 | Stored as censored at 0 dB |
| LEI-SFD, **synthetic** | Age has no stated visit | 162 eyes | 114 | No age per visit derived |

## Checks that passed

Unique keys, column types, one patient per eye, one sex per patient, right and left codes, time in order, first exam at year 0, plausible ranges, blind-spot positions, exams per eye against the source's own total, and summary values against their point values (MS and MTD, within 0.000001 dB).

## Problems that cannot be fixed

- UWHVF mixes test strategies without saying which exam used which. Part of the change between exams may be a change of strategy.
- UWHVF has no reliability indices, diagnosis or treatment.
- A UWHVF sensitivity of 0 may mean "0 dB seen" or "not seen". Both are treated as censored.
- GRAPE records age in whole years.
