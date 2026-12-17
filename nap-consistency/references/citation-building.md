# Citation Building & Setup

Citations are third-party listings of the business's NAP. This step BUILDS them — claiming
existing listings and creating missing ones — and keeps every one consistent with the
canonical NAP. Enter the canonical Name/Address/Phone verbatim on each; that's the point.

Work top-down by priority so the highest-impact listings are live first.

## Tier 1 — Core (build/claim these for every local business, in this order)

1. **Google Business Profile** — the anchor; feeds Google Maps, the local pack, and AI
   answers. Claim/verify first. Set name, address, phone, category, hours, website.
2. **Apple Maps** (Apple Business Connect) — feeds Siri/Apple Maps.
3. **Bing Places** — feeds Bing + Copilot.
4. **Facebook Page** — set the About/contact NAP fields.
5. **Yelp** — high authority; claim the business.
6. **Instagram** — bio/contact NAP.

## Tier 2 — Data aggregators (build these to syndicate NAP downstream)

- **Data Axle** (formerly Infogroup), **Localeze/Neustar**, **Foursquare**.
- These push NAP to dozens of smaller directories automatically, so setting them up
  correctly builds a long tail of consistent citations for you.

## Tier 3 — General directories

- Yellow Pages (YP.com), Superpages, Nextdoor, Better Business Bureau (BBB), MapQuest,
  Hotfrog, Manta, Chamber of Commerce listings, local .gov/.edu community pages.

## Tier 4 — Industry-specific (pick what fits the vertical)

- Medical/dental: Healthgrades, Zocdoc, Vitals, WebMD, RateMDs
- Legal: Avvo, FindLaw, Justia, Martindale
- Home services/contractors: Angi, HomeAdvisor, Houzz, Thumbtack, Porch
- Restaurants/hospitality: TripAdvisor, OpenTable, Zomato, delivery-app listings
- Auto: Cars.com, CarGurus, DealerRater
- Real estate: Zillow, Realtor.com, Redfin

## How to build each citation

For each listing, via the Chrome browser tools (or by guiding the user where owner login is
required):

1. Search whether a listing already exists (claim it) or needs creating.
2. Enter the canonical NAP verbatim — exact name, address style, phone format.
3. Fill category, hours, website, and description where offered.
4. Trigger/verify ownership (phone/postcard/email) — note when verification is pending.
5. Record the live listing URL and status in the tracker.

Many platforms require owner verification you can't complete unattended (postcard codes,
phone PINs). When that happens, set up everything you can, then hand the user a short list
of exactly which verifications they need to finish.

## Tracker (build as xlsx via the xlsx skill)

One row per directory. Suggested columns:

| Column | Purpose |
|--------|---------|
| Directory | Name of the site |
| Tier | 1–4 priority |
| Listing URL | Link to the live listing (blank until built) |
| Status | Not started / Building / Pending verification / Live |
| Name | Match / Mismatch / Missing |
| Address | Match / Mismatch / Missing |
| Phone | Match / Mismatch / Missing |
| Correct value | The canonical value entered |
| Action needed | Claim / Create / Edit / Verify / OK |
| Owner | Who completes it |
| Date verified | When last confirmed correct |

Put the canonical Name/Address/Phone in a header block so everything is copied from one
source of truth. Sort by Tier so the highest-impact work stays at the top.
