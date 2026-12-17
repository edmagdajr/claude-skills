#!/usr/bin/env python3
"""
SEO-AEO-Checklist auto-auditor (platform-agnostic).

Crawls any live site (WordPress, Wix, Squarespace, Shopify, Webflow, Duda,
Netlify static, custom, etc.) and produces a weighted 0-100 score + letter grade
across 9 categories, combining classic SEO with AEO/GEO (answer-engine) signals.

Stdlib only (urllib, re, json, html) so it runs anywhere with no pip install.

Overall weighting (expert-tuned; total 100):
    Technical Foundation & Indexability  18
    On-Page SEO                          17
    Structured Data / Schema             15
    AEO Content                          12
    Crawlability & AI Access             10
    PageSpeed / Core Web Vitals           9
    Local SEO & NAP                       8  (conditional: renormalized out for non-local sites)
    Analytics & Tracking                  6
    Content & Authority                   5
Any category that cannot run (PageSpeed skipped, site is non-local) is renormalized
OUT of the total so the site is never penalized for a check that didn't apply.
"""

import argparse
import json
import re
import sys
import urllib.request
import urllib.error
import urllib.parse
from html.parser import HTMLParser
from urllib.parse import urlparse

UA = "Mozilla/5.0 (compatible; SEO-AEO-Checklist/2.0)"
TIMEOUT = 20

AI_BOTS = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot",
           "Claude-Web", "anthropic-ai", "PerplexityBot", "Google-Extended", "CCBot"]

SITEMAP_CANDIDATES = ["/sitemap.xml", "/sitemap_index.xml", "/wp-sitemap.xml",
                      "/sitemap-index.xml", "/sitemap1.xml", "/sitemap/sitemap.xml"]

CONFIRMATION_PATHS = ["/thank-you", "/thank-you/", "/thankyou", "/thank_you",
                      "/confirmation", "/order-confirmation", "/order-received/"]


def fetch(url, method="GET"):
    """Return (status_code, final_url, headers_dict, body_text). Never raises."""
    req = urllib.request.Request(url, method=method, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            body = resp.read()
            text = body.decode("utf-8", errors="replace")
            return resp.status, resp.geturl(), dict(resp.headers), text
    except urllib.error.HTTPError as e:
        try:
            text = e.read().decode("utf-8", errors="replace")
        except Exception:
            text = ""
        return e.code, url, dict(e.headers or {}), text
    except Exception as e:
        return None, url, {}, f"__ERROR__ {e}"


class DocParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = None
        self._in_title = False
        self.metas = []
        self.links = []
        self.headings = []
        self._cur_h = None
        self._cur_h_text = []
        self.a_hrefs = []
        self.imgs = []
        self.jsonld = []
        self._in_ld = False
        self._ld_buf = []
        self.has_tel = False
        self.has_mailto = False
        self.iframe_srcs = []
        self.scripts_src = []
        self.body_text_parts = []
        self.generator = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "title":
            self._in_title = True
        elif tag == "meta":
            self.metas.append(a)
            if (a.get("name") or "").lower() == "generator":
                self.generator = a.get("content")
        elif tag == "link":
            self.links.append(a)
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._cur_h = tag
            self._cur_h_text = []
        elif tag == "a":
            href = a.get("href", "")
            self.a_hrefs.append(href)
            if href.lower().startswith("tel:"):
                self.has_tel = True
            if href.lower().startswith("mailto:"):
                self.has_mailto = True
        elif tag == "img":
            self.imgs.append({"src": a.get("src", ""), "alt": a.get("alt")})
        elif tag == "script":
            if (a.get("type") or "").lower() == "application/ld+json":
                self._in_ld = True
                self._ld_buf = []
            if a.get("src"):
                self.scripts_src.append(a.get("src"))
        elif tag == "iframe":
            self.iframe_srcs.append(a.get("src", ""))

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6") and self._cur_h == tag:
            self.headings.append((tag, "".join(self._cur_h_text).strip()))
            self._cur_h = None
            self._cur_h_text = []
        elif tag == "script" and self._in_ld:
            self.jsonld.append("".join(self._ld_buf))
            self._in_ld = False
            self._ld_buf = []

    def handle_data(self, data):
        if self._in_title:
            self.title = (self.title or "") + data
        if self._cur_h is not None:
            self._cur_h_text.append(data)
        if self._in_ld:
            self._ld_buf.append(data)
        s = data.strip()
        if s:
            self.body_text_parts.append(s)

    def meta_by_name(self, name):
        name = name.lower()
        for m in self.metas:
            if (m.get("name") or "").lower() == name:
                return m.get("content", "")
        return None

    def meta_by_prop(self, prop):
        prop = prop.lower()
        for m in self.metas:
            if (m.get("property") or "").lower() == prop:
                return m.get("content", "")
        return None

    def parsed_jsonld(self):
        out = []
        for raw in self.jsonld:
            raw = raw.strip()
            if not raw:
                continue
            try:
                data = json.loads(raw)
            except Exception:
                m = re.search(r"\{.*\}", raw, re.DOTALL)
                if not m:
                    continue
                try:
                    data = json.loads(m.group(0))
                except Exception:
                    continue
            if isinstance(data, list):
                out.extend(data)
            elif isinstance(data, dict):
                if "@graph" in data and isinstance(data["@graph"], list):
                    out.extend(data["@graph"])
                else:
                    out.append(data)
        return out


def schema_types(objs):
    types = []
    for o in objs:
        if not isinstance(o, dict):
            continue
        t = o.get("@type")
        if isinstance(t, list):
            types.extend(t)
        elif t:
            types.append(t)
    return [str(x) for x in types]


def detect_platform(html, headers, generator):
    h = html.lower()
    hdr = " ".join(f"{k}:{v}" for k, v in headers.items()).lower()
    gen = (generator or "").lower()
    server = (headers.get("Server") or headers.get("server") or "").lower()

    def has(*subs):
        return any(s in h or s in hdr or s in gen for s in subs)

    if has("wp-content", "wp-includes", "wordpress"):
        return "WordPress" + (" + WooCommerce" if "woocommerce" in h else "")
    if has("static.wixstatic", "wix.com", "x-wix", "_wixcssinjoverride"):
        return "Wix"
    if has("squarespace"):
        return "Squarespace"
    if has("cdn.shopify", "myshopify", "x-shopid", "shopify"):
        return "Shopify"
    if has("assets.website-files.com", "webflow"):
        return "Webflow"
    if has("irp.cdn-website.com", "dudaone", "duda"):
        return "Duda"
    if has("framerusercontent", "framer"):
        return "Framer"
    if has("hubspot", "hs-scripts"):
        return "HubSpot CMS"
    if "netlify" in server or "x-nf-request-id" in hdr:
        return "Static (Netlify)"
    if "vercel" in server or "x-vercel" in hdr:
        return "Static (Vercel)"
    if "github.io" in h:
        return "Static (GitHub Pages)"
    return "Unknown / custom"


def discover_sitemap(origin, robots_body):
    candidates = []
    for m in re.findall(r"(?im)^\s*sitemap:\s*(\S+)", robots_body or ""):
        candidates.append(m.strip())
    candidates += [origin + p for p in SITEMAP_CANDIDATES]

    for url in candidates:
        st, _, _, body = fetch(url)
        if st != 200 or not body:
            continue
        low = body.lower()
        if "<sitemapindex" in low:
            child = re.findall(r"<loc>\s*(.*?)\s*</loc>", body, re.I)[:4]
            locs = []
            for c in child:
                cst, _, _, cbody = fetch(c)
                if cst == 200:
                    locs += re.findall(r"<loc>\s*(.*?)\s*</loc>", cbody, re.I)
                if len(locs) > 500:
                    break
            return url, locs, True, body
        if "<urlset" in low:
            locs = re.findall(r"<loc>\s*(.*?)\s*</loc>", body, re.I)
            return url, locs, False, body
    return None, [], False, ""


class Cat:
    def __init__(self, key, name, weight):
        self.key = key
        self.name = name
        self.weight = weight
        self.checks = []
        self.available = True
        self.note = None

    def add(self, label, points, earned, evidence):
        self.checks.append({
            "label": label,
            "points": round(points, 2),
            "earned": round(max(0.0, min(earned, points)), 2),
            "evidence": evidence,
        })

    def raw(self):
        return sum(c["points"] for c in self.checks)

    def earned(self):
        return sum(c["earned"] for c in self.checks)

    def pct(self):
        r = self.raw()
        return (self.earned() / r * 100) if r else 0.0


def grade(pct):
    if pct >= 90:
        return "A"
    if pct >= 80:
        return "B"
    if pct >= 70:
        return "C"
    if pct >= 60:
        return "D"
    return "F"


def contains_any(text, needles):
    t = (text or "").lower()
    return any(n.lower() in t for n in needles if n)


def latest_year(lastmods):
    years = [int(x[:4]) for x in lastmods if re.match(r"\d{4}", x)]
    return max(years) if years else None


def run_audit(args):
    base = args.url.rstrip("/")
    parsed = urlparse(base)
    origin = f"{parsed.scheme}://{parsed.netloc}"
    keywords = [k.strip() for k in (args.keywords or "").split(",") if k.strip()]
    siblings = [s.strip().lower() for s in (args.sibling_domains or "").split(",") if s.strip()]

    result = {"url": base, "categories": [], "manual": [], "warnings": []}

    hp_status, hp_final, hp_headers, hp_body = fetch(base)
    if hp_status is None or hp_body.startswith("__ERROR__"):
        print(f"FATAL: could not fetch homepage {base}: {hp_body}", file=sys.stderr)
        sys.exit(2)

    doc = DocParser()
    try:
        doc.feed(hp_body)
    except Exception:
        pass
    ld = doc.parsed_jsonld()
    stypes = schema_types(ld)
    body_text = " ".join(doc.body_text_parts)
    hrefs_l = " ".join(doc.a_hrefs).lower()

    platform = detect_platform(hp_body, hp_headers, doc.generator)

    robots_status, _, _, robots_body = fetch(origin + "/robots.txt")
    llms_status, _, _, llms_body = fetch(origin + "/llms.txt")
    sm_url, sitemap_urls, sm_is_index, sitemap_body = discover_sitemap(origin, robots_body)

    geo_region = doc.meta_by_name("geo.region")
    geo_place = doc.meta_by_name("geo.placename")
    geo_pos = doc.meta_by_name("geo.position") or doc.meta_by_name("ICBM")
    geo_ct = sum(1 for g in [geo_region, geo_place, geo_pos] if g)

    biz_types = ("LocalBusiness", "Organization", "ProfessionalService",
                 "Restaurant", "HomeAndConstructionBusiness", "Store", "Dentist",
                 "Attorney", "MedicalBusiness", "AutoRepair")
    local_biz_types = tuple(t for t in biz_types if t != "Organization")
    has_local_schema = any(t in stypes for t in local_biz_types) or \
        any("business" in t.lower() for t in stypes)
    has_org_schema = any(t in stypes for t in biz_types) or \
        any("business" in t.lower() for t in stypes)

    if args.local:
        is_local = True
    elif args.not_local:
        is_local = False
    else:
        is_local = bool(has_local_schema or args.city or args.address or args.phone or geo_ct)

    entity = None
    for o in ld:
        if not isinstance(o, dict):
            continue
        t = o.get("@type")
        tl = [t] if isinstance(t, str) else (t or [])
        if any(str(x) in biz_types or "business" in str(x).lower() for x in tl):
            entity = o
            break

    # CATEGORY 1: Technical Foundation & Indexability (18)
    c1 = Cat("technical", "Technical Foundation & Indexability", 18)
    https_ok = base.startswith("https://")
    http_redirects = False
    if https_ok:
        _, fin, _, _ = fetch("http://" + parsed.netloc)
        http_redirects = fin.startswith("https://")
    c1.add("HTTPS + http->https redirect", 5,
           5 if (https_ok and http_redirects) else (3 if https_ok else 0),
           f"https={https_ok}, http_redirects={http_redirects}")
    robots_ok = robots_status == 200 and "user-agent" in (robots_body or "").lower()
    c1.add("robots.txt present & valid", 2, 2 if robots_ok else 0, f"status={robots_status}")
    sm_ref = "sitemap" in (robots_body or "").lower()
    sm_ok = bool(sm_url) and len(sitemap_urls) > 0
    c1.add("XML sitemap discoverable & referenced", 4,
           (2 if sm_ok else 0) + (2 if sm_ref else 0),
           f"sitemap={sm_url or 'none'}, urls={len(sitemap_urls)}, in_robots={sm_ref}")
    canon = None
    for lk in doc.links:
        if "canonical" in (lk.get("rel") or "").lower():
            canon = lk.get("href")
    canon_self = bool(canon) and (canon.rstrip("/") in (base, hp_final.rstrip("/")))
    c1.add("Canonical tag self-referential", 3,
           3 if canon_self else (1.5 if canon else 0), f"canonical={canon}")
    st404, _, _, b404 = fetch(origin + "/__seo_probe_404__")
    c1.add("Proper 404 handling", 1, 1 if st404 == 404 else 0, f"status={st404}")
    favicon = any("icon" in (lk.get("rel") or "").lower() for lk in doc.links)
    c1.add("Favicon", 1, 1 if favicon else 0, f"favicon={favicon}")
    viewport = doc.meta_by_name("viewport")
    c1.add("Mobile viewport meta", 2, 2 if viewport else 0, f"viewport={bool(viewport)}")

    # CATEGORY 2: Crawlability & AI Access (10)
    c2 = Cat("crawl_ai", "Crawlability & AI Access", 10)
    llms_ok = llms_status == 200 and len(llms_body or "") > 20
    c2.add("llms.txt present", 3, 3 if llms_ok else 0, f"status={llms_status}")
    blocked = []
    for bot in AI_BOTS:
        pat = re.compile(r"user-agent:\s*" + re.escape(bot) + r"\s*(.*?)(?=user-agent:|$)",
                         re.I | re.DOTALL)
        m = pat.search(robots_body or "")
        if m and re.search(r"disallow:\s*/\s*($|\n)", m.group(1), re.I):
            blocked.append(bot)
    ai_ok = len(blocked) == 0
    c2.add("AI crawlers allowed (GPTBot/ClaudeBot/PerplexityBot/Google-Extended)", 3,
           3 if ai_ok else max(0, 3 - len(blocked)), f"blocked={blocked or 'none'}")
    robots_meta = (doc.meta_by_name("robots") or "").lower()
    hp_indexable = "noindex" not in robots_meta
    c2.add("Primary pages indexable (no accidental noindex)", 2,
           2 if hp_indexable else 0, f"robots_meta='{robots_meta or 'none'}'")
    conf_found, conf_noindex = None, False
    for p in CONFIRMATION_PATHS:
        st, _, _, cbody = fetch(origin + p)
        if st == 200 and len(cbody) > 200:
            conf_found = p
            cdoc = DocParser()
            try:
                cdoc.feed(cbody)
            except Exception:
                pass
            conf_noindex = "noindex" in (cdoc.meta_by_name("robots") or "").lower()
            break
    if conf_found:
        c2.add("Thank-you/confirmation pages noindexed", 2,
               2 if conf_noindex else 0, f"page={conf_found}, noindex={conf_noindex}")
    else:
        c2.note = "No confirmation/thank-you page found; that check was skipped."

    # CATEGORY 3: On-Page SEO (17)
    c3 = Cat("onpage", "On-Page SEO", 17)
    title = (doc.title or "").strip()
    tlen = len(title)
    c3.add("Title present & length 30-60", 4,
           4 if (30 <= tlen <= 60) else (2 if title else 0), f"len={tlen}: '{title[:70]}'")
    tkw = contains_any(title, keywords)
    tgeo = contains_any(title, [args.city] if args.city else [])
    kw_pts = (1 if tkw else 0) + (1 if (tgeo or not is_local) else 0)
    c3.add("Title contains keyword" + (" + geo" if is_local else ""), 2, kw_pts,
           f"keyword={tkw}, geo={tgeo}, local={is_local}")
    md = doc.meta_by_name("description") or ""
    mdlen = len(md)
    c3.add("Meta description present & length 70-160", 3,
           3 if (70 <= mdlen <= 160) else (1.5 if md else 0), f"len={mdlen}")
    md_ctx = contains_any(md, ([args.city] if (is_local and args.city) else keywords) or ["a"])
    c3.add("Meta description on-topic (keyword/geo/CTA)", 1, 1 if md_ctx else 0,
           f"contextual={md_ctx}")
    h1s = [t for (tag, t) in doc.headings if tag == "h1"]
    one_h1 = len(h1s) == 1
    h1_kw = contains_any(h1s[0] if h1s else "", keywords) if h1s else False
    c3.add("Exactly one H1 + keyword", 3,
           (2 if one_h1 else 0) + (1 if h1_kw else 0), f"h1_count={len(h1s)}, keyword={h1_kw}")
    tags_seq = [tag for (tag, _) in doc.headings]
    hierarchy_ok = bool(h1s) and "h2" in tags_seq
    c3.add("Heading hierarchy (H1 then H2s)", 1, 1 if hierarchy_ok else 0, f"tags={tags_seq[:8]}")
    imgs = doc.imgs
    with_alt = sum(1 for i in imgs if (i.get("alt") is not None and i.get("alt") != ""))
    alt_ratio = (with_alt / len(imgs)) if imgs else 1.0
    c3.add("Image alt-text coverage", 2, 2 * alt_ratio, f"{with_alt}/{len(imgs)} imgs have alt")
    og = doc.meta_by_prop("og:title") or doc.meta_by_prop("og:image")
    tw = doc.meta_by_name("twitter:card")
    c3.add("Open Graph + Twitter card tags", 1,
           (0.5 if og else 0) + (0.5 if tw else 0), f"og={bool(og)}, twitter={bool(tw)}")

    # CATEGORY 4: Structured Data / Schema (15)
    c4 = Cat("schema", "Structured Data / Schema", 15)
    c4.add("JSON-LD present", 2, 2 if ld else 0, f"blocks={len(ld)}, types={stypes}")
    c4.add("Organization/LocalBusiness schema", 3, 3 if has_org_schema else 0,
           f"present={has_org_schema}")
    if is_local:
        expected = ["name", "address", "telephone", "url"]
        base_present = sum(1 for f in expected if entity and entity.get(f))
        extra = (1 if (entity and entity.get("geo")) else 0) + \
                (1 if (entity and entity.get("sameAs")) else 0) + \
                (1 if (entity and (entity.get("openingHoursSpecification") or entity.get("openingHours"))) else 0)
        comp, total = base_present + extra, 7
        ev = f"local: name/addr/tel/url={base_present}/4, geo/sameAs/hours={extra}/3"
    else:
        exp = {"name": entity and entity.get("name"),
               "url": entity and entity.get("url"),
               "sameAs": entity and entity.get("sameAs"),
               "logo": entity and (entity.get("logo") or entity.get("image")),
               "description": entity and entity.get("description"),
               "contactPoint": entity and entity.get("contactPoint")}
        comp = sum(1 for v in exp.values() if v)
        total = 6
        ev = "org fields present: " + (",".join(k for k, v in exp.items() if v) or "none")
    c4.add("Primary entity completeness", 4, 4 * comp / total, ev)
    c4.add("WebSite schema", 1, 1 if "WebSite" in stypes else 0, "")
    c4.add("BreadcrumbList schema", 1, 1 if "BreadcrumbList" in stypes else 0, "")
    c4.add("Service/Product schema", 1,
           1 if any(t in stypes for t in ["Service", "Product", "Offer"]) else 0, "")
    c4.add("FAQPage schema", 2, 2 if "FAQPage" in stypes else 0, "")
    has_review = any(t in stypes for t in ["Review", "AggregateRating"])
    c4.add("Review/AggregateRating schema", 1, 1 if has_review else 0, "")

    # CATEGORY 5: AEO Content (12)
    c5 = Cat("aeo", "AEO Content", 12)
    faq_content = ("FAQPage" in stypes) or contains_any(body_text, ["frequently asked", "faq"])
    c5.add("FAQ section present", 4, 4 if faq_content else 0, f"faq={faq_content}")
    q_headings = sum(1 for (_, t) in doc.headings if t.strip().endswith("?")
                     or re.match(r"^(how|what|why|when|where|who|do|does|can|is|are)\b", t.strip(), re.I))
    c5.add("Question-based headings", 2,
           2 if q_headings >= 2 else (1 if q_headings == 1 else 0), f"question_headings={q_headings}")
    short_answers = sum(1 for p in doc.body_text_parts if 15 <= len(p.split()) <= 70)
    c5.add("Answer-first concise paragraphs", 3,
           3 if short_answers >= 3 else (1.5 if short_answers >= 1 else 0),
           f"concise_blocks={short_answers}")
    speakable = "SpeakableSpecification" in stypes or "speakable" in hp_body.lower()
    c5.add("Speakable schema", 1, 1 if speakable else 0, "")
    about = "about" in hrefs_l
    contact = "contact" in hrefs_l
    c5.add("E-E-A-T (About + Contact pages)", 2,
           2 if (about and contact) else (1 if (about or contact) else 0),
           f"about={about}, contact={contact}")

    # CATEGORY 6: Local SEO & NAP (8) -- conditional
    c6 = Cat("local", "Local SEO & NAP", 8)
    if not is_local:
        c6.available = False
        c6.note = "Non-local site: Local SEO category renormalized out of the score."
    else:
        phone_present = bool(args.phone) and (args.phone in hp_body
                                              or re.sub(r"\D", "", args.phone) in re.sub(r"\D", "", hp_body))
        c6.add("NAP phone present sitewide", 1.5, 1.5 if (phone_present or doc.has_tel) else 0,
               f"phone_present={phone_present}, tel_link={doc.has_tel}")
        addr_present = bool(args.address) and contains_any(hp_body, [args.address])
        city_present = bool(args.city) and contains_any(hp_body, [args.city])
        c6.add("NAP address/city present", 1.5,
               (0.75 if addr_present else 0) + (0.75 if city_present else 0),
               f"address={addr_present}, city={city_present}")
        c6.add("Geo meta tags (region/placename/position)", 2, 2 * geo_ct / 3,
               f"region={bool(geo_region)}, place={bool(geo_place)}, pos={bool(geo_pos)}")
        map_embed = any("google.com/maps" in (s or "") or "maps.google" in (s or "") for s in doc.iframe_srcs)
        c6.add("Embedded map", 1, 1 if map_embed else 0, f"map={map_embed}")
        c6.add("Click-to-call (tel: link)", 1, 1 if doc.has_tel else 0, f"tel={doc.has_tel}")
        local_kw = tgeo and (tkw or h1_kw)
        c6.add("Service + city targeting in title/H1", 1,
               1 if local_kw else (0.5 if tgeo else 0), f"service+city={local_kw}")
    cross = [d for d in siblings if d and d in hrefs_l]
    if cross:
        result["warnings"].append(
            f"PORTFOLIO HYGIENE: homepage links to sibling site(s) {cross} "
            "— avoid cross-linking a network of related sites (doorway fingerprint).")

    # CATEGORY 7: Analytics & Tracking (6)
    c7 = Cat("analytics", "Analytics & Tracking", 6)
    ga4_m = re.search(r"G-[A-Z0-9]{6,}", hp_body)
    ga4 = bool(ga4_m) or "gtag(" in hp_body or "googletagmanager.com/gtag" in hp_body
    ga4_id = ga4_m.group(0) if ga4_m else ("detected" if ga4 else None)
    ua_legacy = bool(re.search(r"UA-\d{4,}-\d", hp_body))
    c7.add("Analytics installed (GA4)", 3, 3 if ga4 else 0,
           f"ga4={ga4_id}, legacy_UA={ua_legacy}")
    gtm = "googletagmanager.com/gtm" in hp_body or bool(re.search(r"GTM-[A-Z0-9]+", hp_body))
    c7.add("Tag manager (optional)", 0.5, 0.5 if gtm else 0, f"gtm={gtm}")
    has_form = "<form" in hp_body.lower()
    c7.add("Lead capture form present", 1.5, 1.5 if has_form else 0, f"form={has_form}")
    conv = has_form or doc.has_tel or doc.has_mailto
    c7.add("Conversion path (form/call/email)", 1, 1 if conv else 0,
           f"form={has_form}, tel={doc.has_tel}, mailto={doc.has_mailto}")

    # CATEGORY 8: PageSpeed / Core Web Vitals (9)
    c8 = Cat("pagespeed", "PageSpeed / Core Web Vitals", 9)
    if args.skip_psi:
        c8.available = False
        c8.note = "PageSpeed skipped (--skip-psi); renormalized out of the score."
    else:
        psi = run_psi(base, args.psi_key)
        if psi is None:
            c8.available = False
            c8.note = "PageSpeed API unavailable; renormalized out of the score."
        else:
            m, d = psi.get("mobile_score"), psi.get("desktop_score")
            c8.add("Mobile performance score", 3, 3 * (m or 0) / 100 if m is not None else 0, f"mobile={m}")
            c8.add("Desktop performance score", 2, 2 * (d or 0) / 100 if d is not None else 0, f"desktop={d}")
            lcp, cls = psi.get("lcp"), psi.get("cls")
            inp = psi.get("inp") or psi.get("tbt")
            c8.add("LCP < 2.5s", 2,
                   2 if (lcp is not None and lcp <= 2.5) else (1 if (lcp is not None and lcp <= 4) else 0),
                   f"lcp={lcp}s")
            c8.add("CLS < 0.1", 1.5,
                   1.5 if (cls is not None and cls <= 0.1) else (0.75 if (cls is not None and cls <= 0.25) else 0),
                   f"cls={cls}")
            c8.add("INP/TBT healthy", 0.5, 0.5 if (inp is not None and inp <= 200) else 0,
                   f"inp_or_tbt_ms={inp}")

    # CATEGORY 9: Content & Authority (5)
    c9 = Cat("content", "Content & Authority", 5)
    blog_link = "blog" in hrefs_l or any(("blog" in u.lower() or "/news" in u.lower()
                                          or "/article" in u.lower()) for u in sitemap_urls)
    c9.add("Blog/resources section present", 2, 2 if blog_link else 0, f"blog={blog_link}")
    blog_urls = [u for u in sitemap_urls if any(k in u.lower() for k in
                 ["blog", "/post", "/news", "/article", "/resources"])]
    c9.add("At least 3 articles", 1, 1 if len(blog_urls) >= 3 else 0,
           f"article_urls_in_sitemap={len(blog_urls)}")
    lastmods = re.findall(r"<lastmod>\s*(.*?)\s*</lastmod>", sitemap_body or "", re.I)
    ly = latest_year(lastmods)
    recent = ly is not None and ly >= 2025
    c9.add("Content freshness (lastmod)", 2, 2 if recent else 0,
           f"latest_lastmod_year={ly if ly else 'n/a'}")

    cats = [c1, c2, c3, c4, c5, c6, c7, c8, c9]
    for c in cats:
        if c.note:
            result["warnings"].append(f"{c.name}: {c.note}")

    avail = [c for c in cats if c.available and c.raw() > 0]
    total_weight = sum(c.weight for c in avail)
    overall = sum((c.earned() / c.raw()) * c.weight for c in avail)
    overall_pct = (overall / total_weight * 100) if total_weight else 0

    result["profile"] = {"platform": platform, "is_local": is_local,
                         "sitemap": sm_url, "sitemap_is_index": sm_is_index,
                         "generator": doc.generator}
    result["categories"] = [{
        "key": c.key, "name": c.name, "weight": c.weight, "available": c.available,
        "pct": round(c.pct(), 1), "grade": grade(c.pct()) if c.available else "N/A",
        "earned": round(c.earned(), 2), "raw": round(c.raw(), 2), "checks": c.checks,
    } for c in cats]
    result["overall_score"] = round(overall_pct, 1)
    result["overall_grade"] = grade(overall_pct)
    result["effective_weights"] = {c.key: round(c.weight / total_weight * 100, 1)
                                    for c in avail}
    result["manual"] = [
        "Google Search Console: property verified + sitemap submitted",
        "Bing Webmaster Tools: verified + sitemap submitted",
        "Analytics: data actually flowing to the correct property",
        "Google Business Profile: claimed, verified, categories/photos/posts (local sites)",
        "Bing Places / Apple Business Connect listings (local sites)",
        "Facebook / Nextdoor / Waze listings where applicable (local sites)",
        "Review generation across Google/Yelp/Facebook + industry platforms",
        "Backlink profile & citation/NAP consistency across directories",
    ]
    return result


def run_psi(url, key=None):
    out = {}
    for strategy, skey in (("mobile", "mobile_score"), ("desktop", "desktop_score")):
        api = ("https://www.googleapis.com/pagespeedonline/v5/runPagespeed"
               f"?url={urllib.parse.quote(url, safe='')}&strategy={strategy}&category=performance")
        if key:
            api += f"&key={key}"
        st, _, _, body = fetch(api)
        if st != 200:
            continue
        try:
            data = json.loads(body)
        except Exception:
            continue
        lr = data.get("lighthouseResult", {})
        score = lr.get("categories", {}).get("performance", {}).get("score")
        out[skey] = round(score * 100) if score is not None else None
        audits = lr.get("audits", {})
        if strategy == "mobile":
            for key_name, audit_id, div in (("lcp", "largest-contentful-paint", 1000),
                                            ("cls", "cumulative-layout-shift", 1),
                                            ("tbt", "total-blocking-time", 1)):
                try:
                    v = audits[audit_id]["numericValue"] / div
                    out[key_name] = round(v, 3 if key_name == "cls" else 2)
                except Exception:
                    pass
    return out if out else None


def render_markdown(r):
    p = r.get("profile", {})
    lines = [f"# SEO-AEO Audit — {r['url']}", "",
             f"**Platform:** {p.get('platform')}  |  "
             f"**Profile:** {'Local business' if p.get('is_local') else 'Non-local / general'}  |  "
             f"**Sitemap:** {p.get('sitemap') or 'not found'}", "",
             f"## Overall: {r['overall_score']}/100  (Grade {r['overall_grade']})", ""]
    lines.append("| Category | Weight | Score | Grade |")
    lines.append("|---|---|---|---|")
    for c in r["categories"]:
        if c["available"]:
            lines.append(f"| {c['name']} | {c['weight']} | {c['pct']}% | {c['grade']} |")
        else:
            lines.append(f"| {c['name']} | {c['weight']} | _n/a_ | — |")
    ew = r.get("effective_weights")
    if ew:
        lines.append("")
        lines.append("_Effective weights after renormalizing out any n/a categories:_ " +
                     ", ".join(f"{k} {v}%" for k, v in ew.items()))
    lines.append("")
    for c in r["categories"]:
        head = f"{c['pct']}% (Grade {c['grade']})" if c["available"] else "n/a — renormalized out"
        lines.append(f"### {c['name']} — {head}")
        lines.append("")
        if c["checks"]:
            lines.append("| ✓ | Check | Pts | Evidence |")
            lines.append("|---|---|---|---|")
            for ck in c["checks"]:
                mark = "✅" if ck["earned"] >= ck["points"] * 0.99 else ("\U0001f7e1" if ck["earned"] > 0 else "❌")
                lines.append(f"| {mark} | {ck['label']} | {ck['earned']}/{ck['points']} | {ck['evidence']} |")
        lines.append("")
    if r["warnings"]:
        lines.append("### ⚠️ Notes & Warnings")
        lines.append("")
        for w in r["warnings"]:
            lines.append(f"- {w}")
        lines.append("")
    lines.append("### \U0001f50d Manual verification (off-site — not auto-detectable)")
    lines.append("")
    for m in r["manual"]:
        lines.append(f"- [ ] {m}")
    lines.append("")
    return "\n".join(lines)


def main():
    p = argparse.ArgumentParser(description="SEO-AEO-Checklist auto-auditor (platform-agnostic)")
    p.add_argument("--url", required=True)
    p.add_argument("--business-name", default="")
    p.add_argument("--city", default="")
    p.add_argument("--phone", default="")
    p.add_argument("--address", default="")
    p.add_argument("--keywords", default="")
    p.add_argument("--sibling-domains", default="")
    p.add_argument("--local", action="store_true", help="Force local-business scoring")
    p.add_argument("--not-local", action="store_true", help="Force non-local scoring")
    p.add_argument("--skip-psi", action="store_true")
    p.add_argument("--psi-key", default=None)
    p.add_argument("--max-pages", type=int, default=5)
    p.add_argument("--output", default=None)
    p.add_argument("--json", dest="json_path", default=None)
    args = p.parse_args()
    r = run_audit(args)
    md = render_markdown(r)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(md)
    if args.json_path:
        with open(args.json_path, "w", encoding="utf-8") as f:
            json.dump(r, f, indent=2)
    print(md)


if __name__ == "__main__":
    main()
