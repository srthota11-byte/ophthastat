# Release and rollback

## Website at Vercel

| Setting | Value |
|---|---|
| Account | The owner's personal account on the Hobby plan, 0 USD a month. The [terms](https://vercel.com/legal/terms) allow Hobby for personal, non-commercial use, which fits a research portfolio without sales, ads or paid work |
| Root directory | `dashboard`, with files outside it included, because the build copies PDF and HTML documents from `docs/` |
| Framework, Node | Vite; Node 22 |
| Install, build, output | `npm ci`; `npm run build:release && npm run scan`; `dist`. A failed scan stops the deployment |
| Environment variables, functions, databases, analytics, custom domain | None |
| Addresses | Pages follow a `#`, so no rewriting is needed. Documents are at `/documents/docs/…`. Unknown addresses show `404.html` |
| Cache | Files in `/assets/` carry a checksum in their names and are kept for a year. Everything else is checked at each visit |
| Headers | In `dashboard/vercel.json` |
| Deployments by push | Off (`deploymentEnabled: false`). Each deployment is a decision |

Limits read on 27 December 2026: 100 deployments a day and [other limits](https://vercel.com/docs/limits). If a free limit is reached, Vercel pauses the site; it does not bill a Hobby account.

## If something is wrong

| Problem | Do this |
|---|---|
| The website shows an error or a wrong file | In Vercel, open the project, choose the last good deployment and use "Instant Rollback". If there is none, delete the deployment |
| The website must go offline | Delete the project at Vercel. The repository is not affected |
| A document has a mistake in wording | Correct the source, render, run the checks, release 1.0.1. **Never replace a published tag** |
| A result looks wrong | Do not edit the result file. Open an issue, describe the difference, and correct the presentation if the result file is right |
| Private information is found | 1. Make the repository private. 2. Take the website offline. 3. If it is a key, revoke it first. 4. Remove the information, then decide about the history. Copies made meanwhile cannot be called back |
| The release itself is wrong | Mark it as a pre-release or delete it on GitHub, keep the tag, and publish 1.0.1 |

The tags `sap-v1.0` and `confirm-v1` are evidence. They are never moved or used for a release.

## Maintenance

Corrections, security updates of packages and hosting only. After any update of packages: `npm test`, `npm run build:release`, `npm run scan`, `npm run e2e -- --trace off`, and `uv run pytest`. New research needs a new, separately authorised project phase.
