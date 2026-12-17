#!/usr/bin/env python3
"""
generate_schema.py — build LocalBusiness JSON-LD from a canonical NAP record.

Produces valid schema.org LocalBusiness structured data (JSON-LD) ready to paste
into a page's <head>. Keeps NAP identical to the canonical record so the site's
structured data reinforces — rather than contradicts — the business's citations.

Usage:
  python generate_schema.py --input business.json [--script-tag] [--out schema.json]

business.json (fields beyond NAP are optional):
  {
    "type": "Dentist",                 # schema.org @type; defaults to LocalBusiness
    "name": "Example Dental",
    "url": "https://example.com",
    "image": "https://example.com/office.jpg",
    "phone": "+1-555-555-0100",
    "street": "123 Main St, Suite 200",
    "city": "Anytown",
    "state": "ST",
    "zip": "00000",
    "country": "US",
    "latitude": 0.0000,
    "longitude": 0.0000,
    "hours": [
      {"days": ["Monday","Tuesday","Wednesday","Thursday","Friday"],
       "opens": "09:00", "closes": "17:00"}
    ],
    "sameAs": ["https://facebook.com/...", "https://yelp.com/biz/..."]
  }
"""
import argparse
import json
import re
import sys


def format_phone(value):
    """Normalize phone toward +1-XXX-XXX-XXXX when it looks like a US 10-digit number."""
    if not value:
        return value
    digits = re.sub(r"\D", "", str(value))
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]
    if len(digits) == 10:
        return f"+1-{digits[0:3]}-{digits[3:6]}-{digits[6:]}"
    return str(value)  # leave international / unusual numbers untouched


def build_schema(b):
    schema = {
        "@context": "https://schema.org",
        "@type": b.get("type", "LocalBusiness"),
    }
    if b.get("name"):
        schema["name"] = b["name"]
    if b.get("image"):
        schema["image"] = b["image"]
    if b.get("url"):
        schema["url"] = b["url"]
    if b.get("phone"):
        schema["telephone"] = format_phone(b["phone"])

    address = {"@type": "PostalAddress"}
    if b.get("street"):
        address["streetAddress"] = b["street"]
    if b.get("city"):
        address["addressLocality"] = b["city"]
    if b.get("state"):
        address["addressRegion"] = b["state"]
    if b.get("zip"):
        address["postalCode"] = str(b["zip"])
    address["addressCountry"] = b.get("country", "US")
    schema["address"] = address

    if b.get("latitude") is not None and b.get("longitude") is not None:
        schema["geo"] = {
            "@type": "GeoCoordinates",
            "latitude": b["latitude"],
            "longitude": b["longitude"],
        }

    if b.get("hours"):
        specs = []
        for h in b["hours"]:
            specs.append({
                "@type": "OpeningHoursSpecification",
                "dayOfWeek": h.get("days", []),
                "opens": h.get("opens"),
                "closes": h.get("closes"),
            })
        schema["openingHoursSpecification"] = specs

    if b.get("sameAs"):
        schema["sameAs"] = b["sameAs"]

    return schema


def validate(b):
    """Warn about the fields that most commonly cause weak/invalid local schema."""
    warnings = []
    if not b.get("name"):
        warnings.append("missing 'name'")
    if not b.get("phone"):
        warnings.append("missing 'phone' (telephone) — key NAP field")
    if not b.get("street") or not b.get("city") or not b.get("state"):
        warnings.append("incomplete address (need street, city, state at minimum)")
    if not b.get("url"):
        warnings.append("missing 'url' — recommended for entity linking")
    if not b.get("sameAs"):
        warnings.append("no 'sameAs' — add GBP/Facebook/Yelp URLs to reinforce the entity")
    return warnings


def main():
    ap = argparse.ArgumentParser(description="Generate LocalBusiness JSON-LD from NAP.")
    ap.add_argument("--input", required=True, help="business JSON file")
    ap.add_argument("--script-tag", action="store_true",
                    help="wrap output in a <script type=application/ld+json> tag")
    ap.add_argument("--out", help="write to file instead of stdout")
    args = ap.parse_args()

    b = json.load(open(args.input))
    schema = build_schema(b)
    body = json.dumps(schema, indent=2)

    if args.script_tag:
        body = '<script type="application/ld+json">\n' + body + "\n</script>"

    if args.out:
        with open(args.out, "w") as f:
            f.write(body + "\n")
        print(f"wrote {args.out}")
    else:
        print(body)

    for w in validate(b):
        print(f"  [warn] {w}", file=sys.stderr)


if __name__ == "__main__":
    main()
