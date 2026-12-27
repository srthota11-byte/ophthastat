# Readiness for a public release

Phase 9, 27 December 2026. **The repository is not ready to be made public, and nothing was published.** Six decisions or steps are open, all listed first. No patient-level data and no credentials were found, in the files or in the Git history.

This is a technical check, not legal advice.

## What blocks a release

| # | Blocker | Who | What to do |
|---|---|---|---|
| 1 | **No license for the project's own code.** Without one, nobody may reuse it | Owner | Choose one; a recommendation is below. Then add `LICENSE`, and update `r/ophthastat/LICENSE`, `r/ophthastat/DESCRIPTION` and `pyproject.toml` |
| 2 | **No author name or affiliation** | Owner | Decide how to be named; then complete the [citation draft](drafts/CITATION.cff.draft) and move it to `CITATION.cff` in the main folder |
| 3 | **The owner's first name and account name are in the repository**, in the access log, the gate file, two tests and nine files with the repository's address. They are also in the history | Owner | Decide whether that is acceptable. The access log should not be edited, because each entry carries the checksum of the one before |
| 4 | **Hosted checks have never confirmed the later phases.** GitHub starts no job because of account billing | Owner | Settle the billing, or accept that the badge and the hosted results are missing. A public repository normally has free standard runners, but that was not tested |
| 5 | **One tag is missing on GitHub.** `confirm-v1` marks the commit of the protected run | Owner | Push it from a computer: `git tag confirm-v1 c427c13`, `git push origin confirm-v1` |
| 6 | **The manuscript has not been read by an expert** in ophthalmology or biostatistics | Owner | Ask for a review before calling it anything other than a research report |

## What was checked

| Item | Result | How |
|---|---|---|
| Patient-level data | **None found.** Every tracked table is a summary. No tracked table has a column with a patient, eye or record identifier | Column names of all 230 tracked CSV files; the test suite also refuses such files |
| Individual predictions and slopes | **None found** in files or history | Every path that ever existed in the history was listed; there are no `parquet`, `rds`, `pkl`, `npz` or `sqlite` files |
| Raw data archives | **None.** No path under `data/` or `artifacts/` was ever committed | Same list |
| Model artifacts | **None** | Same list |
| Small groups | A few data quality rows describe 2 to 6 people, for example "IOP above 40 mmHg: 5 patients". Both datasets are already public and the rows hold no identifiers. One could still hide counts under 10 before a release | Counts of people below 10 in all tables |
| Suspected repeated people | Only the number of pairs is given, never which records | Search of the documents |
| Git history | One table was renamed after its first commit. It held three summary rows. Nothing sensitive was removed later, so **no rewriting is needed** | All 84 commits before the ones that finish Phase 9; the final check repeats it |
| Credentials | **None.** Ten strings looked like cloud keys, but all are parts of images embedded in HTML files | Patterns for GitHub, AWS, Hugging Face and API keys, private keys and passwords, over every change in the history |
| Email addresses | Only those of package authors in `renv.lock`, and the no-reply address of the commits | Search of all text files |
| Personal information | First name and account name of the owner (blocker 3) | Search of all text files |
| Absolute paths | Two, in one runbook: [PROTECTED_EXECUTION_READINESS.md](PROTECTED_EXECUTION_READINESS.md). They name folders of a cloud machine and are harmless | Search of all text files |
| Commit messages | Each ends with a line naming the AI assistant and a private session link. The links open only for the owner. The assistant is the author of all commits, not the owner | `git log` |
| PDF files | The metadata name the typesetting program and no person | `pdfinfo` |
| Links | All links of the README to files work | `test_final_report.py` |

## Use of an AI assistant

The code, analyses and documents were written with an AI assistant under the owner's direction. Most journals ask authors to state this, and none accepts an assistant as an author. The commit history shows it openly. The owner should add a statement in their own words.

## Data: permissions and citations

No data are redistributed. The program downloads them from their publishers and checks them.

| Dataset | License | May it be shared? | Citation |
|---|---|---|---|
| UWHVF | BSD 3-Clause, applied by its authors to the data | Yes, with the copyright notice. The project does not do so | Montesano 2022, [10.1167/tvst.11.1.1](https://doi.org/10.1167/tvst.11.1.1) |
| GRAPE workbook | CC0 1.0 | Yes. The authors ask for a citation | Huang 2023, [10.1038/s41597-023-02424-4](https://doi.org/10.1038/s41597-023-02424-4) |
| LEI-SFD (synthetic) | BSD 3-Clause, applied by its authors to the data | Yes, with the copyright notice | Turpin 2026, [10.1167/tvst.15.2.28](https://doi.org/10.1167/tvst.15.2.28) |

The BSD licenses do not allow the names of the authors or institutions to be used as an endorsement. Details are in [data sources](DATA_SOURCES.md).

**Figures and tables.** All 11 final figures and all earlier ones were drawn by this project from its own summary tables. None was copied from a paper.

## Third-party code

No third-party source code is copied into the repository. Packages are named in `uv.lock` and `renv.lock` and installed by each user.

| Part | Licenses |
|---|---|
| Python packages | MIT, BSD, Apache 2.0, PSF, MIT-CMU |
| R packages (77 in the lock file) | Mostly MIT; about 25 are GPL, among them `lme4`; single ones use Apache 2.0, BSD, LGPL, MPL or Artistic 2.0 |
| CmdStan and Stan | BSD 3-Clause |
| HTML documents | Contain the style files of Quarto and Bootstrap (MIT) |

## Recommended license (not chosen)

| Part | Recommendation | Why |
|---|---|---|
| Code | **MIT** | Short, well known, and close to the licenses of the data and most packages |
| Documents and figures | **CC BY 4.0** | Allows reuse with credit |

The R code calls GPL packages but does not contain them. Permissive licenses are common for such scripts. If the owner wants no doubt at all about the R package in `r/`, GPL-3 for that folder alone is the cautious choice. Apache 2.0 is an alternative for the code if an explicit patent clause matters.

## Dependencies and documents

- Python and R versions are locked. `renv` itself must be installed first on a new computer; the README now says so.
- CmdStan 2.39.0 and a C++ compiler are not locked by a file; their versions are written in the documents.
- The data must be fetched from three hosts. If one closes, the study cannot be rebuilt from this repository alone.
- The README, report, brief, supplement, register and audits are complete. The initial report stays unchanged as a milestone. It predates the confirmatory results and does not mention them; the README says so.

## Steps on the day of a release

1. Decide blockers 1 to 3 and update the files.
2. Scan again: `git log --all --name-only`, and the tests in `tests/python/`.
3. Read the final report once more as an outsider would.
4. Push the tag, make the repository public, and let the hosted checks run.
5. Only then create a release, and a DOI if wanted.

Each step needs the owner's own decision. None is authorized by Phase 9.
