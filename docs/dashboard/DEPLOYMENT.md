# Preparing the dashboard for hosting

**Nothing is deployed, and no service is connected.** This page is for the day the owner authorises a release. The [blockers](../PUBLIC_RELEASE_READINESS.md#what-blocks-a-release) come first: license, author name, the owner's name in the files, hosted checks, one tag, and an expert reading.

## What a host needs

| Item | Value |
|---|---|
| Folder of the project | `dashboard` |
| Node | 22 (`.nvmrc`); at least 22.12 |
| Install, build | `npm ci`, then `npm run build && npm run scan` |
| Folder to publish | `dashboard/dist` |
| Secrets | None |
| Settings | Two optional ones, below |
| Server rules for addresses | None: pages follow a `#` in the address, and all paths are relative, so any folder of any static host works |

## Links to documents

| Setting at build time | Effect |
|---|---|
| Nothing (default) | The documents are listed without links |
| `VITE_DOCUMENT_LINKS=released` and `VITE_DOCUMENT_BASE_URL=https://…` | Each document links to that address followed by its path in the repository, such as `docs/FINAL_RESEARCH_BRIEF.pdf` |

After the repository is public, the base address can be `https://github.com/srthota11-byte/ophthastat/blob/main`. **Do not set it before**, because visitors would meet broken links.

`npm run dev` links to the copies on the same computer. It serves only the listed documents and only to that computer.

## Choice of host

| | Vercel | GitHub Pages |
|---|---|---|
| Works while the repository is private | Yes, from a personal account | Not with GitHub Free, which needs a public repository |
| The site itself | Public or protected, by its settings | Always public |
| Security headers | Set in `dashboard/vercel.json` | Cannot be set |
| Needs GitHub Actions, which starts no job at present | No | Yes, for the prepared workflow |
| Cost | Free plan for personal use; check its terms at the time | Free for public repositories |

**Recommendation: Vercel**, because it does not depend on GitHub Actions and can send the security headers. Sources, read on 27 December 2026: [GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site), [Vercel limits](https://vercel.com/docs/limits), [Vercel Git settings](https://vercel.com/docs/project-configuration/git-configuration).

## Vercel, once authorised

1. In the owner's account, import the repository and set the root directory to `dashboard`. The other settings come from `vercel.json`.
2. Automatic deployments are off in `vercel.json` (`"deploymentEnabled": false`). Remove that line to deploy on each push.
3. Decide whether search engines may list the site. To allow it, remove the `X-Robots-Tag` header from `vercel.json` and the `robots` line from `index.html`, and adjust the browser test that expects the line.

## GitHub Pages, once authorised

1. Make the repository public, which is a separate decision.
2. In the settings of the repository, choose GitHub Actions as the source for Pages.
3. Copy `dashboard/deploy/github-pages.yml` to `.github/workflows/dashboard.yml` and push. It runs only when started by hand.

While the file stays in `dashboard/deploy/`, GitHub ignores it. The workflow has never run.

## Before going live

```
uv run ophthastat dashboard --check
cd dashboard
npm ci
npm test
npm run build
npm run scan
npm run e2e -- --trace off
```

Then open the deployed site and check the notices, the seven pages, the document links and one phone. To take the site down, delete the deployment at the host.
