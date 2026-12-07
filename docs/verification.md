# Verification protocol

Rental data is inconsistent across sources. This project treats classification as an evidence problem, not a scraping problem.

## Hard filters

A listing can only be an exact match when all of these are confirmed:

- Allowed Manhattan neighborhood
- 2 bedrooms
- 1 bathroom
- Rent at or under $5,000/month
- January lease window, flexible by a few weeks
- Doorman
- Elevator
- Laundry in unit or in building

## Evidence rules

1. Recheck every hard filter on every refresh. Do not copy labels forward from an older snapshot.
2. A missing field on one listing page is not proof that an amenity is absent.
3. Before calling anything unconfirmed, check the same unit and building on other major sources and official building pages.
4. Distinguish confirmed present, confirmed absent, conflicting evidence, and genuinely unconfirmed.
5. When sources conflict, use the conservative supported label.
6. Every near-miss must show the specific reason it fails.
7. Deduplicate the same unit across sources and retain source links.
8. Remove stale listings and recompute all counts from the final cards.
9. Audit the finished page against the evidence check before deployment.
10. Report anything that could not be verified instead of guessing.

## Why this matters

An early version labelled several buildings as laundry-unconfirmed because the evidence already on the page was incomplete. A building-by-building recheck showed that every listing actually had laundry in unit or in building. The protocol above was added to prevent that class of mistake from returning after future refreshes.
