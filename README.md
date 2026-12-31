# Search Viral / New Location

Find places that **actually just opened** — a new cafe, restaurant, venue, or
branch — and return a short list where every row carries its proof: a source
link, the opening-evidence date, an address/district, and a Maps link.

Promo posts, old places reposting, and duplicates of places you already know
are rejected by rule, not by vibes.

## How it works

```mermaid
flowchart LR
    A[User query] --> B[Check user criteria]
    B --> C[Search social media with keywords]
    C --> D[Check location on Google Maps]
    D --> E[Verify information]
    E --> F[Dedupe vs known list]
    F --> G{Valid?}
    G -- No --> B
    G -- Yes --> H[Return the list]
```

1. **User query** — city, category, date range, target count.
2. **Check user criteria** — exact city, category, genuinely new opening or
   new branch, not a promo, viral/crowded when required, exclude list.
3. **Search social media with keywords** — `plan` prints a keyword matrix
   (opening phrases x Instagram/TikTok/Facebook/Threads/web). A human or an
   agent runs the searches and saves candidate posts. This tool does not
   scrape platforms and does not invent places.
4. **Check location on Google Maps** — address, district, pin; the social
   post and the Maps listing must agree.
5. **Verify information** — evidence of an actual opening (not a promo),
   a clear date inside the range, a second source when possible.
6. **Dedupe** — against everything already reported, recorded, or crossed off.
7. **Valid?** — if no, loop back with better keywords or more sources.
   The evidence bar never drops to fill the list.
8. **Return the list** — valid rows only; doubtful rows go to a separate
   *needs check* section, failures to *rejected* with reasons.

## Install

```bash
pip install git+https://github.com/KuroriShizuri/search-viral-new-location
```

## Usage

Generate the search plan:

```bash
search-viral-new-location plan --city Semarang --category cafe --since 2026-12-01
```

Validate collected candidates (JSONL, one candidate per line):

```bash
search-viral-new-location check --city Semarang --category cafe \
    --since 2026-12-01 --require-viral \
    --exclude "Old Cafe,Already Reported Place" \
    examples/candidates.example.jsonl
```

Output is a Markdown table: name, district, evidence date, source link,
Maps link, notes — plus *needs check* and *rejected* sections with reasons.

### Candidate fields

| Field | Required for "valid" | Meaning |
|---|---|---|
| `name`, `city` | yes | Place name; city must match the criteria exactly |
| `evidence_url` | yes | Source post/page proving the opening |
| `opening_evidence` | yes | Quoted text showing an actual opening, not a promo |
| `evidence_date` | yes | ISO date (`YYYY-MM-DD`) of that evidence |
| `address`, `district` | yes | Street address and district |
| `maps_url` | yes | Google Maps link for the place |
| `viral_signal` | when `--require-viral` | Crowd/queue/viral evidence |
| `category`, `notes` | no | Free text |

## Rules that keep the list honest

- A promo, discount, or giveaway post is **not** opening evidence.
- Evidence outside the requested date range is rejected.
- A place already on your known/exclude list is rejected as a duplicate.
- Missing address, district, Maps link, or viral signal does not pass
  silently — the row lands in *needs check*, never in the returned list.
- Stop when the target is met, sources are exhausted, or two loops add
  nothing new. Report that honestly instead of padding the list.

## Agent skill

`skills/search-viral-new-location/SKILL.md` packages this workflow for
coding/research agents: criteria first, keyword matrix, source + Maps link
for every row, dedupe before reporting.

## Development

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

No runtime dependencies; Python 3.10+ standard library only.

## License

MIT
