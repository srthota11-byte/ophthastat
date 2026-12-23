# Architecture

Phase 0, 23 December 2026. This describes what will be built. Only the documents and the `audit/` scripts exist today.

## 1. Decisions

| Decision | Choice | Reason |
|---|---|---|
| Shape | One repository of scripts and two small packages | A study does not need services, a database or a web backend |
| Python | Ingestion, validation, splits, simulation, scoring | Strong for data checks and fast array simulation |
| R | Mixed models, Bayesian models, report | `lme4` and `brms` are the most mature free tools for nested random effects |
| Hand-over between languages | Parquet files with a written schema | Each side runs and is tested alone. No `rpy2` or `reticulate` |
| Bayesian engine | Stan through `brms`, and `cmdstanr` for custom models | One engine to validate. PyMC is left out |
| Workflow | One Python command that runs numbered stages | Works on Windows and macOS. `make` is not standard on Windows |
| Report | Quarto | Runs both languages and builds HTML and PDF |
| Dashboard | Deferred | Phase 8 only; static Quarto pages may be enough |

**Left out unless a need appears:** PyMC and ArviZ, XGBoost, Plotly, Streamlit, Docker, workflow servers, databases and cloud storage. scikit-learn may supply the one boosting benchmark.

## 2. Repository structure

```
README.md
docs/                 specification, plan, audit and registers
audit/                Phase 0 scripts and their results
config/               YAML: datasets, cohorts, split, models, simulation scenarios
python/ophthastat/    ingest, validate, cohorts, split, simulate, score, cli
r/ophthastat/         mixed models, Stan wrappers, forecasts
stan/                 custom Stan programs
report/               Quarto source
tests/python/         pytest
tests/r/              testthat
tests/fixtures/       small synthetic files, clearly named
data/                 not in Git
  raw/                read-only downloads
  interim/            one harmonised Parquet file per dataset
  processed/          analysis cohorts and the split
artifacts/            not in Git: fits, predictions, logs
results/              in Git: small final tables and figures
```

Folders are created when a phase first needs them.

## 3. Data flow

`raw files → ingest and validate → interim Parquet → cohort and split → R fits → prediction Parquet → Python scoring → results → Quarto report`

R writes predictions and Python scores them, so every model is judged by the same code.

### Core table: one row per eye-visit

| Column | Meaning |
|---|---|
| `dataset`, `patient_id`, `eye_id`, `visit` | Keys, prefixed by dataset so that IDs cannot collide |
| `is_synthetic` | True for LEI-SFD and all simulated data |
| `years` | Time since the first field |
| `age_baseline`, `sex` | Baseline fields |
| `perimeter`, `metric`, `value_db` | Device, and which summary the value is (MS, MTD or MD) |
| `iop`, `cct`, `rnfl_mean` | Empty where the dataset has none |

Pointwise sensitivities go in a separate long table with a `censored` flag. **Metrics are never merged into a single "MD" column**, because the datasets measure different things.

### Storage rules

- Raw files are read-only and checked against recorded checksums.
- No raw or patient-level derived data enter Git. The user downloads them with a script.
- Harvard-GDP material is never redistributed in any form.
- Published tables hold aggregates only, with cells under 5 patients suppressed.

## 4. Configuration and artifacts

Each run reads one YAML file, and command-line overrides are not allowed for confirmatory runs. A run writes to `artifacts/<stage>/<config-hash>/`:

- the resolved configuration, seed and SAP version;
- the Git commit and whether the tree was clean;
- input checksums, package versions and operating system;
- fits, convergence diagnostics and predictions;
- status, **including failures**.

Fits are saved as `.rds` files, with posterior draws in Parquet. MLflow and similar tools are unnecessary at this scale.

## 5. Protecting the test set

- The split file is made once and its hash is recorded in Git.
- Functions that load data return development patients by default.
- The protected set opens only through one command, which requires a clean Git tag and SAP 1.0 or later, and writes a permanent log line.

This prevents accidents. It does not stop a determined person, because the raw data are public.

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

**GitHub Actions** (from Phase 1, if the repository is hosted on GitHub) runs Python and R quick tests and the end-to-end check on synthetic fixtures. It downloads no patient data.

## 7. Reproducibility

- `uv` with `uv.lock` for Python and `renv` with `renv.lock` for R. CmdStan is pinned to one version.
- Seeds come from the configuration, with a separate stream for each scenario and replicate, so results do not depend on the number of cores.
- The report reads only from `results/`, and no number is typed by hand.
- Exact equality is expected on one machine. Between Windows and macOS, results must agree within stated tolerances.

## 8. Machines

| Machine | Use |
|---|---|
| Windows, Ryzen 5 7600X, 32 GB | Main machine for Stan fits and large simulations. Needs Rtools for CmdStan |
| MacBook Air M4, 16 GB | Development, tests, report. Without a fan, long jobs may slow down |
| RTX 3060 | Not needed |
