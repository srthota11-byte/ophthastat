# Phase 10A report: preparation of the public release

27 December 2026. **Everything is ready for the release of version 1.0.0, and nothing is public.** The repository is private, the website is not deployed, and no tag was changed. The owner's approval of the [privacy findings](FINAL_PRIVACY_AUDIT.md), the [inventory](PUBLICATION_INVENTORY.md) and the license for documents comes next.

## 1. What the owner decides

| Question | Recommendation |
|---|---|
| Publish the inventory with the original history? | Yes. A clean copy would lose the proof that plan, frozen models, one run and result came in this order |
| Replace the tag `sap-v1.0`, which shows the owner's personal email address? | Yes, at the same commit with the same message and date |
| Delete the old branch `phase2-r-environment`? | Yes. `main` holds the finished work |
| CC BY 4.0 for documents and figures? | Yes. It allows reuse with credit. Without it, all rights stay reserved |

The owner should also know that **GitHub shows "Claude" as the author of all commits**, that nearly every commit message contains a link to the private work session, and that one accepted audit has a section about the AI assistant. The sharing setting of that session should be checked before the release.

## 2. What was done

| Area | Result |
|---|---|
| Phase 8 | [Closed](PHASE_8_CLOSURE.md) |
| Attribution | Suhas Thota in README, website, report, brief, supplement, portfolio, citation and PDF metadata, with a statement that the university did not sponsor or endorse the work |
| Licenses | [MIT](../LICENSE) for code, [CC BY 4.0](../LICENSE-DOCUMENTS.md) prepared for documents, [notices](../THIRD_PARTY_NOTICES.md), [audit of 33 Python, 77 R and all website packages](DEPENDENCY_LICENSE_AUDIT.md) |
| Citation | [CITATION.cff](../CITATION.cff), valid for schema 1.2.0. The release date is a placeholder until the day of publication |
| Reporting | [TRIPOD+AI and ADEMP](REPORTING_CHECKLIST.md). Main gaps: table of participant characteristics, comparison of the two groups, fairness, and statements on ethics, funding and conflicts of interest |
| Website | Plain introduction, short explanations of the methods, author and license in the footer, document links, own policy for report pages, `Permissions-Policy`, `robots.txt`, page for wrong addresses |
| README | Shortened; the list of all documents moved to the [index](INDEX.md) |
| Release | [Checklist](RELEASE_CHECKLIST.md), [rollback plan](RELEASE_AND_ROLLBACK.md), [notes](RELEASE_NOTES_v1.0.0.md), [changelog](../CHANGELOG.md) |

## 3. Results did not change

- No model was fitted, no simulation was run and no protected table was opened.
- All 360 accepted files in `results/`, the confirmatory result, the access log and the initial report have their earlier checksums.
- Eight final documents were rendered or written again. The comparison with the earlier versions shows changes in author, disclaimer, links and license note only, and in the portfolio summary some added bullets. All 411 claims were verified against their sources.
- H1 is supported with uncertain practical size. H2 and H3 were not shown.
- `ophthastat confirm preflight` refuses another run and leaves the log as it was.

## 4. Tests

One Linux computer, 27 December 2026.

| Check | Result |
|---|---|
| Python tests | 590 passed, none failed or skipped, in three groups |
| R tests | 247 checks passed, none failed |
| `ophthastat final --check`, `report --check`, `dashboard --check` | 0 problems |
| Website: unit tests | 50 passed |
| Website: browser tests in Chromium, five emulated sizes | 115 passed |
| Firefox 162 and WebKitGTK 2.52, shorter script | Passed: [details](dashboard/TESTING.md#other-browsers) |
| Accessibility (axe, WCAG 2.1 A and AA) | No problem found on any page. Automated checks find only part of all problems |
| Scan of the finished site | 40 files, nothing found |
| Known vulnerabilities in website packages (`npm audit`) | 0 |

**Not tested:** Safari, real phones, screen readers, macOS, the live host.

## 5. Speed of the website

| Measure | Phase 8 | Now |
|---|---|---|
| JavaScript for the first page, compressed | 89 kB | 90 kB |
| Everything for the first page | 154 kB | 155 kB |
| Largest content painted, emulated phone | 1.2 s | 1.2 s |
| Slowest filter change, emulated phone | 267 ms | 133 ms; the values vary between runs, and the program is the same |

## 6. GitHub Actions

The last run, for commit `d05be65`, is marked as failed. **No job started**: GitHub reports that recent payments failed or the spending limit must be raised. This is missing infrastructure and not a failed test. The jobs correspond to the local checks in section 4, on Linux only; the hosted Windows jobs have no local equivalent for this version. Nothing was bought or changed. Public repositories have free standard runners, but whether jobs start for this account can be seen only after publication. The README shows no badge.

## 7. Hosting

The owner's Vercel account is on the free Hobby plan. Its terms allow personal, non-commercial use. The planned cost is 0 USD a month, without functions, databases, analytics or a custom domain. The plan and cost will be checked again after deployment.

## 8. Remaining blockers

1. The owner's approval.
2. The tag `confirm-v1` is not on GitHub yet. It will be pushed to its original commit `c427c13`.

Limits of the study itself, such as one clinic, no external validation, 37 values outside the tolerances and three phases not rebuilt in full elsewhere, stay visible in the README, the report and the website. They do not block a release that states them.
