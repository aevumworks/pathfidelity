"""Measured released PyMuPDF behavior; generated integer inputs only."""
import json
from fractions import Fraction
from itertools import combinations, product
import pymupdf as pm
from rect_quad_receipt import rect_quad_receipt


def independent(q, r):
    # Solve affine coordinates in a parallelogram, independently of edge signs.
    a, b, _, d = q
    u = (b[0]-a[0], b[1]-a[1])
    v = (d[0]-a[0], d[1]-a[1])
    determinant = u[0]*v[1]-u[1]*v[0]
    for x,y in product((r[0],r[2]), (r[1],r[3])):
        x,y = x-a[0], y-a[1]
        s = Fraction(x*v[1]-y*v[0],determinant)
        t = Fraction(u[0]*y-u[1]*x,determinant)
        if not (0<=s<=1 and 0<=t<=1):
            return False
    return True


def observe():
    out = {}
    for label, q in {
        "axis": ((-10,-10),(10,-10),(10,10),(-10,10)),
        "diamond": ((0,-10),(10,0),(0,10),(-10,0)),
        "shear": ((-10,-10),(5,-5),(10,10),(-5,5)),
        "reverse": ((0,-10),(-10,0),(0,10),(10,0)),
    }.items():
        native = pm.Quad(q[0],q[1],q[3],q[2])
        assert native.is_convex
        counts = dict(total=0, contained=0, rect_false_positive=0,
                      rect_false_negative=0, quad_false_positive=0,
                      quad_false_negative=0, exact_mismatch=0)
        for (x0,x1),(y0,y1) in product(combinations(range(-12,13,3),2),repeat=2):
            r = (x0,y0,x1,y1)
            expected = independent(q,r)
            actual = pm.Rect(r)
            counts["total"] += 1
            counts["contained"] += expected
            for key, result in (("rect",actual in native),("quad",actual.quad in native)):
                if result != expected:
                    counts[key + ("_false_negative" if expected else "_false_positive")] += 1
            counts["exact_mismatch"] += rect_quad_receipt(q,r)["contained"] != expected
        out[label] = counts
    q=((0,-10),(10,0),(0,10),(-10,0))
    r=(-8,-1,1,8)
    p=pm.Quad(q[0],q[1],q[3],q[2])
    return {"version":pm.VersionBind,"cases":out,"issue_5400":{
        "rect":pm.Rect(r) in p,"quad":pm.Rect(r).quad in p,**rect_quad_receipt(q,r)}}


if __name__ == "__main__":
    print(json.dumps(observe(),sort_keys=True,indent=2))
