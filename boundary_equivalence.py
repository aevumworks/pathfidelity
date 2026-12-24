"""Exact directed polygon boundary equality, independent of redundant line vertices."""
import argparse
import json

from pathsyntax import parse
from topology import between, orient, signature


def canonical(rings):
    # Validate before simplification so backtracking, contacts and crossings
    # are not erased. This is the same narrow simple-ring contract.
    signature(rings)
    result = []
    for ring in rings:
        corners = tuple(point for i, point in enumerate(ring)
                        if not (orient(ring[i-1], point, ring[(i+1)%len(ring)]) == 0
                                and between(ring[i-1], ring[(i+1)%len(ring)], point)))
        if len(corners) < 3:
            raise ValueError("no valid corner sequence")
        start = min(range(len(corners)), key=corners.__getitem__)
        result.append(corners[start:] + corners[:start])
    # Directed orientation remains; reversing a ring is not normalized away.
    return tuple(sorted(result))


def compare(source, target):
    a,b = canonical(source),canonical(target)
    return {"source_vertices": sum(map(len,source)), "candidate_vertices": sum(map(len,target)),
            "source_canonical_corners": sum(map(len,a)), "candidate_canonical_corners": sum(map(len,b)),
            "same_exact_directed_boundary": a == b}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", help="absolute M/L/Z path")
    p.add_argument("candidate", help="absolute M/L/Z path")
    args=p.parse_args()
    try:
        result=compare(parse(args.source),parse(args.candidate))
    except ValueError as e:
        p.error(str(e))
    print(json.dumps(result,indent=2))
    return int(not result["same_exact_directed_boundary"])


if __name__ == "__main__":
    raise SystemExit(main())
