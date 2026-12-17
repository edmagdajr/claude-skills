---
name: nap-consistency
description: >-
  SEO NAP (Name, Address, Phone) skill. Use this ANY time the user mentions "NAP", "NAP for
  SEO", "NAP consistency", "NAP audit", "NAP citations", or "name address phone" — treat any
  mention of NAP as a trigger for this skill. It audits, standardizes, DEPLOYS, and builds a
  local business's name/address/phone across its live website and online citations. Also
  triggers on "citation building", "citation consistency", "listing consistency", "build my
  citations", "get listed on directories", "get us on the map listings", inconsistent
  business info across the web, or requests to check, fix, deploy, or standardize NAP across
  Google Business Profile, Apple Maps, Bing Places, Facebook, Yelp, or industry directories.
  Also generates/deploys LocalBusiness JSON-LD schema and corrects NAP on a live site's
  footer/contact page. Reach for it even when the user only says "our address is different
  on Google than our site" without naming NAP explicitly.
---

# SEO: Name, Address, Phone (NAP)

## What NAP is and why it matters

NAP stands for **Name, Address, Phone number** — the core identity fields of a local
business. Search engines (and the AI answer engines now sitting on top of them) build
confidence in a business by cross-referencing these fields across the website, Google
Business Profile, and third-party directories. When the fields disagree — "Ave" here,
"Avenue" there, a tracking phone number on one listing, a missing suite on another —
confidence erodes, local rankings suffer, and customers get sent to the wrong place.

This skill takes a business from "info is inconsistent / not listed" to "one canonical NAP,
deployed live on the site and built out across every important citation." It doesn't just
report problems — it **deploys** the fix on the live site and **builds** the citations.

## Step 1 — Intake (ALWAYS start here)

Open every engagement with a single intake message. Ask for the business details and, in
the same message, tell the user exactly what you'll do and which citations you'll build.
This sets expectations up front. Use this template (adapt the wording naturally):

---
**To run your NAP audit and build-out, I need your canonical business details:**

1. **Business name** — exactly as it should appear everywhere (brand/legal name)
2. **Website URL**
3. **Full address** — street, suite/unit, city, state, ZIP
4. **Primary phone** — the main local number customers should reach

**Anything else that helps (optional):** business category/industry, hours, service-area
vs. storefront, existing Google Business Profile link, any listings you already manage,
website platform (WordPress, Wix, Squarespace, Shopify, Webflow, etc.), and any secondary
locations.

**Here's what I'll do with it:**

- **Audit** your website (home, contact, footer, schema) and your existing citations for
  NAP consistency, and flag every mismatch.
- **Deploy** the corrected canonical NAP on your live site (footer, contact page, and
  `LocalBusiness` schema) once you approve it.
- **Build / claim** your citations, starting with the top-tier listings below.

**Top-level citations I'll build first (Tier 1 + aggregators):**
Google Business Profile · Apple Maps (Apple Business Connect) · Bing Places · Facebook ·
Yelp · Instagram — plus the data aggregators (Data Axle, Localeze/Neustar, Foursquare) that
syndicate your NAP to dozens of smaller directories automatically. After those, I'll cover
general directories and any industry-specific ones for your vertical.
---

Wait for the user's details (and any "additional criteria") before proceeding. Don't guess
the NAP — an audit against the wrong canonical value is worse than none.

## Step 2 — Lock the canonical NAP

From the intake, pin down the one correct version and the style rules that go with it:

- **Name**: exact brand/legal name. Decide whether descriptors ("LLC", "Inc.") are part of
  it. Keyword-stuffed names ("Example Plumbing — Best Emergency Plumber Anytown") violate
  Google's guidelines — flag them, don't propagate them.
- **Address**: pick ONE abbreviation style ("Street" vs "St", "Suite" vs "Ste") and use it
  everywhere.
- **Phone**: one primary local number in one format. Call-tracking numbers are the most
  common source of mismatches — note them, don't treat them as canonical.

Record it with `scripts/normalize_nap.py`, present it back to the user, and get a thumbs-up
before deploying anything.

## Step 3 — Audit the website + citations

Inventory every place NAP appears (site pages, footer, schema, GBP, each directory), record
what each shows, and compare against canonical with `normalize_nap.py`. It distinguishes
formatting-only differences from genuine data mismatches so you prioritize real problems.
Full procedure and the findings-table format: `references/audit-workflow.md`.

## Step 4 — Deploy NAP on the live site

This is a real deployment, not a recommendation. Generate the canonical NAP block and
`LocalBusiness` JSON-LD (`scripts/generate_schema.py`), then push them live via the browser:
footer, contact page, and `<head>` schema. Work one location at a time and re-verify each
rendered page. Full safe procedure: `references/deploy-live-site.md`.

## Step 5 — Build and set up the citations

Actively claim/create the listings, not just track them. Start with the top-tier set named
in the intake (Google Business Profile → Apple → Bing → Facebook → Yelp → Instagram), then
the aggregators, then general and industry directories. Enter the canonical NAP verbatim on
each. Track progress in an xlsx tracker so nothing is missed and everything can be verified.
Full build procedure, priority order, and tracker structure: `references/citation-building.md`.

## Normalization: why it matters

Two NAP entries can be "the same" while differing character-by-character (`(555) 555-0100`
vs `555.555.0100`; `123 Main St` vs `123 Main Street`). Naive string comparison drowns you
in false positives. `scripts/normalize_nap.py` reduces each field to a canonical comparison
form (uppercased, punctuation-stripped, street types and directionals standardized, phone
reduced to digits) so you compare *meaning*, not formatting.

```
python scripts/normalize_nap.py --canonical canonical.json --candidates found.json
```

## Output expectations

Unless the user asks otherwise, deliver: a copy-paste **canonical NAP block** + style rules;
an **audit findings table** (one row per source); the **deployed** site changes (with a
page-by-page record of what changed); the **LocalBusiness JSON-LD**; and a **citation
tracker** (xlsx) showing what's been built/claimed and what's left. Prefer real deliverable
files over dumping everything into chat.

## Reference files

- `references/audit-workflow.md` — inventory sources and run the consistency audit.
- `references/deploy-live-site.md` — safely deploy NAP + schema on the live site.
- `references/citation-building.md` — build/claim citations (priority order + tracker).
- `references/schema-templates.md` — LocalBusiness JSON-LD templates, field + input notes.
