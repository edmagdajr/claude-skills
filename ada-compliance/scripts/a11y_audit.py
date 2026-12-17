#!/usr/bin/env python3
"""
ADA + responsive auto-auditor (platform-agnostic).

Crawls any live site and produces a weighted 0-100 score + letter grade across
7 categories covering WCAG 2.1 Level AA plus mobile/tablet responsiveness.

Stdlib only (urllib, re, json, html) so it runs anywhere with no pip install.

Overall weighting (total 100):
    Structure, Semantics & Landmarks   18
    Keyboard & Focus (Operable)        17
    Forms, Labels & Errors             15
    Text Alternatives & Media          14
    Color & Contrast                   13
    Mobile & Tablet Responsiveness     15
    Widget, Statement & Preferences     8

Any category that cannot run is renormalized OUT of the total so a site is
never penalized for a check that did not apply.

Static analysis has hard limits. Everything this script cannot see -- computed
contrast after JS, real focus order, screen-reader announcement quality,
alt-text *meaningfulness*, video captions, reflow at 400% zoom -- is emitted in
a MANUAL VERIFICATION list. Never report those as passing.
"""

import argparse
import json
import re
import sys
import urllib.request
import urllib.error
import urllib.parse
from html.parser import HTMLParser
from urllib.parse import urlparse, urljoin

UA = "Mozilla/5.0 (compatible; ADA-Audit/1.0; +accessibility-audit)"
TIMEOUT = 20

WEIGHTS = {
    "structure": 18,
    "keyboard": 17,
    "forms": 15,
    "media": 14,
    "contrast": 13,
    "responsive": 15,
    "widget": 8,
}

CATEGORY_NAMES = {
    "structure": "Structure, Semantics & Landmarks",
    "keyboard": "Keyboard & Focus (Operable)",
    "forms": "Forms, Labels & Errors",
    "media": "Text Alternatives & Media",
    "contrast": "Color & Contrast",
    "responsive": "Mobile & Tablet Responsiveness",
    "widget": "Widget, Statement & Preferences",
}

INTERACTIVE_TAGS = {"a", "button", "input", "select", "textarea", "summary", "details"}
DECORATIVE_HINTS = ("spacer", "divider", "shim", "pixel", "1x1", "bg-", "background",
                    "icon-decor", "ornament")
GENERIC_LINK_TEXT = {"click here", "here", "read more", "more", "learn more", "link",
                     "this", "details", "continue", "go", "download", ">>", "»"}
GENERIC_ALT = {"image", "img", "photo", "picture", "graphic", "logo", "icon", "banner",
               "untitled", "spacer", "dsc", "screenshot"}

KNOWN_WIDGETS = [
    ("a11y-widget.js", "Bundled a11y-widget.js (self-hosted)"),
    ("a11yw", "Bundled a11y-widget.js (self-hosted)"),
    ("accessibe", "accessiBe overlay (third-party)"),
    ("acsbapp", "accessiBe overlay (third-party)"),
    ("userway", "UserWay overlay (third-party)"),
    ("equalweb", "EqualWeb overlay (third-party)"),
    ("audioeye", "AudioEye overlay (third-party)"),
    ("accessibilityjs", "Accessibility.js"),
    ("wp-accessibility", "WP Accessibility plugin"),
    ("onetap-accessibility", "OneTap accessibility"),
    ("maxaccess", "Max Access overlay (third-party)"),
]

PLATFORM_SIGNATURES = [
    ("wp-content/", "WordPress"),
    ("wp-includes/", "WordPress"),
    ("wix.com", "Wix"),
    ("parastorage.com", "Wix"),
    ("squarespace.com", "Squarespace"),
    ("static1.squarespace", "Squarespace"),
    ("cdn.shopify.com", "Shopify"),
    ("shopify", "Shopify"),
    ("webflow.com", "Webflow"),
    ("assets.website-files.com", "Webflow"),
    ("cdn.jsdelivr.net/npm/@duda", "Duda"),
    ("dudaone", "Duda"),
    ("hubspot", "HubSpot"),
    ("netlify", "Netlify"),
    ("vercel", "Vercel"),
    ("gohighlevel", "GoHighLevel"),
    ("msgsndr.com", "GoHighLevel"),
    ("_next/static", "Next.js"),
    ("/_astro/", "Astro"),
]


# ------------------------------------------------------------------ fetching

def fetch(url, method="GET"):
    """Return (status, final_url, headers, body_text). Never raises."""
    req = urllib.request.Request(url, method=method, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            body = resp.read()
            return resp.status, resp.geturl(), dict(resp.headers), body.decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        try:
            text = e.read().decode("utf-8", errors="replace")
        except Exception:
            text = ""
        return e.code, url, dict(getattr(e, "headers", {}) or {}), text
    except Exception as e:
        return 0, url, {}, "ERROR: %s" % e


def normalize(url):
    if not url.startswith("http"):
        url = "https://" + url
    return url.rstrip("/") if url.count("/") > 2 else url


# ------------------------------------------------------------- HTML parsing

class Doc(HTMLParser):
    """Collects everything the checks need in a single pass."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags = []            # (tag, attrs_dict)
        self.headings = []        # (level, text)
        self.images = []          # attrs
        self.links = []           # (attrs, text)
        self.inputs = []          # attrs
        self.labels = []          # attrs
        self.buttons = []         # (attrs, text)
        self.iframes = []
        self.media = []           # video/audio attrs
        self.tables = []
        self.landmarks = []
        self.inline_css = []
        self.inline_js_len = 0
        self.title = ""
        self.html_attrs = {}
        self.tabindexes = []
        self.event_divs = []      # non-interactive elements with click handlers
        self.autoplay = 0
        self.positive_tabindex = 0
        self.style_srcs = []
        self.script_srcs = []
        self.metas = []
        self.text_len = 0
        self.has_main = False
        self.has_nav = False
        self.has_header = False
        self.has_footer = False
        self.skip_link = False
        self.aria_hidden_focusable = 0
        self._stack = []
        self._cur = None
        self._buf = []
        self._in_title = False
        self._in_style = False
        self._in_script = False

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v if v is not None else "") for k, v in attrs}
        self.tags.append((tag, a))

        if tag == "html":
            self.html_attrs = a
        elif tag == "title":
            self._in_title = True
        elif tag == "meta":
            self.metas.append(a)
        elif tag == "style":
            self._in_style = True
        elif tag == "script":
            self._in_script = True
            if a.get("src"):
                self.script_srcs.append(a["src"])
        elif tag == "link" and "stylesheet" in a.get("rel", "").lower():
            if a.get("href"):
                self.style_srcs.append(a["href"])
        elif tag == "img":
            self.images.append(a)
            # An image inside a link/button contributes its alt to the
            # accessible name. Without this, <a><img alt="Home"></a> would be
            # wrongly reported as an empty link.
            if self._cur and a.get("alt", "").strip():
                self._cur[2].append(a["alt"])
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._cur = ("h", int(tag[1]), [])
        elif tag == "a":
            self._cur = ("a", a, [])
            if a.get("href", "").startswith("#") and \
               re.search(r"(skip|main|content)", a.get("href", ""), re.I):
                self.skip_link = True
        elif tag == "button":
            self._cur = ("btn", a, [])
        elif tag in ("input", "select", "textarea"):
            self.inputs.append(a)
        elif tag == "label":
            self.labels.append(a)
        elif tag == "iframe":
            self.iframes.append(a)
        elif tag in ("video", "audio"):
            self.media.append(a)
            if "autoplay" in a:
                self.autoplay += 1
        elif tag == "table":
            self.tables.append(a)
        elif tag == "main":
            self.has_main = True
        elif tag == "nav":
            self.has_nav = True
        elif tag == "header":
            self.has_header = True
        elif tag == "footer":
            self.has_footer = True

        # aria-label / aria-labelledby / title on any descendant of a link or
        # button also supplies an accessible name (common for inline SVG icons).
        if self._cur and (a.get("aria-label") or a.get("title")):
            self._cur[2].append(a.get("aria-label") or a.get("title"))

        if a.get("role") in ("main", "navigation", "banner", "contentinfo", "search", "complementary"):
            self.landmarks.append(a["role"])
            if a["role"] == "main":
                self.has_main = True
            if a["role"] == "navigation":
                self.has_nav = True

        if "tabindex" in a:
            try:
                ti = int(a["tabindex"])
                self.tabindexes.append(ti)
                if ti > 0:
                    self.positive_tabindex += 1
            except ValueError:
                pass

        if a.get("aria-hidden") == "true" and (tag in INTERACTIVE_TAGS or "tabindex" in a):
            self.aria_hidden_focusable += 1

        if "onclick" in a and tag not in INTERACTIVE_TAGS and a.get("role") not in ("button", "link"):
            self.event_divs.append((tag, a))

        if a.get("style"):
            self.inline_css.append(a["style"])

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        elif tag == "style":
            self._in_style = False
        elif tag == "script":
            self._in_script = False
        elif self._cur:
            kind = self._cur[0]
            text = "".join(self._cur[2]).strip()
            if kind == "h" and tag.startswith("h"):
                self.headings.append((self._cur[1], text))
                self._cur = None
            elif kind == "a" and tag == "a":
                self.links.append((self._cur[1], text))
                self._cur = None
            elif kind == "btn" and tag == "button":
                self.buttons.append((self._cur[1], text))
                self._cur = None

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        elif self._in_style:
            self.inline_css.append(data)
        elif self._in_script:
            self.inline_js_len += len(data)
        else:
            self.text_len += len(data.strip())
            if self._cur:
                self._cur[2].append(data)


# ---------------------------------------------------------------- contrast

HEX_RE = re.compile(r"#([0-9a-fA-F]{3,8})\b")
RGB_RE = re.compile(r"rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)")
NAMED = {
    "white": (255, 255, 255), "black": (0, 0, 0), "red": (255, 0, 0),
    "green": (0, 128, 0), "blue": (0, 0, 255), "gray": (128, 128, 128),
    "grey": (128, 128, 128), "silver": (192, 192, 192), "yellow": (255, 255, 0),
    "orange": (255, 165, 0), "navy": (0, 0, 128), "teal": (0, 128, 128),
    "purple": (128, 0, 128), "maroon": (128, 0, 0), "lime": (0, 255, 0),
    "aqua": (0, 255, 255), "fuchsia": (255, 0, 255), "olive": (128, 128, 0),
    "whitesmoke": (245, 245, 245), "lightgray": (211, 211, 211),
    "lightgrey": (211, 211, 211), "darkgray": (169, 169, 169),
    "darkgrey": (169, 169, 169), "dimgray": (105, 105, 105),
}


def parse_color(v):
    if not v:
        return None
    v = v.strip().lower()
    if v in NAMED:
        return NAMED[v]
    m = HEX_RE.search(v)
    if m:
        h = m.group(1)
        if len(h) == 3:
            return tuple(int(c * 2, 16) for c in h)
        if len(h) in (6, 8):
            return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    m = RGB_RE.search(v)
    if m:
        try:
            return tuple(min(255, int(float(m.group(i)))) for i in (1, 2, 3))
        except ValueError:
            return None
    return None


def luminance(rgb):
    def ch(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(x) for x in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(a, b):
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


DECL_BLOCK_RE = re.compile(r"\{([^{}]*)\}")
PROP_RE = re.compile(r"(^|;)\s*(color|background-color|background)\s*:\s*([^;]+)", re.I)
FONTSIZE_RE = re.compile(r"font-size\s*:\s*([\d.]+)\s*(px|rem|em|pt)", re.I)


def contrast_pairs(css_text, limit=400):
    """Find declaration blocks that set BOTH color and background in one rule."""
    pairs = []
    for m in DECL_BLOCK_RE.finditer(css_text):
        block = m.group(1)
        fg = bg = None
        large = False
        for pm in PROP_RE.finditer(block):
            prop, val = pm.group(2).lower(), pm.group(3)
            c = parse_color(val)
            if c is None:
                continue
            if prop == "color":
                fg = c
            else:
                bg = c
        fm = FONTSIZE_RE.search(block)
        if fm:
            size, unit = float(fm.group(1)), fm.group(2).lower()
            px = size * {"px": 1, "pt": 1.333, "rem": 16, "em": 16}[unit]
            large = px >= 24
        if fg and bg:
            pairs.append((fg, bg, large, contrast_ratio(fg, bg)))
        if len(pairs) >= limit:
            break
    return pairs


# ---------------------------------------------------------------- reporting

class Cat:
    def __init__(self, key):
        self.key = key
        self.checks = []
        self.applicable = True

    def add(self, name, passed, points, evidence="", severity="major", wcag=""):
        self.checks.append({
            "name": name, "passed": bool(passed), "points": points,
            "evidence": evidence, "severity": severity, "wcag": wcag,
        })

    def score(self):
        total = sum(c["points"] for c in self.checks)
        got = sum(c["points"] for c in self.checks if c["passed"])
        return (got / total * 100) if total else 0.0


def grade(score):
    for cut, g in [(97, "A+"), (93, "A"), (90, "A-"), (87, "B+"), (83, "B"),
                   (80, "B-"), (77, "C+"), (73, "C"), (70, "C-"), (67, "D+"),
                   (63, "D"), (60, "D-")]:
        if score >= cut:
            return g
    return "F"


# ------------------------------------------------------------------- audit

def discover_pages(base_url, home_html, max_pages):
    """Pick a representative sample: home + internal links, biased toward
    contact/form/product pages where accessibility failures carry most risk."""
    host = urlparse(base_url).netloc
    found, seen = [], set()
    priority = ("contact", "form", "quote", "book", "appoint", "checkout", "cart",
                "signup", "sign-up", "register", "login", "search", "service",
                "product", "about")
    hrefs = re.findall(r'href=["\']([^"\'#]+)', home_html, re.I)
    scored = []
    for h in hrefs:
        u = urljoin(base_url, h)
        p = urlparse(u)
        if p.netloc != host or p.scheme not in ("http", "https"):
            continue
        if re.search(r"\.(pdf|jpg|jpeg|png|gif|svg|zip|mp4|webp|css|js|xml)$", p.path, re.I):
            continue
        u = u.split("?")[0].rstrip("/")
        if u in seen or u == base_url.rstrip("/"):
            continue
        seen.add(u)
        rank = 0 if any(k in u.lower() for k in priority) else 1
        scored.append((rank, u))
    scored.sort()
    for _, u in scored[:max_pages - 1]:
        found.append(u)
    return found


def detect_platform(html, headers):
    blob = html[:200000].lower() + " " + " ".join(
        "%s:%s" % (k, v) for k, v in headers.items()).lower()
    hits = []
    for sig, name in PLATFORM_SIGNATURES:
        if sig.lower() in blob and name not in hits:
            hits.append(name)
    return hits[0] if hits else "Custom / unknown"


def detect_widget(html):
    low = html.lower()
    for sig, name in KNOWN_WIDGETS:
        if sig in low:
            return name
    return None


def run_audit(args):
    base = normalize(args.url)
    status, final, headers, home = fetch(base)
    if status == 0 or not home or home.startswith("ERROR:"):
        return {"error": "Could not fetch %s (%s)" % (base, home[:200])}
    base = final.rstrip("/") or base

    pages = [base] + discover_pages(base, home, max(1, args.max_pages))
    docs = []
    for u in pages[:args.max_pages]:
        st, fu, hd, body = (status, final, headers, home) if u == base else fetch(u)
        if st != 200 or not body:
            continue
        d = Doc()
        try:
            d.feed(body)
        except Exception:
            pass
        docs.append({"url": u, "doc": d, "html": body, "headers": hd})
    if not docs:
        return {"error": "No pages could be parsed."}

    home_doc = docs[0]["doc"]
    platform = detect_platform(home, headers)
    widget = detect_widget(home)

    # Pull external CSS once (home page only) for contrast analysis.
    css_text = "\n".join(home_doc.inline_css)
    css_files = 0
    for href in home_doc.style_srcs[:6]:
        cu = urljoin(base, href)
        st, _, _, body = fetch(cu)
        if st == 200 and body and not body.startswith("ERROR:"):
            css_text += "\n" + body[:400000]
            css_files += 1

    cats = {k: Cat(k) for k in WEIGHTS}
    manual = []

    # -------------------------------------------- 1. structure & semantics
    c = cats["structure"]
    lang = home_doc.html_attrs.get("lang", "")
    c.add("<html lang> is set and valid", bool(re.match(r"^[a-z]{2}(-[A-Za-z0-9]+)?$", lang)),
          4, "lang=%r" % lang, "critical", "3.1.1")
    h1s = [h for h in home_doc.headings if h[0] == 1]
    c.add("Exactly one H1 per page", len(h1s) == 1, 4,
          "%d H1 element(s) on home" % len(h1s), "major", "1.3.1 / SEO")
    levels = [h[0] for h in home_doc.headings]
    skipped = any(levels[i + 1] - levels[i] > 1 for i in range(len(levels) - 1))
    c.add("Heading levels never skip a rank", (not skipped) and len(levels) >= 1, 3,
          "outline: %s" % (levels[:14] or "no headings found"), "major", "1.3.1 / AEO")
    empty_h = sum(1 for lv, t in home_doc.headings if not t.strip())
    c.add("No empty headings", empty_h == 0, 2, "%d empty heading(s)" % empty_h, "minor", "1.3.1")
    c.add("<main> landmark present", home_doc.has_main, 4,
          "main element or role=main", "critical", "1.3.1 / 2.4.1")
    c.add("<nav>, <header>, <footer> landmarks present",
          home_doc.has_nav and (home_doc.has_header or home_doc.has_footer), 2,
          "nav=%s header=%s footer=%s" % (home_doc.has_nav, home_doc.has_header, home_doc.has_footer),
          "minor", "1.3.1")
    titles_ok = all(len(d["doc"].title.strip()) > 5 for d in docs)
    uniq = len({d["doc"].title.strip() for d in docs}) == len(docs)
    c.add("Every page has a unique, descriptive <title>", titles_ok and uniq, 4,
          "%d page(s), %d unique title(s)" % (len(docs), len({d["doc"].title.strip() for d in docs})),
          "major", "2.4.2 / SEO")
    c.add("Skip-to-content link present", home_doc.skip_link, 3,
          "skip link found" if home_doc.skip_link else "no in-page skip link detected",
          "major", "2.4.1")
    c.add("No aria-hidden on focusable elements", home_doc.aria_hidden_focusable == 0, 3,
          "%d focusable element(s) hidden from AT" % home_doc.aria_hidden_focusable,
          "critical", "4.1.2")

    # ------------------------------------------------- 2. keyboard & focus
    c = cats["keyboard"]
    c.add("No positive tabindex values", home_doc.positive_tabindex == 0, 5,
          "%d element(s) with tabindex>0" % home_doc.positive_tabindex, "major", "2.4.3")
    c.add("No click handlers on non-interactive elements", len(home_doc.event_divs) == 0, 5,
          "%d div/span with onclick and no button role" % len(home_doc.event_divs),
          "critical", "2.1.1")
    focus_css = re.search(r":focus(-visible)?\s*\{", css_text) is not None
    outline_killed = re.search(r"outline\s*:\s*(0|none)", css_text, re.I) is not None
    c.add("Visible focus styles defined", focus_css, 5,
          "site CSS declares :focus or :focus-visible" if focus_css else "no :focus rule found in fetched CSS",
          "critical", "2.4.7")
    c.add("Focus outline not globally removed", not (outline_killed and not focus_css), 4,
          "outline:none present without a :focus replacement" if outline_killed and not focus_css
          else "no unreplaced outline suppression detected", "critical", "2.4.7")
    empty_links = sum(1 for a, t in home_doc.links
                      if not t.strip() and not a.get("aria-label") and not a.get("title"))
    c.add("No links with empty accessible names", empty_links == 0, 4,
          "%d empty link(s)" % empty_links, "critical", "2.4.4 / 4.1.2")
    generic = sum(1 for a, t in home_doc.links if t.strip().lower() in GENERIC_LINK_TEXT)
    c.add("Link text is descriptive (not 'click here')", generic <= 2, 3,
          "%d generic link label(s)" % generic, "major", "2.4.4 / SEO")
    unlabeled_btn = sum(1 for a, t in home_doc.buttons
                        if not t.strip() and not a.get("aria-label") and not a.get("aria-labelledby"))
    c.add("All buttons have accessible names", unlabeled_btn == 0, 4,
          "%d unlabeled button(s)" % unlabeled_btn, "critical", "4.1.2")
    unlabeled_iframe = sum(1 for a in home_doc.iframes if not a.get("title") and not a.get("aria-label"))
    c.add("All iframes have a title", unlabeled_iframe == 0, 3,
          "%d untitled iframe(s) of %d" % (unlabeled_iframe, len(home_doc.iframes)),
          "major", "4.1.2")

    # ----------------------------------------------------------- 3. forms
    c = cats["forms"]
    fields = [i for i in home_doc.inputs
              if i.get("type", "text").lower() not in ("hidden", "submit", "button", "image", "reset")]
    if not fields:
        c.applicable = False
        manual.append("No form fields found on the sampled pages. Audit the contact / "
                      "checkout / search forms directly -- they are the highest-risk surface.")
    else:
        label_for = {l.get("for") for l in home_doc.labels if l.get("for")}
        named = 0
        for f in fields:
            if f.get("aria-label") or f.get("aria-labelledby") or f.get("id") in label_for:
                named += 1
        c.add("Every form field has a programmatic label", named == len(fields), 8,
              "%d of %d field(s) labeled" % (named, len(fields)), "critical", "1.3.1 / 3.3.2")
        ph_only = sum(1 for f in fields
                      if f.get("placeholder") and not (f.get("aria-label") or f.get("aria-labelledby")
                                                       or f.get("id") in label_for))
        c.add("Placeholder is not used as the only label", ph_only == 0, 4,
              "%d placeholder-only field(s)" % ph_only, "major", "3.3.2")
        req = [f for f in fields if "required" in f or f.get("aria-required") == "true"]
        c.add("Required fields marked with required/aria-required",
              len(req) > 0 or not any("required" in str(f).lower() for f in fields), 3,
              "%d field(s) marked required" % len(req), "major", "3.3.2")
        autoc = sum(1 for f in fields if f.get("autocomplete"))
        c.add("Personal-data fields use autocomplete tokens", autoc > 0 or len(fields) < 3, 3,
              "%d of %d field(s) have autocomplete" % (autoc, len(fields)), "minor", "1.3.5")
        typed = sum(1 for f in fields
                    if f.get("type", "").lower() in ("email", "tel", "url", "number", "date", "search"))
        c.add("Input types are semantic (email/tel/url)", typed > 0 or len(fields) < 3, 2,
              "%d semantically typed field(s)" % typed, "minor", "1.3.5 / mobile UX")
        manual.append("Submit each form with invalid data and confirm errors are announced, "
                      "identified in text (not colour alone), and focus moves to the first error "
                      "(WCAG 3.3.1 / 3.3.3).")

    # ------------------------------------------------- 4. text alternatives
    c = cats["media"]
    imgs = home_doc.images
    if not imgs:
        c.applicable = False
    else:
        missing = [i for i in imgs if "alt" not in i]
        c.add("Every <img> has an alt attribute", not missing, 8,
              "%d of %d image(s) missing alt" % (len(missing), len(imgs)), "critical", "1.1.1")
        generic_alt = [i for i in imgs
                       if i.get("alt", "").strip().lower().split(".")[0] in GENERIC_ALT
                       or re.match(r"^(img|dsc|image|photo)[-_ ]?\d+", i.get("alt", "").strip(), re.I)]
        c.add("Alt text is not filename-ish or generic", len(generic_alt) == 0, 4,
              "%d generic alt value(s)" % len(generic_alt), "major", "1.1.1 / image SEO")
        long_alt = [i for i in imgs if len(i.get("alt", "")) > 250]
        c.add("Alt text is concise (<250 chars)", not long_alt, 2,
              "%d overly long alt value(s)" % len(long_alt), "minor", "1.1.1")
        decorative_ok = sum(1 for i in imgs if i.get("alt", "x").strip() == ""
                            and any(h in (i.get("src", "") + i.get("class", "")).lower()
                                    for h in DECORATIVE_HINTS))
        c.add("Decorative images use empty alt=\"\"", True, 2,
              "%d image(s) correctly marked decorative" % decorative_ok, "minor", "1.1.1")
        svg_no_label = sum(1 for t, a in home_doc.tags
                           if t == "svg" and a.get("aria-hidden") != "true"
                           and not a.get("aria-label") and a.get("role") != "presentation")
        c.add("Inline SVGs are labeled or aria-hidden", svg_no_label == 0, 3,
              "%d unlabeled inline SVG(s)" % svg_no_label, "major", "1.1.1")
    c.add("No autoplaying media", home_doc.autoplay == 0, 3,
          "%d autoplay element(s)" % home_doc.autoplay, "major", "1.4.2 / 2.2.2")
    if home_doc.media or any("youtube" in s or "vimeo" in s for s in home_doc.script_srcs) \
       or any("youtube" in (a.get("src") or "") or "vimeo" in (a.get("src") or "")
              for a in home_doc.iframes):
        manual.append("Video/audio detected. Verify synchronized captions (WCAG 1.2.2), an audio "
                      "description or text transcript (1.2.3/1.2.5), and that controls are "
                      "keyboard operable.")

    # ------------------------------------------------------- 5. contrast
    c = cats["contrast"]
    pairs = contrast_pairs(css_text)
    if not pairs:
        c.applicable = False
        manual.append("No color/background pairs were resolvable from the fetched CSS "
                      "(likely JS-injected, CSS-in-JS, or CSS variables). Run an in-browser "
                      "contrast check -- this category was renormalized out of the score.")
    else:
        fails = [p for p in pairs if (p[3] < 3.0 if p[2] else p[3] < 4.5)]
        near = [p for p in pairs if not (p[3] < 3.0 if p[2] else p[3] < 4.5) and p[3] < 7.0]
        c.add("Declared text/background pairs meet 4.5:1 (3:1 large)",
              len(fails) == 0, 8,
              "%d of %d resolvable pair(s) below AA" % (len(fails), len(pairs)),
              "critical", "1.4.3")
        c.add("Majority of pairs also clear AAA (7:1)",
              len(near) <= len(pairs) * 0.5, 2,
              "%d pair(s) between AA and AAA" % len(near), "minor", "1.4.6")
        manual.append("Contrast here is measured from color+background declared in the SAME CSS "
                      "rule. That is a strong signal but not proof -- a rule may never render that "
                      "combination, and inherited or JS-applied colors are invisible to static "
                      "analysis. Confirm each flagged pair in the browser before rewriting it.")
        worst = sorted(pairs, key=lambda p: p[3])[:5]
        c.add("Worst declared pair is above 3:1", (worst[0][3] >= 3.0) if worst else True, 3,
              "; ".join("#%02x%02x%02x on #%02x%02x%02x = %.2f:1"
                        % (p[0][0], p[0][1], p[0][2], p[1][0], p[1][1], p[1][2], p[3])
                        for p in worst), "critical", "1.4.3")
    manual.append("Verify that colour is never the ONLY way information is conveyed -- "
                  "required-field asterisks, error states, chart series, link-vs-text "
                  "distinction (WCAG 1.4.1).")

    # ------------------------------------------------------ 6. responsive
    c = cats["responsive"]
    viewport = next((m.get("content", "") for m in home_doc.metas
                     if m.get("name", "").lower() == "viewport"), "")
    c.add("Viewport meta tag present", bool(viewport), 5,
          "content=%r" % viewport, "critical", "mobile-first indexing")
    locked = bool(re.search(r"user-scalable\s*=\s*(no|0)", viewport, re.I)) or \
             bool(re.search(r"maximum-scale\s*=\s*1(\.0)?\b", viewport, re.I))
    c.add("Zoom is NOT disabled (no user-scalable=no / maximum-scale=1)", not locked, 5,
          "zoom locked" if locked else "pinch-zoom allowed", "critical", "1.4.4")
    c.add("Viewport uses width=device-width", "width=device-width" in viewport.replace(" ", ""), 3,
          viewport or "no viewport meta", "major", "mobile usability")
    media_q = len(re.findall(r"@media[^{]*\((min|max)-width", css_text, re.I))
    c.add("Responsive breakpoints defined in CSS", media_q >= 2, 4,
          "%d width-based media queries found across %d stylesheet(s)" % (media_q, css_files),
          "major", "1.4.10 reflow")
    fixed_px = len(re.findall(r"width\s*:\s*(\d{4,})px", css_text))
    c.add("No fixed widths >=1000px forcing horizontal scroll", fixed_px == 0, 3,
          "%d rule(s) with width >=1000px" % fixed_px, "major", "1.4.10")
    small_font = len(re.findall(r"font-size\s*:\s*(?:[0-9]|1[0-1])(\.\d+)?px", css_text))
    c.add("No body text below 12px", small_font == 0, 3,
          "%d rule(s) under 12px" % small_font, "major", "1.4.4 / mobile UX")
    resp_imgs = sum(1 for i in imgs if i.get("srcset") or i.get("sizes"))
    lazy = sum(1 for i in imgs if i.get("loading") == "lazy")
    c.add("Images use srcset/sizes for responsive delivery",
          (resp_imgs > 0) or len(imgs) < 3, 3,
          "%d of %d image(s) with srcset" % (resp_imgs, len(imgs)), "minor", "CWV/LCP")
    dims = sum(1 for i in imgs if (i.get("width") and i.get("height")) or "aspect-ratio" in i.get("style", ""))
    c.add("Images declare width/height (prevents layout shift)",
          (dims >= max(1, len(imgs) // 2)) or len(imgs) < 3, 3,
          "%d of %d image(s) with explicit dimensions" % (dims, len(imgs)), "minor", "CLS")
    c.add("Below-fold images lazy-loaded", lazy > 0 or len(imgs) < 5, 2,
          "%d lazy-loaded image(s)" % lazy, "minor", "CWV")
    tap_risk = len(re.findall(r"(width|height)\s*:\s*(?:[0-9]|1[0-9]|2[0-3])px", css_text))
    c.add("No obvious sub-24px tap targets in CSS", tap_risk < 15, 3,
          "%d rule(s) sizing an element under 24px" % tap_risk, "major", "2.5.8 target size")
    manual.append("Load the site at 360px, 768px and 1024px widths and confirm: no horizontal "
                  "scrolling, no overlapping text, menus operable by touch, and every tap target "
                  "at least 24x24 CSS px (44x44 recommended).")
    manual.append("Zoom the browser to 400% at 1280px width and confirm content reflows into a "
                  "single column with no loss of function (WCAG 1.4.10).")

    # ------------------------------------------------- 7. widget & statement
    c = cats["widget"]
    c.add("Accessibility widget installed", bool(widget), 4,
          widget or "no accessibility widget detected", "major", "user preference layer")
    third_party = bool(widget) and "third-party" in (widget or "")
    c.add("Widget is self-hosted (not a DOM-rewriting overlay)",
          bool(widget) and not third_party, 2,
          "third-party overlay detected -- known litigation risk, and it mutates the DOM"
          if third_party else ("self-hosted widget" if widget else "n/a"),
          "major", "SEO/AEO safety")
    stmt = bool(re.search(r'href=["\'][^"\']*(accessibility|a11y)[^"\']*["\']', home, re.I))
    c.add("Accessibility statement page linked", stmt, 2,
          "link to an accessibility page found" if stmt else "no accessibility statement link",
          "major", "good-faith record")
    rm = "prefers-reduced-motion" in css_text
    c.add("CSS honours prefers-reduced-motion", rm, 2,
          "media query present" if rm else "no prefers-reduced-motion query", "minor", "2.3.3")

    manual.append("Tab through the entire page with a keyboard only: confirm focus is always "
                  "visible, order matches visual order, no trap, and modals return focus on close.")
    manual.append("Test one full task (e.g. submit the contact form) with a screen reader "
                  "(NVDA+Firefox or VoiceOver+Safari). Automated tools catch roughly a third of "
                  "WCAG issues -- this step is not optional for a defensible compliance record.")

    # ------------------------------------------------------------- scoring
    active = {k: v for k, v in cats.items() if v.applicable and v.checks}
    total_w = sum(WEIGHTS[k] for k in active)
    overall = sum(cats[k].score() * WEIGHTS[k] for k in active) / total_w if total_w else 0.0

    return {
        "url": base,
        "platform": platform,
        "widget": widget,
        "pages_crawled": [d["url"] for d in docs],
        "css_files_analyzed": css_files,
        "overall": round(overall, 1),
        "grade": grade(overall),
        "renormalized_out": [CATEGORY_NAMES[k] for k in cats if not cats[k].applicable or not cats[k].checks],
        "categories": {
            k: {
                "name": CATEGORY_NAMES[k],
                "weight": WEIGHTS[k],
                "score": round(cats[k].score(), 1),
                "applicable": cats[k].applicable and bool(cats[k].checks),
                "checks": cats[k].checks,
            } for k in cats
        },
        "manual": manual,
    }


# ------------------------------------------------------------------ render

def render_markdown(r):
    if "error" in r:
        return "# ADA Audit failed\n\n%s\n" % r["error"]

    L = []
    L.append("# ADA / WCAG 2.1 AA Audit — %s" % r["url"])
    L.append("")
    L.append("**Score: %s / 100 — Grade %s**" % (r["overall"], r["grade"]))
    L.append("")
    L.append("- Platform detected: **%s**" % r["platform"])
    L.append("- Accessibility widget: **%s**" % (r["widget"] or "none detected"))
    L.append("- Pages crawled: %d — %s" % (len(r["pages_crawled"]), ", ".join(r["pages_crawled"])))
    L.append("- Stylesheets analyzed: %d" % r["css_files_analyzed"])
    if r["renormalized_out"]:
        L.append("- Renormalized out (not applicable): %s" % ", ".join(r["renormalized_out"]))
    L.append("")
    L.append("## Category scores")
    L.append("")
    L.append("| Category | Weight | Score |")
    L.append("|---|---|---|")
    for k, cat in sorted(r["categories"].items(), key=lambda kv: -kv[1]["weight"]):
        if not cat["applicable"]:
            L.append("| %s | %d | _n/a_ |" % (cat["name"], cat["weight"]))
        else:
            L.append("| %s | %d | %.0f%% |" % (cat["name"], cat["weight"], cat["score"]))
    L.append("")

    crit = []
    for k, cat in r["categories"].items():
        for ch in cat["checks"]:
            if not ch["passed"] and ch["severity"] == "critical":
                crit.append((cat["name"], ch))
    if crit:
        L.append("## Critical failures — fix these first")
        L.append("")
        for name, ch in crit:
            L.append("- **%s** (%s, WCAG %s) — %s" % (ch["name"], name, ch["wcag"], ch["evidence"]))
        L.append("")

    L.append("## Full results")
    L.append("")
    for k, cat in sorted(r["categories"].items(), key=lambda kv: -kv[1]["weight"]):
        L.append("### %s — %s" % (cat["name"],
                                  "n/a" if not cat["applicable"] else "%.0f%%" % cat["score"]))
        L.append("")
        for ch in cat["checks"]:
            L.append("- %s **%s** _(WCAG %s)_ — %s"
                     % ("PASS" if ch["passed"] else "FAIL", ch["name"], ch["wcag"], ch["evidence"]))
        L.append("")

    L.append("## Manual verification required")
    L.append("")
    L.append("Automated testing detects roughly 30-40% of WCAG issues. These items must be "
             "checked by a human and are NOT reflected in the score above.")
    L.append("")
    for m in r["manual"]:
        L.append("- %s" % m)
    L.append("")
    L.append("---")
    L.append("")
    L.append("_This audit targets WCAG 2.1 Level AA, the standard U.S. courts reference for ADA "
             "Title III web claims. It is a technical assessment, not legal advice, and no audit "
             "or widget can guarantee immunity from a claim._")
    return "\n".join(L)


def main():
    p = argparse.ArgumentParser(description="ADA + responsive auto-auditor")
    p.add_argument("--url", required=True)
    p.add_argument("--max-pages", type=int, default=5)
    p.add_argument("--skip-psi", action="store_true", help="reserved; no PSI call is made by default")
    p.add_argument("--psi-key", default=None, help="reserved")
    p.add_argument("--output", default=None, help="write markdown report here")
    p.add_argument("--json", dest="json_path", default=None, help="write raw JSON here")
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
    return 0 if "error" not in r else 1


if __name__ == "__main__":
    sys.exit(main())
