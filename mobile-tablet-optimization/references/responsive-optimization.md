# Mobile & Tablet Optimization

Accessibility and responsive design are the same project. WCAG 1.4.4 (resize text), 1.4.10 (reflow)
and 2.5.8 (target size) are all mobile requirements, and mobile usability is a live ranking signal
under mobile-first indexing. Fix them in one pass.

## Two rules that are never negotiable

**1. Never disable zoom.**
```html
<!-- WRONG — WCAG 1.4.4 failure and a mobile-usability penalty -->
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no">

<!-- RIGHT -->
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
```
If the layout breaks when zoomed, the layout is the bug.

**2. Never serve different content to mobile.**
Google indexes the mobile rendering. Content, structured data, headings, metadata, and links must
match desktop exactly. Responsive CSS only — no `display:none` on mobile for content that matters, no
separate `m.` subdomain, no user-agent branching.

Hiding a *decorative* image on mobile is fine. Hiding a paragraph of copy is a self-inflicted ranking
loss.

---

## Breakpoints to design and test at

| Width | Represents | Must be true |
|---|---|---|
| 320px | WCAG 1.4.10 reflow floor | Single column, zero horizontal scroll |
| 360px | Most common Android | Nav usable, CTAs reachable by thumb |
| 390px | iPhone 14/15/16 | Same |
| 768px | iPad portrait / small tablet | Layout adapts — not a stretched phone view |
| 1024px | iPad landscape / small laptop | Multi-column engages cleanly |
| 1280px @ 400% zoom | WCAG 1.4.10 | Equivalent to 320px — reflows to one column |

**The tablet range is what most sites get wrong.** 768–1024px commonly falls into a gap where the
mobile breakpoint has ended but the desktop grid is too wide, producing cramped columns and orphaned
sidebars. Test it explicitly; don't assume it inherits.

Mobile-first CSS:
```css
/* base = mobile */
.grid { display: grid; grid-template-columns: 1fr; gap: 1rem; }
@media (min-width: 768px)  { .grid { grid-template-columns: repeat(2, 1fr); } }
@media (min-width: 1024px) { .grid { grid-template-columns: repeat(3, 1fr); } }
```

---

## The checklist

### Viewport and reflow
- [ ] Viewport meta present, `width=device-width, initial-scale=1`
- [ ] No `user-scalable=no`, no `maximum-scale` under 5
- [ ] No horizontal scrollbar at 320px. Find the culprit:
      ```js
      // paste in console
      document.querySelectorAll('*').forEach(el => {
        if (el.getBoundingClientRect().right > document.documentElement.clientWidth + 1)
          console.log(el);
      });
      ```
- [ ] No fixed pixel widths on containers — use `max-width` + `width: 100%`
- [ ] `img, video, iframe, table, pre { max-width: 100%; }` as a global safety net
- [ ] Long strings (URLs, emails) don't overflow: `overflow-wrap: anywhere;`

### Touch targets — WCAG 2.5.8 (AA) and 2.5.5 (AAA)
- [ ] Every interactive target at least **24×24 CSS px** (AA minimum)
- [ ] **44×44 px** for primary actions — the practical usability standard
- [ ] At least 8px of spacing between adjacent targets
- [ ] Inline text links in body copy are exempt, but nav links and buttons are not

```css
button, .btn, nav a, [role="button"] {
  min-height: 44px;
  min-width: 44px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}
```

### Typography
- [ ] Body text at least 16px on mobile — under 16px, iOS Safari auto-zooms form fields on focus,
      which breaks the layout
- [ ] Form inputs explicitly `font-size: 16px` (this is the single most common iOS bug)
- [ ] Line length 45–75 characters at every breakpoint
- [ ] Fluid type instead of breakpoint jumps:
      ```css
      h1 { font-size: clamp(1.75rem, 5vw, 3rem); }
      ```
- [ ] Layout survives WCAG 1.4.12 text spacing (line-height 1.5, letter-spacing .12em,
      word-spacing .16em, paragraph spacing 2em) — avoid fixed-height text containers

### Navigation
- [ ] Hamburger button is a real `<button>` with `aria-expanded` and `aria-controls`
- [ ] Menu opens on tap AND keyboard Enter; closes on Escape
- [ ] Focus moves into the open menu and is trapped there
- [ ] No hover-only submenus — mobile has no hover; provide a tap-to-expand affordance
- [ ] Sticky headers consume no more than ~15% of viewport height on mobile
- [ ] Primary CTA reachable in the bottom-third thumb zone on a 390px screen

### Images and media
- [ ] `srcset` + `sizes` on content images
- [ ] Modern formats (WebP/AVIF) with fallbacks
- [ ] Explicit `width` and `height` (or `aspect-ratio`) on every image — this is the top cause of CLS
- [ ] `loading="lazy"` below the fold; **never** on the LCP image
- [ ] `fetchpriority="high"` on the LCP image
- [ ] Videos responsive via `aspect-ratio`, not fixed dimensions
- [ ] No autoplaying video on mobile — data cost, WCAG 2.2.2, and an LCP hit

```html
<img src="hero-800.webp"
     srcset="hero-400.webp 400w, hero-800.webp 800w, hero-1600.webp 1600w"
     sizes="(max-width: 768px) 100vw, 50vw"
     width="1600" height="900"
     fetchpriority="high"
     alt="Technician servicing a rooftop HVAC unit">
```

### Forms on mobile
- [ ] Correct `type` so the right keyboard appears: `email`, `tel`, `url`, `number`, `search`
- [ ] `autocomplete` tokens (`name`, `email`, `tel`, `street-address`, `postal-code`) — WCAG 1.3.5
      and a real conversion lift
- [ ] `inputmode="numeric"` for numeric-but-not-number fields (zip, card)
- [ ] Labels above fields, not beside — side labels break under 400px
- [ ] Submit button full-width and at least 48px tall on mobile

### Core Web Vitals (the SEO half)
- [ ] **LCP < 2.5s** on mobile — usually the hero image or hero text block
- [ ] **INP < 200ms** — audit third-party scripts; they're the usual cause
- [ ] **CLS < 0.1** — reserve space for images, ads, embeds, and late-loading fonts
- [ ] `font-display: swap` on webfonts, preload the critical one
- [ ] Defer non-critical JS (including the accessibility widget)

Measure with real mobile field data (PageSpeed Insights / Search Console Core Web Vitals report), not
just the lab score.

---

## Verification pass

1. Chrome DevTools device toolbar at 320, 360, 390, 768, 1024. Screenshot each.
2. Real device if available — emulators miss touch-target feel and iOS Safari quirks entirely.
3. Rotate to landscape at 768px. Check the sticky header doesn't eat the viewport.
4. Zoom to 400% at 1280px. Confirm single-column reflow, no horizontal scroll.
5. Tab through on desktop; then navigate the mobile layout with a Bluetooth keyboard if possible.
6. Run PageSpeed Insights mobile before and after. Record both numbers in the deliverable.
7. Search Console -> Page Indexing and Core Web Vitals after ~28 days to confirm no regression.
