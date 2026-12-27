# Final security and patient-data audit

Phase 10, 27 December 2026. It covers the repository at this version with its history, and the built website.

## Patient data

| Must not be present | Result | How it was checked |
|---|---|---|
| Raw datasets | None | `.gitignore` excludes `data/`; list of all files in the history; a repository test |
| Patient or eye identifiers | None | Search of tables and exported data for identifier columns; tests of the export; scan of the site |
| Slopes, forecasts or errors of single people | None | They exist only on the owner's computers, outside Git |
| Protected outcomes | None | The released files hold totals, intervals and counts. `results/split.json` holds counts and a checksum, no members |
| Fitted model files with patient effects | None | Kept outside Git |
| Figures that show single eyes | None found | Figure code was read: charts show summaries, histograms or made-up patients. The one map of real eyes by RNFL and sensitivity hides cells with fewer than 5 patients |

The study's datasets are already public and carry no direct identifiers.

## Small groups

All tables under `results/` were searched for counts below 10 that describe real people.

| Where | Smallest count | Content | Decision |
|---|---|---|---|
| `results/data_quality.csv` and the documents that quote it | 2 to 5 patients | How many records failed a plausibility check, such as first exam before age 5 or eye pressure above 40 mmHg | Keep. No other attribute of these people is given |
| `results/cohort_flow.csv`, `results/development/grape_structure.csv` | 5 patients | People with angle closure in GRAPE | Keep. The dataset's own paper describes this group |
| [DATA_QUALITY_REPORT.md](DATA_QUALITY_REPORT.md) | 1 pair of records | A difference in recorded age between two suspected copies of one person | Keep. It gives a difference and no age, sex or number |

Nobody can be identified from these counts alone, and each can be recalculated from the open files. **No table had to be suppressed.** Small counts elsewhere are numbers of exams in simulated designs.

## Keys and secrets

No key, token, password, cookie, private key or environment file was found in the current files or in the history. Four planted examples in `dashboard/scripts/scan-build.test.mjs` prove that the scanner works. No service needs a secret. `npm audit` result: see the [Phase 10 report](PHASE_10A_REPORT.md).

## The protected evaluation

| Check | Result |
|---|---|
| Authorised runs on record | Exactly one, `20261225T040452182330`: 6 log entries, one approval |
| Access log | Unchanged, SHA-256 `327601b6…a937`; each entry contains the checksum of the one before |
| Released result, 4 files | Unchanged, equal to the [closure of Phase C1](PHASE_C1_CLOSURE.md) |
| Frozen hypotheses, analysis plan, split | Unchanged since the execution commit |
| Another run | Refused. `ophthastat confirm preflight` opens nothing and reports: no approval, already opened and released once, and tag not at the current commit |
| Tag `confirm-v1` on this computer | At `c427c136c2455bd97ddf41af4d14a38f957e1cd0`, the execution commit |
| Tag `confirm-v1` on GitHub | **Missing.** It will be pushed, without moving it, after the owner's approval |

## Website

| Topic | Setting |
|---|---|
| Content Security Policy | Only files of the site itself; no frames, plugins or form targets |
| Report pages (`/documents/`) | An own policy. These single files made by Quarto need scripts inside the page, and may load nothing from anywhere |
| Other headers | `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, `Permissions-Policy` without camera, microphone, location, payment or USB |
| HTTPS | Provided by Vercel. To be checked on the real address |
| Requests to other servers | None, confirmed by a browser test on every page |
| Input | Filters only. No field takes patient data, and there is no form, account, analytics or cookie |
| Indexing | `noindex, nofollow` as a header on every file, PDF files included, and in each page of the site. `robots.txt` allows reading, because a crawler that may not read a page never sees the instruction |

**`noindex` is a request to search engines and not access control.** Anyone with the address can open the site. It also has no effect on GitHub: a public repository, with the same documents, can appear in search results.

## Limits of this audit

It was made inside the project with searches, tests and reading. No outside security test was done.
