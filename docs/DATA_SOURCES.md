# Data sources, licences and attribution

Full details, including every checksum, are in [`config/datasets.yaml`](../config/datasets.yaml). `ophthastat acquire` verifies each file and writes [`results/provenance.json`](../results/provenance.json) with download dates.

| | UWHVF | GRAPE workbook | LEI-SFD |
|---|---|---|---|
| Real or synthetic | Real | Real | **Synthetic** |
| Version | Commit `0c07384b1345aca702f503a959d8815ff0bfa17a` | figshare 23674350 v1, collection 6406319 v1 | Commit `65e41aad77ec352ef93ac317146ae7768889aa47` |
| Files used | 6 (33.8 MB) | 1 (0.4 MB) | 14 |
| Data licence | BSD 3-Clause | CC0 1.0 | BSD 3-Clause |
| Does the licence cover the data? | Yes. The datasheet applies it to the dataset itself, not only the code | Yes. It is the licence of the figshare item | Yes. The datasheet applies it to the dataset itself |
| Obligations | Keep the copyright notice; no endorsement; cite the paper | None in law; the authors ask for citation | Keep the copyright notice; no endorsement; cite the paper |

**Project policy is stricter than the licences.** No raw rows, patient-level tables, split lists or identifiers enter Git, and nothing is redistributed. Each user downloads from the source.

## Please cite

- Montesano G, Chen A, Lu R, Lee CS, Lee AY. UWHVF. *Transl Vis Sci Technol.* 2022;11(1):2. [doi:10.1167/tvst.11.1.1](https://doi.org/10.1167/tvst.11.1.1)
- Huang X, Kong X, Shen Z, et al. GRAPE. *Sci Data.* 2023;10:520. [doi:10.1038/s41597-023-02424-4](https://doi.org/10.1038/s41597-023-02424-4)
- Turpin A, Muthusamy V, Raviselvan M, McKendrick AM. LEI-SFD. *Transl Vis Sci Technol.* 2026;15(2):28. [doi:10.1167/tvst.15.2.28](https://doi.org/10.1167/tvst.15.2.28)

## Left out on purpose

| Item | Reason |
|---|---|
| UWHVF series summary and slope files | They hold outcomes for every patient, including protected ones |
| GRAPE images and annotations | Not needed for any planned analysis |
| Harvard-GDP | Outside the MVP; one record per patient; its licence forbids sharing modified copies |

## Rules for raw files

- Files are downloaded once over HTTPS from a pinned version, checked for size and SHA-256, then made read-only.
- A mismatch stops the run. Nothing is replaced or repaired automatically.
- Each file is checked again just before it is read.

## Code

The project's own code is under the [MIT License](../LICENSE), and its documents and figures are under [CC BY 4.0](../LICENSE-DOCUMENTS.md). Neither covers the datasets above, which keep the licences of their owners. Dependencies are listed in `uv.lock`, `renv.lock` and `dashboard/package-lock.json` and keep their own licences: see [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md).
