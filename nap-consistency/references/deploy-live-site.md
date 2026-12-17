# Deploying NAP on the Live Site

This step DEPLOYS the canonical NAP to production — it doesn't just recommend changes. The
order of operations is: confirm the canonical value, confirm scope, deploy one location,
verify, repeat.

## Before deploying

1. Confirm the canonical NAP is signed off by the user (Step 2 of the skill).
2. Generate the assets to deploy:
   - The plain-text canonical NAP block (for footer/contact copy).
   - The `LocalBusiness` JSON-LD via `scripts/generate_schema.py` (for `<head>`).
3. Confirm scope explicitly — which of these to update:
   - Sitewide **footer** (usually one template edit fixes every page)
   - **Contact** page
   - **About** / location / landing pages
   - Embedded **JSON-LD schema** in `<head>`
4. Identify the platform (WordPress, Wix, Squarespace, Shopify, Webflow, Duda, custom) —
   the editing path differs. Ask if unknown (you may have collected it at intake).

## Deploying the changes

Use the right tool for the platform:

- **Web-based CMS admin** → use the Chrome browser tools (navigate, read_page, form_input).
  Prefer DOM-aware form input over pixel clicks.
- Have the user log in first, or log in as them with their consent; never request, store,
  or type credentials you were not explicitly given for this purpose.

Rules of engagement:

- Deploy **one location at a time**, then reload the public page and confirm the rendered
  NAP now matches canonical before moving to the next.
- For the footer, edit the shared template/widget once rather than page-by-page.
- Match the canonical formatting exactly — consistency is the whole point, so "Suite" vs
  "Ste" matters here.
- Deploy the JSON-LD schema too. A corrected footer with stale schema is still inconsistent
  to a crawler, and the schema is what feeds AI answer engines.
- **Never** touch billing, plan/subscription, domain, or account-deletion controls. If a
  change requires that, stop and hand back to the user.

## After deploying

- Reload each edited page fresh (bypass cache if the platform caches aggressively).
- Re-run the audit comparison on the site sources to confirm they're now green.
- Validate the deployed schema with Google's Rich Results Test and the Schema.org validator.
- Give the user a page-by-page record of exactly what was changed and where.

If anything is ambiguous or a control looks destructive, pause and ask rather than guessing.
