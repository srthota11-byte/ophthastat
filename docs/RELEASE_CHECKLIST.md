# Release checklist for 1.0.0

**State: prepared, waiting for the owner's approval.** Steps under "After approval" have not been done.

## Before approval

- [x] Results, hypotheses, split and access log compared with their checksums
- [x] Author and disclaimers in documents, website and metadata
- [x] License files, notices and valid citation file
- [x] Privacy, security and license audits
- [x] Reporting checklists
- [x] Website built and tested with the settings of the host
- [x] Python, R, unit and browser tests on one Linux computer: [report](PHASE_10A_REPORT.md)
- [x] Release notes, changelog, inventory, rollback plan
- [ ] **Owner approves the [inventory](PUBLICATION_INVENTORY.md), the [privacy findings](FINAL_PRIVACY_AUDIT.md) and CC BY 4.0 for documents**

## After approval, in this order

1. [ ] Compare all checksums again at the release candidate
2. [ ] Replace the tag `sap-v1.0` without the email address, at the same commit; delete the branch `phase2-r-environment`
3. [ ] Push `confirm-v1` at `c427c136c2455bd97ddf41af4d14a38f957e1cd0`
4. [ ] Set description, topics and visibility of the repository to public
5. [ ] Open the repository without signing in; look at the first hosted run, if one starts
6. [ ] Deploy the website once; check the plan (Hobby) and the cost (0 USD)
7. [ ] Check the public address: seven pages, filters, charts, downloads, document links, headers, HTTPS, `noindex`, desktop and phone sizes
8. [ ] Add the address to README, website documents, portfolio and citation file; set the release date
9. [ ] Tag that commit `v1.0.0` and publish the GitHub release with the [notes](RELEASE_NOTES_v1.0.0.md)
10. [ ] Production screenshots, `PHASE_10_REPORT.md`, closure
