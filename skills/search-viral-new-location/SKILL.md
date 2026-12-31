---
name: search-viral-new-location
description: Find viral or newly opened places (cafes, restaurants, venues, new branches) in a city with evidence-first validation. Use when asked for new openings, viral spots, or new locations in an area.
---

# Search Viral / New Location

1. Lock criteria first: exact city, category, date range, target count,
   viral/crowd requirement, and the exclude list of already-known places.
2. Build the keyword matrix: opening phrases ("grand opening", "now open",
   "soft opening", "new branch", "baru buka", "cabang baru") x category x
   city, across Instagram, TikTok, Facebook, Threads, and web search.
   `search-viral-new-location plan` prints it.
3. For every candidate keep: source link, evidence date, quoted opening
   evidence, address + district, and a Google Maps link. A promo post is
   not opening evidence.
4. Cross-check the social post against the Maps listing; they must agree
   on name and location.
5. Dedupe against the exclude/known list before reporting anything.
6. Validate with `search-viral-new-location check` and return only valid
   rows. Doubtful rows go in a separate needs-check list with the missing
   piece named; never pad the list by lowering the evidence bar.
7. Stop at the target, when sources are exhausted, or after two loops with
   no new valid candidate — and say which one happened.
