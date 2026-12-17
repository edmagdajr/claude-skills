#!/usr/bin/env python3
"""
SEO-AEO-Checklist deliverable generator.

Reads a scorecard.json produced by audit.py and writes TWO deliverables:

  1. client_report.md   — client-facing. Grade + plain-English insight,
                          Quick Wins / Medium-Term / Longer-Term priorities
                          (ranked by score impact x effort), off-site
                          opportunities, and a 12-month growth outlook.
  2. internal_ops.md    — internal. What the automated agent will execute vs.
                          what the operator must do/collect, access
                          dependencies, a 12-month internal outlook, and a
                          hand-off note to the local-seo-optimizer skill.

Usage:
    python3 reports.py --scorecard scorecard.json \
        --client-report client_report.md \
        --internal-doc internal_ops.md

Brand-neutral: leaves "Prepared for" / "Prepared by" blank for you to fill.
"""

import argparse
import datetime
import json

# ---------------------------------------------------------------------------
# Per-check knowledge: effort, who owns it, the action, and why it matters.
# Matched by substring against the check label. First match wins.
# effort: Quick | Moderate | Heavy   owner: Agent | You | Both
# ---------------------------------------------------------------------------
KB = [
    ("https", "Quick", "Agent", "Force HTTPS sitewide and 301-redirect all http traffic",
     "Insecure or mixed pages erode trust and rankings"),
    ("robots.txt", "Quick", "Agent", "Add/repair robots.txt and reference the sitemap",
     "Search engines use it to crawl the site efficiently"),
    ("sitemap", "Quick", "Agent", "Generate an XML sitemap and reference it in robots.txt",
     "Tells search engines every page that should be indexed"),
    ("canonical", "Quick", "Agent", "Add self-referential canonical tags on every page",
     "Prevents duplicate-content dilution across URLs"),
    ("404", "Moderate", "Agent", "Return a real 404 status with a branded not-found page",
     "Soft-404s waste crawl budget and confuse indexing"),
    ("favicon", "Quick", "Agent", "Add a favicon and touch icons",
     "Brand trust and a clean browser/SERP presentation"),
    ("viewport", "Quick", "Agent", "Add the mobile viewport meta tag",
     "Google indexes mobile-first; this is required for it"),
    ("llms.txt", "Quick", "Agent", "Publish an llms.txt describing the business, services and key pages",
     "Guides AI assistants to accurate, citable information"),
    ("AI crawlers", "Quick", "Agent", "Allow GPTBot, ClaudeBot, PerplexityBot and Google-Extended in robots.txt",
     "Blocking them removes you from AI answers and citations"),
    ("indexable", "Quick", "Agent", "Remove any accidental noindex from live pages",
     "A noindexed page cannot rank at all"),
    ("noindexed", "Quick", "Agent", "Add noindex to thank-you/utility pages",
     "Keeps thin, non-marketing pages out of the index"),
    ("Title present", "Quick", "Agent", "Write unique 30-60 character keyword titles per page",
     "Title tags are among the strongest on-page signals"),
    ("Title contains", "Quick", "Agent", "Work the primary keyword (and city, if local) into titles",
     "Aligns the page with what searchers type"),
    ("Meta description present", "Quick", "Agent", "Write compelling 70-160 character meta descriptions",
     "Drives click-through from the search results"),
    ("Meta description on-topic", "Quick", "Agent", "Add keyword/geo/CTA to meta descriptions",
     "Relevance and click-through both improve"),
    ("Exactly one H1", "Quick", "Agent", "Set a single keyword-bearing H1 per page",
     "Clarifies the page's primary topic"),
    ("Heading hierarchy", "Quick", "Agent", "Restructure headings as H1 -> H2 -> H3",
     "Helps search engines and AI parse the content"),
    ("alt-text", "Moderate", "Agent", "Add descriptive alt text to all meaningful images",
     "Image search visibility and accessibility"),
    ("Open Graph", "Quick", "Agent", "Add Open Graph and Twitter card tags",
     "Clean link previews across social and AI surfaces"),
    ("JSON-LD present", "Moderate", "Agent", "Deploy JSON-LD structured data sitewide",
     "The foundation for rich results and AI understanding"),
    ("Organization/LocalBusiness", "Moderate", "Agent", "Add Organization/LocalBusiness schema",
     "Defines the business as an entity to Google"),
    ("entity completeness", "Moderate", "Agent", "Complete all schema fields (NAP, geo, hours, sameAs/logo, contact)",
     "Fuller schema unlocks more rich-result types"),
    ("WebSite schema", "Quick", "Agent", "Add WebSite schema",
     "Enables sitelinks search box eligibility"),
    ("BreadcrumbList", "Quick", "Agent", "Add breadcrumb schema on inner pages",
     "Breadcrumb rich results in search"),
    ("Service/Product", "Moderate", "Agent", "Add Service or Product schema",
     "Eligibility for service/product rich results"),
    ("FAQPage schema", "Moderate", "Agent", "Add FAQ content wrapped in FAQPage schema",
     "Wins FAQ rich results and feeds AI answers"),
    ("Review/AggregateRating", "Heavy", "Both", "Stand up review collection, then add review schema",
     "Star ratings in search — but real reviews must come first"),
    ("FAQ section", "Moderate", "Agent", "Write an FAQ answering real customer questions",
     "The primary answer-engine (AEO) surface"),
    ("Question-based headings", "Moderate", "Agent", "Rewrite key headings as the questions people ask",
     "Matches voice and AI-assistant queries"),
    ("Answer-first", "Moderate", "Agent", "Lead each section with a 40-60 word direct answer",
     "AI and voice assistants extract concise answers"),
    ("Speakable", "Quick", "Agent", "Add Speakable schema to answer content",
     "Voice-assistant eligibility"),
    ("E-E-A-T", "Moderate", "Agent", "Build out real About and Contact pages",
     "Trust and authority signals for Google and AI"),
    ("NAP phone", "Quick", "Agent", "Show the phone sitewide as a click-to-call link",
     "Local trust plus direct conversions"),
    ("NAP address", "Quick", "Both", "Confirm exact NAP and publish it consistently sitewide",
     "NAP consistency is a core local ranking factor"),
    ("Geo meta", "Quick", "Agent", "Add geo.region / placename / position meta tags",
     "Reinforces local relevance"),
    ("Embedded map", "Quick", "Agent", "Embed a map on the contact/location area",
     "A local signal and a UX win"),
    ("Click-to-call", "Quick", "Agent", "Make every phone number tap-to-call",
     "Lifts mobile conversion"),
    ("Service + city", "Moderate", "Agent", "Target service + city in titles, H1s and content",
     "Captures local-intent searches"),
    ("Analytics installed", "Quick", "Both", "Create/confirm the GA4 property and install it sitewide",
     "You cannot improve what you cannot measure"),
    ("Tag manager", "Quick", "Agent", "Optionally add Google Tag Manager",
     "Flexible, centralized tag management"),
    ("Lead capture form", "Moderate", "Agent", "Add a tracked lead-capture form",
     "Converts visitors into contactable leads"),
    ("Conversion path", "Quick", "Agent", "Ensure a clear form / call / email path on every page",
     "Traffic without a conversion path is wasted"),
    ("Mobile performance", "Heavy", "Agent", "Compress/convert images, defer unused JS, cut render-blocking CSS",
     "Page speed is both a ranking factor and a UX factor"),
    ("Desktop performance", "Heavy", "Agent", "Apply the same speed optimizations for desktop",
     "Speed and experience on larger screens"),
    ("LCP", "Heavy", "Agent", "Optimize the largest/hero element and preload it",
     "Largest Contentful Paint — a Core Web Vital"),
    ("CLS", "Moderate", "Agent", "Set media dimensions and reserve space for embeds",
     "Cumulative Layout Shift — a Core Web Vital"),
    ("INP/TBT", "Heavy", "Agent", "Reduce main-thread JavaScript work",
     "Interactivity — a Core Web Vital"),
    ("Blog/resources", "Moderate", "Agent", "Launch a blog/resources section",
     "Builds topical authority and fresh content"),
    ("At least 3 articles", "Heavy", "Agent", "Publish an ongoing article cadence",
     "Compounding content authority over time"),
    ("freshness", "Heavy", "Agent", "Maintain a regular publishing cadence",
     "Freshness signals an active, maintained site"),
]

DEFAULT_KB = ("Moderate", "Agent", "Address this item", "Improves search and AEO performance")

TIER_BY_EFFORT = {"Quick": "low", "Moderate": "medium", "Heavy": "later"}


def lookup(label):
    for sub, effort, owner, action, why in KB:
        if sub.lower() in label.lower():
            return effort, owner, action, why
    return DEFAULT_KB


def collect_items(sc):
    """Return list of dicts for every check that isn't full marks."""
    items = []
    for c in sc["categories"]:
        if not c.get("available"):
            continue
        raw = c.get("raw") or sum(ck["points"] for ck in c["checks"]) or 1
        for ck in c["checks"]:
            deficit = ck["points"] - ck["earned"]
            if deficit <= 0.01:
                continue
            effort, owner, action, why = lookup(ck["label"])
            impact = round(deficit / raw * c["weight"], 1)  # recoverable grade points
            items.append({
                "category": c["name"], "label": ck["label"], "evidence": ck["evidence"],
                "effort": effort, "owner": owner, "action": action, "why": why,
                "impact": impact, "tier": TIER_BY_EFFORT.get(effort, "medium"),
            })
    items.sort(key=lambda x: x["impact"], reverse=True)
    return items


def strengths(sc):
    out = []
    for c in sc["categories"]:
        if c.get("available") and c["pct"] >= 90:
            out.append(c["name"])
    return out


# ---------------------------------------------------------------------------
# 12-month outlook (top-level; adjusts tone to the starting grade)
# ---------------------------------------------------------------------------


def outlook_bands(score, client_facing=True):
    if score < 60:
        pace = "Because the site is starting from a weak technical base, the early months tend to produce the largest visible gains."
    elif score < 80:
        pace = "With a reasonable foundation already in place, early work compounds steadily rather than spiking."
    else:
        pace = "The site is already strong, so gains come from refinement and defending position rather than fixing basics."

    if client_facing:
        return pace, [
            ("Months 1-3 — Foundation",
             "Technical, indexing, on-page and schema fixes land. Search engines and AI crawlers can fully read and index the site. "
             "Expect rising impressions and the first long-tail keywords beginning to rank."),
            ("Months 4-6 — Authority & Answers",
             "FAQ/AEO content, complete schema, business-listing and review work take hold. The business starts appearing in the local map "
             "results and being cited by AI assistants, with mid-tail keywords climbing."),
            ("Months 7-9 — Expansion",
             "Deeper content, page-speed improvements and broader topic coverage widen the keyword footprint. Traffic and lead volume "
             "grow as more pages reach the first page."),
            ("Months 10-12 — Compounding",
             "Content authority and review velocity compound. The result is a steady, defensible flow of qualified local traffic and leads "
             "that is far cheaper to sustain than paid ads."),
        ]
    return pace, [
        ("Months 1-3 — Foundation",
         "Agent clears the technical/indexing/on-page/schema punch-list. Baselines captured. Expect impression growth in Search Console "
         "and long-tail ranking movement first."),
        ("Months 4-6 — Authority & Answers",
         "AEO content, listings, and review engine come online. Map-pack and AI-citation movement begins; mid-tail keywords rise."),
        ("Months 7-9 — Expansion",
         "Content cadence + CWV work broaden coverage. Lead volume becomes the headline metric."),
        ("Months 10-12 — Compounding",
         "Authority compounds; focus shifts to defending rankings, refreshing content, and review velocity."),
    ]


DISCLAIMER = ("SEO and AEO outcomes depend on competition, budget, and consistency, and are not guaranteed. "
              "Ranges above are directional expectations based on the current audit, not promises.")


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------


def tier_table(items, tier):
    rows = [i for i in items if i["tier"] == tier]
    if not rows:
        return ["_None identified._", ""]
    out = ["| Improvement | Why it matters | Score lift |", "|---|---|---|"]
    for i in rows:
        out.append(f"| {i['action']} | {i['why']} | +{i['impact']} pts |")
    out.append("")
    return out


def render_client(sc, business=""):
    today = datetime.date.today().isoformat()
    p = sc.get("profile", {})
    items = collect_items(sc)
    good = strengths(sc)
    score, gr = sc["overall_score"], sc["overall_grade"]
    L = []
    L += ["# Website SEO & AEO Audit", "",
          "**Prepared for:** ______________________  ",
          "**Prepared by:** ______________________  ",
          f"**Website:** {sc['url']}  ",
          f"**Date:** {today}  ",
          f"**Platform:** {p.get('platform','n/a')}  |  "
          f"**Profile:** {'Local business' if p.get('is_local') else 'General / non-local'}", "",
          "---", "",
          f"## Overall Score: {score}/100  —  Grade {gr}", ""]
    if score >= 90:
        verdict = "Your website is in excellent shape. The work ahead is about refinement and staying ahead of competitors."
    elif score >= 80:
        verdict = "Your website has a solid foundation with clear, high-value opportunities to pull ahead."
    elif score >= 70:
        verdict = "Your website is doing several things right, but meaningful gaps are holding back its visibility."
    elif score >= 60:
        verdict = "Your website has real issues limiting how often it's found in search and AI answers — most are very fixable."
    else:
        verdict = "Your website is significantly under-optimized, which means a large amount of visibility is being left on the table."
    L += [verdict, "",
          "This audit scores nine areas that determine how well your site is found in Google **and** in AI answer "
          "engines like ChatGPT, Perplexity and Google's AI Overviews. Here's how each area scored:", "",
          "| Area | Score | Grade |", "|---|---|---|"]
    for c in sc["categories"]:
        if c.get("available"):
            L.append(f"| {c['name']} | {c['pct']}% | {c['grade']} |")
        else:
            L.append(f"| {c['name']} | n/a | — |")
    L += ["", "_Areas marked n/a don't apply to this type of site and were excluded from the score._", ""]
    if good:
        L += ["### What's already working", "",
              "You're in good shape on: " + ", ".join(good) + ". We'll protect these while improving the rest.", ""]
    L += ["---", "", "## Your Priorities", "",
          "We've grouped every opportunity into three tiers so it's clear what delivers the fastest return. "
          "\"Score lift\" is how many points each fix adds back to your overall grade.", "",
          "### 1. Quick Wins — fast, high-return fixes", ""]
    L += tier_table(items, "low")
    L += ["### 2. Medium-Term Improvements", ""]
    L += tier_table(items, "medium")
    L += ["### 3. Longer-Term & Ongoing", ""]
    L += tier_table(items, "later")
    # off-site opportunities
    L += ["---", "", "## Off-Site Opportunities", "",
          "These live outside your website but strongly influence local and AI visibility. They're part of the "
          "engagement and reported separately because they can't be measured from the site alone:", ""]
    for m in sc.get("manual", []):
        L.append(f"- {m}")
    L += ["", "---", "", "## 12-Month Growth Outlook", ""]
    pace, bands = outlook_bands(score, client_facing=True)
    L += [pace, ""]
    for title, body in bands:
        L += [f"**{title}**", "", body, ""]
    L += ["> The compounding nature of SEO/AEO is the point: unlike ads, which stop the moment you stop paying, "
          "the visibility built here keeps working. Clients who stay the full 12 months typically move from being "
          "hard to find to owning a defensible position in both search results and AI answers for their core services.",
          "", f"_{DISCLAIMER}_", "",
          "---", "", "## Recommended Next Step", "",
          "Approve the engagement and we'll begin with the Quick Wins in the first weeks, then work down the "
          "priority list while building your off-site presence in parallel. You'll receive progress updates as "
          "each tier is completed.", ""]
    return "\n".join(L)


def render_internal(sc, business=""):
    today = datetime.date.today().isoformat()
    p = sc.get("profile", {})
    items = collect_items(sc)
    score, gr = sc["overall_score"], sc["overall_grade"]
    agent = [i for i in items if i["owner"] in ("Agent", "Both")]
    you = [i for i in items if i["owner"] in ("You", "Both")]
    L = []
    L += ["# INTERNAL — Fulfillment Plan", "",
          f"**Website:** {sc['url']}  ",
          f"**Date:** {today}  ",
          f"**Platform:** {p.get('platform','n/a')}  |  "
          f"**Profile:** {'Local' if p.get('is_local') else 'Non-local'}  |  "
          f"**Starting score:** {score}/100 (Grade {gr})", "",
          "> Not client-facing. This is the execution split: what the automated agent handles, and what you "
          "need to do or collect. If the client signs, feed the audit + this plan into the **local-seo-optimizer** "
          "skill to execute.", "",
          "---", "", "## Snapshot", ""]
    weak = sorted([c for c in sc["categories"] if c.get("available")], key=lambda c: c["pct"])[:3]
    L += ["Biggest gaps to close: " + ", ".join(f"{c['name']} ({c['pct']}%)" for c in weak) + ".", "",
          f"Total recoverable score across all fixes: **~{round(sum(i['impact'] for i in items),1)} points**.", "",
          "---", "", "## What the agent will execute (automated)", "",
          "Runnable by the local-seo-optimizer skill once site access is granted. Ordered by score impact.", "",
          "| Fix | Category | Effort | Score lift |", "|---|---|---|---|"]
    for i in agent:
        L.append(f"| {i['action']} | {i['category']} | {i['effort']} | +{i['impact']} |")
    if not agent:
        L.append("| _Nothing outstanding_ | | | |")
    L += ["", "---", "", "## What you need to do (manual / your side)", "",
          "The agent cannot do these without you — they need external accounts, the client's assets, or a human decision.", "",
          "| Action | Why it's on you | Effort |", "|---|---|---|"]
    seen = set()
    for i in you:
        key = i["action"]
        if key in seen:
            continue
        seen.add(key)
        L.append(f"| {i['action']} | {i['why']} | {i['effort']} |")
    # standard off-site / access tasks that are always operator-side
    operator_tasks = [
        ("Collect & confirm exact business NAP, hours, categories, service list", "Feeds schema, GBP, and citations", "Quick"),
        ("Get Google Business Profile owner/manager access (or have client create it)", "Required to optimize the map listing", "Quick"),
        ("Confirm/verify Google Search Console + Bing Webmaster (DNS or file)", "Needed to submit sitemap and read performance", "Quick"),
        ("Provide CMS/site admin login for the agent to make changes", "No access = no on-site changes", "Quick"),
        ("Create or confirm the analytics (GA4) property to report into", "Establishes the measurement baseline", "Quick"),
        ("Approve published content (blogs, FAQs, page copy) before it goes live", "Quality/brand control", "Ongoing"),
        ("Claim Bing Places / Apple Business Connect / Facebook / Nextdoor listings", "Local + AI-engine coverage beyond Google", "Moderate"),
        ("Stand up the review-generation process with the client's customers", "Reviews need real customers; agent can't fabricate them", "Ongoing"),
    ]
    for a, w, e in operator_tasks:
        if a not in seen:
            L.append(f"| {a} | {w} | {e} |")
    L += ["", "---", "", "## Access checklist before kickoff", "",
          "The agent is blocked until these are in hand:", "",
          "- [ ] CMS / website admin login",
          "- [ ] Google Business Profile access",
          "- [ ] Search Console + Bing Webmaster access (or DNS to verify)",
          "- [ ] GA4 property (existing or new)",
          "- [ ] Confirmed NAP, hours, categories, services",
          "- [ ] Brand assets (logo, photos) + content approval process", "",
          "---", "", "## 12-Month Internal Outlook", ""]
    pace, bands = outlook_bands(score, client_facing=False)
    L += [pace, ""]
    for title, body in bands:
        L += [f"**{title}** — {body}", ""]
    L += [f"_{DISCLAIMER}_", "", "---", "", "## Hand-off", "",
          "If the client signs: upload this audit's `scorecard.json`, the client report, and this plan into the "
          "**local-seo-optimizer** skill. The agent-executed table above maps directly onto its implementation "
          "phases; the manual list is your parallel workstream. Re-run the SEO-AEO-Checklist audit monthly to "
          "track the score climbing.", ""]
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description="Generate client + internal deliverables from a scorecard.json")
    ap.add_argument("--scorecard", required=True)
    ap.add_argument("--client-report", default="client_report.md")
    ap.add_argument("--internal-doc", default="internal_ops.md")
    ap.add_argument("--business-name", default="")
    args = ap.parse_args()
    with open(args.scorecard, encoding="utf-8") as f:
        sc = json.load(f)
    with open(args.client_report, "w", encoding="utf-8") as f:
        f.write(render_client(sc, args.business_name))
    with open(args.internal_doc, "w", encoding="utf-8") as f:
        f.write(render_internal(sc, args.business_name))
    print(f"Wrote {args.client_report} and {args.internal_doc}")


if __name__ == "__main__":
    main()
