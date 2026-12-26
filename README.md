# OphthaStat

A computational study of visual field progression and clinical trial methodology.

1. **Visual field progression** in real clinical data: how well can future fields be forecast?
2. **Baseline nerve fibre layer thickness** and later functional change, in a small glaucoma dataset.
3. **Trial design and power** under explicitly hypothetical treatment effects.

**Status: the one protected evaluation of the three frozen hypotheses ran on 25 December 2026 (UTC). [Confirmatory result](results/confirmatory/REPORT.md):** H1 is supported (M3 forecasts the next exam better than the mean of the eye's earlier exams, M0, and than a line per eye, M1; the gain over M0 is 0.16 dB, 95% interval 0.07 to 0.26, so its practical size is uncertain). H2 (skewed slopes forecast better) and H3 (baseline age, MTD and PSD predict later slopes) are not shown. Power was limited, so this is not evidence of no effect. Phases 3 and 5 came after the [initial integrated research report](docs/INITIAL_RESEARCH_REPORT.md) ([PDF](docs/INITIAL_RESEARCH_REPORT.pdf), [two-page brief](docs/RESEARCH_BRIEF.md)), which stays as it was accepted. Nothing here is peer reviewed. Forecasting results below are internal cross-validation on development patients. Before the run, protected measurements were processed for structural verification, but protected predictive performance and confirmatory results were not examined ([audit](docs/PROTECTED_DATA_AUDIT.md)). Documents from before the run that call protected outcomes "unopened" or "sealed" mean the same.

**Robustness.** Phase 7 tested 24 conclusions of the study against other assumptions: 7 are robust, 10 sensitive, 5 reversed in at least one scenario and 2 unresolved. The average decline of −0.14 dB/year depends on who is followed: it is absent in people seen for under three years. The gain over M0 would vanish if visits that nobody recorded had simply matched the eye's past mean. No analysis of a trial keeps its error rate under every pattern of dropout, two-stage slopes included. The confirmatory results are unchanged. See the [register](docs/CONCLUSION_ROBUSTNESS_REGISTER.md) and the [Phase 7 report](docs/PHASE_7_REPORT.md).

**Baseline RNFL.** In 128 people with open-angle glaucoma, eyes with thinner RNFL at the first visit later lost visual field sensitivity faster, when eyes of equal baseline sensitivity are compared: 0.18 dB/year for each 10 µm (95% interval 0.06 to 0.31). Without that adjustment the interval includes zero. The result is suggestive only: it depends on the model, is imprecise, is unstable under the plan's rule, and is not causal. RNFL was measured once, so nothing here concerns repeated OCT. See the [Phase 4A report](docs/PHASE_4A_REPORT.md).

**Trial simulator.** All treatment effects are hypothetical. To detect a 30% slowing over 24 months with 80% power takes about 450 patients per arm if the noise of one exam is 0.94 dB, and about 1,515 if it is 1.97 dB. The simulator matches closed forms and one published design. It does not show that any treatment works. See the [Phase 6A report](docs/PHASE_6A_REPORT.md).

**Enrichment.** In simulated trials, choosing likely fast progressors with a score as weak as the one found in Phase 5 cuts randomised patients by 33% to 45% if the drug slows everyone's own decline by the same share. It saves no examinations: the total is 5% to 28% higher, because more people are screened. If the score has no signal, which the protected test does not rule out, nothing is saved. If the drug gives everyone the same benefit, enrichment makes the trial larger. See the [Phase 6B report](docs/PHASE_6B_REPORT.md).

**Joint model, synthetic data only.** On the synthetic LEI-SFD, adding repeated RNFL scans to a pooled field model does not measurably improve forecasts (change −0.004 dB, −0.010 to 0.002). In invented cohorts the gain is 0.004 dB if the two rates correlate at 0.4 and 0.019 dB at 0.7, and there is no false gain without a link. Noise that lasts between visits can create a false link. This is a check of the method, not evidence about OCT in patients. See the [Phase 4B report](docs/PHASE_4B_REPORT.md).

**Forecasting.** A nested mixed model forecast later fields with a mean absolute error of 1.61 dB, against 1.70 dB for the average of an eye's earlier exams. The gain is small, and several of the model's assumptions do not hold. See the [Phase 2 report](docs/PHASE_2_REPORT.md).

> For research only. Not for clinical decisions, and not validated for regulatory use.

**Bayesian models.** Progression rates in the UWHVF are skewed: a few eyes lose vision much faster than a normal curve allows. A model with skewed rates describes that better, yet it did not clearly improve forecasts in cross-validation: the gain is 0.003 dB on a distribution score (95% interval −0.009 to 0.017), against a planned threshold of 0.05. The average rate depends on the model: −0.14 dB/year with normal rates and −0.17 with skewed ones. A model with noise that depends on damage failed its simulation check and is not validated. See the [Phase 3 report](docs/PHASE_3_REPORT.md).

**Risk stratification.** Age and the first two visual fields predict later progression only a little. The planned regression removes 3.8% of the squared error left by the average rate (95% interval 0.4 to 7.5%), and the plan calls 5% the smallest useful amount. It separates eyes with fast later decline from the others only weakly (AUROC 0.65, 0.56 to 0.73). In eyes with more damage at the start almost nothing is left. This is internal cross-validation, not a clinical tool. See the [Phase 5 report](docs/PHASE_5_REPORT.md).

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
uv run ophthastat phase6a      # trial simulator, about 40 minutes; needs no data
quarto render report/phase6a.qmd --output-dir ../docs
uv run ophthastat phase6b      # trial enrichment, about 90 minutes; needs no data
quarto render report/phase6b.qmd --output-dir ../docs
uv run ophthastat phase7       # robustness, about 2.5 hours; needs the local development data
quarto render report/phase7.qmd --output-dir ../docs    # also robustness_register.qmd
uv run ophthastat phase4b      # synthetic joint model, about 40 minutes; needs LEI-SFD only
quarto render report/phase4b.qmd --output-dir ../docs
uv run ophthastat phase4a      # baseline RNFL in GRAPE, about 3 hours; mostly synthetic checks
quarto render report/phase4a.qmd --output-dir ../docs
uv run ophthastat phase3       # Bayesian models, about 11.5 hours; needs CmdStan 2.39.0 and a C++ compiler
quarto render report/phase3.qmd --output-dir ../docs
uv run ophthastat phase5       # risk stratification, about 40 minutes; mostly synthetic checks
quarto render report/phase5.qmd --output-dir ../docs
uv run ophthastat confirm rehearse      # protected evaluation on made-up data, about 10 minutes; needs CmdStan
uv run ophthastat confirm preflight     # checks the gate; opens nothing
uv run ophthastat report       # numbers and figures of the integrated report, seconds
quarto render report/integrated.qmd --output-dir ../docs    # also brief.qmd and portfolio.qmd
uv run ophthastat report --check   # compares the finished documents with the result files
Rscript -e "pkgload::load_all('r/ophthastat'); testthat::test_dir('r/ophthastat/tests/testthat', load_package = 'none')"
```

Full runs write to `results/` and need committed code. **Shortened runs** (`--scale`, `--replicates`) write to `scratch/smoke/` and cannot replace validated results. `--output development` writes a full run of uncommitted code to `scratch/development/`.

## Documents

| Read | For |
|---|---|
| **[Initial research report](docs/INITIAL_RESEARCH_REPORT.md)** | All three parts together, with evidence types kept apart |
| [Research brief](docs/RESEARCH_BRIEF.md), [portfolio summary](docs/PORTFOLIO_SUMMARY.md) | Short versions; resume and interview material |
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
| **[Conclusion robustness register](docs/CONCLUSION_ROBUSTNESS_REGISTER.md)** | Each main conclusion: robust, sensitive, reversed or unresolved, and why |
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

A licence for this project's own code has not been chosen yet.
