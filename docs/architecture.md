# Architecture

## Overview

NYC Rental Listings is a static, mobile-first web page backed by a scheduled research and verification workflow.

```text
Public listing sources
        |
        v
Scheduled scan and deduplication
        |
        v
Hard-filter verification and audit
        |
        v
Static HTML snapshot
        |
        v
Vercel production deployment
        |
        v
Shareable public link
```

## Frontend

The frontend is a single static page using HTML, CSS, and vanilla JavaScript. It provides:

- Neighborhood filters for the 11 location options covering Manhattan below 59th Street to South Ferry
- Text search
- Rent sorting
- Exact-match and near-miss sections, with large 1 bedroom flex units in near-misses only
- A compact "One question away" section near the top, recomputed from each scan, listing true 2 bedroom near-misses whose only blocker is one answerable question. Flex units are excluded from this section and appear only in near-misses
- Session shortlist
- True-cost calculator
- Tour checklist
- Source listing and Apple Maps links

Keeping the frontend static makes the page fast, inexpensive to host, and easy to share without accounts or a database.

## Snapshot model

The page intentionally shows a checked snapshot rather than pretending to be a live feed. Each scan produces a new snapshot with a checked date in the title. The Refresh button reloads the latest published snapshot and shows a progress bar while preventing duplicate clicks.

## Deployment

Production is hosted on Vercel at:

https://nyc-rental-listings.vercel.app

After every successful scan and audit, the refreshed page is exported and deployed to the same Vercel project, which is the primary shareable link. The public URL stays stable while the content changes.

The exported page inlines the hero photo and other assets. The deployment helper in `scripts/deploy_vercel.py` extracts those assets, compresses images, splits any large script into chunks loaded in order, and uploads each file separately before creating the production deployment. It expects the Vercel team ID in the `VERCEL_TEAM_ID` environment variable; no team ID or credential is stored in this repository.

## Trade-offs

- Static hosting is simple and reliable, but updates require a new deployment.
- A session shortlist avoids accounts and databases, but it is not shared across devices.
- Scheduled verification is more trustworthy than blind scraping, but listing data can still change between scans.

## Update boundary

Updates are website-only. The workflow does not contact leasing agents or building contacts; it publishes the latest verified information on the page with a short line on what to inquire about.
