# The SEO/AEO Guardrail

Every accessibility fix must pass this file before it ships. If a proposed fix isn't listed here,
apply the test at the bottom.

## The one-sentence rule

**Accessibility fixes change how content is *labeled, structured, and presented*. They never change
what content exists, whether crawlers can reach it, or how fast it renders.**

## Fixes that are actively GOOD for SEO/AEO

Lead with these. They're free wins and they're the bulk of real remediation.

| Fix | Why search wins too |
|---|---|
| Descriptive `alt` on meaningful images | Image search ranking, and answer engines use alt as extractable context |
| Single H1 + logical H2/H3 outline | The primary structure Google and AI crawlers use to segment and extract answers |
| Descriptive link text instead of "click here" | Anchor text is a ranking signal; "click here" wastes it entirely |
| Semantic HTML (`<nav>`, `<main>`, `<article>`, `<button>`) | Helps crawlers separate boilerplate from primary content; improves main-content extraction |
| Unique, descriptive `<title>` per page | Direct ranking factor and the SERP headline |
| `<html lang>` set correctly | Language targeting; prevents wrong-locale serving |
| Form labels and `autocomplete` tokens | Conversion rate; indirectly protects rankings via engagement signals |
| Captions and transcripts for video | Adds a large block of indexable, highly extractable text — one of the biggest AEO wins available |
| Table `<caption>`, `<th scope>` | Structured tables get extracted into featured snippets and AI answers |
| Fixing tap targets and reflow | Mobile usability is a live ranking signal under mobile-first indexing |

## Fixes that are NEUTRAL — safe, no SEO effect either way

- ARIA attributes (`aria-label`, `aria-labelledby`, `aria-describedby`, `aria-expanded`, `role`) on
  elements that already have visible content. ARIA is read by assistive tech, largely ignored for
  ranking.
- Visible focus indicators (`:focus-visible` outlines).
- Skip-to-content links — the link is visually hidden until focused, but it is present in the DOM and
  crawlable, which is fine. Use the clip/off-screen pattern, never `display:none`.
- `prefers-reduced-motion` media queries.
- Keyboard event handlers added alongside existing click handlers.
- A self-hosted, CSS-only accessibility widget loaded `defer` (installed via the
  **ada-widget-installer** skill, not this one).

## Fixes that are DANGEROUS — do these the specific way described

### 1. Hiding content for visual/contrast reasons

**Never** `display:none` or `visibility:hidden` on indexed copy. Google treats hidden text as
lower-weight or, at volume, as a manipulation signal.

**Do instead:** fix the contrast (change the color values), or use the visually-hidden clip pattern
which keeps content in the accessibility tree AND the DOM:

```css
.visually-hidden {
  position: absolute; width: 1px; height: 1px;
  padding: 0; margin: -1px; overflow: hidden;
  clip: rect(0 0 0 0); clip-path: inset(50%); white-space: nowrap; border: 0;
}
```

### 2. `aria-hidden="true"`

Removes an element from the accessibility tree. It does **not** remove it from the index — but if you
use it on real content you've created a divergence between what users hear and what crawlers read,
which is exactly the pattern that gets flagged.

**Rule:** `aria-hidden` belongs only on decorative icons, duplicate content already announced
elsewhere, and off-screen inert regions. Never on headings, body copy, or navigation.

### 3. Replacing text with images (or vice versa)

Never move an H1 into an image to solve a contrast or font problem. You lose the single most
important on-page signal.

**Do instead:** live text with corrected colors, or live text with a background image behind it.

### 4. Third-party overlay widgets

The failure mode that matters here: overlays that inject ARIA and text nodes at runtime, restructure
headings, or wrap the page in a new container. This produces a rendered DOM that differs materially
from the served HTML. Consequences range from wasted crawl budget to Googlebot extracting widget
chrome as page content, plus a measurable LCP hit from the blocking third-party script.

**Do instead:** a self-hosted widget that only toggles CSS classes on `<html>`, mounts outside
`<body>`, carries `data-nosnippet`, adds no indexable text, and loads `defer` — the
**ada-widget-installer** skill's `a11y-widget.js` meets all of these. Installation is that skill's
job, not this one's.

### 5. Adding ARIA where HTML would do

`role="button"` on a `<div>` is worse for both crawlers and screen readers than just using
`<button>`. First rule of ARIA: don't use ARIA. Native elements carry semantics that both consumers
already understand.

### 6. Anything that slows the page

Core Web Vitals is a ranking signal and LCP/INP degradation is the single most common way an
accessibility project loses rankings. Budget: the widget adds one deferred file. Any remediation that
adds a blocking script, a webfont, or a render-blocking stylesheet needs an explicit performance
justification.

## Genuine conflicts and their resolutions

**Conflict: long descriptive alt text vs. keyword stuffing.**
Resolution: describe the image as you would to someone on the phone. Natural description is both
accessible and good SEO. Repeating your target keyword in 40 alt attributes is neither.

**Conflict: high-contrast brand redesign vs. brand guidelines.**
Resolution: contrast is a legal requirement; brand color is a preference. Adjust the *shade*, not the
hue — darkening a brand color 15-20% usually clears 4.5:1 while staying recognizably on-brand. Show
the client both versions.

**Conflict: skip links look bad in the design.**
Resolution: visually-hidden-until-focused, per the clip pattern above. This is the standard solution
and has no visual cost.

**Conflict: "we need `user-scalable=no` so the mobile layout doesn't break."**
Resolution: no. That's a WCAG 1.4.4 failure and a mobile-usability signal. The layout is the bug.

## The test for anything not listed

Ask three questions. All three must be "no":

1. Does this remove, hide, or duplicate content that crawlers currently index?
2. Does this change the rendered DOM in a way that differs from the served HTML?
3. Does this add render-blocking bytes?

If any answer is "yes", find another way to satisfy the success criterion.
