"""Exact closed-rectangle containment in a strictly convex integer quad.

Vertices in boundary order (UL, UR, LR, LL for PyMuPDF). No coordinate
conversion, tolerance, empty rectangles or degenerate quadrilaterals.
"""
from itertools import product
from topology import orient


def _integers(values, size):
    values = tuple(values)
    if len(values) != size or any(type(v) is not int for v in values):
        raise ValueError("expected integer coordinates")
    return values


def rect_quad_receipt(quad, rect):
    q = tuple(_integers(p, 2) for p in quad)
    x0, y0, x1, y1 = _integers(rect, 4)
    if len(q) != 4 or x0 >= x1 or y0 >= y1:
        raise ValueError("expected four vertices and nonempty ordered rectangle")
    turns = [orient(q[i], q[(i+1)%4], q[(i+2)%4]) for i in range(4)]
    if not (all(t > 0 for t in turns) or all(t < 0 for t in turns)):
        raise ValueError("expected strictly convex boundary order")
    sign = 1 if turns[0] > 0 else -1
    outside = []
    for point in product((x0, x1), (y0, y1)):
        if any(sign * orient(q[i], q[(i+1)%4], point) < 0 for i in range(4)):
            outside.append(list(point))
    return {"contained": not outside, "outside_corners": outside}
