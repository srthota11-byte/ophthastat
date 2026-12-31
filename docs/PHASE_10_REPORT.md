# Phase 10 report: public release 1.0.0

29 December 2026. This is the last report of the project. Numbered as in the owner's list.

## 1. Summary

OphthaStat is public. The repository can be read and cloned without signing in, the website is online at no cost, and all accepted results are the same as before the release. No new analysis was made. After the release, GitHub's free computers ran the tests again for the first time since Phase 5. They found two faults in the test setup, which are corrected. One test failed on macOS in version 1.0.0. Its cause was found and corrected on 30 December: see [hosted checks](#hosted-checks).

## 2 to 5. Where it is

| Item | Address |
|---|---|
| Release commit | The commit with the tag `v1.0.0`. The [release page](https://github.com/srthota11-byte/ophthastat/releases/tag/v1.0.0) shows its identifier, because a file cannot contain the identifier of its own commit |
| Repository | [github.com/srthota11-byte/ophthastat](https://github.com/srthota11-byte/ophthastat) |
| Website | [ophthastat.vercel.app](https://ophthastat.vercel.app) |
| Release | [releases/tag/v1.0.0](https://github.com/srthota11-byte/ophthastat/releases/tag/v1.0.0) |

## 6. Tags

| Tag | Commit | Meaning |
|---|---|---|
| `sap-v1.0` | `3eca4b5` | Frozen analysis plan. The tag was replaced once before publication, at the same commit with the same message and date, to remove the owner's personal email address |
| `confirm-v1` | `c427c136c2455bd97ddf41af4d14a38f957e1cd0` | The code of the single protected evaluation. First pushed on 29 December 2026, never moved |
| `v1.0.0` | Release commit | This software release. It is not the code of the evaluation |

## 7 and 8. Author and licenses

Suhas Thota, independent research project; undergraduate student at UC San Diego. The university did not sponsor or endorse the work. Code is under the [MIT License](../LICENSE), original documents and figures under [CC BY 4.0](../LICENSE-DOCUMENTS.md), both approved by the owner. Third-party parts and datasets keep their own licenses: [notices](../THIRD_PARTY_NOTICES.md), [audit](DEPENDENCY_LICENSE_AUDIT.md). The history is unchanged, and GitHub shows the recorded author of each commit.

## 9. Privacy

The owner approved the [audit](FINAL_PRIVACY_AUDIT.md) and the inventory on 27 December 2026. The tag was replaced and the old branch deleted before the repository became public. A copy cloned without signing in contains only no-reply addresses in commits and tags. Links to the private work session remain in commit messages, as approved; they are meant to open only for the owner.

## 10. Security

No key, password or patient-level data was found in the files, the history or the website: [audit](FINAL_SECURITY_AUDIT.md). Read at the public address: HTTPS with redirection from HTTP, `Strict-Transport-Security`, the content policy, `nosniff`, `X-Frame-Options: DENY`, `no-referrer` and the permissions policy. No page made a request to another server. The site has no cookies, analytics, forms, functions or environment variables.

## 11. Published documents

The [inventory](PUBLICATION_INVENTORY.md) lists every document with checksum, address and license. The website serves the PDF and HTML files itself and links to the rest on GitHub.

## 12. Results preserved

- 360 accepted result files, the confirmatory result, the frozen hypotheses, the patient split, the access log and the initial report have their earlier checksums.
- One protected evaluation is on record. Another is refused.
- **H1 is supported:** 0.1614 dB better than the mean of past exams and 0.8749 dB better than a line per eye, Holm p = 0.0027. Its practical size is uncertain. **H2 was not shown** (0.0080 dB, p = 0.6636). **H3 was not shown** (R² 0.045, p = 0.0814).

## 13. Automated tests

| Where | Check | Result |
|---|---|---|
| Linux computer of the project, 27 December | Python; R | 590 tests passed; 247 checks passed |
| Same | `final`, `report` and `dashboard --check` | 0 problems |
| Same, 29 December | Website unit tests; scan of the built site | 50 passed; 40 files, nothing found |

### Hosted checks

Since the repository is public, GitHub starts the jobs, free of charge.

| Job | First run, commit `88b3702` | Second run, commit `bd1953b` |
|---|---|---|
| Python, Ubuntu | 550 passed, **2 failed** | Passed (552) |
| Python, Windows | 548 passed, **the same 2 failed** | Passed (550) |
| Python, macOS | Not run: no computer became free | 551 passed, **1 failed** |
| R | Passed | Passed |
| Stan models and rehearsal on made-up data | Passed | Passed |
| Locked R packages, Windows | Passed | Passed |

The first two failures were real and had been hidden on the project's own computers. One test looks for the commits that froze the hypotheses, and the hosted copy had no history. The other expected copies of eight figures that are deliberately not in Git; it now compares their originals, which are. No result file, model or conclusion was involved.

**The failure on macOS was a fault in the code, corrected on 30 December 2026** in commit `323ba51`, and released on 31 December as [version 1.0.1](RELEASE_NOTES_v1.0.1.md). When the joint model is fitted, the search can stop just above the convergence limit because of rounding. The program then tries other starting points. In this test, on 2,000 made-up people without a link, a later start reached the same solution and met the limit, but it was discarded because its likelihood was not higher. Which start stops early depends on the processor: the failure was repeated on Linux by changing only the processor type used for the arithmetic. The program now keeps the start with the smaller gradient when the solutions are the same. The limit was not relaxed, and a new test covers the case. All six jobs pass at that commit, with 553 tests on macOS. The macOS job had to be started twice, because GitHub first had no free computer for it.

**Accepted results are unchanged, and nothing was run again.** They come from the earlier code, which the tag `v1.0.0` keeps. The correction can only affect fits stored as not converged: 66 of 75,000 in the simulations and 21 of 14,400 on LEI-SFD. Those fits were counted openly and kept in the results. If Phase 4B is run again, some of them may be counted as converged, with estimates that differ only by rounding.

Current results: [Actions](https://github.com/srthota11-byte/ophthastat/actions).

These jobs use made-up data. They do not repeat the study.

## 14. Website at its public address

| Check | Result |
|---|---|
| All 40 files compared with a build on another computer | Identical |
| Chromium at five sizes: seven pages in light and dark, menu, keyboard, filters, charts, downloads, document links, no indexing | 115 of 115 tests passed |
| Firefox 162 and WebKitGTK 2.52, shorter script at two widths | 19 of 19 steps passed in each |
| **Not tested** | Safari, real phones and tablets |

## 15. Accessibility

The automatic check (axe, WCAG 2.1 levels A and AA) found no problem on any page, size or theme, and the site can be used by keyboard. Automatic checks find only part of all problems. **No screen reader was tried**, so this is no statement of full compliance.

## 16. Speed at the public address

| Measure | Desktop | Emulated slow phone |
|---|---|---|
| JavaScript of the first page, compressed | 93 kB | 93 kB |
| Everything for the first page | 164 kB | 164 kB |
| Largest content painted | 0.2 s | 1.2 s |
| Slowest change of a filter | 24 ms | 120 ms |

Median of three loads for the paint times, from one computer: [all values](dashboard/performance-live.json). The transferred sizes are about 6% larger than in the local test, because the host compresses differently and sends more headers.

## 17. Pictures

The [pictures in this repository](dashboard/screenshots) were taken from the public address.

## 18 and 19. Cost and search engines

Vercel reports the plan **Hobby**, which costs **0 USD a month**. There is no custom domain, function, database or analytics. The site asks search engines not to list it, with a header on every file, a line in each page and a readable `robots.txt`. **That is a request and not access control:** anyone with the address can open the site, and GitHub pages may be listed.

## 20. Scientific limits

- One clinic for the main dataset, no external validation, and no recorded diagnosis or treatment there.
- The association with RNFL is suggestive and unstable. The joint model used invented data only. All treatment effects are hypothetical.
- Of 24 conclusions, 7 were robust, 10 sensitive, 5 reversed in some scenario and 2 unresolved.
- The plan was frozen inside the project and not registered externally. The report is not peer reviewed.

## 21. Engineering limits

- 37 of 362,781 compared values fell outside the limits fixed beforehand. Phases 3, 4A and 7 were not rebuilt in full on a second computer, nothing was rebuilt on macOS, and every rebuild used the same code. The project as a whole has not been independently reproduced.
- The report of 27 December says that hosted tests did not start. That was true on its date.

## 22. How to reproduce

See the [README](../README.md#run-it) and the [reproducibility audit](REPRODUCIBILITY_AUDIT.md). The protected evaluation is not repeated.

## 23. Portfolio

Entries for four roles, with public links and interview preparation: [portfolio summary](FINAL_PORTFOLIO_SUMMARY.md).

## 24. Acceptance criteria

All 20 are met: [list with evidence](ACCEPTANCE_CRITERIA.md#phase-10).

## 25. Maintenance

**Version 1.0.0 is complete, and no further phase follows.** What remains is limited to corrections of errors, security updates of packages, corrections of documents, care of the hosting, and research that the owner authorises separately. Look at the Vercel plan and the security notices of GitHub about twice a year. The first correction is [version 1.0.1](RELEASE_NOTES_v1.0.1.md); published tags are never moved: [release and rollback](RELEASE_AND_ROLLBACK.md).
