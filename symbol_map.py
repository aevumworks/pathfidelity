"""Exact mapping for one declared SVG symbol viewport (not a general SVG expander)."""
import argparse
import json

from viewport_witness import mapping, number


def symbol_mapping(viewbox, aspect, x, y, width, height):
    if viewbox is None:
        raise ValueError("symbol contract requires explicit viewBox")
    sx, sy, dx, dy = mapping(viewbox, aspect, width, height)
    return sx, number("0"), number("0"), sy, number(x)+dx, number(y)+dy


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--viewbox",required=True)
    p.add_argument("--aspect",default=None)
    p.add_argument("--x",required=True);p.add_argument("--y",required=True)
    p.add_argument("--width",required=True);p.add_argument("--height",required=True)
    a=p.parse_args()
    try:
        matrix=symbol_mapping(a.viewbox,a.aspect,a.x,a.y,a.width,a.height)
    except ValueError as exc:
        p.error(str(exc))
    print(json.dumps({"matrix_exact_rationals":list(map(str,matrix)),
                      "scope":"declared mapping only; no clipping or expansion"}))
    return 0


if __name__=="__main__":
    raise SystemExit(main())
