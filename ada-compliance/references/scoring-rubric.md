# Scoring Rubric

`scripts/a11y_audit.py` returns a weighted 0–100 score with a letter grade across 7 categories.

## Weights

| # | Category | Weight | Why |
|---|---|---|---|
| 1 | Structure, Semantics & Landmarks | 18 | Highest overlap with SEO/AEO; foundation for everything else |
| 2 | Keyboard & Focus (Operable) | 17 | The most-litigated failure class |
| 3 | Forms, Labels & Errors | 15 | Where users are actually blocked from transacting |
| 4 | Mobile & Tablet Responsiveness | 15 | WCAG 1.4.4 / 1.4.10 / 2.5.8 plus a direct ranking signal |
| 5 | Text Alternatives & Media | 14 | 1.1.1 is the single most-cited criterion in demand letters |
| 6 | Color & Contrast | 13 | 1.4.3 is the most common automated finding |
| 7 | Widget, Statement & Preferences | 8 | Supporting layer — deliberately the smallest weight |

The widget category is worth only 8 points on purpose. A site can score 8/8 there and still fail
badly. Never present widget installation as compliance.

## Renormalization

A category that cannot be evaluated is dropped from the denominator, not scored as zero:

- **Forms** — no form fields found on sampled pages
- **Text Alternatives** — no `<img>` elements found
- **Color & Contrast** — no color/background pairs resolvable from fetched CSS (CSS-in-JS, CSS
  variables, or JS-injected styles)

The report lists what was renormalized out. Treat those as "unmeasured," not "passing," and say so.

## Grade bands

| Score | Grade | Reading |
|---|---|---|
| 97+ | A+ | Exemplary; audit annually |
| 93–96 | A | Strong; only manual items remain |
| 90–92 | A- | Good; minor cleanup |
| 87–89 | B+ | Solid foundation, real gaps |
| 83–86 | B | Functional but several AA failures |
| 80–82 | B- | Meaningful risk |
| 77–79 | C+ | Multiple AA failures across categories |
| 73–76 | C | Substantial remediation needed |
| 70–72 | C- | Substantial remediation needed |
| 60–69 | D | High risk; blockers likely present |
| <60 | F | Users are being excluded; treat as urgent |

Anything below B- with critical failures present should be described to a client as carrying real
legal exposure — accurately, without scaremongering.

## Severity

Every check carries a severity that drives fix order, independent of its point value:

- **critical** — blocks a user from completing a task, or is a common demand-letter citation. Fix first.
- **major** — significant barrier or degraded experience.
- **minor** — best practice; polish.

Critical failures are surfaced in their own section at the top of the report.

---

## Every check

### 1. Structure, Semantics & Landmarks (18)

| Check | Pts | Sev | WCAG |
|---|---|---|---|
| `<html lang>` set and valid | 4 | critical | 3.1.1 |
| Exactly one H1 per page | 4 | major | 1.3.1 / SEO |
| Heading levels never skip a rank | 3 | major | 1.3.1 / AEO |
| No empty headings | 2 | minor | 1.3.1 |
| `<main>` landmark present | 4 | critical | 1.3.1, 2.4.1 |
| nav/header/footer landmarks present | 2 | minor | 1.3.1 |
| Unique descriptive `<title>` per page | 4 | major | 2.4.2 / SEO |
| Skip-to-content link present | 3 | major | 2.4.1 |
| No `aria-hidden` on focusable elements | 3 | critical | 4.1.2 |

### 2. Keyboard & Focus (17)

| Check | Pts | Sev | WCAG |
|---|---|---|---|
| No positive `tabindex` values | 5 | major | 2.4.3 |
| No click handlers on non-interactive elements | 5 | critical | 2.1.1 |
| Visible focus styles defined | 5 | critical | 2.4.7 |
| Focus outline not globally removed | 4 | critical | 2.4.7 |
| No links with empty accessible names | 4 | critical | 2.4.4, 4.1.2 |
| Link text descriptive (not "click here") | 3 | major | 2.4.4 / SEO |
| All buttons have accessible names | 4 | critical | 4.1.2 |
| All iframes have a title | 3 | major | 4.1.2 |

### 3. Forms, Labels & Errors (15)

| Check | Pts | Sev | WCAG |
|---|---|---|---|
| Every field has a programmatic label | 8 | critical | 1.3.1, 3.3.2 |
| Placeholder not used as the only label | 4 | major | 3.3.2 |
| Required fields marked `required`/`aria-required` | 3 | major | 3.3.2 |
| Personal-data fields use `autocomplete` | 3 | minor | 1.3.5 |
| Input types are semantic | 2 | minor | 1.3.5 / mobile |

### 4. Text Alternatives & Media (14)

| Check | Pts | Sev | WCAG |
|---|---|---|---|
| Every `<img>` has an `alt` attribute | 8 | critical | 1.1.1 |
| Alt text not filename-ish or generic | 4 | major | 1.1.1 / image SEO |
| Alt text concise (<250 chars) | 2 | minor | 1.1.1 |
| Decorative images use `alt=""` | 2 | minor | 1.1.1 |
| Inline SVGs labeled or `aria-hidden` | 3 | major | 1.1.1 |
| No autoplaying media | 3 | major | 1.4.2, 2.2.2 |

### 5. Color & Contrast (13)

| Check | Pts | Sev | WCAG |
|---|---|---|---|
| Declared pairs meet 4.5:1 (3:1 large) | 8 | critical | 1.4.3 |
| Majority of pairs also clear AAA (7:1) | 2 | minor | 1.4.6 |
| Worst declared pair above 3:1 | 3 | critical | 1.4.3 |

**Method and its limits.** The script fetches up to 6 stylesheets plus inline CSS, finds declaration
blocks that set *both* `color` and a background in the same rule, and computes WCAG relative-luminance
contrast. It infers large-text status from `font-size` in the same block.

This catches real problems but produces false positives (a rule may never render that combination)
and false negatives (inherited colors, CSS variables, JS-applied styles). Always confirm flagged pairs
in the browser before rewriting them. The report says this too.

### 6. Mobile & Tablet Responsiveness (15)

| Check | Pts | Sev | Basis |
|---|---|---|---|
| Viewport meta present | 5 | critical | mobile-first indexing |
| Zoom NOT disabled | 5 | critical | 1.4.4 |
| Viewport uses `width=device-width` | 3 | major | mobile usability |
| Responsive breakpoints defined (>=2 media queries) | 4 | major | 1.4.10 |
| No fixed widths >=1000px | 3 | major | 1.4.10 |
| No body text below 12px | 3 | major | 1.4.4 |
| Images use `srcset`/`sizes` | 3 | minor | CWV/LCP |
| Images declare width/height | 3 | minor | CLS |
| Below-fold images lazy-loaded | 2 | minor | CWV |
| No obvious sub-24px tap targets | 3 | major | 2.5.8 |

### 7. Widget, Statement & Preferences (8)

| Check | Pts | Sev | Basis |
|---|---|---|---|
| Accessibility widget installed | 4 | major | user preference layer |
| Widget is self-hosted (not a DOM-rewriting overlay) | 2 | major | SEO/AEO safety |
| Accessibility statement page linked | 2 | major | good-faith record |
| CSS honours `prefers-reduced-motion` | 2 | minor | 2.3.3 |

---

## What the score does NOT cover

Automated testing catches roughly 30–40% of WCAG issues. The report emits these as manual items and
they are excluded from the score entirely. A high score with these unverified is not compliance.

- Real keyboard focus **order** versus visual order
- Screen-reader announcement quality and flow
- Whether alt text is *meaningful*, not merely present
- Video captions and audio description quality
- Error messages: announced, in text, focus moved
- Colour used as the sole carrier of information
- Reflow at 400% zoom
- Actual rendered contrast after JS
- Touch target size as rendered
- Session timeout warnings
- Cognitive load, plain language, consistent navigation
