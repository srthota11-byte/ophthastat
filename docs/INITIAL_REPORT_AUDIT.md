# Audit of the initial integrated report

> **Correction, 25 December 2026.** Where this document says that protected data or outcomes are "unopened", "not opened" or "sealed", read: protected measurements were processed for structural verification, but protected predictive performance and confirmatory results were not examined. See the [audit](PROTECTED_DATA_AUDIT.md). The text below is unchanged.

24 December 2026. This is the completion record of the reporting milestone. It covers the 15 items the owner asked for.

## 1. Executive summary

- **The [report](INITIAL_RESEARCH_REPORT.md) is finished** in Markdown, [HTML](INITIAL_RESEARCH_REPORT.html) and [PDF](INITIAL_RESEARCH_REPORT.pdf), with a two-page [brief](RESEARCH_BRIEF.md) and a [portfolio summary](PORTFOLIO_SUMMARY.md).
- **No model was refitted and no new result was produced.** The report draws only on the committed tables of Phases 1, 2, 4A and 6A.
- **Every quoted result is read from a result file** and matches it. The claims table holds 155 numbers, and the texts use 124 of them. Nothing in the finished text failed the check.
- **All 15 acceptance conditions are met.** One reference check could not be completed (section 8).
- **Quick runs can no longer overwrite validated results** in any phase.
- The protected test set is still sealed.

## 2. Phase 4A closure

| Item | Status |
|---|---|
| Completion commit | `570138126717455112ff67a0b3a96915dede8875`; results in `484f798` |
| Final CI | Passed, all 5 jobs, at both commits |
| 4A results and manifests | Unchanged since `484f798` |
| Failed original estimator | Kept in `validation_recovery.csv`: bias +0.0192, 16.5 Monte Carlo standard errors |
| SAP amendment 1 | Kept, with its date and what had been seen. It precedes the first fit to GRAPE outcomes |
| Instability and coverage | Kept: 28.6% and 89.5% singular refits; 92.4% and 93.2% coverage |
| SAP tag and split | `sap-v1.0` = `3eca4b5`; split hash `7cee8496f378…`; both unchanged |
| Protected UWHVF outcomes | Unopened |
| Repository | Private |

## 3. Commits and CI

| Commit | Content | CI |
|---|---|---|
| `dfb1e71` | Quick and development runs kept apart from production | Passed, all 5 jobs |
| `f0969c1` | Claims, evidence table, figures, templates, checks | Covered by `c3c1844` |
| `ef5c9e9` | Wording; **code that built the report** | Covered by `c3c1844` |
| `c3c1844` | **Report, results, registers. This is the completion commit** | Passed, all 5 jobs |
| Later | Records these check results in this file. No code or result changed | Not run |

## 4. Report structure

Abstract, introduction, methods, four separate results sections (A forecasting, B RNFL association, C synthetic checks, D simulated trials), discussion, one limitations table, conclusion, reproducibility, reference checks and references. There are eight figures and one consolidated evidence table.

## 5. Main scientific conclusions

1. **Forecasting, internal development data.** The nested mixed model beat a line per eye by 0.706 dB and the mean of the eye's history by only 0.096 dB, which is below the 0.10 dB reference.
2. **RNFL association.** Suggestive, model-dependent and unstable: +0.178 (+0.063 to +0.307) dB/year for 10 µm at equal true baseline, +0.140 (+0.028 to +0.252) at equal observed baseline, and inconclusive without baseline adjustment.
3. **Simulated trials.** Sizes depend strongly on measurement noise: 450 against 1,515 patients per arm. Informative dropout biases the mixed model by up to 28%.

## 6. Statistical limitations

The report's section 5 lists them. The most important are:

- no confirmatory test has been run, and H1 has low power;
- both baseline-adjusted RNFL estimates are unstable, and their intervals cover slightly too rarely;
- the noise assumptions of the forecasting model fail, and visit timing is informative;
- every trial size depends on assumed effects, noise and dropout.

## 7. Claim-to-evidence verification

| Check | Result |
|---|---|
| Every claim recomputed from its result file | 155 of 155 agree |
| Checksums of the result files used | 47 of 47 agree |
| Every claim found, in order, in the finished Markdown and HTML | No problem |
| 23 headline numbers against values typed separately from the accepted phase reports | All agree |
| Results typed by hand in the templates | None. Settings such as 0.10 dB and 80% are allowed by name, and published values only beside a citation or in the paragraph on failed reproductions |
| Altered result, altered report, altered brief | Each is detected in a test |
| PDF | Built from the same source. Ten key numbers were searched for in its text and all were found; the pages were also looked at |

Numbers in this audit and in the README were typed by hand and compared with the claims table.

## 8. Reference verification

- **Crossref:** all 70 DOIs of the project were found, and none is marked as retracted. For two dataset DOIs, the retraction status was not available.
- **PubMed:** 28 of the 30 cited papers were found, with no retraction or expression of concern. Diggle 1994 and Bates 2015 are not listed there.
- **Corrections:** one cited paper, UKGTS (Garway-Heath 2015), has a published correction. **Its text could not be opened.** The report uses that paper only for the direction of its main result.
- **Not done:** publisher pages were not opened one by one. Crossref carries the publisher's record.
- **Depth of reading** is shown for every reference. Most were read as abstracts only.

## 9. Engineering corrections

- Shortened runs write to `scratch/smoke/`, and full runs of uncommitted code to `scratch/development/`. Neither folder is in Git.
- A shortened run that asks for `production` is refused. So is a production run with uncommitted code.
- The same fault was present in Phases 2, 4A and 6A, and is fixed in all three.
- A production run of some stages no longer replaces the manifest of the full Phase 6A run.
- The recheck script had a wrong name in the Phase 6A report. This is corrected.
- **Production numbers are unchanged.** Real quick runs of Phases 4A and 6A left every checksum in `results/` and `artifacts/` the same.

## 10. Reproduction commands

```
uv run ophthastat report
quarto render report/integrated.qmd --output-dir ../docs
quarto render report/brief.qmd --output-dir ../docs
quarto render report/portfolio.qmd --output-dir ../docs
uv run ophthastat report --check
```

This takes under two minutes and needs no patient data. The commands for the underlying phases are in the [README](../README.md).

## 11. Tests

| Suite | Passed | Failed | Skipped |
|---|---|---|---|
| Python, Linux, real data present | 279 | 0 | 0 |
| R, Linux | 150 checks | 0 | 0 |

In the full Python run, 278 tests passed and one failed. The failing test refused the citation key "garwayheath2015" as a typed number. The test was corrected, and its file was run again and passed. No other code changed in between. In automated checks the Python jobs leave out tests that need real data or R, and a separate job runs those that need R. The PDF and HTML were built on Linux only.

## 12. Files

- **Report:** `docs/INITIAL_RESEARCH_REPORT.md`, `.html`, `.pdf`; `docs/RESEARCH_BRIEF.md`, `.pdf`; `docs/PORTFOLIO_SUMMARY.md`; this audit
- **Sources:** `report/integrated.qmd`, `brief.qmd`, `portfolio.qmd`, `_shared.R`, `references.bib`, `reference_checks.csv`, styles and one filter
- **Evidence:** `results/report/claims.csv`, `evidence_table.csv`, `manifest.json`, eight figures
- **Code:** `evidence.py`, `report_figures.py`; changes to `config.py`, `access.py`, `cli.py` and the phase commands
- **Tests:** `test_report.py`, `test_outputs.py`; stronger run tests for Phases 2, 4A and 6A
- **Updated:** README, architecture, roadmap (with the 13-item future research register), risk register, acceptance criteria, references

## 13. Protected test set

**Sealed.** The gate is closed, no access log exists, and the split is unchanged. A test builds and checks the report in a copy of the repository that has no data folder.

## 14. Unresolved

No blocker remains for this milestone. Open points:

- the content of the UKGTS correction;
- the author's name, which the report leaves out until the owner chooses how to be named;
- a licence for the code, needed only for a public release;
- a real-data run on the MacBook, deferred since Phase 2.

## 15. Recommended Phase 3 scope

**Not started. It needs separate authorisation.**

1. **Timing test first.** Fit M3 in Stan on synthetic data and then on development patients. If the full run would take more than 12 hours, use the subset rule in the risk register.
2. **M3 in Stan against `lme4`.** Means and variances should agree. Do this before any extension.
3. **M4, skewed slopes,** because normal slopes understate fast decline. This is the model H2 needs.
4. **M5, noise that depends on level,** with a learning term, as planned. Heavy tails and a visit effect shared by both eyes are extensions that the Phase 2 checks suggest. They need a logged entry before use.
5. **Checks:** prior and posterior predictive checks, simulation-based calibration, and recovery on synthetic data before real outcomes.
6. **RNFL model, secondary.** Refit the GRAPE model with weakly informative priors, to see whether the instability comes from small variances. Label it exploratory, and report it beside the frequentist estimates whatever it shows.
7. **Stop** with the H1 and H2 specifications frozen. Do not open the protected set.
