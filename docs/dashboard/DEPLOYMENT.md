# How the website is published

The host is Vercel, as the owner decided. The address is [ophthastat.vercel.app](https://ophthastat.vercel.app). The owner approved the [publication inventory](../PUBLICATION_INVENTORY.md) on 27 December 2026, and the site went online on 29 December. Settings, terms and what to do when something goes wrong are in [release and rollback](../RELEASE_AND_ROLLBACK.md).

## Two kinds of build

| Command in `dashboard/` | Documents page |
|---|---|
| `npm run build` | Lists the documents without links |
| `npm run build:release` | Links work. PDF and HTML files are copied into the site after a comparison with their checksums. Markdown files open on GitHub, so **the repository has to be public first** |

`npm run dev` links to the copies on the same computer. It serves only the listed documents and only to that computer.

## Before each deployment

```
uv run ophthastat dashboard --check
cd dashboard
npm ci
npm test
npm run build:release
npm run scan
npm run e2e -- --trace off
```

After it, run the browser tests again at the public address: `SITE_URL=https://ophthastat.vercel.app/ npm run e2e -- --trace off`. `npm run screenshots` and `npm run measure` understand the same variable.

If a document changed, run `uv run ophthastat dashboard` first. Otherwise the release build stops, because the checksum in the index is old.

## Search engines

Three settings ask search engines not to list the site: the `X-Robots-Tag` header on every file, the `robots` line in each page, and a `robots.txt` that lets crawlers read both. This is a request and not access control. It does not apply to GitHub. To allow listing later, remove the header from `vercel.json` and the line from `index.html` and `404.html`, and adjust the browser test.

## Another host

Pages follow a `#` in the address and all paths are relative, so any static host works. `dashboard/deploy/github-pages.yml` is an unused template for GitHub Pages, which cannot send the security headers and needs GitHub Actions.
