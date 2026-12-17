# WCAG 2.1 AA Fix Playbook

Failure -> fix -> success criterion -> SEO impact. Work top to bottom; the order is by legal risk.

Every fix below is SEO-neutral or SEO-positive. Anything that isn't is called out explicitly.

---

## Tier 1 — Blockers (what actually gets sued)

### Keyboard traps / unreachable controls — 2.1.1, 2.1.2
**Symptom:** `<div onclick>`, custom dropdowns, modals that can't be closed with Escape.

```html
<!-- before -->
<div class="btn" onclick="submit()">Send</div>
<!-- after -->
<button type="button" class="btn" onclick="submit()">Send</button>
```

For genuinely custom controls: add `role`, `tabindex="0"`, and a keydown handler for Enter+Space.
Modals need focus trapping, Escape-to-close, and focus returned to the trigger on close.

**SEO:** positive. `<button>` is unambiguous to crawlers; a clickable div is invisible as an action.

### No visible focus indicator — 2.4.7
**Symptom:** `outline: none` or `*:focus { outline: 0 }` with nothing replacing it.

```css
:focus-visible {
  outline: 3px solid #0b5fff;
  outline-offset: 2px;
  border-radius: 2px;
}
/* only if you must keep the mouse-click outline suppressed */
:focus:not(:focus-visible) { outline: none; }
```

**SEO:** neutral.

### Unlabeled form controls — 1.3.1, 3.3.2, 4.1.2
```html
<!-- before -->
<input type="email" placeholder="Email">
<!-- after -->
<label for="email">Email address</label>
<input type="email" id="email" name="email" autocomplete="email" required>
```
Placeholder is not a label — it disappears on input and many screen readers skip it. If the design
truly can't show a label, use `.visually-hidden` on the `<label>` (never `display:none`).

**SEO:** positive via conversion rate.

### Unlabeled buttons, links, and icons — 2.4.4, 4.1.2
```html
<a href="/cart" aria-label="Shopping cart, 3 items"><svg aria-hidden="true">…</svg></a>
<button aria-label="Close dialog">&times;</button>
```
Icon-only controls need an accessible name. Decorative SVGs inside a labeled control get
`aria-hidden="true"` plus `focusable="false"`.

**SEO:** neutral to positive.

### Inaccessible navigation — 2.1.1, 2.4.3
Hover-only dropdowns fail. Menus must open on focus/Enter and close on Escape. Mobile hamburger
buttons need `aria-expanded` and `aria-controls`.

```html
<button aria-expanded="false" aria-controls="mainmenu" aria-label="Menu">…</button>
<ul id="mainmenu" hidden>…</ul>
```

**SEO:** positive — crawlers follow links in the DOM; hover-only CSS menus are often fine but
JS-gated menus that never render links are a discovery problem.

---

## Tier 2 — Structural

### Missing or duplicate H1 / broken heading order — 1.3.1
One H1 per page, matching the page's actual subject. H2s for major sections, H3s nested under them.
Never skip a level. Never pick a heading level for its font size — style with CSS.

**SEO/AEO:** this is the single highest-leverage overlap. Answer engines extract using the heading
outline; a broken outline costs you featured snippets and AI citations at the same time it fails WCAG.

### Missing landmarks — 1.3.1, 2.4.1
```html
<header>…</header>
<nav aria-label="Main">…</nav>
<main id="main">…</main>
<aside aria-label="Related">…</aside>
<footer>…</footer>
```
One `<main>` per page. Label multiple `<nav>`s distinctly (`aria-label="Main"`, `"Footer"`,
`"Breadcrumb"`).

**SEO:** positive — helps main-content extraction and boilerplate detection.

### No skip link — 2.4.1
```html
<a class="skip-link" href="#main">Skip to main content</a>
```
```css
.skip-link { position:absolute; left:-9999px; top:0; z-index:9999;
             background:#111; color:#fff; padding:12px 18px; }
.skip-link:focus { left:0; }
```
Give the target `tabindex="-1"` so focus actually lands there.

**SEO:** neutral. Must stay in the DOM — do not `display:none` it.

### Missing / wrong `<html lang>` — 3.1.1
`<html lang="en">`. Mark inline foreign-language phrases with `<span lang="es">`.

**SEO:** positive.

### Non-descriptive page titles — 2.4.2
Unique per page, most specific information first: `Contact Us | Example Plumbing | Anytown ST`.

**SEO:** direct ranking factor.

---

## Tier 3 — Perceivable

### Insufficient contrast — 1.4.3
Minimums: **4.5:1** for normal text, **3:1** for large text (>=24px, or >=18.66px bold) and for UI
component boundaries and graphical objects (1.4.11).

Fix by adjusting lightness, not hue — that keeps the color on-brand. `#7bb3ff` on white is 2.0:1;
`#0b5fff` on white is 5.2:1 and is recognizably the same blue.

Placeholder text, disabled-looking-but-active controls, and text over hero images are the three most
commonly missed cases. For text over images, add a semi-opaque scrim rather than lightening the text.

**SEO:** neutral. See the guardrail — never solve contrast by hiding text.

### Missing or useless alt text — 1.1.1
- **Informative image:** describe what it conveys. `alt="Technician replacing a water heater element"`
- **Decorative image:** `alt=""` (empty, but present).
- **Functional image** (inside a link/button): describe the *action*, not the picture.
  `alt="Search"`, not `alt="magnifying glass"`.
- **Image of text:** the alt must contain the exact text.
- **Complex chart:** short alt + a longer description in adjacent text or via `aria-describedby`.

Never: `alt="image"`, `alt="IMG_4471.jpg"`, the filename, or a keyword list.

**SEO:** positive — image search plus AEO context.

### Color as the only signal — 1.4.1
Red-only error text, color-only chart legends, links distinguished from body text by color alone.
Add an icon, a text label, an underline, or a pattern.

```css
main p a { text-decoration: underline; }
```

**SEO:** neutral.

### Generic link text — 2.4.4
"Read more" x12 on a page tells a screen-reader user nothing when they pull up the links list.
Rewrite to be self-describing, or extend with `.visually-hidden` text.

**SEO:** positive — anchor text is a ranking signal you're currently wasting.

### Errors not identified in text — 3.3.1, 3.3.3
```html
<input id="email" aria-invalid="true" aria-describedby="email-err">
<p id="email-err" role="alert">Enter an email address in the format name@example.com</p>
```
Move focus to the first error on submit. Say what's wrong AND how to fix it.

**SEO:** neutral, conversion-positive.

### Missing captions / transcripts — 1.2.2, 1.2.3
Captions for all prerecorded video with audio. Transcript for audio-only.

**SEO/AEO:** one of the largest wins available — a transcript is a big block of highly extractable
text on a page that currently has none.

### Tables without structure — 1.3.1
```html
<table>
  <caption>2026 service pricing</caption>
  <thead><tr><th scope="col">Service</th><th scope="col">Price</th></tr></thead>
  <tbody><tr><th scope="row">Drain cleaning</th><td>$149</td></tr></tbody>
</table>
```
Never use tables for layout.

**SEO/AEO:** positive — structured tables get pulled into snippets and AI answers.

---

## Tier 4 — Polish

### Autoplaying media / carousels — 1.4.2, 2.2.2
Anything that moves for more than 5 seconds needs a pause control. Audio that autoplays for more than
3 seconds needs a stop control. Best fix: don't autoplay.

### Motion and animation — 2.3.3
```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: .01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: .01ms !important;
    scroll-behavior: auto !important;
  }
}
```

### Timeouts — 2.2.1
Session timeouts need a warning with at least 20 seconds to extend.

### Text spacing must not break layout — 1.4.12
The page must survive: line-height 1.5x, paragraph spacing 2x font size, letter-spacing 0.12em,
word-spacing 0.16em. Avoid fixed-height containers around text.

### Reflow — 1.4.10
At 320 CSS px wide (or 400% zoom at 1280px) content must reflow to one column with no horizontal
scrolling. Reflow and the rest of the responsive work belong to the **mobile-tablet-optimization**
skill — hand off there.

---

## Post-fix verification

1. Re-run `scripts/a11y_audit.py` and diff the score.
2. Keyboard-only pass: Tab through the whole page. Focus always visible, order matches visual order,
   no trap, modals return focus.
3. Screen reader pass on one complete task (NVDA+Firefox or VoiceOver+Safari).
4. Zoom to 400% at 1280px. Confirm reflow.
5. Confirm no SEO regression: same indexable text, same heading outline, same or better LCP.
