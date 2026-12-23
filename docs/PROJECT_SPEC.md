# Project specification

Phase 0, 23 December 2026. Decisions and positioning updated in Phase 1 after the project owner's review.

## 1. Purpose

OphthaStat is a computational ophthalmic biostatistics and clinical trial methodology study. The research report is its main product. The software supports the study, and a dashboard is optional.

It has three parts:

1. **Longitudinal visual field progression** modelled on real clinical data (UWHVF).
2. **Baseline RNFL and later functional change** in GRAPE, estimated with low precision.
3. **Trial design and power simulation** under explicitly hypothetical treatment effects.

Joint OCT and field modelling on LEI-SFD is **methodological verification on synthetic data, not clinical evidence**.

**Population wording.** UWHVF does not record diagnosis. Its patients are "people with visual fields recorded in one academic eye department", or "people with abnormal visual fields" for the study cohorts. They are not called glaucoma patients anywhere, including later summaries of this work.

## 2. Research questions, revised

| | As proposed | As it can be answered |
|---|---|---|
| RQ1 | Can longitudinal models estimate individual rates? | How much do pooling, skewness and censoring improve forecasts over simple methods, and how reliable is an individual slope? |
| RQ2 | Does integrating OCT and VF improve estimation? | (a) Does *baseline* RNFL add information in GRAPE? (b) Does a joint model help on synthetic data with known truth? (c) The question in patients stays open until paired longitudinal data are obtained |
| RQ3 | Can baseline biomarkers identify rapid progressors? | How well do age and baseline field predict later slope? IOP, corneal thickness and RNFL are exploratory in GRAPE |
| RQ4 | Can design choices improve trial efficiency? | Same, with stated hypothetical effects, Type I error checked first, and screening costs counted |
| RQ5 | How robust are findings? | Same, as prespecified sensitivity analyses |

## 3. Critical review of the original proposal

| Assumption in the brief | Problem | Better approach |
|---|---|---|
| GRAPE supports longitudinal structure-function modelling | RNFL is measured only at baseline | Limit GRAPE to baseline RNFL; test the joint method on synthetic data; request real paired data |
| Harvard-GDP is a secondary longitudinal source | One record per patient, with no visits or dates | Leave it out of the MVP |
| GRAPE can be the primary dataset | 144 patients, a median of 4 visits over 2.3 years. At moderate noise, a single eye's slope has reliability of about 0.30 | Make UWHVF primary |
| The two datasets can support each other | Different perimeters, label rules, populations and design | No pooling and no "external validation" claim |
| Eyes can be classified as rapid progressors | 14 to 40 events in GRAPE; labels depend on noisy slopes | Predict continuous slope; limit GRAPE models to three parameters |
| XGBoost may be justified | Not in GRAPE. Possibly as one benchmark in UWHVF | Regression first |
| Combining OCT and VF should help | Published results conflict, and an influential comparison mixes pooling with structure | Always compare with a pooled field-only model |
| Enrichment improves efficiency | Already simulated on UWHVF; screening and regression to the mean are often left out | Count the full cost and separate selection from baseline |
| Observational progression can stand in for a control arm | Patients are treated, and treatment is not recorded | Label as "under unrecorded care"; vary the rate |
| A full suite of tools and a dashboard | Adds work without adding evidence | One Bayesian stack; the dashboard stays optional |

## 4. Scope

### Minimum viable study (recommended)

1. Validated ingestion of UWHVF, GRAPE and LEI-SFD.
2. H1 to H3 on UWHVF with a protected test set.
3. E1 on GRAPE, reported as low precision.
4. Joint-model verification on synthetic LEI-SFD (one simple bivariate model).
5. Trial simulator validated against closed forms and published results, covering endpoints, schedules and enrichment.
6. Sensitivity analyses R1 to R6.
7. A Quarto report that rebuilds from raw data.

This uses Phases 1 to 7 in reduced form, and Phase 9. It is useful even if every hypothesis fails.

### Full scope (adds)

- Pointwise censored and spatial models.
- Real joint OCT and VF modelling, **only if** paired data are obtained.
- External validation on another longitudinal field dataset.
- Assurance and adaptive designs.
- An interactive viewer (Phase 8) and public release (Phase 10).

### Out of scope

Clinical decision support; treatment efficacy claims; image segmentation or deep learning; paid data or services; regulatory submissions.

## 5. Principles

- Never fabricate results, citations or records. Synthetic data are labelled wherever they appear.
- Split by patient, and respect time.
- Write the analysis plan before opening protected results.
- Separate descriptive, predictive, associative and causal statements.
- Report uncertainty, failures and negative findings.
- Follow each dataset's licence, and never try to re-identify patients.

## 6. Feasibility

| Aspect | Assessment |
|---|---|
| Data | Good for RQ1, RQ4 and RQ5; partial for RQ3; poor for RQ2 |
| Statistics | Standard mixed models are well supported. Skewed and censored models carry moderate convergence risk |
| Computing | CPU is enough. Neither machine needs a GPU |
| Complexity | Moderate, provided there is one repository, two languages and files as the interface |
| Largest scientific risk | True change is small relative to noise, so gains may be too small to matter |

**Timing check.** In the cloud workspace used for this phase (4 CPU cores), 10,000 simulated two-arm trials with 500 patients per arm and 9 visits took about 1.5 seconds using the two-stage slope analysis. The rejection rate with no effect was 5.0%. One nested mixed model on 10,000 made-up rows ran for about 10 seconds in Python's `statsmodels` and **did not converge**, which supports using `lme4` for these models. The script is [`audit/timing_check.py`](../audit/timing_check.py). Stan times were **not measured**; Phase 3 opens with a timing test, and the pointwise model runs on a subset if a full fit is too slow.

**Storage.** UWHVF, LEI-SFD and the GRAPE workbook are small. The 9.5 GB Harvard-GDP archive and the GRAPE image archives are not needed.

## 7. Decisions for the project owner

| Decision | Status, 23 December 2026 |
|---|---|
| UWHVF primary; GRAPE secondary; LEI-SFD for verification | **Approved** |
| Harvard-GDP outside the MVP | **Approved** |
| Paired longitudinal OCT and field data | Stays an open question. The MVP does not wait for restricted data |
| Python, R, Stan, Parquet and Quarto, at zero cost | **Approved** |
| Licence for the project's own code | **Open.** MIT or BSD 3-Clause, chosen before any public release |
