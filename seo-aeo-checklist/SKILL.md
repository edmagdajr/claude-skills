---
name: seo-aeo-checklist
description: >
  Scored (0-100 + letter grade) SEO + AEO/GEO audit and launch checklist for ANY website on ANY
  platform (WordPress, Wix, Squarespace, Shopify, Webflow, Duda, static/Netlify, custom, etc.). Use
  this whenever building, launching, QA-ing, grading, or auditing a site — or when the user says "run
  the SEO checklist", "audit this site", "grade this site's SEO", "is this site ready to launch", "score
  this URL", "SEO-AEO-Checklist", "check llms.txt / schema / sitemap / robots", "AEO audit", "is the
  site optimized for AI answers / answer engines", or asks whether a site has the SEO + AEO essentials.
  It auto-detects the platform, crawls the live site with a bundled Python script, and returns a
  weighted 0-100 scorecard across 9 categories plus a manual off-site checklist. Local-SEO scoring is
  applied only to local-business sites and renormalized out for non-local sites so scores stay fair.
  Reach for it even when "checklist" isn't said but the task is clearly "is this site built right for
  search and AI".
---

# SEO-AEO-Checklist

A repeatable, platform-agnostic framework for auditing and launching websites. It answers one question
objectively: **is this site built right for search engines AND answer engines?** It returns a weighted
**0–100 score with a letter grade**, a per-category breakdown with evidence for every check, and a short
list of off-site items that must be verified by hand.

It works on any site — the bundled script auto-detects the platform (WordPress, Wix, Squarespace,
Shopify, Webflow, Duda, HubSpot, static hosts, or custom) and adapts (e.g. it finds Yoast/WordPress
sitemap indexes, not just `/sitemap.xml`). It also detects whether the site is a **local business** and
only then scores the Local SEO category; for non-local sites (SaaS, publishers, e-commerce brands) that
category is renormalized out so they aren't penalized for lacking a storefront.

## When to use it

Three situations: (1) **pre-launch QA** on a new build, (2) **grading** an existing or competitor site
to find gaps, and (3) **spot-checking** one thing ("does it have llms.txt and allow AI crawlers?").
Default to the full audit unless the user asks for a single item.

## Do not crawl until asked

The audit makes live HTTP requests to the target site and to Google's PageSpeed API. If the user is
still designing the checklist, comparing versions, or hasn't picked a target, **do not run the
script** — discuss the framework instead. Only crawl once the user names a site and says go.

## Workflow

### Step 1 — Collect inputs (one short round of questions)

You need the URL. These sharpen the score if the site is a local business:

- **Business name**, **city / service area**
- **Target phone** and **address/city** (for NAP consistency)
- **Top 2–5 keywords** (checked in title/H1/meta)
- **Sibling domains** if this is part of a network of related sites (flags cross-linking — a doorway
  fingerprint to avoid)

If the user just says "audit example.com", run with the URL alone. The script auto-detects local vs
non-local; override with `--local` / `--not-local` if it guesses wrong.

### Step 2 — Run the auto-audit

```bash
python3 scripts/audit.py \
  --url https://example.com \
  --business-name "Example Co" \
  --city "Anytown" \
  --phone "555-555-0100" \
  --address "Anytown, ST" \
  --keywords "widgets, custom widgets, anytown widgets" \
  --output report.md --json scorecard.json
```

- `--not-local` / `--local` — force the profile if auto-detection is wrong.
- `--psi-key <KEY>` — PageSpeed Insights API key (optional; the call works without one but can be
  rate-limited). `--skip-psi` skips PageSpeed entirely (the category is renormalized out).
- `--sibling-domains a.com,b.com` — flag portfolio cross-linking.

Stdlib-only — no `pip install`.

### Step 3 — Generate the two deliverables

The audit's `scorecard.json` feeds a second bundled script that writes the two documents that ARE the
product of a run:

```bash
python3 scripts/reports.py --scorecard scorecard.json \
  --client-report client_report.md \
  --internal-doc internal_ops.md
```

1. **`client_report.md` — client-facing.** Overall grade + a plain-English verdict, the category
   scorecard, then priorities split into **Quick Wins → Medium-Term → Longer-Term & Ongoing** (each fix
   labeled with the score points it adds back), off-site opportunities, and a **12-Month Growth Outlook**
   that sells the compounding value of staying engaged. Brand-neutral: it leaves "Prepared for / Prepared
   by" blank — fill in branding when the user provides it.
2. **`internal_ops.md` — internal (operator only).** Splits every fix into **what the automated agent
   will execute** vs. **what the operator must do or collect** (access, GBP, GA4, NAP, approvals, review
   generation), an **access checklist** that blocks kickoff, a 12-month internal outlook, and a hand-off
   note to the `local-seo-optimizer` skill.

The triage is automatic: `reports.py` classifies each imperfect check by effort (Quick→Quick Win,
Moderate→Medium, Heavy/ongoing→Later) and ranks within each tier by how many grade points the fix
recovers. After generating, refine the narrative/verdict with judgment where the canned text is generic,
but the structure and prioritization come from the script so every run is consistent.

### Step 4 — Present & offer next steps

Present both files. Lead the client report with **platform + profile + overall grade**; surface the
**⚠️ warnings** and the manual off-site items. Then offer to (a) re-run after fixes to show the score
delta, (b) fix detectable issues directly if you have access to the site source, (c) batch-audit several
sites into a comparison scoreboard, or (d) schedule a recurring monthly audit to track the score climbing.

### Hand-off to local-seo-optimizer

If the client signs, the deliverables are designed to drop straight into the `local-seo-optimizer` skill:
its implementation phases map onto the internal doc's "agent will execute" table, and the "operator must
do" list is the parallel human workstream. Re-running this audit monthly tracks progress.

## The overall 0–100 score — weighting and rationale

Weights reflect what actually moves SEO + AEO outcomes, not a naive equal split. Total = 100.

| # | Category | Weight | Why this weight |
|---|---|---|---|
| 1 | Technical Foundation & Indexability | **18** | Existential — if the site can't be crawled, canonicalized, and indexed, nothing else can rank |
| 2 | On-Page SEO | **17** | The core per-page ranking signals; applies to every page |
| 3 | Structured Data / Schema | **15** | Drives rich results AND gives AI/LLMs a clean, entity-level understanding of the business |
| 4 | AEO Content | **12** | Answer-engine visibility — the rising differentiator as search shifts to AI answers |
| 5 | Crawlability & AI Access | **10** | llms.txt + AI-crawler access; gates whether LLMs can read and cite the site |
| 6 | PageSpeed / Core Web Vitals | **9** | Real but over-weighted by most tools; treated as a tiebreaker |
| 7 | Local SEO & NAP | **8** | Decisive for local businesses; renormalized out for non-local sites |
| 8 | Analytics & Tracking | **6** | Operationally vital but not itself a ranking signal |
| 9 | Content & Authority | **5** | Supporting signal — depth, freshness, and topical authority |

**Grade scale:** A ≥90, B ≥80, C ≥70, D ≥60, F <60. Each category scores `earned / possible` of its
point pool and is combined by the Weight column into the overall 100. Any category that can't run
(PageSpeed skipped, or Local SEO on a non-local site) is renormalized out so the site is never
penalized for a check that didn't apply.

See `references/scoring-rubric.md` for the full per-check breakdown — what each check detects, its
points, and the fix when it fails.
