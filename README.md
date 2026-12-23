# OphthaStat

A computational study of visual field progression and clinical trial methodology.

1. **Visual field progression** in real clinical data: how well can future fields be forecast?
2. **Baseline nerve fibre layer thickness** and later functional change, in a small glaucoma dataset.
3. **Trial design and power** under explicitly hypothetical treatment effects.

**Status: Phase 1 (data foundation) is complete and awaiting review.** No model has been fitted to patient outcomes, protected outcomes are unopened, and there are no study findings yet.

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

The report needs R 4.4 or later and Quarto:

```
quarto render report/exploration.qmd --output-dir ../docs
Rscript -e "pkgload::load_all('r/ophthastat'); testthat::test_dir('r/ophthastat/tests/testthat', load_package = 'none')"
```

## Documents

| Read | For |
|---|---|
| [Phase 1 report](docs/PHASE_1_REPORT.md) | What was done, checked and left open |
| [Exploration report](docs/EXPLORATION_REPORT.md) | Development-only descriptive results |
| [Statistical analysis plan 1.0](docs/STATISTICAL_ANALYSIS_PLAN.md) | Hypotheses, cohorts, models, protected run |
| [Data quality](docs/DATA_QUALITY_REPORT.md), [dictionary](docs/DATA_DICTIONARY.md), [sources](docs/DATA_SOURCES.md) | The data |
| [Leakage prevention](docs/LEAKAGE_PREVENTION.md) | Controls and their limits |
| [Specification](docs/PROJECT_SPEC.md), [architecture](docs/ARCHITECTURE.md) | Scope and design |
| [Roadmap](docs/IMPLEMENTATION_ROADMAP.md), [acceptance criteria](docs/ACCEPTANCE_CRITERIA.md), [risks](docs/RISK_REGISTER.md) | Order of work |
| [Dataset audit](docs/DATASET_AUDIT.md), [literature review](docs/LITERATURE_REVIEW.md), [references](docs/REFERENCES.md) | Phase 0 |

A licence for this project's own code has not been chosen yet.
