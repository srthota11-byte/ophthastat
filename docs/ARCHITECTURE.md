# Architecture

Updated 25 December 2026. The data foundation, frequentist and Bayesian models, scoring, core trial simulator, baseline RNFL analysis and risk models exist.

## 1. Decisions

| Decision | Choice | Reason |
|---|---|---|
| Shape | One repository of scripts and two small packages | A study does not need services, a database or a web backend |
| Python | Ingestion, validation, splits, simulation, scoring | Strong for data checks and fast array simulation |
| R | Mixed models, Bayesian models, report | `lme4` and Stan are the most mature free tools for nested random effects |
| Hand-over between languages | Parquet files with a written schema | Each side runs and is tested alone. No `rpy2` or `reticulate` |
| Bayesian engine | Stan programs run by `cmdstanr`, CmdStan 2.39.0 | One engine to validate. The plan named `brms`; the models here need code of their own (skewed slopes, effects integrated out), so `brms` is not used |
| Workflow | One command, `ophthastat`, with steps `acquire`, `build`, `explore`, `all`, `phase2`, `phase6a`, `phase6b`, `phase4a`, `phase3`, `phase5` or `report` | Works on Windows and macOS. `make` is not standard on Windows |
| Report | Quarto | Runs both languages and builds HTML and PDF |
| Dashboard | Static site: React, TypeScript, Vite | Phase 8. Reads exported aggregate results only: [specification](DASHBOARD_SPECIFICATION.md). Deployment: [release and rollback](RELEASE_AND_ROLLBACK.md) |

**Left out unless a need appears:** PyMC and ArviZ, XGBoost, Plotly, Streamlit, Docker, workflow servers, databases and cloud storage. scikit-learn supplies the one boosting benchmark (Phase 5).

## 2. Repository structure

```
README.md
config/               datasets, study rules, trial scenarios, protected-access gate
docs/                 plan, reports, registers
audit/                Phase 0 scripts and results, kept as they ran
python/ophthastat/    config, acquire, schema, readers, linkage, split, access,
                      cohorts, forecasting (interfaces), quality, pipeline, explore, cli;
                      Phase 2: forecast_inputs, reference_model, scoring,
                      visit_timing, reliability, phase2, phase2_figures;
                      Phase 6A: trial_calibration, trial_data, trial_analysis,
                      trial_theory, trial_validation, phase6a, phase6a_figures;
                      Phase 6B (extends 6A): enrichment_data, enrichment_theory,
                      enrichment_validation, enrichment_endpoints,
                      enrichment_planning, phase6b, phase6b_figures;
                      Phase 4A: biomarker_inputs, biomarker_precision, phase4a,
                      phase4a_figures;
                      Phase 3: mixture, phase3, phase3_tables, phase3_figures;
                      Phase 5: risk_inputs, risk_synthetic, risk_benchmarks,
                      risk_scoring, phase5, phase5_tables, phase5_figures;
                      Phase 7: sensitivity_data (cohort versions), noise_model (M3 with
                      other noise), sensitivity_checks (R1 to R6), sensitivity_validation,
                      rnfl_sensitivity, risk_sensitivity, trial_missing,
                      enrichment_sensitivity, conclusions (labels), phase7_posthoc,
                      phase7, phase7_figures;
                      Phase 4B (synthetic only): joint_model (models A, B, C), joint_data
                      (LEI-SFD, invented cohorts, known answers kept apart),
                      joint_studies, phase4b, phase4b_figures;
                      Protected run: protected_gate (the only reader of protected tables),
                      single_run (one run at a time), confirm_models, confirmatory,
                      gain_diagnostics (descriptive), confirm_report, confirm_cli;
                      rehearsal, rehearsal_scenarios, multiplicity (made-up data);
                      Report: evidence, report_figures (initial report, unchanged);
                      final_claims (every number), final_figures, final_report (build,
                      README and register, checks); reproduce (compares two result folders)
r/ophthastat/         R package: development data access, models, forecasts, folds
r/phase2.R            fits and forecasts, called by the Python command
r/phase6a.R           lme4 reference fits that check the Python mixed model
r/phase4a.R           synthetic validation, then GRAPE models, bootstrap and imputation
r/phase3.R            every Stan run: simulation checks, fits, folds, prior sensitivity
r/phase5.R            H3 and MTD-only mixed regressions, for every fold and shuffle
r/phase4b.R           nlme reference for the joint model
r/confirm.R           models and predictions of the protected run
r/confirm_reference.R separate recomputation of its results, for rehearsals
scripts/              planning arithmetic
report/               Quarto source
tests/python/         pytest, with synthetic raw files made at test time
.github/workflows/    checks on synthetic fixtures
results/              in Git: aggregates and figures only
governance/           in Git: protected access log, created at the first attempt
stan/                 core (M3, M4), latent (M3 check), flexible (M5 and extensions),
                      pointwise (M6)
data/                 not in Git
  raw/                read-only downloads
  interim/            GRAPE and LEI-SFD tables
  processed/          UWHVF, development patients only
  protected/          UWHVF, protected patients
  private/            split list, links, exclusion log, GRAPE labels
artifacts/            not in Git: fits and predictions, from Phase 2
scratch/              not in Git: results/ and artifacts/ of quick and development runs
```

Folders are created when a phase first needs them.

## 3. Data flow

`raw files → ingest and validate → interim Parquet → cohort and split → R fits → prediction Parquet → Python scoring → results → Quarto report`

Bayesian forecasts take the same road. For each posterior draw, R writes the mean and SD of the forecast. Python scores the mixture of those normals exactly, without sampling noise.

The trial simulator is separate: `trial_scenarios.yaml → simulated trials in memory → counts and sums per block → results → Quarto report`. It reads no patient data. Simulated patients are not stored.

R writes predictions and Python scores them, so every model is judged by the same code.

### Tables

The [data dictionary](DATA_DICTIONARY.md) defines them. Three choices matter most:

- `mtd_db`, `md_db` and `ms_db` are separate columns, never one "MD".
- Baseline structure has its own one-row-per-eye table and never appears as a visit measurement.
- Development and protected UWHVF rows are in separate folders.

### Storage rules

- Raw files are read-only and checked against recorded checksums.
- No raw or patient-level derived data enter Git. The user downloads them with a script.
- Harvard-GDP material is never redistributed in any form.
- Published tables hold aggregates only, with demographic cells under 10 patients suppressed. Data quality and flow counts are shown in full, because they describe records and not personal traits.

## 4. Configuration and artifacts

Each run reads one YAML file, and command-line overrides are not allowed for confirmatory runs. A run writes to `artifacts/<stage>/<config-hash>/`:

- the resolved configuration, seed and SAP version;
- the Git commit and whether the tree was clean;
- input checksums, package versions and operating system;
- fits, convergence diagnostics and predictions;
- status, **including failures**.

**Three places to write,** so that a trial run cannot replace a validated result:

| Output | Folder | When |
|---|---|---|
| `production` | `results/`, `artifacts/` | A full run, from committed code only |
| `smoke` | `scratch/smoke/` | The default for any run with fewer replicates |
| `development` | `scratch/development/` | Asked for with `--output development`, for full runs of uncommitted code |

A shortened run is refused if it asks for `production`. Tests check that such runs leave every production file unchanged. A production run of some stages adds a note to the manifest and does not replace it.

Fits are saved as `.rds` files, with posterior draws in Parquet. MLflow and similar tools are unnecessary at this scale.

## 5. Protecting the test set

See [leakage prevention](LEAKAGE_PREVENTION.md). In short, the split hash is committed, loaders return development patients only, and one gate controls everything else. This prevents accidents. It does not stop a determined person, because the raw data are public.

## 6. Testing

| Layer | Examples |
|---|---|
| Unit | Parsing, blind-spot removal, censoring, metrics against hand-worked values |
| Data contract | Column types, ranges, unique keys, audited counts |
| Leakage | No patient in two splits; no field after the landmark reaches a model; forbidden files rejected |
| Statistical | Parameter recovery, interval coverage, Type I error; `lme4` against a second implementation |
| Regression | Small stored results within tolerance |
| End to end | Synthetic fixtures run through to a report |

Statistical tests use fixed seeds and tolerances set from Monte Carlo error. Quick tests run on every change. Slow simulation checks run on demand.

**GitHub Actions**, in the private repository, runs Python and R quick tests and the end-to-end check on synthetic fixtures. It downloads no patient data.

## 7. Reproducibility

- `uv` with `uv.lock` for Python and `renv` with `renv.lock` for R. CmdStan is pinned to one version.
- Seeds come from the configuration, with a separate stream for each scenario and replicate, so results do not depend on the number of cores.
- The integrated report, brief and portfolio read every result from `results/report/claims.csv`, which `ophthastat report` builds from the committed tables. `ophthastat report --check` recomputes each number, compares file checksums, and looks for the numbers in the finished text. Tests refuse a result that was typed by hand.
- Exact equality is expected on one machine. Between Windows and macOS, results must agree within stated tolerances.

## 8. Machines

| Machine | Use |
|---|---|
| Windows, Ryzen 5 7600X, 32 GB | Main machine for Stan fits and large simulations. Needs Rtools for CmdStan |
| MacBook Air M4, 16 GB | Development, tests, report. Without a fan, long jobs may slow down |
| RTX 3060 | Not needed |
