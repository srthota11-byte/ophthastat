# OphthaStat dashboard

A static website that presents the finished, aggregate results of OphthaStat. React, TypeScript and Vite; no server, account, database, key or paid service.

It is for research only. It is not a diagnostic tool, it makes no predictions about a person, and it does not recommend treatment.

## Run it

Needs Node 22.12 or later. Run all commands in this folder. They are the same in PowerShell, macOS and Linux shells.

```
npm ci              # install the locked packages
npm run dev         # http://127.0.0.1:5173, with links to the documents on this computer
npm run build       # type check, then the production site in dist/, without document links
npm run build:release   # the same with document links, as published
npm run preview     # http://127.0.0.1:4173, the production site
```

## Check it

```
npm test            # numbers, units, filters, warnings, decisions
npm run scan        # searches dist/ for keys, local paths, addresses and patient-level fields
npx playwright install chromium      # once per computer
npm run e2e -- --trace off           # five screen sizes, keyboard, links, accessibility
npm run measure     # sizes and speed, written to docs/dashboard/performance.json
npm run screenshots # pictures, written to docs/dashboard/screenshots/
```

Run `npm run build:release` before `scan`, `e2e`, `measure` and `screenshots`: they test `dist/`.

## Refresh the data

The files in `public/data/` are written by a program and are never edited by hand. From the main folder of the repository:

```
uv run ophthastat dashboard            # write them from the accepted result files
uv run ophthastat dashboard --check    # compare them without writing
```

## Layout

| Folder | Content |
|---|---|
| `public/data/` | Exported results and `manifest.json` with checksums |
| `src/pages/` | One file per page, loaded when opened |
| `src/components/` | Evidence labels, charts, tables, inserted numbers |
| `src/lib/` | Rounding, scenario filters, data loading |
| `src/styles/` | Colors, type and layout |
| `e2e/`, `scripts/` | Browser tests; scan, measurements, screenshots |
| `vercel.json`, `deploy/` | Hosting settings; unused template for GitHub Pages |

Read more: [specification](../docs/DASHBOARD_SPECIFICATION.md), [where the data come from](../docs/dashboard/DATA_PROVENANCE.md), [testing](../docs/dashboard/TESTING.md), [deployment](../docs/dashboard/DEPLOYMENT.md), [phase report](../docs/PHASE_8_REPORT.md).

The code is under the [MIT License](../LICENSE). The fonts are Atkinson Hyperlegible Next and Mono, under the SIL Open Font License 1.1. Packages and fonts in the site: [licenses](public/licenses.txt), written by `npm run licenses`.
