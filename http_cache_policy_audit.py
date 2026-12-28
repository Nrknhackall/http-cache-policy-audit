"""Summarize HTTP cache policy headers provided as text."""
from __future__ import annotations
import argparse
import json
import re
import sys
from email.utils import parsedate_to_datetime
from pathlib import Path

def split_directives(value: str) -> list[str]:
    parts, current, quoted, escaped = [], [], False, False
    for char in value:
        if quoted and escaped:
            current.append(char)
            escaped = False
            continue
        if quoted and char == "\\":
            current.append(char)
            escaped = True
            continue
        if char == '"': quoted = not quoted
        if char == ',' and not quoted:
            parts.append(''.join(current).strip()); current = []
        else: current.append(char)
    if current: parts.append(''.join(current).strip())
    return [part for part in parts if part]

def parse_headers(text: str) -> dict[str, str]:
    headers: dict[str, str] = {}
    for line in re.split(r"\r\n|\r|\n", text):
        if not line.strip() or line.lstrip().startswith(("#", "//")): continue
        if ":" not in line: raise ValueError(f"header line missing colon: {line}")
        name, value = line.split(":", 1)
        if not name or any(
            not char.isascii() or not (char.isalnum() or char in "!#$%&'*+-.^_`|~")
            for char in name
        ):
            raise ValueError(f"invalid HTTP field name: {name!r}")
        key = name.casefold()
        if key in headers: headers[key] += ", " + value.strip()
        else: headers[key] = value.strip()
    return headers

def summarize(text: str) -> dict[str, object]:
    headers = parse_headers(text)
    directives: dict[str, list[str | None]] = {}
    for item in split_directives(headers.get("cache-control", "")):
        name, sep, value = item.partition("=")
        directives.setdefault(name.strip().casefold(), []).append(value.strip().strip('"') if sep else None)
    max_age = directives.get("s-maxage", directives.get("max-age", [None]))[-1]
    seconds = None
    if max_age is not None and max_age.isascii() and max_age.isdecimal():
        try: seconds = int(max_age)
        except ValueError: pass
    expires = headers.get("expires")
    expires_iso = None
    if expires:
        try: expires_iso = parsedate_to_datetime(expires).isoformat()
        except (TypeError, ValueError, OverflowError): pass
    return {"directives": directives, "duplicateDirectives": sorted(name for name, values in directives.items() if len(values) > 1),
            "private": "private" in directives, "noStore": "no-store" in directives,
            "noCache": "no-cache" in directives, "mustRevalidate": "must-revalidate" in directives,
            "sharedMaxAgeSeconds": seconds, "expires": expires, "expiresIso": expires_iso,
            "vary": headers.get("vary"), "etag": headers.get("etag"), "lastModified": headers.get("last-modified")}

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Summarize cache-related HTTP response headers from a local text file.")
    parser.add_argument("input", type=Path)
    args = parser.parse_args(argv)
    try: result = summarize(args.input.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr); return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__": raise SystemExit(main())
