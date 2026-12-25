# Phase 1 report: data foundation

> **Correction, 25 December 2026.** Where this document says that protected data or outcomes are "unopened", "not opened" or "sealed", read: protected measurements were processed for structural verification, but protected predictive performance and confirmatory results were not examined. See the [audit](PROTECTED_DATA_AUDIT.md). The text below is unchanged.

23 December 2026. Everything here was observed in Phase 1 unless it is marked **planned**.

## 1. Summary

- The data foundation is built, and the analysis plan is frozen at version 1.0. A fresh copy of the repository downloaded the data again and reproduced every committed result file exactly on Linux. On Windows every number matched.
- **UWHVF contains repeated people.** 42 record numbers share exams and appear to be 21 people. They were linked before the split. Otherwise some would have been in both sets.
- The planned E1 analysis had an error, now corrected: a random intercept does not adjust for baseline sensitivity.
- H1 may have too little power. This depends on a quantity that can only be estimated in Phase 2.
- No outcome model was fitted. No protected outcome was opened. No confirmatory analysis was run. Nothing was made public.
- **Not finished:** restoring R packages from the lock file is untested, and the R code and report have not been run on Windows. See section 13.

## 2. Repository and commits

The working copy is the project folder in Downloads on the Windows desktop. It tracks a **private** GitHub repository, [srthota11-byte/ophthastat](https://github.com/srthota11-byte/ophthastat). The Phase 1 authorisation asked for a local repository only. The project owner approved the private one later the same day. Making it public needs separate approval.

| Commit | Content |
|---|---|
| `f9cae17` | Phase 0 baseline |
| `97f9c33` | Data foundation, tests, exploration |
| `3eca4b5` | Analysis plan 1.0, tag `sap-v1.0` |
| `656bf0c` | This report and updated registers |
| Later commits | Windows findings: fixed line endings and figure font, this update |

## 3. Sources and checksums

All 21 files matched their pinned size and SHA-256. The rest of the checksums are in [`results/provenance.json`](../results/provenance.json).

| Dataset | Version | Main file SHA-256 | Licence of the data |
|---|---|---|---|
| UWHVF | `0c07384b1345aca702f503a959d8815ff0bfa17a` | `5b6999ca0ca229a93b1aacc44bbac7f68eb28962ace0aa9ef31e7fca28fb6b0e` | BSD 3-Clause |
| GRAPE workbook | figshare 23674350 v1 | `40dcce24b54974373a60950c45cff0b530c37d2655befe36a92103b8ecbd32ae` | CC0 |
| LEI-SFD, **synthetic** | `65e41aad77ec352ef93ac317146ae7768889aa47` | `b7cc951ee8770a707243015cd874d302faaebc79eec4287e133341eae8439f89` (`true.csv`) | BSD 3-Clause |

Both BSD datasheets apply the licence to the dataset itself. Harvard-GDP, the GRAPE images and UWHVF's slope files were not downloaded.

## 4. Observed counts

| Dataset | Patients | Eyes | Exams |
|---|---|---|---|
| UWHVF | 3,871 record numbers, at most 3,850 people | 7,428 | 28,943 |
| GRAPE | 144 | 263 | 1,115 |
| LEI-SFD, **synthetic** | 114 | 162 | 1,620 in each of 9 variants |

These match the Phase 0 audit. Differences from the papers and READMEs are in the [data quality report](DATA_QUALITY_REPORT.md).

## 5. Final cohorts

| Cohort | Patients | Eyes | Exams |
|---|---|---|---|
| UWHVF rate | 2,053 | 3,593 | 18,748 |
| UWHVF forecast (H1, H2) | 1,075 | 1,857 | 7,562 |
| UWHVF risk (H3) | 661 | 1,106 | 9,217 |
| GRAPE association (E1) | 128 | 237 | 1,021 |

Cohorts overlap. All flow tables are in the [exploration report](EXPLORATION_REPORT.md#cohort-flow).

## 6. Development and protected counts

| | Development patients / eyes / exams | Protected patients / eyes / exams |
|---|---|---|
| All UWHVF | 2,708 / 5,193 / 20,072 | 1,163 / 2,235 / 8,871 |
| Rate | 1,423 / 2,486 / 12,992 | 630 / 1,107 / 5,756 |
| Forecast | 752 / 1,301 / 5,275 | 323 / 556 / 2,287 |
| Risk | 456 / 769 / 6,395 | 205 / 337 / 2,822 |

Seed 20261223. Membership hash `7cee8496f378ecd34dd71f2d2de55bc34ce51d2618e112968115359b6776637a`. GRAPE has no protected part.

A first draft of the split used record numbers alone. It was replaced when the repeated people were found, before it was committed or used for any exploration.

## 7. Data quality findings

- 21 pairs of UWHVF record numbers share exams.
- 30 patients were first recorded before age 18, including 3 before age 5.
- 56 exams have an implausible MTD above +5 dB.
- 914 UWHVF record numbers have no recorded sex.
- UWHVF mixes test strategies and does not say which was used.
- 19 of 263 GRAPE eyes have no baseline RNFL, and 38 are at or below 60 µm, near the floor.
- LEI-SFD does not include the coordinate file its README mentions.

## 8. Exclusions and anomalies

Harmonised tables keep every record. Exclusions happen only in cohort building. Each is written to a private log with its rule, and tests check that the log and the flow tables agree exactly. Implausible exams are removed one by one. Children are removed with both eyes. For repeated people, the record with more exams is kept and nothing is merged.

## 9. Leakage prevention

Protected rows are stored apart, normal loaders cannot return them, and one gate controls access. The gate has never been opened. Details, and the limits of these controls, are in [leakage prevention](LEAKAGE_PREVENTION.md).

Structural steps read all rows, but they publish only counts. One earlier exception, printing the spread of PSD and out-of-range MTD values before the split existed, is disclosed in the plan.

## 10. Changes to the analysis plan

The full log, with reasons and whether data informed each change, is in [section 17 of the plan](STATISTICAL_ANALYSIS_PLAN.md#17-amendment-log). The main ones:

1. One split for everything, by person.
2. One landmark and one target per eye, by fixed rule.
3. New patients' effects come only from their permitted history.
4. Patient-weighted loss, with paired tests at patient level.
5. H1, H2 and H3 are opened together, once, after all are frozen.
6. E1 redefined, with three estimands reported together.
7. Practical thresholds and noise ceilings labelled as pragmatic and model-based.

The plan is **not** externally preregistered.

## 11. Tests

| Environment | Suite | Run | Passed | Failed | Skipped |
|---|---|---|---|---|---|
| Linux, Python 3.13.18 | pytest | 108 | 108 | 0 | 0 |
| Linux, R 4.6.2 | testthat checks | 7 | 7 | 0 | 0 |
| Windows 11, Python 3.13.15 | pytest | 108 | 108 | 0 | 0 |
| GitHub Actions: Linux, Windows, macOS | pytest, synthetic fixtures only | 105 each | 105 each | 0 | 0 |
| GitHub Actions: Linux | testthat checks | 4 | 4 | 0 | 1 test that needs real data |

These runs are of commit `656bf0c`. The two fixes made afterwards (line endings and figure font) came with one more test. That version passes all 109 tests on Linux and on the Windows desktop.

Three of the Python tests need the downloaded data. The others use synthetic files. Faults were planted on purpose: altered files, bad ages, swapped times, duplicate exams, wrong laterality, future exams, protected rows and more. All were refused.

During development, early test runs failed because of errors in the test files, which were corrected. One reader error was found and fixed before the tests were written.

## 12. Reproduce

```
uv sync
uv run ophthastat all
uv run pytest
uv run python scripts/plan_precision.py
quarto render report/exploration.qmd --output-dir ../docs
```

Data steps take under a minute. The tests take about one more.

## 13. Computing and platforms

| Platform | Status |
|---|---|
| Linux, 4 CPU cores | Verified, including a clean copy |
| Windows 11 desktop | Python verified on real data. All result tables matched the Linux ones. Two JSON files first differed in line endings, which is fixed. The three figures show the same content but are not pixel-identical across systems, because text is placed a few pixels apart. **R and Quarto are not installed there, so the R code and the report were not run** |
| macOS | Python verified on synthetic fixtures by GitHub Actions. Not run on real data or on the project's MacBook |
| Continuous integration | Runs on every push to `main` and passes |
| `renv.lock` | Written from the working R library. **Restoring from it is not tested**, because CRAN could not be reached |

No GPU or paid service was used.

## 14. Limitations

- UWHVF has no diagnosis, treatment, pressure or test strategy.
- More repeated people may exist if their records share no exam.
- The protected split can be rebuilt from public data. It guards against accidents only.
- **H1's power is uncertain.** With 323 protected patients, power for a true 0.10 dB gain is 85% if patient-level loss differences have an SD of 0.6 dB, and 43% if the SD is 1.0 dB. These are assumed values.
- GRAPE's 128 patients allow estimation, not a prediction model.
- Repeated OCT in real patients remains untested.

## 15. Acceptance criteria

14 of 15 criteria are met. The R lock file restore is not verified. The evidence for each is in [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md).

## 16. Recommended Phase 2 (**planned, not authorised**)

1. Fit M0 to M3 and M7 on development patients, with patient-grouped cross-validation.
2. Check parameter recovery on simulated data first.
3. Estimate the SD of patient-level loss differences early, and report H1's power.
4. Report slope reliability and a noise-ceiling range.
5. Test whether visit timing follows recent worsening.

Before or during Phase 2, it would help to ask the UWHVF authors about the repeated record numbers.

## 17. Files

**Created**

- `config/`: `datasets.yaml`, `study.yaml`, `protected_access.yaml`
- `python/ophthastat/`: 13 modules
- `r/ophthastat/`: package with one access file and its tests
- `tests/python/`: 6 test files and the synthetic data generator
- `scripts/plan_precision.py`, `report/exploration.qmd`, `.github/workflows/checks.yml`
- `pyproject.toml`, `uv.lock`, `renv.lock`
- `results/`: aggregate tables, three figures, provenance and split record
- `docs/`: exploration report, data dictionary, data quality report, data sources, leakage prevention, this report

**Changed:** `README.md` and, in `docs/`, the analysis plan, architecture, roadmap, acceptance criteria, risk register, specification, dataset audit (one note) and references (one entry). The Phase 0 `audit/` folder is unchanged.
