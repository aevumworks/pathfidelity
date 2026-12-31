"""Compare explicit root SVG text references against an independently approved SVG."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from svg_aria_reference_receipt import inventory, review

MAX_BYTES=1024*1024


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def compare(approved, delivered, pin):
    if not re.fullmatch(r"[0-9a-f]{64}",pin) or sha(approved)!=pin:
        raise ValueError("approved SVG digest mismatch")
    # This narrow receipt accepts trusted UTF-8 SVG documents only.
    approved.decode("utf-8")
    delivered.decode("utf-8")
    a=inventory(approved)
    labels=a["aria-labelledby"]
    descriptions=a["aria-describedby"]
    if a["role"]!="img" or not labels or any(v is None or not v.strip() for v in [*labels,*descriptions]):
        raise ValueError("source explicit role and complete literal label references required")
    return {**review(delivered,a["role"],labels,descriptions),
            "approved_sha256":pin,"delivered_sha256":sha(delivered),"browser_ax_observed":False}


def read(path):
    with path.open("rb") as f:return f.read(MAX_BYTES+1)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("approved",type=Path)
    p.add_argument("delivered",type=Path)
    p.add_argument("--require-approved-sha256",required=True)
    a=p.parse_args()
    try:r=compare(read(a.approved),read(a.delivered),a.require_approved_sha256)
    except (OSError,ValueError,TypeError,UnicodeError,ET.ParseError,RecursionError):
        p.exit(2,"explicit SVG reference evidence unavailable\n")
    print(json.dumps(r,sort_keys=True));return int(not r["matched"])


if __name__=="__main__":
    raise SystemExit(main())
