# OphthaStat

<!-- Written by `ophthastat final --finish` from report/README.template.md. Edit the template, not this file. -->

**How well can noisy vision tests be forecast, and what does that mean for glaucoma trials?** OphthaStat is a reproducible biostatistics study on open data. It covers hierarchical models of visual field progression, one protected confirmatory evaluation, the association of a retinal measurement with later change, and simulated clinical trials with hypothetical effects.

> **For research only.** Not peer reviewed, not clinically validated, and not for clinical or regulatory decisions. No treatment was studied. The analysis plan was frozen inside this project and not registered externally.

**Read first:** [final report](docs/FINAL_RESEARCH_REPORT.md) ([PDF](docs/FINAL_RESEARCH_REPORT.pdf)) · [two-page brief](docs/FINAL_RESEARCH_BRIEF.pdf) · [supplement](docs/SCIENTIFIC_SUPPLEMENT.md) · [claim register](docs/CLAIM_EVIDENCE_REGISTER.md) · [reproducibility audit](docs/REPRODUCIBILITY_AUDIT.md)

## Main results

**Real patients, tested once in a protected group** ([record](results/confirmatory/REPORT.md))

| Hypothesis | Result (95% interval) | Holm p | Decision |
|---|---|---|---|
| H1: a hierarchical model forecasts better than the mean of an eye's past exams | `r v("h1_m0_short")` dB less error | `r v("h1_holm")` | **Supported**; practical size uncertain |
| H1: and better than a line fitted to each eye | `r v("h1_m1_short")` dB less error | same test | **Supported** |
| H2: allowing skewed slopes improves forecasts | `r v("h2_gain_short")` dB better score | `r v("h2_holm")` | Not shown |
| H3: age and two baseline field measures predict later decline | R² `r v("h3_r2")` | `r v("h3_holm")` | Not shown |

"Not shown" is not evidence of no effect.

![Confirmatory results](results/final/figures/3_confirmatory.png)

**Real patients, observational.** In `r v("e1_patients")` people with glaucoma, 10 µm thicker RNFL at baseline went with `r v("beta_star")` dB/year slower loss at equal true baseline sensitivity. The estimate depends on the model, is unstable and is not causal.

**Simulated trials, hypothetical effects.** Selecting likely progressors with a weak score cut the number randomized by `r v("e_w50_fewer")` to `r v("e_w25_fewer")` but multiplied exams, screening included, by `r v("x_w50")` to `r v("x_w25")`. If the score carries no information, which the protected test does not rule out, the best quarter needs `r v("x_n25")` times the exams and saves nothing. No analysis kept its false-positive rate under every dropout pattern.

**Synthetic data only.** Adding repeated scans to a model that already pools fields changed forecast error by `r v("j_cb")` dB. Whether repeated OCT helps in real patients was not studied.

**Robustness.** Of `r v("n_conclusions")` conclusions, `r v("n_robust")` are robust, `r v("n_sensitive")` sensitive, `r v("n_reversed")` reversed in at least one scenario and `r v("n_unresolved")` unresolved ([register](docs/CONCLUSION_ROBUSTNESS_REGISTER.md)).

## Dashboard

The folder [`dashboard/`](dashboard/README.md) holds a static website of these finished results: the protected test, forecasting, the retinal measurement, an explorer of the simulated trials, all robustness checks and the methods. It reads aggregate files only and adds no analysis. **It is private and not deployed**; run it on your own computer with Node 22:

```
cd dashboard
npm ci
npm run dev
```

![Overview page of the dashboard](docs/dashboard/screenshots/overview-desktop.png)

## How it works

```mermaid
flowchart LR
  A[Open data, checksums] --> B[Validate, find repeated people]
  B --> C[Split once by person]
  C --> D[Development: models, checks]
  C --> E[Protected group]
  D --> F[Frozen models and hypotheses]
  F --> G[One sealed evaluation]
  E --> G
  H[Synthetic data] --> D
  H --> I[Trial simulations]
  G --> J[Report, numbers inserted by program]
  D --> J
  I --> J
```

| Dataset | Role | People / eyes / exams |
|---|---|---|
| UWHVF | Real. One US eye clinic; **diagnosis and treatment not recorded** | `r v("uw_records")` record numbers / `r v("uw_eyes")` / `r v("uw_exams")` |
| GRAPE | Real. People with glaucoma; OCT at **baseline only** | `r v("gr_patients")` / `r v("gr_eyes")` / `r v("gr_exams")` |
| LEI-SFD | **Synthetic**, known true rates | `r v("j_people")` / `r v("j_eyes")` / `r v("j_visits")` visits per eye |

No patient-level data are stored here. Licenses and citations: [data sources](docs/DATA_SOURCES.md).

**Main limits.** One clinic, no external validation, forecasts scored only in people who returned, one retinal scan per eye, and trial results that depend on assumed inputs. The [report](docs/FINAL_RESEARCH_REPORT.md) lists all of them.

## Run it

Needs [uv](https://docs.astral.sh/uv/) and about 100 MB of disk. The same commands work in PowerShell, macOS and Linux shells.

```
uv sync --locked
uv run ophthastat all              # download, verify, split, build cohorts
uv run pytest                      # tests; those that need R, CmdStan or data are skipped without them
uv run ophthastat final --check    # compare the finished documents with the result files
```

Models and documents also need R 4.6 and Quarto. Phase 3 needs a C++ compiler and CmdStan 2.39.0. **On a new computer install `renv` first:**

```
Rscript -e "install.packages('renv', repos = 'https://cloud.r-project.org')"
Rscript -e "renv::restore(prompt = FALSE)"
```

| Command (`uv run ophthastat …`) | What | Time on 4 cores |
|---|---|---|
| `phase2` | Mixed models | 25 to 30 min |
| `phase3` | Bayesian models | 11.5 h |
| `phase4a` | RNFL association | 3 h |
| `phase4b` | Synthetic joint model | 40 min |
| `phase5` | Risk model | 40 min |
| `phase6a`, `phase6b` | Trial simulator, enrichment | 40 min, 90 min |
| `phase7` | Robustness; run `phase2`, `phase3`, `phase4a` and `phase5` first on the same computer | 2.5 h |
| `confirm rehearse` | Protected evaluation on made-up data | 10 min |
| `final`, then `quarto render report/final_report.qmd --output-dir ../docs` (also `final_supplement`, `final_brief`, `final_portfolio`), then `final --finish` | Final documents, this README and the claim register | 2 min |
| `dashboard` | Export finished results for the website; `--check` compares only | seconds |

**On Windows** R uses one core, so `phase2` took 82 minutes on the test computer, and `phase4a` may take 9 to 10 hours (an estimate).

Full runs write to `results/` and need committed code. **Shortened runs** (`--scale`, `--replicates`) write to `scratch/smoke/`, cannot replace results, and do not reproduce the study. The real protected evaluation is finished, and its gate refuses another run.

**Tools.** Python 3.13 (NumPy, pandas, SciPy, Matplotlib, pytest), R 4.6 (`lme4`, testthat), Stan, Quarto; React, TypeScript, Vite and Playwright for the dashboard.

**Hosted checks.** GitHub Actions has not started any job for recent phases because of an account billing limit, so no hosted result exists for them. Local results and gaps are in the [reproducibility audit](docs/REPRODUCIBILITY_AUDIT.md).

## Layout

| Folder | Content |
|---|---|
| `python/`, `r/`, `stan/` | Pipeline, simulations, models |
| `config/` | Settings, seeds, frozen hypotheses and checksums |
| `results/` | Aggregate tables and figures, by phase |
| `dashboard/` | Website of the finished results, private |
| `report/`, `docs/` | Document sources; finished documents, plans, specifications |
| `governance/` | Access log of the protected data, checksums of accepted results |
| `tests/` | Python tests; R tests are in `r/ophthastat/tests` |

## All documents

| Read | For |
|---|---|
| [Final research report](docs/FINAL_RESEARCH_REPORT.md) ([HTML](docs/FINAL_RESEARCH_REPORT.html), [PDF](docs/FINAL_RESEARCH_REPORT.pdf)) | Everything together, evidence types kept apart |
| [Scientific supplement](docs/SCIENTIFIC_SUPPLEMENT.md) | Equations, priors, settings, failed validations, scenarios |
| [Final brief](docs/FINAL_RESEARCH_BRIEF.md) ([PDF](docs/FINAL_RESEARCH_BRIEF.pdf)), [portfolio summary](docs/FINAL_PORTFOLIO_SUMMARY.md) | Short versions |
| [Claim register](docs/CLAIM_EVIDENCE_REGISTER.md), [audit of the final report](docs/FINAL_REPORT_AUDIT.md) | Source of each number; how numbers and references were checked |
| [Reproducibility audit](docs/REPRODUCIBILITY_AUDIT.md), [public release readiness](docs/PUBLIC_RELEASE_READINESS.md) | What was rebuilt elsewhere; what blocks a public release |
| [Phase 8 report](docs/PHASE_8_REPORT.md), [specification](docs/DASHBOARD_SPECIFICATION.md) | The dashboard: content, checks, limits |
| Dashboard: [data](docs/dashboard/DATA_PROVENANCE.md), [testing](docs/dashboard/TESTING.md), [deployment](docs/dashboard/DEPLOYMENT.md) | Source of its numbers; test results; how to publish it once authorised |

**Earlier milestones and phase documents**

| Read | For |
|---|---|
| [Initial research report](docs/INITIAL_RESEARCH_REPORT.md) | Milestone of 23 December 2026, before the Bayesian, confirmatory and later phases |
| [Research brief](docs/RESEARCH_BRIEF.md), [portfolio summary](docs/PORTFOLIO_SUMMARY.md) | Short versions of the initial report |
| [Audit of the initial report](docs/INITIAL_REPORT_AUDIT.md) | How its numbers and references were checked |
| [Readiness report](docs/PROTECTED_EXECUTION_READINESS.md), [audit of protected data](docs/PROTECTED_DATA_AUDIT.md), [gain diagnostics](docs/GAIN_DIAGNOSTICS_SPECIFICATION.md) | State before the protected run, what is still needed, exact commands |
| [Rehearsal report](docs/PROTECTED_REHEARSAL_REPORT.md), [specification](docs/PROTECTED_EVALUATION_SPECIFICATION.md) | The protected evaluation: how it works, how it was tested, what is still needed |
| [Power statement](docs/POWER_STATEMENT.md), [empty result template](docs/PROTECTED_RESULT_TEMPLATE.md) | What the protected evaluation can and cannot show |
| [Phase 5 report](docs/PHASE_5_REPORT.md) and [results](docs/PHASE_5_RESULTS.md) | Predicting later slopes from baseline: accuracy, calibration, limits |
| [Phase 5 specification](docs/PHASE_5_SPECIFICATION.md), [frozen H1, H2 and H3](docs/FROZEN_HYPOTHESES.md) | Choices fixed before fitting; what the protected run will test |
| [Phase 3 report](docs/PHASE_3_REPORT.md) and [results](docs/PHASE_3_RESULTS.md) | Bayesian models: calibration, slopes, forecasts, limits |
| [Phase 3 specification](docs/PHASE_3_SPECIFICATION.md) | Choices fixed before fitting |
| [Phase 4A report](docs/PHASE_4A_REPORT.md) and [results](docs/PHASE_4A_RESULTS.md) | Baseline RNFL and later field change: estimates, checks, limits |
| [Phase 4A specification](docs/PHASE_4A_SPECIFICATION.md) | Choices fixed before fitting, and what changed since |
| [Conclusion robustness register](docs/CONCLUSION_ROBUSTNESS_REGISTER.md) | Each main conclusion: robust, sensitive, reversed or unresolved, and why |
| [Phase 7 report](docs/PHASE_7_REPORT.md) and [results](docs/PHASE_7_RESULTS.md) | Robustness: missing data, visit timing, noise, cohorts, dropout, enrichment |
| [Phase 7 specification](docs/PHASE_7_SPECIFICATION.md) and [scenarios](config/sensitivity_scenarios.yaml) | Rules fixed before the run |
| [Phase 4B report](docs/PHASE_4B_REPORT.md) and [results](docs/PHASE_4B_RESULTS.md) | Synthetic joint model of fields and scans: recovery, controls, limits |
| [Phase 4B specification](docs/PHASE_4B_SPECIFICATION.md) and [settings](config/joint_models.yaml) | Rules fixed before the run |
| [Phase 6B report](docs/PHASE_6B_REPORT.md) and [results](docs/PHASE_6B_RESULTS.md) | Enrichment: patients, screening and examinations; dropout, two endpoints, clustered exams |
| [Phase 6B specification](docs/PHASE_6B_SPECIFICATION.md) and [scenarios](config/enrichment_scenarios.yaml) | Rules fixed before the run, and what was corrected after it |
| [Phase 6A report](docs/PHASE_6A_REPORT.md) and [results](docs/PHASE_6A_RESULTS.md) | Trial simulator: validation, power, sample sizes, limits |
| [Phase 6A specification](docs/PHASE_6A_SPECIFICATION.md) and [scenarios](config/trial_scenarios.yaml) | Designs and rules fixed before the run |
| [Phase 2 report](docs/PHASE_2_REPORT.md) and [results](docs/PHASE_2_RESULTS.md) | Forecasting models: results, checks and limits |
| [Phase 2 specification](docs/PHASE_2_SPECIFICATION.md) | Choices fixed before fitting |
| [Phase 1 report](docs/PHASE_1_REPORT.md) | What was done, checked and left open |
| [Exploration report](docs/EXPLORATION_REPORT.md) | Development-only descriptive results |
| [Statistical analysis plan 1.0](docs/STATISTICAL_ANALYSIS_PLAN.md) | Hypotheses, cohorts, models, protected run; one amendment, for E1 and E2 |
| [Data quality](docs/DATA_QUALITY_REPORT.md), [dictionary](docs/DATA_DICTIONARY.md), [sources](docs/DATA_SOURCES.md) | The data |
| [Leakage prevention](docs/LEAKAGE_PREVENTION.md) | Controls and their limits |
| [Specification](docs/PROJECT_SPEC.md), [architecture](docs/ARCHITECTURE.md) | Scope and design |
| [Roadmap](docs/IMPLEMENTATION_ROADMAP.md), [acceptance criteria](docs/ACCEPTANCE_CRITERIA.md), [risks](docs/RISK_REGISTER.md) | Order of work |
| [Dataset audit](docs/DATASET_AUDIT.md), [literature review](docs/LITERATURE_REVIEW.md), [references](docs/REFERENCES.md) | Phase 0 |
| [Closures](docs/PHASE_C1_CLOSURE.md): [6B](docs/PHASE_6B_CLOSURE.md), [7](docs/PHASE_7_CLOSURE.md), [4B](docs/PHASE_4B_CLOSURE.md), [9](docs/PHASE_9_CLOSURE.md) | Records of acceptance |

A license for this project's own code has not been chosen yet. Author names are undecided.
