# How the dashboard was tested

All checks ran on 27 December 2026 on one Linux computer, with Node 22.24 and Chromium. **No hosted check ran**, and Firefox, Safari, real phones and screen readers were not tested.

## Results

| Check | Command | Result |
|---|---|---|
| Production build with type check | `npm run build` | Passed |
| Numbers, units, intervals, filters, warnings, decisions, counts | `npm test` | 50 tests passed |
| Browser tests, five screen sizes | `npm run e2e -- --trace off` | 105 passed: 21 at each size |
| Scan of the finished site | `npm run scan` | 32 files, nothing found |
| Export and unchanged results | `uv run pytest tests/python/test_dashboard_export.py tests/python/test_results_unchanged.py` | 23 passed |
| Known vulnerabilities in packages | `npm audit` | 0 |

The first full browser run failed 70 of 105 tests. Two faults caused all of them: the color of the label for invented data had too little contrast, and the menu bar lay outside a page landmark. Both were corrected, and all 70 passed afterwards.

## Screen sizes

| Name | Width × height |
|---|---|
| Desktop | 1440 × 900 |
| Laptop | 1024 × 768 |
| Tablet | 768 × 1024 |
| Phone | 390 × 844 |
| Small phone | 360 × 740 |

These are emulated in Chromium. At each size, every page is opened in the light and the dark theme. The test fails if anything reaches beyond the screen, except tables that scroll inside their own box.

## What is covered

| Requirement | Where |
|---|---|
| Export equals its sources; same bytes every time; checksums; allow-list | `test_dashboard_export.py` |
| No patient-level field, identifier or unlisted file | `test_dashboard_export.py`, `scan-build.mjs` and its own tests with planted problems |
| Decisions of H1, H2 and H3, with four decimals | `test_dashboard_export.py`, `App.test.tsx` |
| 24 conclusions: 7 robust, 10 sensitive, 5 reversed, 2 unresolved | Both |
| 37 values outside tolerance stay visible | Both |
| Rounding, signs, units, p-values | `format.test.ts` |
| Filters offer only simulated designs; an unsupported combination shows an explanation and no numbers | `explorer.test.ts`, `site.spec.ts` |
| Inflated false positives show a warning and no size | `explorer.test.ts`, `App.test.tsx` |
| Navigation, focus, keyboard, tooltips, theme, downloads | `site.spec.ts` |
| No link to a document and no indexing in the production build | `site.spec.ts` |
| No request leaves the site, no error in the console | `site.spec.ts` |

The browser tests run with the security headers prepared for hosting, so the content policy is tested too. The site was also opened from a subfolder, as GitHub Pages would serve it.

## Accessibility

- **axe** (WCAG 2.0 and 2.1, levels A and AA, and best practices) finds no problem on any page, size or theme, with the hidden tables opened.
- **By keyboard:** a link to skip the menu, visible focus, the title in focus after each change of page, and tooltips on chart points.
- **Charts** have a text description and a table with the same numbers. Evidence types and warnings use words and shapes, not only color.
- **Colors of the three chart series** were checked for color-blind readers, all pairs, on both panel colors: light `#008A7B`, `#B4570C`, `#3F5FCB`; dark `#23A396`, `#C47A2C`, `#5F86E0`. All checks passed.

Automatic tools find only part of all accessibility problems. A test by people who use a screen reader has not been done.

## Size and speed

Full numbers: [performance.json](performance.json). The phone is emulated with a processor slowed four times and a 1.6 Mbit/s connection with 150 ms delay. Loads are the median of three.

| Measure | Target | Result |
|---|---|---|
| Compressed JavaScript, first page | 150 kB | 89 kB |
| Everything, first page | 300 kB | 154 kB |
| Everything, trial explorer opened directly | none set | 265 kB |
| Largest content painted, desktop | none set | 0.1 s |
| Largest content painted, phone | none set | 1.2 s |
| The same, trial explorer | none set | 0.4 s and 1.5 s |
| Layout shift | none set | 0 |
| Filter change, desktop | none set | 22 ms median, 26 ms slowest |
| Filter change, phone | 200 ms | 139 ms median, **267 ms slowest** |
| Change of a chart, phone | none set | 51 ms median, 104 ms slowest |

**The target for filters is met by the median and missed by the slowest change.** Six changes were timed, and an earlier run had a slowest of 183 ms. The values vary by up to about 80 ms between runs.
