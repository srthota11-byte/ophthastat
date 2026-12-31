# Changelog

## 1.0.1, 31 December 2026

Correction of one fault. Accepted results, the report and the website are unchanged. [Notes](docs/RELEASE_NOTES_v1.0.1.md).

- The joint model keeps a later starting point that converges at the same solution. Before, it was discarded, which made one test fail on macOS.
- All hosted checks pass on Linux, Windows and macOS.

## 1.0.0, 29 December 2026

First public release. The research is finished, and its results are frozen.

**Study**

- Forecasting models for visual fields, from the mean of past exams to Bayesian hierarchical models, on 28,943 exams of the open UWHVF dataset.
- One confirmatory evaluation in protected patients. H1 supported, with uncertain practical size; H2 and H3 not shown.
- Association of baseline RNFL with later change in the open GRAPE dataset.
- Joint model of fields and scans, on synthetic data only.
- Simulated trials with hypothetical effects: endpoints, exam schedules, enrichment, dropout and multiple testing.
- Robustness labels for 24 conclusions.

**Documents**

- Final report, two-page brief, supplement, claim register, reproducibility audit and all phase documents.
- Reporting checklists for TRIPOD+AI and ADEMP.

**Software**

- Python, R and Stan pipeline with locked packages, checksums and tests.
- Static website with seven pages and 577 precomputed trial designs.

**Prepared for the release**

- Author, MIT License for code, CC BY 4.0 for documents, notices, citation file.
- The final documents carry the author and working links. Their results did not change.
- Website: an introduction for newcomers, document links, license page, stricter headers, no indexing.

Later versions will hold only corrections, security updates and hosting maintenance.
