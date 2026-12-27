# Reporting checklists

The final manuscript, [FINAL_RESEARCH_REPORT.md](FINAL_RESEARCH_REPORT.md), compared with two reporting guides. The project is a methods study on open data. The guides are used to show what a reader can find and what is missing, and no claim of full compliance is made. Nothing was analyzed or added to the results for this list.

- **TRIPOD+AI**, 27 items for prediction model studies: Collins GS, et al. *BMJ* 2024;385:e078378, [doi:10.1136/bmj-2023-078378](https://doi.org/10.1136/bmj-2023-078378). Items are paraphrased here.
- **ADEMP**, a scheme for simulation studies: Morris TP, White IR, Crowther MJ. *Stat Med* 2019;38:2074-2102, [doi:10.1002/sim.8086](https://doi.org/10.1002/sim.8086).

**Reported** means that the manuscript says it. **Partly** means that some of it is missing or stands only in another document of the repository, which is named. "Section" means a section of the manuscript, and "supplement" means [SCIENTIFIC_SUPPLEMENT.md](SCIENTIFIC_SUPPLEMENT.md).

## 1. TRIPOD+AI

The prediction models are M0 to M4 and M7, which forecast visual fields, and the risk model of H3. Both were developed and then evaluated in people set aside from the same clinic.

| Item | Topic | Status | Where, and what is missing |
|---|---|---|---|
| 1 | Title names the study type, population and outcome | Partly | The title says hierarchical analysis, confirmatory evaluation and simulation. It does not say "prediction model" |
| 2 | Abstract | Reported | Abstract, with all three confirmatory results |
| 3a | Health context and reason for the models | Reported | Section 1 |
| 3b | Target population, purpose and intended users | Partly | Section 1 gives the purpose, which is methodological. No clinical user or point of care is intended, and the first page says so |
| 3c | Known health inequalities | Not reported | No discussion of inequalities between groups |
| 4 | Objectives | Reported | Section 1, four questions; section 2.13, three hypotheses |
| 5a | Data sources | Reported | Section 2.1, Table 1 |
| 5b | Dates of the data | Not reported | The manuscript gives no calendar dates. GRAPE's file contains none ([DATASET_AUDIT.md](DATASET_AUDIT.md)) |
| 6a | Setting and number of centers | Reported | Table 1 and section 11: one US academic clinic for the forecasting data |
| 6b | Eligibility | Reported | Section 2.2 |
| 6c | Treatments received | Partly | Sections 2.1 and 11 say that treatment is not recorded in UWHVF |
| 7 | Data preparation and quality checks | Reported | Sections 2.2 to 2.4; details in [DATA_QUALITY_REPORT.md](DATA_QUALITY_REPORT.md) |
| 8a | Outcome and its timing | Reported | Sections 2.2, 2.4 and 2.11: mean total deviation 1 to 3 years after the landmark, and later slope |
| 8b | Assessors of a subjective outcome | Not applicable | The outcome is calculated by an instrument and a fixed formula |
| 8c | Blinding of outcome assessment | Reported | Section 2.13: forecasts were sealed before outcomes were opened |
| 9a | Choice of predictors | Partly | Section 2.11 lists them. The reasons are in [PHASE_5_SPECIFICATION.md](PHASE_5_SPECIFICATION.md) |
| 9b | Definition and timing of predictors | Reported | Sections 2.4, 2.11 and 2.12 |
| 9c | Assessors of subjective predictors | Not applicable | Age and test measurements only |
| 10 | Study size | Partly | Sections 2.2 and 4 give sizes and power. The size was set by the open dataset and not by a calculation. Details in [POWER_STATEMENT.md](POWER_STATEMENT.md) |
| 11 | Missing data | Partly | Sections 9 to 11 cover unrecorded exams and people who did not return. The handling rules are in section 12 of the [analysis plan](STATISTICAL_ANALYSIS_PLAN.md) |
| 12a | Use of data for development and evaluation | Reported | Sections 2.5, 2.12 and 2.13 |
| 12b | Handling of predictors in the models | Reported | Section 2.11 and supplement, section 1 |
| 12c | Type of model, building steps, internal validation | Reported | Sections 2.7, 2.8, 2.11 and 2.12; supplement, sections 1 to 4 |
| 12d | Differences between clusters | Partly | Patients and eyes are modeled as clusters. Clinics cannot be compared, because there is one |
| 12e | Measures of performance | Reported | Section 2.12: absolute error, CRPS, coverage, R² |
| 12f | Model updating | Not applicable | The models were frozen, and none was recalibrated after the evaluation |
| 12g | How forecasts were calculated in the evaluation | Reported | Sections 2.12 and 2.13 |
| 13 | Class imbalance | Not applicable | Outcomes are continuous. One exploratory ROC curve area used the probabilities as they were |
| 14 | Fairness | Not reported | No method addressed fairness. UWHVF has no field for race, and sex is missing for 914 record numbers ([analysis plan](STATISTICAL_ANALYSIS_PLAN.md), section 12) |
| 15 | Model output | Reported | Sections 2.7, 2.11 and 2.12. There is no classification or risk group |
| 16 | Differences between development and evaluation data | Reported | Sections 2.5 and 11: same clinic, random division of people |
| 17 | Ethics approval | Not reported | The manuscript makes no statement. The project used only published datasets without direct identifiers and did not contact anyone. Whether the original collections had approval is a matter for their own papers, cited in section 2.1 |
| 18a | Funding | Not reported | The manuscript makes no funding statement |
| 18b | Conflicts of interest | Not reported | The manuscript makes no such statement |
| 18c | Protocol | Reported | Section 2.6; [STATISTICAL_ANALYSIS_PLAN.md](STATISTICAL_ANALYSIS_PLAN.md) |
| 18d | Registration | Reported | Section 2.6 says that the study was not registered externally |
| 18e | Data sharing | Reported | Section "Data, code and supporting documents"; [DATA_SOURCES.md](DATA_SOURCES.md) |
| 18f | Code sharing | Reported | The same section and section 2.18 |
| 19 | Patient and public involvement | Not reported | The manuscript does not say it. There was none |
| 20a | Flow of participants | Reported | Section 2.2 and Figure 1; counts of the evaluated people in section 4 |
| 20b | Characteristics of participants | Partly | The manuscript has no table of characteristics. Age, sex, visits and follow-up of the development patients are in the [exploration report](EXPLORATION_REPORT.md) |
| 20c | Development and evaluation data compared | Not reported | No table compares the two groups. More protected data would have to be opened for one, which the project does not allow |
| 21 | Numbers in each analysis | Reported | Sections 3 to 5, with every table |
| 22 | Full model, so that it can be used | Partly | Equations are in sections 2.7 to 2.11. Estimates of the population values are in `results/phase2/population_parameters.csv` and the reports of Phases 3 and 5. No calculator is offered, because clinical use is not intended |
| 23a | Performance with intervals | Reported | Tables 6 and 7; calibration of intervals in section 3.4 |
| 23b | Performance across clusters | Partly | By severity in section 3.4. Not by clinic |
| 24 | Results of updating | Not applicable | See item 12f |
| 25 | Interpretation, including fairness and earlier studies | Partly | Section 10. Fairness is not covered |
| 26 | Limitations | Reported | Section 11 |
| 27a | Poor or missing input in use | Not applicable | The models are not meant for use in care |
| 27b | Interaction with users | Not applicable | As above |
| 27c | Next steps, applicability | Partly | Section 10 names what a new study should do. The project itself is closed |

**What a reader should take from this list.** The main gaps in the manuscript are a table of participant characteristics, a comparison of the development and evaluation groups, fairness, and the statements on ethics, funding and conflicts of interest. The author would have to supply the last two before any submission to a journal.

## 2. ADEMP

The trial simulations are in section 8 of the manuscript, with [PHASE_6A_REPORT.md](PHASE_6A_REPORT.md), [PHASE_6B_REPORT.md](PHASE_6B_REPORT.md) and the dropout part of [PHASE_7_REPORT.md](PHASE_7_REPORT.md).

| Part | Status | Where, and what is missing |
|---|---|---|
| **Aims** | Reported | Section 2.16, Table 5 |
| **Data-generating mechanisms** | Reported | Table 5 gives the base case and its source. All scenarios are in `config/trial_scenarios.yaml`, `config/enrichment_scenarios.yaml` and `config/sensitivity_scenarios.yaml` |
| **Estimands** | Reported | Table 5. Section 2.16 says that each enrichment strategy has its own estimand |
| **Methods** | Reported | Table 5 and section 2.16; model equation in the supplement, section 1.5 |
| **Performance measures** | Reported | Table 5: Type I error, power, bias, coverage, sample size, people screened, exams |
| Number of repetitions, with reason | Partly | Supplement, section 4: 10,000 null trials and 2,000 per power point. The reasoning, from the Monte Carlo error, is in section 13 of the [analysis plan](STATISTICAL_ANALYSIS_PLAN.md) |
| Monte Carlo error | Reported | Section 8.5 and the result tables |
| Seeds and random streams | Reported | Supplement, section 4 |
| Failed fits | Reported | Supplement, sections 5 to 7 |
| Software and code | Reported | Section 2.18 and the repository |
| Check against known answers | Reported | Section 6 and [PHASE_6A_REPORT.md](PHASE_6A_REPORT.md) |
| Whether the scenarios are realistic | Partly | Section 11. Inputs come from published estimates, treatment effects are hypothetical, and dropout mechanisms cannot be verified |
| Analyses told apart from trials | Reported | Section 8.5: several methods analyze the same simulated trial, so there are more analyses than separate trials |

The synthetic checks of the Bayesian and joint models follow the same plan: aims in sections 2.9 and 2.15, mechanisms and methods in the supplement (sections 5, 6 and 10), and failures in the supplement (section 7).
