"""Propose a normalized OpenCV circle and certify original rational containment."""
import argparse
import hashlib
import json
import math
import re
from fractions import Fraction
from pathlib import Path

from circle_containment_receipt import review

def parse_point(value):
    # No exponent syntax: bound integer work before parsing.
    if not isinstance(value, list) or len(value) != 2:
        raise ValueError("point pair required")
    out = []
    for v in value:
        if not isinstance(v, str) or len(v) > 128 or not re.fullmatch(r"[+-]?(?:\d+(?:\.\d+)?|\d+/[1-9]\d*)", v, re.ASCII):
            raise ValueError("bounded decimal or fraction required")
        out.append(Fraction(v))
    return tuple(out)

def ceil_sqrt_fraction(x):
    n = math.isqrt(x.numerator // x.denominator)
    return n + (n*n*x.denominator < x.numerator)

def propose(points):
    if not isinstance(points, list) or not 1 <= len(points) <= 100000:
        raise ValueError("bounded point set required")
    vertices = [parse_point(v) for v in points]
    ox, oy = map(min, zip(*vertices))
    span = max(max(x for x, _ in vertices)-ox, max(y for _, y in vertices)-oy)
    if span == 0:
        cx, cy, r = ox, oy, Fraction(0)
    else:
        import cv2
        import numpy as np
        normalized = np.asarray([(float((x-ox)/span), float((y-oy)/span))
                                 for x,y in vertices], dtype=np.float32)
        (u,v), radius = cv2.minEnclosingCircle(normalized)
        cx, cy = (ox+Fraction.from_float(float(u))*span,
                  oy+Fraction.from_float(float(v))*span)
        r = Fraction.from_float(float(radius))*span
        if r < 0:
            raise ValueError("negative native radius")
        maximum = max((x-cx)**2+(y-cy)**2 for x,y in vertices)
        if r*r < maximum:
            # Conservative rounding at 2^-32 of the span, not a minimality claim.
            quantum = span/(1<<32)
            r = ceil_sqrt_fraction(maximum/(quantum*quantum))*quantum
    candidate = {"center":[str(cx),str(cy)],"radius":str(r)}
    if not review(points,candidate)["match"]:
        raise ValueError("containment unavailable")
    return candidate

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("points",type=Path)
    p.add_argument("--require-points-sha256",required=True)
    a=p.parse_args()
    try:
        with a.points.open("rb") as f:
            raw=f.read(16*1024*1024+1)
        if len(raw)>16*1024*1024 or hashlib.sha256(raw).hexdigest()!=a.require_points_sha256:
            raise ValueError("point pin")
        candidate=propose(json.loads(raw))
    except (ValueError,TypeError,ArithmeticError,OSError,ImportError,RuntimeError):
        p.exit(2,"circle proposal unavailable\n")
    print(json.dumps(candidate,sort_keys=True))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
