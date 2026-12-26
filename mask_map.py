"""Map an explicit user-space SVG mask region and content through linear-path flattening."""
import argparse
from fractions import Fraction
import json
import re

from affine_path import NUMBER, flatten
from pathsyntax import decimal_token


def remap(path, transforms, region):
    if (not isinstance(region, (tuple, list)) or len(region) != 4 or
            any(not isinstance(v, str) or len(v) > 32 or not re.fullmatch(NUMBER, v)
                for v in region)):
        raise ValueError("expected explicit decimal x,y,width,height")
    x, y, w, h = map(Fraction, region)
    if w <= 0 or h <= 0:
        raise ValueError("mask region must have positive extent")
    result = flatten(path, transforms)
    a,b,c,d,e,f = map(Fraction, result["matrix"])
    # An axis-aligned region can only represent the exact mapped rectangle if
    # its two edge directions remain parallel to the coordinate axes.
    if not ((b == c == 0 and a*d != 0) or (a == d == 0 and b*c != 0)):
        raise ValueError("mapped mask region is not axis-aligned; keep transform")
    points = [(a*u+c*v+e,b*u+d*v+f) for u in (x,x+w) for v in (y,y+h)]
    xs, ys = zip(*points)
    bounds = [min(xs), min(ys), max(xs)-min(xs), max(ys)-min(ys)]
    literals = list(map(decimal_token, bounds))
    group = "matrix(" + " ".join(map(decimal_token, (a,b,c,d,e,f))) + ")"
    if len(group)+sum(map(len,literals)) > 2048:
        raise ValueError("mapped mask literals exceed output budget")
    return {"path": result["path"], "geometry_matrix": result["matrix"],
            "mask_region": dict(zip(("x","y","width","height"), literals)),
            "mask_content_group_transform": group}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("path")
    p.add_argument("--transform", action="append", default=[])
    p.add_argument("--region", nargs=4, required=True, metavar=("X","Y","WIDTH","HEIGHT"))
    a = p.parse_args()
    try:
        result = remap(a.path, a.transform, a.region)
    except ValueError as exc:
        p.error(str(exc))
    print(json.dumps(result))


if __name__ == "__main__":
    main()
