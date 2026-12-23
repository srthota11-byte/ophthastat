# OphthaStat

A reproducible biostatistics study of glaucoma progression: how to estimate it, whether structure adds to function, who progresses quickly, and how trials could be designed.

**Status: Phase 0 (research, dataset audit and analysis plan) is complete and awaiting review.** No statistical models have been fitted to patient outcomes, and there are no study results yet.

> For research only. Not for clinical decisions, and not validated for regulatory use.

## What Phase 0 found

- **GRAPE measures OCT only at baseline.** It cannot support a longitudinal OCT and visual field model.
- **Harvard-GDP has one record per patient**, with no visits or dates. It cannot support longitudinal analysis.
- **UWHVF**, an open set of 28,943 visual fields from 3,871 patients, is a better primary dataset. It has no diagnosis, treatment or OCT.
- **No open real dataset with repeated OCT and repeated fields was found**, so that part of the original question needs data by request.
- The recommended minimum study answers the forecasting, trial-design and robustness questions, and states clearly what it cannot answer.

## Documents

| Read | For |
|---|---|
| [Project specification](docs/PROJECT_SPEC.md) | Questions, critique of the proposal, scope |
| [Dataset audit](docs/DATASET_AUDIT.md) | What each dataset contains |
| [Literature review](docs/LITERATURE_REVIEW.md) | What is known and disputed |
| [Statistical analysis plan](docs/STATISTICAL_ANALYSIS_PLAN.md) | Hypotheses, models, validation |
| [Architecture](docs/ARCHITECTURE.md) | Tools, structure, testing |
| [Roadmap](docs/IMPLEMENTATION_ROADMAP.md) | Phases 0 to 10 |
| [Acceptance criteria](docs/ACCEPTANCE_CRITERIA.md) | What counts as done |
| [Risk register](docs/RISK_REGISTER.md) | Risks and blockers |
| [References](docs/REFERENCES.md) | Sources, with depth of reading |

## Reproduce the audit

Python 3.13 was used. Download the files listed in section 10 of the [dataset audit](docs/DATASET_AUDIT.md), then run:

```
pip install -r audit/requirements.txt
python audit/audit_datasets.py --raw data/raw
python audit/planning_calculations.py --raw data/raw
python audit/timing_check.py
```

## Data and licences

No patient data are stored in this repository. GRAPE is CC0. UWHVF and LEI-SFD are BSD 3-Clause. Harvard-GDP is CC BY-NC-ND 4.0 and must not be redistributed in modified form. LEI-SFD is **synthetic**.

A licence for this project's own code has not been chosen yet.
