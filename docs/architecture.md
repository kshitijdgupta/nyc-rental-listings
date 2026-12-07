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

- Neighborhood filters
- Text search
- Rent sorting
- Exact-match and near-miss sections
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

After every successful scan and audit, the refreshed page is exported and deployed to the same Vercel project. The public URL stays stable while the content changes.

## Trade-offs

- Static hosting is simple and reliable, but updates require a new deployment.
- A session shortlist avoids accounts and databases, but it is not shared across devices.
- Scheduled verification is more trustworthy than blind scraping, but listing data can still change between scans.
