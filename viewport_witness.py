"""Compare the root SVG viewBox mapping for explicitly declared viewports."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

NUMBER = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)")
ALIGN = {"Min": Fraction(0), "Mid": Fraction(1, 2), "Max": Fraction(1)}


def number(token):
    if len(token) > 64 or not NUMBER.fullmatch(token):
        raise ValueError("expected a bounded fixed-point number")
    return Fraction(token)


def mapping(viewbox, aspect, width, height):
    width, height = number(width), number(height)
    if width <= 0 or height <= 0:
        raise ValueError("viewport dimensions must be positive")
    if viewbox is None:
        return tuple(map(Fraction, (1, 1, 0, 0)))
    parts = re.split(r"\s*,\s*|\s+", viewbox.strip())
    if len(parts) != 4:
        raise ValueError("viewBox requires four numbers")
    x, y, w, h = map(number, parts)
    if w <= 0 or h <= 0:
        raise ValueError("viewBox dimensions must be positive")
    sx, sy = width / w, height / h
    tokens = ("xMidYMid meet" if aspect is None else aspect).split()
    if not tokens or len(tokens) > 2 or (len(tokens) == 2 and tokens[1] not in ("meet", "slice")):
        raise ValueError("unsupported preserveAspectRatio")
    if tokens[0] == "none":
        return sx, sy, -x*sx, -y*sy
    align = re.fullmatch(r"x(Min|Mid|Max)Y(Min|Mid|Max)", tokens[0])
    if not align:
        raise ValueError("unsupported preserveAspectRatio")
    scale = max(sx, sy) if tokens[-1] == "slice" else min(sx, sy)
    return (scale, scale, -x*scale + (width-w*scale)*ALIGN[align[1]],
            -y*scale + (height-h*scale)*ALIGN[align[2]])


def read_root(path):
    with Path(path).open("rb") as f:
        raw = f.read(1_048_577)
    if len(raw) > 1_048_576:
        raise ValueError("SVG exceeds byte budget")
    text = raw.decode("utf-8")
    if "<!" in text and re.search(r"<!\s*(?:DOCTYPE|ENTITY)", text, re.I):
        raise ValueError("document type or entity declarations not supported")
    root = ET.fromstring(text)
    if root.tag != "{http://www.w3.org/2000/svg}svg":
        raise ValueError("expected a namespaced root svg")
    if "transform" in root.attrib or "style" in root.attrib:
        raise ValueError("root transforms/styles outside this attribute-only check")
    return root.get("viewBox"), root.get("preserveAspectRatio")


def compare(before, after, sizes):
    rows = []
    for width, height in sizes:
        a = mapping(*before,width,height)
        b = mapping(*after,width,height)
        rows.append({"viewport": [width,height], "matched": a==b,
                     "before": list(map(str,a)), "after": list(map(str,b))})
    if not rows:
        raise ValueError("declare at least one viewport")
    return {"matched": all(row["matched"] for row in rows), "viewports": rows}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--viewport", nargs=2, action="append", required=True)
    args = parser.parse_args(argv)
    try:
        report = compare(read_root(args.before), read_root(args.after), args.viewport)
    except (OSError, UnicodeError, ValueError, ET.ParseError) as exc:
        print(f"comparison unavailable: {type(exc).__name__}", file=sys.stderr)
        return 2
    print(json.dumps(report, sort_keys=True))
    return 0 if report["matched"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
