"""Exact continuous SVG fill areas for validated, non-touching simple rings."""

import argparse
from fractions import Fraction
import json

from pathsyntax import parse
from topology import edges, signature, verify


def fill_areas(rings):
    signs, nesting = signature(rings)
    areas = [abs(Fraction(sum(a[0]*b[1] - b[0]*a[1] for a, b in edges(ring)))) / 2
             for ring in rings]
    evenodd = nonzero = Fraction(0)
    for i, area in enumerate(areas):
        ancestors = [j for j, contained in enumerate(nesting[i]) if contained]
        outside = sum(signs[j] for j in ancestors)
        inside = outside + signs[i]
        evenodd += area * (-1 if len(ancestors) % 2 else 1)
        nonzero += area * (int(inside != 0) - int(outside != 0))
    return {"evenodd": evenodd, "nonzero": nonzero, "ring_areas": areas}


def compare(source, candidate, budget, keep_directions=False):
    drift = verify(source, candidate, budget, keep_directions=keep_directions)
    before, after = fill_areas(source), fill_areas(candidate)

    def change(a, b):
        return {"before": str(a), "after": str(b), "delta": str(b-a),
                "relative_delta": str((b-a)/a) if a else None}

    return {
        "max_squared_vertex_displacement": str(drift),
        "fill": {rule: change(before[rule], after[rule]) for rule in ("evenodd", "nonzero")},
        "ring_areas": [change(a, b) for a, b in zip(before["ring_areas"], after["ring_areas"])],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", help="original absolute linear SVG d value")
    parser.add_argument("candidate", help="candidate absolute linear SVG d value")
    parser.add_argument("--budget", type=Fraction, required=True)
    parser.add_argument("--keep-directions", action="store_true")
    args = parser.parse_args()
    try:
        result = compare(parse(args.source), parse(args.candidate),
                         args.budget, args.keep_directions)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
