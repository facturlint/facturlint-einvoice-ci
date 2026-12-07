from __future__ import annotations
import argparse, json, re, sys, urllib.request
from pathlib import Path
from xml.etree import ElementTree as ET

_EU_VAT_RE = re.compile(r"^(AT|BE|BG|CY|CZ|DE|DK|EE|EL|ES|FI|FR|HR|HU|IE|IT|LT|LU|LV|MT|NL|PL|PT|RO|SE|SI|SK|XI)[A-Z0-9]{2,12}$")

def validate_leitweg_id(raw: str) -> bool:
    val = (raw or "").strip()
    parts = val.split("-")
    if len(parts) < 2 or not parts[0].isdigit():
        return False
    check = parts[-1]
    if len(check) != 2 or not check.isdigit():
        return False
    body = "".join(parts[:-1])
    if not body or not all(ch.isalnum() for ch in body):
        return False
    numeric = "".join(ch if ch.isdigit() else str(ord(ch) - 55) for ch in body.upper() + check)
    return int(numeric) % 97 == 1

def validate_eu_vat_syntax(raw: str) -> bool:
    clean = re.sub(r"[\s.-]+", "", (raw or "")).upper()
    return bool(_EU_VAT_RE.match(clean))

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="facturlint-ci")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p1 = sub.add_parser("leitweg"); p1.add_argument("value")
    p2 = sub.add_parser("vat"); p2.add_argument("value")
    args = parser.parse_args(argv)
    if args.cmd == "leitweg":
        ok = validate_leitweg_id(args.value)
        print(json.dumps({"leitweg_id": args.value, "valid": ok}))
        return 0 if ok else 1
    ok = validate_eu_vat_syntax(args.value)
    print(json.dumps({"vat": args.value, "format_valid": ok}))
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
