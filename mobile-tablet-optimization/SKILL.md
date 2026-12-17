---
name: mobile-tablet-optimization
description: >
  Optimizes any website for mobile and tablet across every platform: Netlify/static, WordPress, Wix,
  Squarespace, Shopify, Webflow, Duda, GoHighLevel, custom. Use for "make the site mobile friendly",
  "mobile optimize", "tablet optimize", "responsive fixes", "the site looks broken on my phone",
  "layout breaks on iPad", "fix the mobile menu", "tap targets", "horizontal scroll on mobile",
  "Core Web Vitals on mobile", "mobile usability errors in Search Console", or any request that a
  site should work well on phones and tablets. Audits the live site, fixes viewport, breakpoints,
  tap targets, typography, navigation, images, and layout shift, then verifies at phone, tablet, and
  zoomed-desktop widths with a before/after PageSpeed comparison. Reach for it even when "mobile" is
  not said but the complaint is clearly device- or screen-size-related. Layout/responsive work
  only — full WCAG remediation is the separate ada-compliance skill.
---

# Mobile & Tablet Optimization

One workflow, one outcome: the site works on every device — phone, tablet, and zoomed desktop —
verified at real breakpoints, with no SEO regression.

Accessibility and responsive design overlap heavily: WCAG 1.4.4 (resize text), 1.4.10 (reflow), and
2.5.8 (target size) are all mobile requirements, and mobile usability is a live ranking signal under
mobile-first indexing. This skill owns the responsive half; the **ada-compliance** skill owns the
full WCAG audit and remediation. When responsive work exposes deeper accessibility failures
(unlabeled controls, keyboard traps, contrast), route those there.

## Two rules that are never negotiable

1. **Never disable zoom.** No `user-scalable=no`, no `maximum-scale=1`. That is a WCAG 1.4.4
   failure and a mobile-usability penalty. If the layout breaks when zoomed, the layout is the bug.
2. **Never serve different content to mobile.** Google indexes the mobile rendering. Content,
   structured data, headings, metadata, and links must match desktop exactly — responsive CSS only,
   no `display:none` on copy that matters, no `m.` subdomain, no user-agent branching.

## Do not crawl or deploy until asked

The audit makes live HTTP requests; fixes write real files and can publish. If the user is scoping
or hasn't named a target, discuss the framework — do not run anything. Before any deploy, confirm
the target explicitly.

## Workflow

### Phase 0 — Intake

Ask only what can't be detected: the URL, and where the source lives (a connected folder, a Git
repo, or a hosted builder with admin access only). Detect the platform from the audit. If the user
reports a device-specific bug ("broken on my iPhone"), get the device/orientation — it usually maps
to one breakpoint.

### Phase 1 — Audit

```bash
python3 scripts/a11y_audit.py --url https://example.com --max-pages 8 \
  --output audit.md --json audit.json
```

Add `--skip-psi` to skip the PageSpeed call, or `--psi-key KEY` for a higher quota. The script
crawls the live site and scores several categories; the one that matters here is **Mobile & Tablet
Responsiveness** — viewport meta, zoom not disabled, breakpoints defined, fixed widths, small text,
`srcset`, width/height attributes, lazy loading, and tap-target size — plus the PageSpeed mobile
numbers. Record the responsive score and the PSI mobile score as the "before".

Failures in the other categories are ADA work — note them and offer the **ada-compliance** skill;
don't silently absorb them.

### Phase 2 — Fix

Work through `references/responsive-optimization.md` top to bottom: viewport and reflow, touch
targets, typography, navigation, images and media, forms, then Core Web Vitals. It contains the
exact CSS patterns (mobile-first grid, fluid type, tap-target sizing, overflow debugging).

**The tablet range is what most sites get wrong.** 768-1024px commonly falls into a gap where the
mobile breakpoint has ended but the desktop grid is too wide, producing cramped columns and orphaned
sidebars. Treat it as its own design target, not an inherited one.

With file access, edit the source. On a hosted builder, ship the CSS through the platform's
custom-code panel — `references/platform-code-paths.md` has the exact path for each builder.

### Phase 3 — Verify

The verification pass from `references/responsive-optimization.md`, in short:

1. Test at 320, 360, 390, 768, and 1024px widths; screenshot each. Real device if available.
2. Rotate to landscape at 768px; check the sticky header doesn't eat the viewport.
3. Zoom to 400% at 1280px — must reflow to one column with no horizontal scroll (WCAG 1.4.10).
4. Re-run the audit and PageSpeed Insights mobile. Record before/after numbers.
5. Confirm content parity: same indexable text, headings, and metadata as desktop.

### Phase 4 — Deliverable

A short report: before/after responsive score and PSI mobile score, every fix applied, screenshots
at each breakpoint, and any deferred items. Recommend checking Search Console's Page Indexing and
Core Web Vitals reports after ~28 days to confirm no regression. If the work should be archived,
offer the **github-backup** skill.

## Reference files

- `references/responsive-optimization.md` — the full checklist: breakpoints, CSS patterns,
  verification pass
- `references/platform-code-paths.md` — where custom code/CSS goes on each platform
- `scripts/a11y_audit.py` — the crawler and scorer (stdlib-only, no pip install); use the
  responsive category and PSI output
