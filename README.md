# OphthaStat

A computational study of visual field progression and clinical trial methodology.

1. **Visual field progression** in real clinical data: how well can future fields be forecast?
2. **Baseline nerve fibre layer thickness** and later functional change, in a small glaucoma dataset.
3. **Trial design and power** under explicitly hypothetical treatment effects.

**Status: Phase 2 (frequentist forecasting models) is complete and awaiting review.** Results so far are internal cross-validation on development patients. No hypothesis has been tested, and protected outcomes are unopened.

**Main result so far.** A nested mixed model forecast later fields with a mean absolute error of 1.61 dB, against 1.70 dB for the average of an eye's earlier exams. The gain is small, and several of the model's assumptions do not hold. See the [Phase 2 report](docs/PHASE_2_REPORT.md).

> For research only. Not for clinical decisions, and not validated for regulatory use.

## Data

| Dataset | Role | Patients / eyes / exams |
|---|---|---|
| UWHVF | Primary. People with visual fields recorded in one academic eye department; **diagnosis not recorded** | 3,871 record numbers / 7,428 / 28,943 |
| GRAPE | Secondary. People with glaucoma; OCT at **baseline only** | 144 / 263 / 1,115 |
| LEI-SFD | **Synthetic.** Method verification, not clinical evidence | 114 / 162 / 1,620 for each of 9 variants |

No patient-level data are stored here. Licences and citations are in [data sources](docs/DATA_SOURCES.md).

## Run it

Needs [uv](https://docs.astral.sh/uv/) and about 100 MB of disk. The same commands work in PowerShell, macOS and Linux shells.

```
uv sync
uv run ophthastat all      # download, verify, build cohorts, explore
uv run pytest              # tests; most use synthetic files
```

The models and reports need R 4.6 and Quarto. Phase 2 takes about 30 minutes on 4 processor cores:

```
Rscript -e "renv::restore(prompt = FALSE)"
uv run ophthastat phase2
quarto render report/phase2.qmd --output-dir ../docs
quarto render report/exploration.qmd --output-dir ../docs
Rscript -e "pkgload::load_all('r/ophthastat'); testthat::test_dir('r/ophthastat/tests/testthat', load_package = 'none')"
```

## Documents

| Read | For |
|---|---|
| [Phase 2 report](docs/PHASE_2_REPORT.md) and [results](docs/PHASE_2_RESULTS.md) | Forecasting models: results, checks and limits |
| [Phase 2 specification](docs/PHASE_2_SPECIFICATION.md) | Choices fixed before fitting |
| [Phase 1 report](docs/PHASE_1_REPORT.md) | What was done, checked and left open |
| [Exploration report](docs/EXPLORATION_REPORT.md) | Development-only descriptive results |
| [Statistical analysis plan 1.0](docs/STATISTICAL_ANALYSIS_PLAN.md) | Hypotheses, cohorts, models, protected run |
| [Data quality](docs/DATA_QUALITY_REPORT.md), [dictionary](docs/DATA_DICTIONARY.md), [sources](docs/DATA_SOURCES.md) | The data |
| [Leakage prevention](docs/LEAKAGE_PREVENTION.md) | Controls and their limits |
| [Specification](docs/PROJECT_SPEC.md), [architecture](docs/ARCHITECTURE.md) | Scope and design |
| [Roadmap](docs/IMPLEMENTATION_ROADMAP.md), [acceptance criteria](docs/ACCEPTANCE_CRITERIA.md), [risks](docs/RISK_REGISTER.md) | Order of work |
| [Dataset audit](docs/DATASET_AUDIT.md), [literature review](docs/LITERATURE_REVIEW.md), [references](docs/REFERENCES.md) | Phase 0 |

A licence for this project's own code has not been chosen yet.
