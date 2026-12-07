# NYC Rental Listings

A mobile-first Manhattan rental tracker that turns a messy apartment search into a clear, shareable shortlist.

**Live demo:** https://nyc-rental-listings.vercel.app

## Why I built it

Apartment hunting in Manhattan usually means checking the same criteria across StreetEasy, Zillow, Apartments.com, HotPads, Realtor.com, Redfin, RentHop, Compass, and building websites. Listings duplicate each other, amenities are inconsistent, and a missing field on one site often gets mistaken for proof that a feature does not exist.

This project collects the strongest candidates into one page, separates exact matches from near-misses, and explains exactly why each near-miss fails a requirement.

## Search criteria

- Manhattan only: Midtown, Chelsea, West Village, Lower West Manhattan, Lower East Side, and Financial District
- 2 bedrooms, 1 bathroom
- Doorman and elevator
- Laundry in unit or in building
- Maximum rent: $5,000/month
- January lease start, flexible by a few weeks

## Features

- Exact matches and clearly flagged near-misses
- Neighborhood, search, and rent sorting filters
- Listing cards with rent, availability, amenities, and source links
- Apple Maps links for every address
- Session shortlist with copy and email sharing
- True monthly cost calculator
- Tour and verification checklist
- Neighborhood coverage summary
- iPhone-first responsive layout
- Refresh progress indicator with duplicate-click protection

## Data verification

A listing is only an exact match when every hard filter is confirmed. Before classification, each listing is checked for neighborhood, beds, baths, rent, lease timing, doorman type, elevator, and laundry.

Missing amenity data on one source is not treated as proof that the amenity is absent. The same unit and building are checked across other listing sources and official building pages before anything is labelled unconfirmed. Conflicting evidence is handled conservatively, and near-misses show the specific reason they fail.

See [docs/verification.md](docs/verification.md) for the full protocol.

## How updates work

Scheduled scans run daily at 8:30 AM and 4:00 PM ET. Each scan:

1. Searches major public listing sources.
2. Deduplicates the same unit across sources.
3. Verifies every hard filter.
4. Recomputes exact-match and near-miss counts from the final cards.
5. Audits prices, dates, labels, coverage, and source links.
6. Deploys the refreshed static page to Vercel.
7. Verifies the public Vercel page loads without login.

See [docs/architecture.md](docs/architecture.md) for the system design.

## Tech stack

- HTML, CSS, and vanilla JavaScript
- Static hosting on Vercel
- Python deployment helper using the Vercel connector available in the build environment
- Scheduled research and verification workflow

## Run locally

Open `index.html` in a browser, or serve the folder with any static file server:

```bash
python3 -m http.server 8000
```

Then visit `http://localhost:8000`.

## Repository structure

```text
.
├── index.html
├── assets/
│   └── hero.svg
├── docs/
│   ├── architecture.md
│   └── verification.md
└── scripts/
    └── deploy_vercel.py
```

## Notes

The live page is a published snapshot, not a live feed. Rent, availability, and amenities should always be re-confirmed on the source listing before booking a tour.

The hero photograph used on the live personal deployment is replaced with a simple SVG in this repository to avoid redistributing an image without a confirmed license.
