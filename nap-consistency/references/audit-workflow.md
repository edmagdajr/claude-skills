# NAP Audit Workflow

The audit answers one question: **does the business's Name, Address, and Phone match the
canonical version everywhere it appears?** Work in three passes.

## Pass 1 — Inventory the sources

Build a list of every place NAP is published. Group them:

- **On the website**: home page, contact page, footer (usually sitewide), about page,
  location/landing pages, and any embedded schema (`LocalBusiness` JSON-LD in `<head>`).
- **The primary listing**: Google Business Profile (the reference point most of the time).
- **Core directories**: Apple Maps, Bing Places, Facebook, Yelp, Nextdoor, Yellow Pages,
  Foursquare, and the data aggregators. See `citation-directories.md`.
- **Industry / niche directories**: depends on vertical (Healthgrades for medical, Avvo for
  legal, TripAdvisor for hospitality, etc.). See `citation-directories.md`.

To find existing citations, search the web for the business name in quotes plus the phone
number and plus the street address separately, e.g. `"Business Name" "555-555-0100"` and
`"Business Name" "123 Main St"`. Discrepant results are exactly what you're hunting for —
an old phone number surfacing means a stale citation exists somewhere.

If the Chrome browser tools are available, open each source and read the rendered NAP. If
not, use web search / fetch to gather what's publicly visible and note which sources need
the user to check while logged in (some listings only show editable fields to the owner).

## Pass 2 — Extract and normalize

For each source, record the Name, Address, and Phone exactly as shown. Put them in a JSON
file shaped like the `--candidates` input for `normalize_nap.py`:

```json
[
  {"source": "Website footer",   "name": "...", "address": "...", "phone": "..."},
  {"source": "Google Business",   "name": "...", "address": "...", "phone": "..."},
  {"source": "Yelp",              "name": "...", "address": "...", "phone": "..."}
]
```

Then compare against the canonical record:

```
python scripts/normalize_nap.py --canonical canonical.json --candidates found.json
```

The script normalizes both sides (street types, directionals, punctuation, phone digits)
and reports per-field match/mismatch so formatting-only differences don't masquerade as
real problems. A formatting difference (`Ste 200` vs `Suite 200`) is still worth fixing for
strict consistency, but the script labels it separately from a genuine data difference
(a wrong phone number), so you can prioritize.

## Pass 3 — Report and prioritize

Produce a findings table, one row per source:

| Source | Name | Address | Phone | Notes |
|--------|------|---------|-------|-------|
| Website footer | ✅ | ✅ | ✅ | canonical |
| Google Business | ✅ | ⚠️ formatting | ✅ | "Ste" vs "Suite" |
| Yelp | ✅ | ✅ | ❌ | old tracking number 555-555-0199 |

Prioritize fixes by impact:

1. **Google Business Profile** first — it feeds Maps, the local pack, and AI answers.
2. **Genuine data mismatches** (wrong phone, wrong suite) over formatting-only differences.
3. **High-authority directories** (Apple, Bing, Facebook, Yelp, data aggregators) next.
4. **Formatting-only** consistency last — real but lower impact.

End with a plain-language summary: how many sources checked, how many fully consistent, and
the top 3–5 actions in order.

## Reading the results carefully

Two nuances in how `normalize_nap.py` labels differences:

- **A "formatting" (FMT) result on the NAME field still deserves a human look.** The
  normalizer drops legal suffixes (LLC, Inc) and collapses punctuation, so
  "Example Auto & Repair" and "Example Auto Repair LLC" both reduce to the canonical and get
  labeled FMT. Dropped suffixes are usually fine, but an added/removed word or an
  "&" vs "and" swap can be a genuine brand-name discrepancy worth fixing — don't
  auto-dismiss NAME FMT results the way you would an address abbreviation.
- **Address input can be one field or components.** In the candidates JSON you can put the
  whole address in a single `address` string, OR split it into `address` (street only)
  plus `city`/`state`/`zip`. Either works — the script assembles a full address before
  comparing. Use whichever is easier from the source you're reading.
