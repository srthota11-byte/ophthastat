# Phase 8 report: a website of the finished results

27 December 2026. **The dashboard presents accepted aggregate results. No model was fitted, no simulation was run and no patient data were opened for it.** Rules: [specification](DASHBOARD_SPECIFICATION.md), committed before the site was built.

## 1. Executive summary

**The website is finished, tested and private.** It has seven pages that show what the study asked, what the protected test decided, what failed, and how far the results were reproduced. It runs as plain files on any static host. Nothing was deployed.

- **Decisions as released.** H1 is supported with uncertain practical size; H2 and H3 were not shown. The home page opens with these results and their intervals.
- **Only what exists.** The trial explorer holds the 577 combinations of design and analysis that were simulated. It estimates nothing between them.
- **Failures stay in view.** Failed models, inflated false-positive rates, all 24 conclusions with their labels, and the 37 values outside tolerance are on the pages.
- **All 15 acceptance criteria are met** ([list](ACCEPTANCE_CRITERIA.md#phase-8)). The checks ran on one Linux computer with Chromium. Real phones, other browsers and screen readers were not tested.

## 2. Completion commit

Private repository [srthota11-byte/ophthastat](https://github.com/srthota11-byte/ophthastat), branch `main`.

| Commit | Content |
|---|---|
| `cb6de74` | Phase 9 closed; specification of the dashboard, before it was built |
| `7e12b26` | Site, data export and tests |
| `90c53fb`, `3a2e5f5` | Documentation and updated plans; README. **`3a2e5f5` is the completion commit**; the commit after it only fills in this section and the test count |

**GitHub Actions ran no test.** All six jobs for `3a2e5f5` were marked failed within seconds, with the message that recent account payments have failed or the spending limit needs to be increased. No billing setting was touched, and no hosted result is claimed.

## 3. Architecture

```
accepted result files  ->  ophthastat dashboard  ->  dashboard/public/data/*.json  ->  Vite  ->  static files
      checksummed             allow-list                 committed, manifest                     not committed
```

- **No backend, account, database, key, language model or GPU.** The browser loads only files of the site itself, which a test confirms.
- **Separate folder.** Everything is in [`dashboard/`](../dashboard/README.md). The Python and R code gained one command, one module and one settings file; nothing else changed.
- **Pages and their data load when opened.** The largest tables, the trial designs, load only with the trial explorer.

## 4. Technology

React 19, TypeScript 7 and Vite 8. Charts are drawn as SVG with the scales and axes of visx. Tests use Vitest, Testing Library, Playwright and axe. All versions are locked in `package-lock.json`, and all packages are free. The specification planned a library for page addresses; a short file of own code replaced it.

## 5. Pages

| Page | What it shows |
|---|---|
| Overview | Question, notice, the three decisions with intervals and useful sizes, six other findings with their evidence type, datasets, method, reproduction, the manuscript and the brief |
| Forecasting | The protected test. Then, separately, development results: mean absolute error, RMSE, CRPS and coverage, frequentist beside Bayesian fits, failed models, and what measurement noise allows. M0 is called the mean of the eye's earlier exams |
| Retinal biomarker | The three RNFL estimates, their Bayesian versions, Phase 7 checks, one eye per person, limits of covariance and of a single scan. The synthetic joint model has its own section |
| Trial explorer | Eleven filters, a list of designs, and one design in detail: patients, screening, exams, duration, power, bias, Type I error, coverage and simulation error. Then dropout failures and the corrected screening count |
| Robustness | All 24 conclusions with search and filters, each with its estimate, checks, limits and report |
| Methods | Data, cohorts, split, models, validation, correction for several tests, sealing, claims, reproduction |
| Documents | Index of 21 documents with formats, sizes and checksums |

Every section and chart carries one of seven evidence labels, in words and with a symbol. Filled symbols mean real patients; hollow ones mean invented data.

## 6. Where the data come from

Twelve data files are written from an allow-list of 42 source files. `manifest.json` holds the checksum of every source and output. Details: [provenance](dashboard/DATA_PROVENANCE.md).

## 7. Consistency of the numbers

| Check | Result |
|---|---|
| Export repeated in memory and compared byte for byte | Identical |
| H1, H2 and H3 against the released record | Identical, full precision; the page shows the same four decimals |
| 69 quoted numbers against the claim file of Phase 9 | Identical |
| Development performance against Phases 2 and 3 | Identical |
| Conclusions | 24: 7 robust, 10 sensitive, 5 reversed, 2 unresolved |
| Values outside tolerance | 37, shown |
| Typed numbers in the text of the pages | Only definitions and design settings on a fixed list |
| Downloaded tables | Hold the source values, not the rounded ones |

## 8. Screenshots

Sixteen pictures are in [`docs/dashboard/screenshots/`](dashboard/screenshots): all pages at 1440 × 900 and 390 × 844, and two in the dark theme.

| Desktop | Phone |
|---|---|
| ![Overview on a desktop](dashboard/screenshots/overview-desktop.png) | <img src="dashboard/screenshots/overview-phone.png" alt="Overview on a phone" width="260"> |
| ![Trial explorer on a desktop](dashboard/screenshots/trials-desktop.png) | <img src="dashboard/screenshots/trials-phone.png" alt="Trial explorer on a phone" width="260"> |

## 9. Tests

| Suite | Result |
|---|---|
| Vitest | 50 passed |
| Playwright, 21 tests at each of five sizes | 105 passed |
| Python: export and unchanged results | 23 passed |
| Python: the whole test suite | 588 passed, on made-up data and committed files |

Sizes: 1440 × 900, 1024 × 768, 768 × 1024, 390 × 844 and 360 × 740. The first browser run found two accessibility faults, which were corrected. Coverage by requirement: [testing](dashboard/TESTING.md).

## 10. Accessibility

axe finds no problem under WCAG 2.1 AA on any page, in both themes, at all five sizes. The site works by keyboard, and each chart has a description and a table. **Automatic checks find only part of the problems, and nobody has tried the site with a screen reader.**

## 11. Performance

| Measure | Target | Result |
|---|---|---|
| Compressed JavaScript, first page | 150 kB | 89 kB |
| Everything, first page | 300 kB | 154 kB |
| Largest content painted, desktop and emulated phone | none set | 0.1 s and 1.2 s |
| Filter change, emulated phone | 200 ms | Median 139 ms; **slowest 267 ms, target missed** |

The whole build is about 1.3 MB before compression. Method and further numbers: [testing](dashboard/TESTING.md#size-and-speed).

## 12. Privacy

- The export cannot open `data/`, `artifacts/`, `scratch/` or any file not on its list. Tests try it.
- No exported field identifies a person or an eye, and none holds an individual prediction or slope.
- A scan of the 32 built files found no key, email address, local path or patient-level field. The scan has its own tests with planted problems.
- The site has no tracking, no form for patient data and no request to other servers.
- It does not name the owner. The document list holds file paths without the repository's address.

## 13. Earlier results

- All 360 files in `results/`, the final documents and the access log match the checksums recorded at the closure of Phase 9.
- The protected evaluation was not rerun. The access log still holds one granted entry.
- The final report, supplement, brief, portfolio, claim register and initial report were not changed.

## 14. Prepared for hosting, not active

[Deployment](dashboard/DEPLOYMENT.md) covers Vercel and GitHub Pages, both free for this use at the time of writing. Automatic deployment is off in `vercel.json`, and the Pages workflow lies where GitHub ignores it. **Vercel is recommended**, because Pages needs a public repository on the free plan and a working GitHub Actions. Document links stay off until a build setting turns them on.

## 15. Remaining limits

- Only Chromium was used, with emulated phones. Safari and Firefox are untested.
- The hosting settings have never run at a host. The security headers were tested locally.
- The slowest filter change misses its target on a slowed processor.
- The site shows numbers as the study produced them, with all its limits: one clinic, no external validation, simulated trials that rest on assumptions.
- The text has not been read by an expert or by its intended readers.
- **The full project has not been independently reproduced.** The website adds no evidence on that.

## 16. What blocks a public release

Unchanged from the [release audit](PUBLIC_RELEASE_READINESS.md): no license for the code, no author name, the owner's first name and account name in files and history, no hosted checks since Phase 5, the tag `confirm-v1` missing on GitHub, and no expert review. For the website, the owner also decides where to host it, whether search engines may list it, and when the documents may be linked.

## 17. Commands

From the main folder:

```
uv sync --locked
uv run ophthastat dashboard --check
uv run pytest tests/python/test_dashboard_export.py tests/python/test_results_unchanged.py
```

In `dashboard/`, with Node 22.12 or later:

```
npm ci
npm run dev                          # http://127.0.0.1:5173
npm test
npm run build
npm run scan
npm run preview                      # http://127.0.0.1:4173
npx playwright install chromium      # once
npm run e2e -- --trace off
npm run measure
```
