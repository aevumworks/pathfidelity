"""Exact arc-length phase audit for one directed rectilinear closed ring."""
import argparse
from fractions import Fraction
import json

from boundary_equivalence import canonical
from pathsyntax import parse
from topology import between


def distance(a, b):
    if a[0] != b[0] and a[1] != b[1]:
        raise ValueError("only axis-aligned edges are supported")
    return abs(b[0]-a[0]) + abs(b[1]-a[1])


def audit(source, candidate, dash, gap):
    dash, gap = Fraction(dash), Fraction(gap)
    if dash <= 0 or gap <= 0 or len(source) != 1 or len(candidate) != 1:
        raise ValueError("expected positive dash and gap and one closed contour")
    if canonical(source) != canonical(candidate):
        raise ValueError("expected identical directed boundaries")
    ring = source[0]
    length = sum(distance(a, b) for a,b in zip(ring, ring[1:]+ring[:1]))
    for a,b in zip(candidate[0], candidate[0][1:]+candidate[0][:1]):
        distance(a,b)
    period = dash + gap
    start = candidate[0][0]
    shift = Fraction(0)
    for a,b in zip(ring, ring[1:]+ring[:1]):
        # In the validated rectilinear ring, a coordinate-bounds hit is
        # exactly a point lying on the edge.
        if between(a,b,start):
            shift += distance(a,start)
            break
        shift += distance(a,b)
    else:
        raise ValueError("candidate start is not on source boundary")
    phase = shift % period
    return {"perimeter": str(length), "dash_period": str(period),
            "start_shift": str(shift), "phase_shift": str(phase),
            "status": ("unmeasured_seam" if length % period else
                       "same_phase" if not phase else "different_phase")}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source")
    p.add_argument("candidate")
    p.add_argument("--dash", required=True, type=Fraction)
    p.add_argument("--gap", required=True, type=Fraction)
    a = p.parse_args()
    try:
        result = audit(parse(a.source),parse(a.candidate),a.dash,a.gap)
    except (ValueError, ZeroDivisionError) as exc:
        p.error(str(exc))
    print(json.dumps(result))
    return {"same_phase":0,"different_phase":1,"unmeasured_seam":2}[result["status"]]


if __name__ == "__main__":
    raise SystemExit(main())
