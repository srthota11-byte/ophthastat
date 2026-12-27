# Audit of the final report and completion of Phase 9

27 December 2026. **Phase 9 is ready for the owner's review.** It reports and checks earlier results; it adds no analysis. The phase authorization asked for the 16 sections below.

## 1. Executive summary

- **The final report is written,** with a supplement, a two-page brief, four portfolio versions and a new README. All evidence types are kept apart.
- **The confirmatory results are unchanged.** H1 is supported with uncertain practical size. H2 and H3 are not shown.
- **271 results are quoted, and each is inserted by program** from a committed file. The checks find no mismatch.
- **All 52 references match a record.** Three published corrections could not be opened.
- **A second physical machine rebuilt the study's data, split and cohorts exactly, and Phases 2, 4B and 6A within the limits fixed beforehand, except for 37 cells of simulated data. The Bayesian models, the RNFL analysis and the robustness phase were not rebuilt there in full.**
- **Hosted checks still do not run,** because GitHub starts no job on this account.
- **The repository is not ready to be public.** Six points are open, mainly the license and the author's name.

## 2. Completion commit

The commit named *Complete Phase 9: final report, audits and reproduction results*. Its number is given in [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md#phase-9) by the commit after it, because a file cannot contain the number of its own commit.

## 3. Structure of the manuscript

*Longitudinal Visual Field Modeling and Ophthalmic Clinical Trial Design: A Hierarchical Statistical Analysis, Confirmatory Evaluation, and Simulation Study*, 20 pages as PDF.

| Section | Content | Evidence |
|---|---|---|
| Abstract | Background, objectives, methods, principal results, conclusions | Each result labelled |
| 1 | Introduction and four questions | Literature |
| 2 | Methods, 18 parts with equations | |
| 3 | Visual fields: forecasting, Bayesian agreement, noise, reliability | Real, development, not confirmatory |
| 4 | **The protected evaluation of H1, H2 and H3** | Real, confirmatory |
| 5 | Baseline RNFL in GRAPE: three estimands and their sensitivity | Real, observational |
| 6 | Methods against known answers, with failures | Synthetic |
| 7 | Joint model of fields and scans | Synthetic |
| 8 | Trial size, enrichment, dropout, multiple endpoints | Simulated, hypothetical effects |
| 9 | Robustness of 24 conclusions | Mixed, labelled |
| 10 to 12 | Discussion, 21 limitations, conclusions | |

## 4. Files

| File | Source |
|---|---|
| [`FINAL_RESEARCH_REPORT.md`](FINAL_RESEARCH_REPORT.md), [`.html`](FINAL_RESEARCH_REPORT.html), [`.pdf`](FINAL_RESEARCH_REPORT.pdf) | `report/final_report.qmd` |
| [`SCIENTIFIC_SUPPLEMENT.md`](SCIENTIFIC_SUPPLEMENT.md) | `report/final_supplement.qmd` |
| [`FINAL_RESEARCH_BRIEF.md`](FINAL_RESEARCH_BRIEF.md), [`.pdf`](FINAL_RESEARCH_BRIEF.pdf) | `report/final_brief.qmd` |
| [`FINAL_PORTFOLIO_SUMMARY.md`](FINAL_PORTFOLIO_SUMMARY.md) | `report/final_portfolio.qmd` |
| [`README.md`](../README.md) | `report/README.template.md` |
| [`CLAIM_EVIDENCE_REGISTER.md`](CLAIM_EVIDENCE_REGISTER.md), [`claims.csv`](../results/final/claims.csv), [`manifest.json`](../results/final/manifest.json) | `python/ophthastat/final_claims.py`, `final_report.py` |
| [`REPRODUCIBILITY_AUDIT.md`](REPRODUCIBILITY_AUDIT.md) | Written by hand; comparisons by `reproduce.py` |
| [`PUBLIC_RELEASE_READINESS.md`](PUBLIC_RELEASE_READINESS.md), [`CITATION.cff.draft`](drafts/CITATION.cff.draft) | Written by hand |

The [initial report](INITIAL_RESEARCH_REPORT.md) and its brief and portfolio are unchanged.

## 5. Figures

All are drawn by `final_figures.py` from committed tables, and each names its evidence type.

| # | Figure | Evidence |
|---|---|---|
| 1 | Study workflow and cohorts | Design; all types |
| 2 | Forecasting performance | Real, development |
| 3 | Confirmatory results | Real, protected |
| 4 | RNFL association and its sensitivity | Real, observational |
| 5 | Trial size, power and schedule | Simulated |
| 6 | Enrichment and screening burden | Simulated |
| 7 | Informative dropout | Simulated |
| 8 | Robustness of 24 conclusions | All types |
| S1 | Bayesian calibration | Synthetic; coverage from real development data |
| S2 | Methods against known answers | Synthetic |
| S3 | Joint model of fields and scans | Synthetic |

## 6. Numerical claims

- **411 claims are defined and 271 are quoted.** The [register](CLAIM_EVIDENCE_REGISTER.md) gives each one's source file, row or JSON key, stored value, shown value, evidence type, cohort, unit and reading.
- **All 411 were recomputed and correctly rounded.** `ophthastat final --check` also compares 105 result files with their checksums and looks for each number in the finished text: 0 problems.
- **The numbers in the owner's request agree** with the committed confirmatory file to four decimals. A test holds them typed by hand.
- **Typed numbers** are limited to settings, nominal levels and published values.

**Problems found while writing, and corrected in the text, never in a result:**

| Problem | Correction |
|---|---|
| A draft said that the partition was made within strata | It was a seeded random ranking of people, about 30% protected |
| A draft gave the entry rule as an average over all exams | It is the average of the first two exams |
| The dropout table of the supplement used first runs where a larger recheck exists | It uses the 40,000-trial rechecks, as the report does |
| The old README told users to restore R packages without installing `renv` | Found on the Windows computer; corrected |

## 7. References

| Depth of reading | Works |
|---|---|
| Methods and results read in full | 7 |
| Full text through an automatic summary | 5 |
| **Abstract only** | **30** |
| Bibliographic record only (standard statistical methods) | 9 |
| Landing page only (FDA guidance) | 1 |

- 49 of 52 match a Crossref record by DOI, in title, authors, journal and year. One is an arXiv record. Holm 1979 and the FDA guidance have no DOI.
- **No retraction notice was found.**
- **Unresolved:** the text of three published corrections, to Garway-Heath 2015 (UKGTS), Barnett 2005, and Wu and Bailey 1989. The report uses each only for a general statement.
- Five works listed in a draft were removed because nothing cited them.
- The [table of checks](../report/final_reference_checks.csv) says what each work supports. The report claims no novelty; its literature search was targeted, not systematic.

## 8. Independent machine

| Rebuilt in full | Second Linux clone | Windows 11 desktop, second physical machine |
|---|---|---|
| Data, split, cohorts | Exact | Exact |
| Phase 2, real patients | Exact | All tables from real patients agree; 13 of 9,493 cells outside, all from simulated data |
| Phase 4B, synthetic | Exact | 24 of 129,102 cells outside |
| Phase 5, risk model | Exact | Running when this was written |
| Phase 6A, simulator | Not rebuilt | All 18 tables agree |
| Phase 6B, enrichment | Not rebuilt | Running when this was written |
| Phases 3, 4A, 7 | Not rebuilt in full | Not rebuilt in full; shortened tests pass, except that Phase 7's test on real data was skipped |
| Protected evaluation | Never rebuilt | Never rebuilt; rehearsal on made-up data passes 31 of 31 scenarios |

Details, levels and gaps: [reproducibility audit](REPRODUCIBILITY_AUDIT.md).

## 9. Hosted checks (GitHub Actions)

**No job has run for any commit since Phase 5, so no hosted result is claimed.** For each of the six jobs GitHub reports: "The job was not started because recent account payments have failed or your spending limit needs to be increased." Each job shows zero steps. No purchase was made and no setting was changed.

| Hosted job | Local equivalent | Still unverified |
|---|---|---|
| `python (ubuntu-latest)` | Same commands on Linux, and in a fresh clone | The hosted image |
| `python (windows-latest)` | Same commands on Windows 11 | The hosted image |
| `python (macos-latest)` | **None** | **All of macOS** |
| `r` (newest package versions) | Same tests with the locked versions only | Newest versions |
| `locked_r` (Windows) | Package restore and R tests on Windows 11 | The hosted image |
| `stan` | Same tests on Linux, and on Windows 11 | The hosted image |

To resume: settle the billing under *Settings, Billing and plans*, then rerun the last workflow. That is the owner's decision.

## 10. Tests

| Where | Passed | Failed | Skipped |
|---|---|---|---|
| Linux, final code: Python without R | 537 | 0 | 0 |
| Linux, final code: end to end with R and CmdStan | 32 | 0 | 0 |
| Linux: R package | 247 | 0 | 0 |
| Windows, commit `0ea4501`: Python without R, before data were present | 506 | 0 | 6 |
| Windows: end to end with R | 25 | 0 | 7, all run later with CmdStan and passed |
| Windows: tests on real data | 2 | 0 | 1 |
| Windows: R package | 247 | 0 | 0 |
| macOS | | | **Not run** |
| GitHub Actions | | | **Not run**, no job started |

`final --check`, `report --check` and `ruff` report no problem. The 23 tests of the final documents were written after the Windows clone was made and ran on Linux only.

## 11. Remaining scientific limitations

The report lists 21 in its section 11. The most important:

- **One clinic**, with no recorded diagnosis or treatment, and no external validation.
- **Only people who returned** can be scored. The gain over the historical mean could vanish if unrecorded visits had matched the past mean.
- **RNFL was measured once** per eye, in 128 people, and the model is unstable.
- **Every treatment effect is assumed.** No estimator was safe under every dropout pattern.
- **Low power** for H1 at the smallest useful size and for H3.
- **No expert has reviewed the work.**

**Changes and departures from the plan**

| Phase | Change |
|---|---|
| 4A | The only amendment: the RNFL estimator, replaced after it failed on synthetic data and before real fits |
| 3 | Own Stan programs in place of `brms`; M5 trained on fewer patients. M5 failed calibration and M6 was not feasible |
| 6B | The count of screening fields was corrected from one to two after the results were seen; both counts are kept |
| 7 | Two planned checks of H2 were not possible; weighting for visit timing failed its validation; checks on protected patients were deferred |
| All | Post hoc analyses are labelled. The plan is internal and was not registered externally |

The TRIPOD+AI checklist, named in an early plan, was not filled in.

## 12. Remaining limits of reproducibility

- **macOS is untested.**
- **Phase 3 (Bayesian, 11.5 hours), Phase 4A and Phase 7** were rebuilt in full on no other machine. Their shortened tests show that the code runs, not that the results are the same. Phase 7 also depends on files of Phase 3 that are kept outside Git.
- **Some counts of simulated fits differ slightly between Linux and Windows,** probably at convergence limits. The cause was not tested.
- **No hosted check** has confirmed the code since Phase 5 began.
- **The protected evaluation** ran once and was not repeated. Its files are unchanged by checksum.
- **Documents were rendered on Linux only.**
- **All rebuilds used the same code,** so they cannot reveal an error in it.

## 13. Blockers of a public release

1. No license for the code (recommended: MIT, with CC BY 4.0 for documents).
2. No author name or affiliation.
3. The owner's first name and account name are in files and history.
4. Hosted checks have not run.
5. The tag of the protected run is not on GitHub.
6. No expert has read the manuscript.

Details: [readiness for a public release](PUBLIC_RELEASE_READINESS.md). No patient-level data and no credentials were found.

## 14. Recommended scope of a dashboard (not authorized, not started)

A **static viewer of finished results**, only if a named audience needs it:

- Four pages: confirmatory results, forecasting, trial scenarios, robustness register.
- It reads the committed summary tables and shows the evidence type on every page.
- Trial scenarios can be picked only from those already simulated.
- **No patient input, no upload, no individual forecast, no new calculation.**
- Free static hosting, and only after the points in section 13.

The brief and report already serve recruiters, so this has low priority.

## 15. Acceptance criteria

All 15 criteria of the request are met; see [criteria 9.5 to 9.19](ACCEPTANCE_CRITERIA.md#phase-9). Two criteria from the original plan are partly met: a full rebuild on a second machine, and the TRIPOD+AI checklist.

## 16. Commands

```
git clone https://github.com/srthota11-byte/ophthastat.git
cd ophthastat
uv sync --locked
uv run ophthastat all                      # data, split, cohorts
uv run pytest -m "not needs_r"             # tests without R
Rscript -e "install.packages('renv', repos = 'https://cloud.r-project.org')"
Rscript -e "renv::restore(prompt = FALSE)"
uv run pytest -m needs_r                   # tests with R; some also need CmdStan 2.39.0
uv run ophthastat phase2                   # then phase3, phase4a, phase4b, phase5, phase6a, phase6b, phase7
uv run python -m ophthastat.reproduce --reference FOLDER_WITH_ACCEPTED_RESULTS --out OUTPUT --only phase2/

uv run ophthastat final                    # claims, figures, manifest
quarto render report/final_report.qmd --output-dir ../docs       # also final_supplement, final_brief, final_portfolio
uv run ophthastat final --finish           # README and register
uv run ophthastat final --check
uv run ophthastat report --check           # the initial report
```

The protected evaluation has no command here on purpose. `uv run ophthastat confirm rehearse` runs it on made-up data, and `confirm preflight` shows that the gate refuses.
