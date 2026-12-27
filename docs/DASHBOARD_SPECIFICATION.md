# Dashboard specification (Phase 8)

Version 1.1, 27 December 2026. Written before the site was built; version 1.1 corrects one library (section 2). **The dashboard presents finished aggregate results. It fits no model, opens no patient data and reruns nothing.** It is private: nothing is deployed in this phase.

## 1. Readers and purpose

| Reader | What they should find within a minute |
|---|---|
| Biostatistics recruiter, clinical development manager | What was asked, what was decided in the protected test, what failed |
| Computational biology researcher | Estimates with intervals, limits, and where each number comes from |
| Machine learning or software recruiter | How leakage, sealing, checks and reproduction were handled |

It is not a clinical tool, a diagnostic tool, a predictor for a person or advice on treatment. It has no field for patient data.

## 2. Architecture

```
results/, config/, report/register_text.yaml, docs/REPRODUCIBILITY_AUDIT.md   (accepted, checksummed)
        |  uv run ophthastat dashboard          reads an allow-list, writes sorted JSON
        v
dashboard/public/data/*.json + manifest.json    committed; checksums of sources and outputs
        |  npm run build                        React, TypeScript, Vite
        v
dashboard/dist/                                 static files, not committed
```

- No backend, account, database, key, language model, GPU or paid service. The browser loads only files of the site itself.
- Libraries at run time: React, visx scales and axes (charts drawn as SVG), and the Atkinson Hyperlegible fonts, served by the site. Pages follow the part of the address after `#`, so any static host works. Version 1.0 named the library wouter for this; 30 lines of own code (`src/router.ts`) proved enough.
- Each page and its data load when opened.

## 3. Data rules

1. The export reads **only** the files named in `SOURCES` of `python/ophthastat/dashboard_export.py`. The list may name nothing under `data/`, `artifacts/` or `scratch/`; a test checks this.
2. The values keep the precision of the source file. Rounding happens once, in `dashboard/src/lib/format.ts`, or was done and verified in Phase 9 for values quoted by claim id.
3. Each data file names its sources, units and evidence type. `manifest.json` holds SHA-256 checksums of every source and output.
4. A value inside a sentence is inserted by claim id (`<Claim id="h1_m0" />`), never typed. An unknown id stops the export.
5. `ophthastat dashboard --check` exports again in memory and compares every byte.
6. The reproduction table is read from the tables of the accepted audit, because those numbers exist nowhere else.
7. Failed fits, flagged checks and withheld sizes are exported with their status.

## 4. Evidence types

Each section, chart and scenario carries one label, with a symbol and words, never color alone.

| Label | Used for |
|---|---|
| Real patients, protected test | H1, H2, H3 |
| Real patients, development | Cross-validation in UWHVF |
| Real patients, observational | GRAPE |
| Real patients, sensitivity check | Phase 7 |
| Synthetic data | LEI-SFD, generated cohorts |
| Simulated trial, hypothetical effect | Phases 6A, 6B, 7 |
| Study design or audit | Counts, governance, reproduction |

Filled symbols are real patients. Hollow symbols are invented data.

## 5. Pages

| Page | Content |
|---|---|
| Overview | Question; notice; the three decisions drawn with their intervals and useful sizes; other findings; datasets; method in brief; reproduction; links |
| Forecasting | Protected test first, then development, clearly apart: error, CRPS, coverage by model and history; mixed models beside Bayesian ones; limits from noise |
| Retinal biomarker | Three RNFL estimands; Bayesian version; sensitivity; one eye per person; limits. Then a separate **synthetic** section on the joint model |
| Trial explorer | Filters, matching designs, one design in detail, dropout stress test, the corrected screening count |
| Robustness | All 24 conclusions, with search and filters |
| Methods | Data, cohorts, partitions, models, validation, multiplicity, sealing, claims, reproduction |
| Documents | Index with purpose, format, size and checksum |

M0 is always called the mean of the eye's earlier exams.

## 6. Trial explorer

**One record** is one simulated design analysed by one estimator. The records are the rows that exist in `results/phase6a` and `results/phase6b`; nothing is interpolated.

- **Filters:** study, treatment effect, target power, measurement variability, visit schedule, endpoint, enrichment strategy, share selected, dropout, estimator, and other assumptions. The names come from the scenario files.
- An option that no remaining design has is disabled. An address with a combination that was not simulated shows an empty state that says so and offers a reset.
- **Always shown:** the label "Simulated trial, hypothetical effect".
- **Sizes** are shown only as found by the simulation. If no size within the simulated range reaches the power, or none was searched, the page says which.
- **Screening** for score-based selection counts two fields per eye. The first count, with one field, appears only in the section on the correction.
- **Inflated false positives:** a design is flagged if its check left the band of 4.5% to 5.5% twice, or if the analysis is wrong on purpose. Its share of significant trials is then shown as "not valid power", without a bar or a ranking.
- Phase 7 tested the estimators under more dropout patterns. Their results have their own table on the page, failures included.

## 7. Design

**Idea.** A reading instrument for estimates. The first thing on the home page is the study's own hardest evidence: four intervals from the one protected run, each on its own axis with the useful size fixed in advance. Nothing else on the page competes with it.

| Token | Light | Dark |
|---|---|---|
| Navy (text, header) | `#0B1F3A` | page `#0A1729`, panel `#10213A` |
| Slate (secondary text, rules) | `#4A5A70`, `#D3DBE5` | `#A9B8CC`, `#2A3D5A` |
| White (panel), mist (page) | `#FFFFFF`, `#F3F6F9` | text `#E8EEF6` |
| Teal (interaction, main model) | `#0B6E66` | `#4CC4B6` |
| Series 1, 2, 3 | see `src/styles/tokens.css`; validated for color-blind readers in both themes | |

- **Type:** Atkinson Hyperlegible Next, drawn by the Braille Institute for people with low vision, which suits a study of vision. Its monospaced companion is used for numbers in tables only, so digits align.
- **Layout:** left-aligned text of at most 72 characters; a sidebar on wide screens, a menu on small ones. Panels have straight rules and small corners. No gradients, no shadows, no entrance animation.
- **Charts:** thin marks, one axis each, direct labels, a tooltip by mouse and keyboard, a text description and a table with the same numbers.
- **Themes:** light and dark, following the system until the reader chooses.

## 8. Accessibility

WCAG 2.1 AA as the target: contrast, visible focus, a skip link, one main heading per page, focus moved to it after navigation, labels on all controls, and tables behind all charts. Checked with axe and by keyboard.

## 9. Tests

| Area | How |
|---|---|
| Export: allow-list, determinism, checksums, equality with sources, no patient-level fields | `tests/python/test_dashboard_export.py` |
| Formatting, units, filters, unsupported combinations, flags, decisions, counts | Vitest |
| Navigation, layout, links, keyboard, accessibility, notices | Playwright and axe at 1440 × 900, 1024 × 768, 768 × 1024, 390 × 844 and 360 × 740 |
| No key, identifier, local path or patient-level field in the built site | A scan of `dist/` |
| Accepted results unchanged | `tests/python/test_results_unchanged.py` |

## 10. Limits for size and speed

Targets for the production build: at most 150 kB of compressed JavaScript on the first page, at most 300 kB compressed in total on the first page, and at most 200 ms for a filter change on a phone-sized screen with a processor slowed four times. Results are reported whether or not they are met.

## 11. Documents and deployment

- The site links to documents only if a build setting allows it. **By default there are no links**, only names, sizes and checksums. In local development the server offers the listed documents on the same computer.
- After a release is authorised, `VITE_DOCUMENT_LINKS=released` and `VITE_DOCUMENT_BASE_URL` turn the links on.
- Settings for Vercel and GitHub Pages are prepared and inactive. Search engines are told not to index the site until release.

## 12. Not included

New analyses, predictions for a person, a calculator between simulated designs, tracking, comments, and any deployment.
