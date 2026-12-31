# OphthaStat

<!-- Written by `ophthastat final --finish` from report/README.template.md. Edit the template, not this file. -->

**How well can noisy vision tests be forecast, and what does that mean for glaucoma trials?** OphthaStat is a reproducible biostatistics study on open data, by Suhas Thota. It compares hierarchical models of visual field progression, tests three hypotheses once in protected patients, studies one retinal measurement, and simulates clinical trials with hypothetical effects.

> **For research only.** Not peer reviewed, not clinically validated, and not for clinical or regulatory decisions. No treatment was studied. The analysis plan was frozen inside this project and not registered externally.

| Read | |
|---|---|
| Two-page brief | [PDF](docs/FINAL_RESEARCH_BRIEF.pdf) |
| Full research report | [PDF](docs/FINAL_RESEARCH_REPORT.pdf), [Markdown](docs/FINAL_RESEARCH_REPORT.md), [supplement](docs/SCIENTIFIC_SUPPLEMENT.md) |
| Interactive website | [ophthastat.vercel.app](https://ophthastat.vercel.app), with its source in [`dashboard/`](dashboard/README.md) |
| Everything else | [Index of all documents](docs/INDEX.md) |

![Overview page of the website](docs/dashboard/screenshots/overview-desktop.png)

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

No patient-level data are stored here, and the datasets are not redistributed. Each user downloads them from the source, and every file is checked against its checksum. Origin, version and license: [data sources](docs/DATA_SOURCES.md).

**Every number has a source.** Results in the report, brief, supplement and this page are inserted by program from committed files and listed in the [claim register](docs/CLAIM_EVIDENCE_REGISTER.md).

**Main limits.** One clinic, no external validation, forecasts scored only in people who returned, one retinal scan per eye, and trial results that depend on assumed inputs. The [report](docs/FINAL_RESEARCH_REPORT.md) lists all of them, and the [reporting checklists](docs/REPORTING_CHECKLIST.md) show what it leaves out.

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

**The website** needs Node 22 and reads finished aggregate results only:

```
cd dashboard
npm ci
npm run dev
```

**Tools.** Python 3.13 (NumPy, pandas, SciPy, Matplotlib, pytest), R 4.6 (`lme4`, testthat), Stan, Quarto; React, TypeScript, Vite and Playwright for the website.

**What was reproduced.** On a second computer 362,744 of 362,781 compared values agreed within limits fixed beforehand. The other 37 are listed. Phases 3, 4A and 7 were not rebuilt in full there, nothing was rebuilt on macOS, and the protected evaluation was not repeated. It was the same code each time, so this is not independent validation. Details: [reproducibility audit](docs/REPRODUCIBILITY_AUDIT.md).

**Hosted checks.** From Phase 5 until the public release, GitHub Actions started no job because of an account billing limit, and tests ran locally. They run again since the release and pass on Linux, Windows and macOS. In version 1.0.0 one test failed on macOS; the cause was a fault in the code, which is corrected since. See the [results](https://github.com/srthota11-byte/ophthastat/actions) and the [Phase 10 report](docs/PHASE_10_REPORT.md#hosted-checks).

## Layout

| Folder | Content |
|---|---|
| `python/`, `r/`, `stan/` | Pipeline, simulations, models |
| `config/` | Settings, seeds, frozen hypotheses and checksums |
| `results/` | Aggregate tables and figures, by phase |
| `dashboard/` | Website of the finished results |
| `report/`, `docs/` | Document sources; finished documents, plans, specifications |
| `governance/` | Access log of the protected data, checksums of accepted results |
| `tests/` | Python tests; R tests are in `r/ophthastat/tests` |

## Author, citation and license

Suhas Thota. Independent research project; undergraduate student at UC San Diego. The university has not sponsored, supervised or endorsed it.

To cite it, use [CITATION.cff](CITATION.cff) (on GitHub: "Cite this repository") and please also cite the three datasets named there. Report: Thota S. *Longitudinal Visual Field Modeling and Ophthalmic Clinical Trial Design.* OphthaStat research report, version 1.0.0, 2026. Not peer reviewed.

Code: [MIT](LICENSE). Documents and figures: [CC BY 4.0](LICENSE-DOCUMENTS.md). Datasets and third-party software keep their own licenses: [notices](THIRD_PARTY_NOTICES.md). Changes: [CHANGELOG.md](CHANGELOG.md).
