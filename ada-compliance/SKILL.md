---
name: ada-compliance
description: >
  Makes any website ADA / WCAG 2.1 AA compliant without damaging SEO or AEO. Works on any platform:
  Netlify/static, WordPress, Wix, Squarespace, Shopify, Webflow, Duda, GoHighLevel, custom. Use for
  "make this site ADA compliant", "ADA", "WCAG", "accessibility audit", "a11y", "508 compliance",
  "ADA demand letter", "screen reader", "color contrast", "alt text audit", "keyboard navigation",
  "accessibility remediation", or "is this site accessible". Crawls the live site, returns a weighted
  0-100 WCAG scorecard with a letter grade, writes SEO-safe code fixes, deploys them, and shows the
  before/after score. Reach for it even when "ADA" is not said but the task is clearly "is this site
  usable by everyone". Audit + code remediation only — installing the accessibility widget is the
  separate ada-widget-installer skill; mobile/tablet layout work is the separate
  mobile-tablet-optimization skill; archiving the result is the separate github-backup skill.
---

# ADA / WCAG 2.1 AA Compliance

One workflow, one outcome: the site audited, scored, and **actually fixed in code**, with every fix
checked against an SEO/AEO guardrail so nothing done for accessibility costs rankings.

Companion skills — recommend them at the end of an engagement, don't do their jobs here:

- **ada-widget-installer** — installs the self-hosted accessibility widget. A widget is a
  user-preference layer on top of real remediation, never a substitute for it.
- **mobile-tablet-optimization** — responsive/mobile fixes. The audit script scores a
  "Mobile & Tablet Responsiveness" category; when it flags failures, hand those to that skill.
- **github-backup** — archives the remediated site as a timestamped remediation record.

## The core principle: accessibility must not cost SEO

Most ADA remediation done badly *does* hurt search. This skill treats that as a hard constraint.
Before any fix ships, it passes the guardrail in `references/seo-safe-fixes.md`. The short version:

- **Never hide real content from crawlers to satisfy a contrast or layout complaint.** No
  `display:none` on indexed copy, no moving H1s into images, no `aria-hidden` on content that carries
  keywords or answers.
- **Alt text is content, not a checkbox.** Descriptive alt improves image search and gives answer
  engines extractable context. Empty `alt=""` is correct *only* for decorative images.
- **Heading structure serves both masters.** A single H1 and a logical H2/H3 outline is a WCAG
  requirement *and* the primary structure AEO uses to extract answers. Fixing one fixes the other.
- **Skip links, landmarks, and labels are neutral-to-positive for SEO.** Semantic HTML (`<nav>`,
  `<main>`, `<header>`, `<footer>`, `<button>` instead of clickable divs) helps crawlers segment the
  page.
- **Nothing added may block render.** Core Web Vitals is a ranking signal; any remediation that adds
  a blocking script or stylesheet needs an explicit performance justification.

Where accessibility and SEO genuinely conflict, the guardrail file names the conflict and gives the
resolution. Do not improvise around it.

## Legal framing — say this, not that

State the following plainly and do not overstate:

- ADA Title III has **no official technical standard for websites**; U.S. courts overwhelmingly
  reference **WCAG 2.1 Level AA** as the de facto benchmark. Section 508 formally adopts WCAG 2.0 AA
  for federal and federally-funded entities. This skill targets **WCAG 2.1 AA**.
- **A widget alone does not make a site compliant.** Overlay-only "compliance" has drawn thousands of
  demand letters precisely because the underlying site was never fixed. Never promise legal immunity,
  "100% compliance", or "lawsuit-proof".
- Claude is not a lawyer. For a demand letter or active litigation the deliverable is a remediation
  record — recommend the client involve counsel.

## Do not crawl or deploy until asked

The audit makes live HTTP requests; remediation writes real files and can publish. If the user is
scoping, comparing, or hasn't named a target, **discuss the framework — do not run anything.** Only
run once the user names a site and says go. Before any deploy, confirm the target explicitly.

## Workflow

### Phase 0 — Intake

Ask only what can't be detected. Usually just: the URL, and where the source lives (a connected
folder, a Git repo, or "it's a hosted builder, I only have admin access"). Detect the platform from
the audit rather than asking.

Then set expectations: audit -> fix -> verify, and that the remediation phase changes the live site.

### Phase 1 — Audit and score

```bash
python3 scripts/a11y_audit.py --url https://example.com --max-pages 8 \
  --output ada-audit.md --json ada-audit.json
```

Add `--skip-psi` to skip the PageSpeed/mobile call, or `--psi-key KEY` for a higher quota.

The script auto-detects the platform, crawls, and returns a weighted **0-100 score + letter grade**
across seven categories with evidence for every check. See `references/scoring-rubric.md` for weights
and all checks. Anything it cannot verify programmatically (screen-reader flow, focus-order sanity,
video captions, meaningful alt-text *quality*) is listed as a manual item — never score those as
passing just because the script was silent.

Two categories belong to companion skills: responsive failures go to
**mobile-tablet-optimization**, and the widget/statement category to **ada-widget-installer**.
Report their scores, then route the work.

Present the scorecard, then the top failures ranked by *legal risk x user impact*, not by count. Ten
missing decorative alts matter less than one unlabeled checkout button.

### Phase 2 — Remediate in code

Work through `references/wcag-fix-playbook.md`, which maps each failed check to a concrete fix, the
WCAG success criterion it satisfies, and its SEO/AEO impact. Order of work:

1. **Blockers** — keyboard traps, unlabeled form controls, missing focus indicators, inaccessible
   navigation. These are what actually get sued.
2. **Structural** — heading hierarchy, landmarks, skip link, `lang` attribute, page titles.
3. **Perceivable** — contrast, alt text, link purpose, error identification.
4. **Polish** — reduced-motion, autoplay, timeout warnings.

With file access, edit the source. On a hosted builder with no file access, produce copy-paste
CSS/HTML for the platform's custom-code panel and walk the user through where it goes —
`references/platform-code-paths.md` has the exact path for each builder.

### Phase 3 — Verify

Re-run the audit after remediation and show the before/after score. That delta is the deliverable.
Then the manual pass from the playbook: keyboard-only navigation, one screen-reader task, 400% zoom
reflow, and confirmation that the indexable text, heading outline, and LCP are unchanged or better.

### Phase 4 — Deliverable

Produce a single markdown or PDF report: before/after score, every fix applied with its WCAG
criterion, an SEO impact statement (should read "neutral or positive" for every line), and remaining
manual items. This document doubles as the client's good-faith remediation record.

Close by offering the companion skills: widget install (ada-widget-installer), responsive work if
the audit flagged it (mobile-tablet-optimization), and an archived remediation record
(github-backup).

## Reference files

- `references/scoring-rubric.md` — all seven categories, weights, and every check
- `references/wcag-fix-playbook.md` — failure -> fix -> WCAG criterion -> SEO impact
- `references/seo-safe-fixes.md` — the guardrail; conflicts and their resolutions
- `references/platform-code-paths.md` — where custom code/CSS goes on each platform
- `scripts/a11y_audit.py` — the crawler and scorer (stdlib-only, no pip install)
