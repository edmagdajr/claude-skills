# Platform Code Paths

Where remediation CSS/HTML and custom code go on every common platform, when there is no file
access and fixes must ship through the builder's own panels.

## Universal principles

- Prefer editing real source when file access exists — these panels are the fallback.
- Custom CSS panels load late, so they can override theme styles; that's what makes them viable for
  contrast, focus-indicator, and layout fixes.
- Anything pasted into a footer/code-injection panel must not block render: scripts get `defer`,
  styles stay small.
- After any change, verify on the **published** site, not the editor preview.

---

## WordPress

- **Remediation CSS:** Appearance -> Customize -> Additional CSS. Survives theme updates and loads
  late enough to override theme styles.
- **PHP / structural changes:** child theme only — never edit a parent theme, updates wipe it. No
  child theme? Use the *WPCode* or *Code Snippets* plugin and set the snippet to run everywhere.
- **Footer scripts without file access:** most themes (Astra, GeneratePress, Kadence, Divi,
  Elementor Pro) have a "Custom Code / Footer Scripts" panel.

## Shopify

- Online Store -> Themes -> ... -> **Edit code**. Duplicate the theme before editing.
- Layout-wide markup: **Layout -> theme.liquid**. CSS: the theme's main stylesheet under Assets, or
  a new asset included from `theme.liquid`.
- Checkout is not themeable on non-Plus plans — say so explicitly to the client; checkout
  accessibility is Shopify's responsibility there.

## Webflow

- Site-wide code: **Site Settings -> Custom Code** (Head for CSS `<style>` blocks, Footer for
  scripts). Per-page: Page Settings -> Custom Code.
- Better: fix it in the Designer where possible so it stays maintainable. Custom code only runs on
  the **published** site, never in the Designer.

## Squarespace

- **Remediation CSS:** Website -> Website Tools -> Custom CSS.
- **Code injection:** Settings -> Advanced -> Code Injection (requires a **Business plan or
  higher** — confirm the client's plan first).
- 7.1 quirks: gallery blocks often ship with empty `alt`; check them all.

## Wix

- **Settings -> Custom Code -> + Add Custom Code**, placed in **Body - end**, all pages. Requires a
  **Premium plan** and a connected domain.
- Run Wix's own accessibility wizard first (Settings -> Accessibility) — it fixes several things at
  the platform level that custom code can't reach.
- Caveat: heavily component-based DOM. Broad CSS overrides are fragile across editor changes.
  Prefer fixing in the Wix editor and reserve custom CSS for what the editor can't do.

## Duda

- **Site -> Site Settings -> Head HTML / Body End HTML** (or per-site under Settings -> Custom
  Code). Republish after changes.
- White-label agency accounts can set code at the *template* level so it propagates to every child
  site — worth doing for a portfolio.

## GoHighLevel (HighLevel)

- **Sites -> Funnels/Websites -> [site] -> Settings -> Tracking Code -> Footer** (or per-funnel:
  Settings -> Tracking Code -> Body End).
- Save and republish **each funnel step** — GHL does not propagate footer code retroactively to
  already-published steps in all versions. Check every page.
- GHL forms are the usual accessibility failure point — the built-in form builder often omits
  labels. Check every form field for a real `<label>` and add `aria-label` via custom code where it
  doesn't.

## HubSpot CMS

- Files: **Marketing -> Files and Templates -> Files**.
- Site-wide markup: **Settings -> Website -> Pages -> Templates -> Site footer HTML**.

## Netlify / static / Astro / Next.js / 11ty / Hugo / Jekyll

- Full file access — edit the source directly. Base layouts: Next.js App Router
  `app/layout.tsx`; Astro `src/layouts/Layout.astro`; Hugo `layouts/_default/baseof.html`;
  11ty/Jekyll the base include every page inherits.
- Deploy is a git push (or drag-drop into Netlify Deploys). Verify at the live URL, not localhost.
