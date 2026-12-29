# Final privacy audit

Phase 10, 27 December 2026. It covers everything that becomes visible when the repository and the website are published. The owner's email address is described here and not repeated.

**Searched:** all files of the current version, all commits of all branches with their messages and authors, tags, workflow logs, PDF, HTML and PNG metadata, the built website and its hosting settings. Method: pattern searches for keys, tokens, passwords, private keys, email addresses, names, phone numbers and local paths, followed by reading the hits.

## Findings

| # | Where | What becomes public | Needed? | Recommended action | Effect of removal on reproducibility | Approval needed before release |
|---|---|---|---|---|---|---|
| 1 | Tag `sap-v1.0`, the tagger field | **The owner's personal email address** and account name | No | **Remove.** Replace the tag with one of the same name, at the same commit `3eca4b5`, with the same message and date and without the address | None. The tag still marks the same frozen plan. Its own identifier changes, and no file refers to that | **Required**, because a tag is replaced |
| 2 | README, documents, website, citation, licenses, PDF metadata | "Suhas Thota", "undergraduate student at UC San Diego" | Yes, as attribution | Keep | None | Given on 27 December 2026; confirm with the inventory |
| 3 | Address of the repository, in about 20 files | GitHub user name | Yes | Keep | Links would break | Confirm |
| 4 | Access log (first entry), `config/protected_access.yaml`, two tests | First name, as the person who approved the protected run, with date and time | Yes: it is the record of the approval | Keep. The log is immutable | Removal would break the chain of checksums in the log | Confirm |
| 5 | Every commit | Author and committer are "Claude", with a no-reply address. GitHub will list Claude, and not the owner, as the contributor | It is the true record | Keep. Do not describe it differently | Rewriting would change every commit identifier, see below | Confirm |
| 6 | Messages of nearly all commits | A link to the private work session. It names no person. It is meant to open only for the owner | No | Keep, and **check in the session's sharing settings that it is not shared**. Removing it needs a rewritten history | As above | **Required** |
| 7 | [PUBLIC_RELEASE_READINESS.md](PUBLIC_RELEASE_READINESS.md), section "Use of an AI assistant" | A statement that an AI assistant wrote code, analyses and documents under the owner's direction | It is an accepted, dated audit and is accurate | Keep unchanged. The README, website, release notes and portfolio contain no such statement, as the owner asked | None | Confirm |
| 8 | Branch `phase2-r-environment` | One early commit that is not in `main`: a check of the R installation on Windows, with paths, user name and time zone already left out | No | Delete the branch. `main` contains the later and complete work | None | **Required**, because it deletes a branch |
| 9 | GitHub Actions | Logs of 64 runs, some showing the account name, and red marks of runs that never started | Partly | Keep. They show no address or key | None | Confirm |
| 10 | [PROTECTED_EXECUTION_READINESS.md](PROTECTED_EXECUTION_READINESS.md) | Folder names of the temporary Linux computer | No | Keep. They identify nobody | None | No |
| 11 | Several documents | Types of computer used (Windows desktop, MacBook) | Useful for reproduction | Keep | Slight loss | No |
| 12 | `renv.lock`, `dashboard/public/licenses.txt` | Names and addresses of the authors of packages, as they published them | Yes, for licenses | Keep | Would break license notices | No |

**Not found:** keys, tokens, passwords, cookies, private keys, environment files, phone numbers, or personal data in screenshots and image metadata. PDF files name only the author and the title. The website needs no secret and sets no cookie. It stores the chosen color theme in the visitor's own browser and sends nothing.

## Owner's approval

On 27 December 2026 at 23:34 UTC the owner chose "Approve with recommended cleanup" for this audit and the [publication inventory](PUBLICATION_INVENTORY.md). The approval covers all findings above: the email address is removed from the tag, the old branch is deleted, documents are licensed under CC BY 4.0, and the repository and the website are published with the full original history.

**Done on 29 December 2026.** The tag was replaced and the branch deleted before the repository became public. A copy cloned without signing in shows only the no-reply addresses, in all commits and tags. GitHub may keep the replaced tag object for a while. It has no link, and its identifier is written nowhere in this repository.

## Why the history should stay

A rewritten or freshly started public repository would remove findings 5 and 6. It would also cost the main evidence of the study:

- The access log and the released result name commit `c427c13` as the code that ran. After a rewrite that commit would not exist.
- The order "plan frozen, models frozen, one run, result" can be checked only in the original history.
- A copy with one clean commit would have to ask readers to trust the order of events.

**Recommendation: publish the original history, replace the one tag, delete the one old branch.** If the owner prefers a clean copy, the original repository should stay private and unchanged, and the public copy must say that the history was removed and that the commit identifiers in the documents refer to the private original.

## Website and hosting

The page source, headers and files name the author and the GitHub account only. The address of the site depends on the name of the project at Vercel and must not contain the name of the Vercel team. Vercel keeps technical logs of visits under its own terms; the project adds no analytics.

## After publication

What is public can be copied at once. Making the repository private again does not call back copies.
