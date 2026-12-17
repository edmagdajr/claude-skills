# SEO-AEO-Checklist — Scoring Rubric

Platform-agnostic. The auto-audit scores 9 weighted categories to a 0–100 total with a letter grade
(**A** ≥90, **B** ≥80, **C** ≥70, **D** ≥60, **F** <60). Each category scores as `earned / possible`
of its point pool; category percentages are combined by the "Weight" column into the overall 100.

**Renormalization:** any category that can't run — PageSpeed skipped, or Local SEO on a non-local
site — is removed and the overall is computed over the remaining weight, so a site is never punished
for a check that didn't apply. The report prints the effective weights used for that site.

## Overall weighting & rationale

| # | Category | Weight | Rationale |
|---|---|---|---|
| 1 | Technical Foundation & Indexability | 18 | Existential; crawl/index/canonical must work first |
| 2 | On-Page SEO | 17 | Core per-page ranking signals |
| 3 | Structured Data / Schema | 15 | Rich results + clean entity understanding for AI |
| 4 | AEO Content | 12 | Answer-engine visibility — the rising differentiator |
| 5 | Crawlability & AI Access | 10 | llms.txt + AI crawler access |
| 6 | PageSpeed / Core Web Vitals | 9 | Real but over-weighted by most tools; a tiebreaker |
| 7 | Local SEO & NAP | 8 | Decisive for local; renormalized out for non-local |
| 8 | Analytics & Tracking | 6 | Operationally vital, not a ranking signal itself |
| 9 | Content & Authority | 5 | Supporting signal |

Every check below lists **what it detects**, **points**, and **the fix** when it fails. Platform notes
are given where the fix differs by builder.

---

## 1. Technical Foundation & Indexability — 18 pts

| Check | Pts | Detects | Fix |
|---|---|---|---|
| HTTPS + http→https redirect | 5 | HTTPS loads and bare http:// 301s to https | Force HTTPS at the host/CDN (WP: Really Simple SSL or host setting; Wix/Squarespace/Shopify: automatic — confirm) |
| robots.txt present & valid | 2 | `/robots.txt` 200 with a User-agent line | Add robots.txt (WP: Yoast/RankMath edit; builders expose a robots setting) |
| XML sitemap discoverable & referenced | 4 | A sitemap (incl. `sitemap_index.xml`, `wp-sitemap.xml`) resolves AND robots.txt has `Sitemap:` | Enable the SEO plugin's sitemap; add `Sitemap:` line to robots.txt |
| Canonical self-referential | 3 | `<link rel=canonical>` points to the page itself | Enable canonical output (Yoast/RankMath do this; builders auto-add — verify) |
| Proper 404 handling | 1 | Unknown path returns HTTP 404 | Ensure missing pages return 404, not 200 soft-404s |
| Favicon | 1 | `<link rel=icon>` present | Add a favicon |
| Mobile viewport meta | 2 | `<meta name=viewport>` present | Add the responsive viewport meta |

## 2. Crawlability & AI Access — 10 pts

| Check | Pts | Detects | Fix |
|---|---|---|---|
| llms.txt present | 3 | `/llms.txt` 200 with real content | Publish llms.txt (business summary, services, key URLs, contact) |
| AI crawlers allowed | 3 | robots.txt does NOT `Disallow: /` for GPTBot, OAI-SearchBot, ClaudeBot, PerplexityBot, Google-Extended, CCBot | Unblock the AI bots you want cited by — llms.txt is pointless if they're blocked |
| Primary pages indexable | 2 | No `noindex` on the homepage | Remove accidental `noindex` (WP: check "Discourage search engines" is OFF) |
| Confirmation pages noindexed | 2 | If a thank-you/confirmation page exists, it carries `noindex` | Add `noindex` to thank-you/confirmation/utility pages. *(Skipped, not penalized, if no such page exists.)* |

## 3. On-Page SEO — 17 pts

| Check | Pts | Detects | Fix |
|---|---|---|---|
| Title present & 30–60 chars | 4 | Title exists and is 30–60 chars | Write a unique 30–60 char title |
| Title has keyword (+ geo if local) | 2 | Title contains a keyword; city too for local sites | Work the primary keyword (and city, if local) into the title |
| Meta description present & 70–160 | 3 | Description exists, 70–160 chars | Write a compelling 70–160 char description |
| Meta description on-topic | 1 | Description contains a keyword/city/CTA | Make the description relevant with a call to action |
| Exactly one H1 + keyword | 3 | One H1, containing a keyword | Use a single keyword-bearing H1 |
| Heading hierarchy | 1 | H1 followed by H2s | Structure content H1 → H2 → H3 |
| Image alt coverage | 2 | Ratio of `<img>` with non-empty alt | Add descriptive alt text to meaningful images |
| Open Graph + Twitter cards | 1 | og:title/og:image and twitter:card present | Add OG + Twitter meta for clean social/AI previews |

## 4. Structured Data / Schema — 15 pts

| Check | Pts | Detects | Fix |
|---|---|---|---|
| JSON-LD present | 2 | ≥1 `application/ld+json` block parses | Add JSON-LD structured data |
| Organization/LocalBusiness | 3 | Org or LocalBusiness (or subtype) node exists | Add the correct top-level entity schema |
| Primary entity completeness | 4 | Local: name/address/telephone/url + geo/sameAs/hours (of 7). Non-local: name/url/sameAs/logo/description/contactPoint (of 6) | Fill every applicable field |
| WebSite schema | 1 | `WebSite` type present | Add WebSite schema (sitelinks searchbox eligibility) |
| BreadcrumbList | 1 | `BreadcrumbList` present | Add breadcrumb schema on inner pages |
| Service/Product schema | 1 | `Service`, `Product`, or `Offer` present | Add Service (services site) or Product (e-commerce) schema |
| FAQPage schema | 2 | `FAQPage` present | Wrap the FAQ content in FAQPage schema |
| Review/AggregateRating | 1 | `Review` or `AggregateRating` present | Add review schema once real reviews exist (don't fabricate) |

## 5. AEO Content — 12 pts

| Check | Pts | Detects | Fix |
|---|---|---|---|
| FAQ section present | 4 | FAQPage schema OR visible FAQ content | Add an FAQ answering real questions |
| Question-based headings | 2 | ≥2 headings phrased as questions | Phrase some H2/H3 as the questions users ask |
| Answer-first concise paragraphs | 3 | ≥3 paragraphs in the 15–70 word extractable range | Lead sections with a tight 40–60 word answer, then elaborate |
| Speakable schema | 1 | SpeakableSpecification / speakable present | Add speakable schema on voice-friendly answers |
| E-E-A-T (About + Contact) | 2 | Links to both About and Contact | Add real About + Contact pages establishing identity |

## 6. Local SEO & NAP — 8 pts *(conditional)*

Scored only when the site is a local business (auto-detected from LocalBusiness schema, provided
address/city/phone, or geo meta; force with `--local` / `--not-local`). Renormalized out otherwise.

| Check | Pts | Detects | Fix |
|---|---|---|---|
| NAP phone present sitewide | 1.5 | Provided phone or a tel: link appears | Show the phone in header/footer with a tel: link |
| NAP address/city present | 1.5 | Provided address and city appear | Display consistent NAP matching the Business Profile |
| Geo meta tags | 2 | geo.region, geo.placename, geo.position/ICBM (of 3) | Add all three geo meta tags |
| Embedded map | 1 | A Google Maps iframe is present | Embed a map near contact/location |
| Click-to-call | 1 | A `tel:` link exists | Make the phone a tap-to-call link |
| Service + city targeting | 1 | City + a service keyword in title/H1 | Target the service+city combo explicitly |

**Warning (unscored):** if the homepage links to any sibling domain passed via `--sibling-domains`, the
report flags it — never cross-link a network of related sites (doorway fingerprint).

## 7. Analytics & Tracking — 6 pts

| Check | Pts | Detects | Fix |
|---|---|---|---|
| Analytics installed (GA4) | 3 | A `G-XXXXXXX` id / gtag loader (legacy `UA-` is noted, not credited) | Install GA4 |
| Tag manager (optional) | 0.5 | GTM container present | Optional — add GTM for tag management |
| Lead capture form present | 1.5 | A `<form>` exists | Add a form/lead capture |
| Conversion path | 1 | A form, tel:, or mailto: exists | Ensure at least one clear conversion path |

**Manual:** analytics actually receiving hits in the right property, and configured conversion
*events*, can't be seen from the page — confirm in the analytics UI.

## 8. PageSpeed / Core Web Vitals — 9 pts

Google PageSpeed Insights (mobile + desktop). Renormalized out if `--skip-psi` or the API fails.

| Check | Pts | Detects | Fix |
|---|---|---|---|
| Mobile performance score | 3 | Lighthouse mobile perf (scaled) | Compress/convert images to WebP, defer unused JS, cut render-blocking CSS |
| Desktop performance score | 2 | Lighthouse desktop perf (scaled) | Same; desktop is usually easier |
| LCP < 2.5s | 2 | Largest Contentful Paint (2 pts <2.5s, 1 pt <4s) | Optimize hero image/font; preload the LCP element |
| CLS < 0.1 | 1.5 | Cumulative Layout Shift (1.5 <0.1, 0.75 <0.25) | Set image width/height; reserve space for embeds |
| INP/TBT healthy | 0.5 | Total Blocking Time ≤200ms (INP proxy) | Reduce main-thread JS |

## 9. Content & Authority — 5 pts

| Check | Pts | Detects | Fix |
|---|---|---|---|
| Blog/resources section | 2 | Blog/news/article link or such URLs in the sitemap | Add a blog/resources section |
| At least 3 articles | 1 | ≥3 article URLs in the sitemap | Publish ≥3 posts |
| Content freshness | 2 | Sitemap `lastmod` shows 2025+ | Keep a real cadence; stale content signals neglect |

---

## Off-site manual checklist (reported every run, never scored)

Not visible in page source, so listed as unchecked boxes so nothing is forgotten:

- Google Search Console — verified + sitemap submitted
- Bing Webmaster Tools — verified + sitemap submitted
- Analytics — data live and hitting the correct pr