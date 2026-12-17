#!/usr/bin/env python3
"""
normalize_nap.py — normalize and compare NAP (Name, Address, Phone) records.

Two NAP entries can mean the same thing while differing character-by-character
("123 Main St" vs "123 Main Street"; "(555) 555-0100" vs "555.555.0100").
This tool reduces each field to a canonical comparison form so you compare
meaning, not formatting, and reports per-field match / formatting-diff / mismatch.

Usage:
  # Compare a canonical record against a list of found records
  python normalize_nap.py --canonical canonical.json --candidates found.json

  # Normalize a single record (see how it canonicalizes)
  python normalize_nap.py --show canonical.json

canonical.json:
  {"name": "...", "address": "...", "phone": "...",
   "city": "...", "state": "...", "zip": "..."}      # city/state/zip optional
                                                       # (can be folded into address)

found.json:
  [ {"source": "Yelp", "name": "...", "address": "...", "phone": "..."}, ... ]

Output: a JSON diff report to stdout (and a human-readable table).
Exit code is 0 always; use the report to decide actions.
"""
import argparse
import json
import re
import sys

# Street-type abbreviations -> canonical full form used for comparison.
STREET_TYPES = {
    "st": "street", "str": "street", "street": "street",
    "ave": "avenue", "av": "avenue", "avenue": "avenue",
    "blvd": "boulevard", "boulevard": "boulevard",
    "rd": "road", "road": "road",
    "dr": "drive", "drive": "drive",
    "ln": "lane", "lane": "lane",
    "ct": "court", "court": "court",
    "pl": "place", "place": "place",
    "sq": "square", "square": "square",
    "ter": "terrace", "terrace": "terrace",
    "pkwy": "parkway", "pky": "parkway", "parkway": "parkway",
    "cir": "circle", "circle": "circle",
    "hwy": "highway", "highway": "highway",
    "way": "way", "trl": "trail", "trail": "trail",
    "ste": "suite", "suite": "suite",
    "apt": "apartment", "apartment": "apartment",
    "unit": "unit", "bldg": "building", "fl": "floor", "floor": "floor",
    "rm": "room", "room": "room", "#": "suite",
}

DIRECTIONALS = {
    "n": "north", "s": "south", "e": "east", "w": "west",
    "ne": "northeast", "nw": "northwest", "se": "southeast", "sw": "southwest",
    "north": "north", "south": "south", "east": "east", "west": "west",
    "northeast": "northeast", "northwest": "northwest",
    "southeast": "southeast", "southwest": "southwest",
}

US_STATES = {
    "alabama": "al", "alaska": "ak", "arizona": "az", "arkansas": "ar",
    "california": "ca", "colorado": "co", "connecticut": "ct", "delaware": "de",
    "florida": "fl", "georgia": "ga", "hawaii": "hi", "idaho": "id",
    "illinois": "il", "indiana": "in", "iowa": "ia", "kansas": "ks",
    "kentucky": "ky", "louisiana": "la", "maine": "me", "maryland": "md",
    "massachusetts": "ma", "michigan": "mi", "minnesota": "mn", "mississippi": "ms",
    "missouri": "mo", "montana": "mt", "nebraska": "ne", "nevada": "nv",
    "new hampshire": "nh", "new jersey": "nj", "new mexico": "nm", "new york": "ny",
    "north carolina": "nc", "north dakota": "nd", "ohio": "oh", "oklahoma": "ok",
    "oregon": "or", "pennsylvania": "pa", "rhode island": "ri",
    "south carolina": "sc", "south dakota": "sd", "tennessee": "tn", "texas": "tx",
    "utah": "ut", "vermont": "vt", "virginia": "va", "washington": "wa",
    "west virginia": "wv", "wisconsin": "wi", "wyoming": "wy",
    "district of columbia": "dc",
}

# Business-name suffixes/noise dropped for comparison (kept in the canonical value).
NAME_NOISE = {"llc", "inc", "incorporated", "co", "corp", "corporation",
              "ltd", "limited", "pllc", "pc", "lp", "llp", "the"}


def norm_phone(value):
    """Reduce a phone to its significant digits (strip leading US country code)."""
    if not value:
        return ""
    digits = re.sub(r"\D", "", str(value))
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]
    return digits


def norm_name(value):
    if not value:
        return ""
    v = str(value).lower()
    v = re.sub(r"[^\w\s]", " ", v)
    tokens = [t for t in v.split() if t and t not in NAME_NOISE]
    return " ".join(tokens)


def _canon_token(tok):
    if tok in STREET_TYPES:
        return STREET_TYPES[tok]
    if tok in DIRECTIONALS:
        return DIRECTIONALS[tok]
    if tok in US_STATES:
        return US_STATES[tok]
    return tok


def norm_address(value):
    """Canonicalize a free-form address string for comparison."""
    if not value:
        return ""
    v = str(value).lower()
    v = v.replace("#", " suite ")
    v = re.sub(r"[.,]", " ", v)
    v = re.sub(r"[^\w\s]", " ", v)
    tokens = [_canon_token(t) for t in v.split() if t]
    return " ".join(tokens)


def build_full_address(rec):
    """Assemble an address string from either a single field or components."""
    if rec.get("address"):
        parts = [rec["address"]]
    else:
        parts = []
    for key in ("city", "state", "zip", "postalCode"):
        if rec.get(key):
            parts.append(str(rec[key]))
    return ", ".join(parts)


def compare_field(canon_raw, cand_raw, normfn):
    canon_n = normfn(canon_raw)
    cand_n = normfn(cand_raw)
    if not cand_raw:
        return "missing"
    if canon_n == cand_n:
        # identical after normalization; check if raw differs (formatting only)
        if str(canon_raw).strip() == str(cand_raw).strip():
            return "match"
        return "formatting"
    return "mismatch"


def compare_record(canonical, candidate):
    ca = build_full_address(canonical)
    da = build_full_address(candidate)
    return {
        "source": candidate.get("source", "(unnamed)"),
        "name": {
            "status": compare_field(canonical.get("name"), candidate.get("name"), norm_name),
            "canonical": canonical.get("name"), "found": candidate.get("name"),
        },
        "address": {
            "status": compare_field(ca, da, norm_address),
            "canonical": ca, "found": da,
        },
        "phone": {
            "status": compare_field(canonical.get("phone"), candidate.get("phone"), norm_phone),
            "canonical": canonical.get("phone"), "found": candidate.get("phone"),
        },
    }


ICON = {"match": "OK", "formatting": "FMT", "mismatch": "DIFF", "missing": "MISS"}


def print_table(report):
    print("\nNAP CONSISTENCY REPORT")
    print("=" * 72)
    print(f"{'Source':<24}{'Name':<10}{'Address':<10}{'Phone':<10}")
    print("-" * 72)
    for row in report["results"]:
        print(f"{row['source'][:23]:<24}"
              f"{ICON[row['name']['status']]:<10}"
              f"{ICON[row['address']['status']]:<10}"
              f"{ICON[row['phone']['status']]:<10}")
    print("-" * 72)
    print("Legend: OK=match  FMT=formatting-only diff  DIFF=data mismatch  MISS=missing\n")
    # detail on problems
    for row in report["results"]:
        for field in ("name", "address", "phone"):
            st = row[field]["status"]
            if st in ("mismatch", "formatting"):
                print(f"  [{ICON[st]}] {row['source']} / {field}:")
                print(f"        canonical: {row[field]['canonical']}")
                print(f"        found    : {row[field]['found']}")
    print(f"\nSummary: {report['summary']}")


def main():
    ap = argparse.ArgumentParser(description="Normalize and compare NAP records.")
    ap.add_argument("--canonical", help="JSON file with the canonical NAP record")
    ap.add_argument("--candidates", help="JSON file: list of found NAP records")
    ap.add_argument("--show", help="Normalize a single record and print its canonical form")
    ap.add_argument("--json", action="store_true", help="Emit JSON report only")
    args = ap.parse_args()

    if args.show:
        rec = json.load(open(args.show))
        out = {
            "name_raw": rec.get("name"), "name_norm": norm_name(rec.get("name")),
            "address_raw": build_full_address(rec),
            "address_norm": norm_address(build_full_address(rec)),
            "phone_raw": rec.get("phone"), "phone_norm": norm_phone(rec.get("phone")),
        }
        print(json.dumps(out, indent=2))
        return

    if not (args.canonical and args.candidates):
        ap.error("provide --canonical and --candidates (or --show)")

    canonical = json.load(open(args.canonical))
    candidates = json.load(open(args.candidates))
    if isinstance(candidates, dict):
        candidates = [candidates]

    results = [compare_record(canonical, c) for c in candidates]
    counts = {"match": 0, "formatting": 0, "mismatch": 0, "missing": 0}
    fully_consistent = 0
    for r in results:
        statuses = [r["name"]["status"], r["address"]["status"], r["phone"]["status"]]
        for s in statuses:
            counts[s] += 1
        if all(s == "match" for s in statuses):
            fully_consistent += 1

    report = {
        "canonical": canonical,
        "results": results,
        "summary": {
            "sources_checked": len(results),
            "fully_consistent": fully_consistent,
            "field_counts": counts,
        },
    }

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print_table(report)


if __name__ == "__main__":
    main()
