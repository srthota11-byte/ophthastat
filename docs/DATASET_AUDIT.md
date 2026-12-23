# Dataset audit

Phase 0, 23 December 2026. Numbers below were computed from the downloaded files by [`audit/audit_datasets.py`](../audit/audit_datasets.py) and saved in [`audit/results/dataset_audit.json`](../audit/results/dataset_audit.json), unless a source is named. The script fits no models and examines no relation between predictors and outcomes.

## 1. Verdict

| Dataset | Real or synthetic | Repeated VF | Repeated OCT | Recommended role |
|---|---|---|---|---|
| **UWHVF** | Real | Yes, large | None | **Primary** for longitudinal modelling and forecasting |
| **GRAPE** | Real | Yes, small and short | **No, baseline only** | Secondary: baseline RNFL question; second-device check |
| **LEI-SFD** | **Synthetic** | Yes | Yes | Method verification only |
| **Harvard-GDP** | Real | **No** | **No** | Outside the MVP; optional cross-sectional work |

**The brief's plan does not match its data.** GRAPE has no repeated OCT and Harvard-GDP has no repeated measurements at all. No open real dataset with both repeated OCT and repeated visual fields was found.

## 2. GRAPE

**Source and licence.** [Paper](https://doi.org/10.1038/s41597-023-02424-4); [figshare collection](https://doi.org/10.6084/m9.figshare.c.6406319.v1), published 2 August 2023. Free download with no login. All eight figshare items are CC0, so redistribution is permitted; the authors ask for citation. The clinical workbook is 0.44 MB and its MD5 matched figshare's. The image archives were listed but not downloaded.

| Property | Value |
|---|---|
| Patients, eyes | 144 patients, 263 eyes (119 with both eyes) |
| Visit rows | 1,115, **including the baseline visit**; 852 later visits |
| Visits per eye | 3: 100, 4: 75, 5: 38, 6: 32, 7: 13, 8: 3, 9: 2 (median 4) |
| Follow-up | Median 2.34 years, mean 2.54, maximum 4.83 |
| Eyes followed 2, 3, 4, 5 years | 169, 87, 25, 0 |
| Diagnosis | 139 open-angle and 5 angle-closure patients |
| Age | Mean 42.5 years, range 18 to 79 in the file (the paper says 81) |
| Sex | 69 female, 75 male |

**IDs.** Subject number and laterality identify an eye. There were no duplicate eye-visits, no unmatched eyes, and visit times always increase. Three patients have ages that differ by a year between their two eyes.

**Function.** Octopus 900 G1 sensitivities at 61 columns, two of which are blind spots, leaving 59. No missing cells; 4.16% of usable values are −1, meaning not seen. The file has **no MD, total deviation, reliability index, test duration or calendar date**. Mean sensitivity can be computed directly. MD would need outside normative values.

**Structure.** Cirrus RNFL (mean and four quadrants) appears **only in the baseline sheet**, with 19 of 263 eyes missing, leaving 244 eyes of 132 patients. Of these, 38 eyes are at or below 60 µm and 21 at or below 57 µm, close to the reported Cirrus floor, so thickness carries little information in them.

**Clinical.** Baseline IOP and corneal thickness are complete, as is IOP at every visit (one baseline value of 55 mmHg needs review). **Treatment, refraction, race and surgery during follow-up are absent.**

**Images.** 631 photographs: 263 at baseline and 368 of 852 later visits. Three camera models were used, and 152 eyes were photographed on more than one, so apparent image change may be camera change.

**Progression labels.**

| Label | Positive eyes | Positive patients | Accuracy from always predicting "no" |
|---|---|---|---|
| PLR2 | 40 | 35 | 84.8% |
| MD | 27 | 26 | 89.7% |
| PLR3 | 14 | 13 | 94.7% |

The labels were derived from the follow-up fields. **Any follow-up field used as a predictor of them leaks the answer.** Nine PLR2 and nine MD positives come from eyes with only three visits.

**Main biases.** One Chinese centre; young; treated; prior glaucoma surgery excluded; inclusion required at least three visits.

## 3. Harvard-GDP

**Source and licence.** [Hugging Face](https://huggingface.co/datasets/harvardairobotics/Harvard-GDP), open without an approval step; [ICCV 2023 paper](https://openaccess.thecvf.com/content/ICCV2023/papers/Luo_Harvard_Glaucoma_Detection_and_Progression_A_Multimodal_Multitask_Dataset_and_ICCV_2023_paper.pdf). Licence **CC BY-NC-ND 4.0**: non-commercial use, and modified versions may not be shared. The project will not redistribute any row, map or derived table from it.

The 0.2 MB summary table was downloaded and inspected. The 9.54 GB archive of maps was **not** opened, so statements about it come from the dataset card.

| Property | Value |
|---|---|
| Records | 1,000 patients, **one record each** |
| Visit, date, follow-up or laterality fields | **None** |
| Structure | One 225 × 225 RNFL thickness map per patient |
| Function | MD and 52 total deviation values, complete |
| Glaucoma | 443 yes, 557 no |
| Progression labels | First 500 patients only; 276 of those do not have glaucoma |
| Age, MD | Mean 63.2 years; mean −3.53 dB |
| Race | 743 White, 162 Black, 95 Asian |
| Missing | Ethnicity for 31 patients |

| Progression label | Positive of 500 | With glaucoma | Positive in the released test split (200) |
|---|---|---|---|
| MD | 44 | 28 | 18 |
| VFI | 43 | 23 | 19 |
| TD pointwise | 47 | 39 | 18 |
| MD fast | 10 | 10 | 4 |
| MD fast, no p-value | 13 | 13 | 6 |
| TD pointwise, no p-value | 148 | 114 | 60 |

"Progression" here is a binary label attached to one baseline record. The underlying slopes, number of tests and follow-up lengths are not released, and the paper as read does not state them. The data cannot support longitudinal models or rate validation.

**Discrepancy:** the paper gives 56% male and 44% female; the file has 556 female and 444 male. Sex-specific analysis should wait for clarification from the authors.

**Overlap:** the group publishes a [patient overlap table](https://huggingface.co/datasets/harvardairobotics/PatientOverlap) because patients recur across its datasets. It must be applied before combining any two of them.

## 4. UWHVF (recommended primary)

**Source and licence.** [Repository](https://github.com/uw-biomedical-ml/uwhvf), BSD 3-Clause; [paper](https://doi.org/10.1167/tvst.11.1.1) (not read in full). No login.

| Property | Value |
|---|---|
| Fields, eyes, patients | 28,943 Humphrey 24-2 fields, 7,428 eyes, 3,871 patients |
| Fields per eye | Mean 3.9, median 3, maximum 19 |
| Follow-up | Median 2.49 years, mean 3.92, maximum 20.8 |
| Function | 54 sensitivities, total deviation, mean total deviation (MTD), PSD |
| Clinical | Age, sex (missing for 914 patients), laterality |

| Subset | Eyes | Patients |
|---|---|---|
| ≥3 fields and ≥1 year | 4,301 | 2,259 |
| ≥5 fields and ≥2 years | 2,017 | 1,075 |
| ≥5 fields and ≥5 years | 1,435 | 755 |
| ≥10 fields and ≥5 years | 345 | 193 |

> **Updated in Phase 1.** 42 UWHVF record numbers turned out to share exams with another number, so the dataset holds at most 3,850 different people. The cohort counts below were provisional. Final counts are in the [analysis plan](STATISTICAL_ANALYSIS_PLAN.md) and the [data quality report](DATA_QUALITY_REPORT.md).

Cohorts proposed in the analysis plan (adults whose first two fields average −2 dB or worse):

| Cohort | Eyes | Patients |
|---|---|---|
| Rate cohort: ≥3 fields over ≥1 year | 3,602 | 2,060 |
| Forecast cohort: 3 fields of history over ≥1 year, then a field 1 to 3 years later | 1,769 | 1,035 |
| Same with 4 fields of history | 1,332 | 787 |
| Same with 5 fields of history | 901 | 541 |
| Risk cohort: 2 baseline fields, then ≥4 fields over ≥2 years | 1,112 | 664 |

**Limitations**

- **No diagnosis.** Fields come from an ophthalmology department and include other eye and neurological disease. Results describe "eyes with abnormal, repeatedly tested fields", not glaucoma.
- No IOP, treatment, OCT, reliability indices or cataract status.
- Test strategies are mixed (SITA Standard, SITA Fast, Full Threshold).
- Who is tested, and how often, depends on clinical concern.
- MTD is close to the Humphrey MD but not identical.
- Anomalies: five baseline ages under 5, and 14 baseline MTD values above +5 dB (maximum 18.05).
- Published counts disagree. The paper's abstract says 7,248 eyes and the files hold 7,428; the README gives two different field totals.

**Disclosure for pre-specification.** The files include ready-made slopes, which were deliberately not examined. The paper's abstract was read and reports a median MTD slope of −0.10 dB/year (interquartile range −0.40 to 0.11), so that summary is known in advance.

## 5. LEI-SFD (synthetic)

**Source and licence.** [Repository](https://github.com/Lions-Eye-Institute/LEI_SFD), BSD 3-Clause; [paper](https://doi.org/10.1167/tvst.15.2.28).

162 eyes of 114 people, each with 10 simulated visits over five years, 52 field locations and six RNFL sectors, plus the **true** values. Final-visit measurements and rates came from real eyes; the earlier visits and noise are generated. There are four progressing and four stable noise variants.

It can answer "does the code recover a known slope, with correct coverage and false-positive rate?" It **cannot** answer "does OCT help in patients?": change is linear by construction and OCT and field noise are drawn independently, which favours a joint model.

## 6. Alternatives considered

| Dataset | Finding | Decision |
|---|---|---|
| Rotterdam longitudinal fields (rodrep.com) | 139 patients with long VF series, according to the LEI-SFD paper; the site could not be opened and terms were not verified | Candidate external VF validation; check terms first |
| OHTS via dbGaP, phs000240 | Controlled access; presence of longitudinal VF and OCT not confirmed | Ask before relying on it |
| DIGS/ADAGES, UKGTS, AGPS | Used in papers with repeated OCT and VF; no open download found | Request by data use agreement |
| [Dryad q6ft5](https://doi.org/10.5061/dryad.q6ft5) | 499 cross-sectional cases | Not useful for progression |

**Route to a real joint model:** a data request to a group holding paired longitudinal OCT and VF. It is free in principle but needs an institutional sponsor, and often ethics review.

## 7. Suitability by research question

| Question | GRAPE | Harvard-GDP | UWHVF | LEI-SFD (synthetic) |
|---|---|---|---|---|
| 1. Progression rates | Weak: 4 visits, 2.3 years | No | **Good** for field loss of any cause | Verification |
| 2. OCT + VF for progression | **Baseline RNFL only** | No | No | Verification |
| 3. Baseline markers of fast change | Exploratory: 14 to 40 events | Exploratory: binary labels of unknown follow-up | Field and age only | No |
| 4. Trial simulation inputs | Weak | No | **Good** for VF rates, noise and visit patterns | Joint-endpoint checks |
| 5. Robustness | Second device | No | **Good** | Known truth |

## 8. Compatibility

No pooling of raw measurements across datasets is planned.

| Issue | Effect |
|---|---|
| Octopus G1 and Humphrey 24-2 differ in locations, stimulus scale and strategy | Decibel values cannot be pooled |
| Mean sensitivity, MTD and MD are different summaries | Compare direction and standardised effects only |
| Progression labels use different rules | GRAPE and Harvard-GDP cannot externally validate each other |
| Populations differ in age, ethnicity, diagnosis and care | Differences cannot be attributed to one cause |

## 9. Precision available in GRAPE

From [`audit/planning_calculations.py`](../audit/planning_calculations.py), using GRAPE's visit times and published values for noise and true-slope spread. These are planning calculations, not results.

| Assumed within-eye SD | Median SE of one eye's slope | Reliability of that slope |
|---|---|---|
| 0.5 dB | 0.29 dB/year | 0.63 |
| 1.0 dB | 0.58 dB/year | 0.30 |
| 1.97 dB | 1.14 dB/year | 0.10 |

At moderate noise, about 70% of the variation in observed GRAPE slopes would be measurement error. Individual eyes cannot be reliably labelled fast or slow.

Under Riley's shrinkage criterion with an assumed Nagelkerke R² of 0.15, GRAPE supports about **1 to 3 candidate parameters** for its binary labels, before allowing for paired eyes. An AUC of 0.75 would carry a 95% interval of about ±0.09 (PLR2) to ±0.15 (PLR3), also before that allowance.

## 10. Reproduce

```
data/raw/grape/VF and clinical information.xlsx   https://ndownloader.figshare.com/files/41670009
data/raw/harvard_gdp/data_summary.csv             ReadMe/data_summary.csv in the Hugging Face repository
data/raw/uwhvf/                                   git clone https://github.com/uw-biomedical-ml/uwhvf
data/raw/lei_sfd/                                 git clone https://github.com/Lions-Eye-Institute/LEI_SFD

pip install -r audit/requirements.txt
python audit/audit_datasets.py --raw data/raw
python audit/planning_calculations.py --raw data/raw
```

Checksums: GRAPE workbook MD5 `8ae16188a7a5fe5b16582a6bb667d797`; Harvard-GDP table SHA-256 `24fb5c587ffac23d5645b2542352102d4d49f21f457e0832afa215574e1e9f24`. Repository commits audited: UWHVF `0c07384b`, LEI-SFD `65e41aad`.
