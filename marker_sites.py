"""Compare vertex-marker positions on one identical directed closed polygon."""
import argparse
import json

from boundary_equivalence import canonical
from pathsyntax import parse


def sites(ring):
    # Z returns to the initial point; its endpoint belongs to marker-end.
    # Duplicate vertices and zero-length segments are refused by canonical().
    return {("start", ring[0]), ("end", ring[0])} | {
        ("mid", point) for point in ring[1:]
    }


def display(entries):
    return [{"role": role, "point": [str(x), str(y)]}
            for role, (x, y) in sorted(entries)]


def audit(source, candidate):
    if len(source) != 1 or len(candidate) != 1:
        raise ValueError("expected exactly one closed ring per path")
    if canonical(source) != canonical(candidate):
        raise ValueError("expected identical directed boundaries")
    before, after = sites(source[0]), sites(candidate[0])
    return {"source_sites": len(before), "candidate_sites": len(after),
            "removed": display(before - after), "added": display(after - before),
            "same_role_positions": before == after}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source")
    p.add_argument("candidate")
    a = p.parse_args()
    try:
        result = audit(parse(a.source), parse(a.candidate))
    except ValueError as exc:
        p.error(str(exc))
    print(json.dumps(result, indent=2))
    return int(not result["same_role_positions"])


if __name__ == "__main__":
    raise SystemExit(main())
