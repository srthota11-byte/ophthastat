# Where the dashboard's data come from

**Every value on the site is read from an aggregate file that was accepted in an earlier phase.** Nothing was typed, fitted or simulated for the site. The program is `python/ophthastat/dashboard_export.py`; run it with `uv run ophthastat dashboard`.

## Files

| File in `dashboard/public/data/` | Shown on | Evidence | Read from |
|---|---|---|---|
| `claims.json` | Numbers inside sentences, all pages | Each number carries its own source | `results/final/claims.csv` |
| `confirmatory.json` | Protected test: Overview, Forecasting | Real, protected test | `results/confirmatory/result.json` |
| `forecasting.json` | Forecasting | Real, development | `results/phase2/cv_differences.csv`, `results/phase2/cv_performance.csv`, `results/phase2/slope_reliability_observed.csv`, `results/phase3/acceptance.csv`, `results/phase3/cv_differences.csv`, `results/phase3/cv_performance.csv` |
| `biomarker.json` | Retinal biomarker, real patients | Real, observational and sensitivity | `results/phase3/grape_estimates.csv`, `results/phase4a/estimates.csv`, `results/phase7/rnfl_checks.csv`, `results/phase7/rnfl_intervals.csv`, `results/phase7/rnfl_simex.csv` |
| `joint.json` | Retinal biomarker, synthetic section | **Synthetic** | `config/joint_models.yaml`, `results/phase4b/gains.csv`, `results/phase4b/lei_gains.csv`, `results/phase4b/zero_link_controls.csv` |
| `trials.json` | Trial explorer: every design | **Simulated, hypothetical effects** | `config/dashboard.yaml`, `config/enrichment_scenarios.yaml`, `config/trial_scenarios.yaml`, `results/phase6a/estimation.csv`, `results/phase6a/sample_size.csv` and 8 more |
| `trial_power.json` | Trial explorer: power at each simulated size | **Simulated, hypothetical effects** | `results/phase6a/power.csv`, `results/phase6b/power.csv` |
| `trial_stress.json` | Trial explorer: dropout checks, screening correction | **Simulated, hypothetical effects** | `config/dashboard.yaml`, `config/sensitivity_scenarios.yaml`, `results/phase6b/two_field_screening.csv`, `results/phase7/trial_dropout.csv` |
| `robustness.json` | Robustness: the 24 conclusions | Labelled per conclusion | `report/register_text.yaml`, `results/phase7/conclusions.csv` |
| `robustness_evidence.json` | Robustness: the checks behind each conclusion | Labelled per check | `results/phase7/conclusion_evidence.csv` |
| `methods.json` | Methods | Study design and audit | `config/datasets.yaml`, `docs/REPRODUCIBILITY_AUDIT.md`, `results/cohort_flow.csv`, `results/counts.csv`, `results/partition_counts.csv` |
| `documents.json` | Documents | Study design and audit | `config/dashboard.yaml` |

`manifest.json` lists all sources of each file, with the SHA-256 checksum of every source and every output.

## Rules

1. **An allow-list.** The program can open only the files named in `SOURCES`. A request for any other file stops it. The list has no path under `data/`, `artifacts/` or `scratch/`, which is where raw records, predictions, patient slopes, fitted models and protected outcomes live. Tests check both.
2. **Full precision.** Values are copied as they stand in the source. Rounding happens in one place, `dashboard/src/lib/format.ts`. Numbers inside sentences use the rounding that was verified in Phase 9.
3. **Numbers in sentences are inserted by id.** A page says `<Claim id="h1_m0" />`, never the number. Each page lists the ids it uses with their source files. A test looks for typed numbers in the page text and allows only a short list of definitions and design settings.
4. **Always the same bytes.** Keys are sorted and there is no date in the files. `ophthastat dashboard --check` exports again in memory and compares every byte.
5. **Status travels with the value.** Failed fits, flagged checks, reversed conclusions and sizes that could not be found keep their status.

## Choices worth knowing

| Topic | What the site does |
|---|---|
| Two versions of the screening count | Selection by the risk score uses the corrected count with **two** fields per eye. The first count, with one field, appears only under "Correction: the screening count" |
| Sizes that do not exist | If no size was found in the simulated range, or the design was run at fixed sizes only, the field says so. Nothing is estimated between designs |
| Inflated false positives | The design gets a warning, and its share of significant trials is described as "not valid power" |
| Reproduction | The table comes from the accepted [audit](../REPRODUCIBILITY_AUDIT.md), because those counts exist in no other file |
| Units | Stored beside the values. The source writes "um"; the site shows "µm" |

## After a change of the results

The accepted results are closed, so none is expected. If one is ever authorised: run the export, `npm test` and `npm run build`, and commit the new data with the results. The checksums in `manifest.json` show which source changed.
