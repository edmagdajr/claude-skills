# LocalBusiness JSON-LD Templates

Structured data tells search and AI engines the business's NAP in a machine-readable form.
Use `scripts/generate_schema.py` to produce this from the canonical record; the templates
below explain the fields and the choices to make.

## Choosing the @type

`LocalBusiness` is the safe generic type. Use a more specific subtype when it fits, because
specificity helps entity understanding:

- `Dentist`, `MedicalBusiness`, `Physician` — healthcare
- `Attorney`, `LegalService` — legal
- `Restaurant`, `CafeOrCoffeeShop`, `BarOrPub` — food
- `HomeAndConstructionBusiness`, `Plumber`, `Electrician`, `HVACBusiness` — trades
- `AutoRepair`, `AutoDealer` — automotive
- `RealEstateAgent` — real estate
- `Store`, `HealthAndBeautyBusiness`, `ProfessionalService` — general retail/services

## Core template

```json
{
  "@context": "https://schema.org",
  "@type": "LocalBusiness",
  "name": "Business Name",
  "image": "https://example.com/photo.jpg",
  "url": "https://example.com",
  "telephone": "+1-555-555-0100",
  "address": {
    "@type": "PostalAddress",
    "streetAddress": "123 Main St, Suite 200",
    "addressLocality": "Anytown",
    "addressRegion": "ST",
    "postalCode": "00000",
    "addressCountry": "US"
  },
  "geo": {
    "@type": "GeoCoordinates",
    "latitude": 0.0000,
    "longitude": 0.0000
  },
  "openingHoursSpecification": [
    {
      "@type": "OpeningHoursSpecification",
      "dayOfWeek": ["Monday","Tuesday","Wednesday","Thursday","Friday"],
      "opens": "09:00",
      "closes": "17:00"
    }
  ],
  "sameAs": [
    "https://www.facebook.com/...",
    "https://www.yelp.com/biz/...",
    "https://g.page/..."
  ]
}
```

## Field notes

- **telephone**: use E.164-ish format (`+1-555-555-0100`). It must be the SAME number as the
  canonical NAP and every listing — do not use a call-tracking number here.
- **streetAddress**: match the canonical style exactly (abbreviation choices included). Put
  the suite/unit here or nowhere; be consistent with the rest of the citations.
- **name**: the clean brand name — never keyword-stuffed.
- **sameAs**: link the business's authoritative profiles (GBP, Facebook, Yelp, LinkedIn).
  This reinforces the entity and ties the citations together. Strongly recommended.
- **geo** and **openingHoursSpecification** are optional but improve completeness; include
  when the data is known.

## Delivery

Wrap the final JSON in a script tag for the page `<head>`:

```html
<script type="application/ld+json">
{ ... }
</script>
```

After deployment, validate with Google's Rich Results Test and Schema.org validator. Note
in the handoff that JSON-LD is preferred by Google over Microdata/RDFa.

## Script input format (important)

`scripts/generate_schema.py` takes a FLAT input JSON — not the schema.org shape shown
above. Do not feed it `streetAddress`/`addressLocality`; use these keys instead:

```json
{
  "type": "AutoRepair",
  "name": "Example Auto Repair",
  "url": "https://example.com",
  "image": "https://example.com/photo.jpg",
  "phone": "(555) 555-0142",
  "street": "45 W Oak Ave Suite B",
  "city": "Anytown",
  "state": "ST",
  "zip": "00000",
  "country": "US",
  "latitude": 0.0000,
  "longitude": 0.0000,
  "hours": [{"days": ["Monday","Tuesday"], "opens": "09:00", "closes": "17:00"}],
  "sameAs": ["https://facebook.com/...", "https://yelp.com/biz/..."]
}
```

The script converts these into the correct schema.org output. If you build the input with
schema.org keys by mistake, the address block will come out nearly empty — so map to the
flat keys above.
