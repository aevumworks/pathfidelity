# Exact integer rectangle containment witness

The [reported PyMuPDF issue #5400](https://github.com/pymupdf/PyMuPDF/issues/5400)
shows a rectangle whose opposite corners are inside a rotated quadrilateral
but another corner is outside. A two-corner test is insufficient to certify
containment in a non-axis-aligned convex region.

Run a dependency-free witness:

```python
from rect_quad_receipt import rect_quad_receipt
print(rect_quad_receipt(((0,-10),(10,0),(0,10),(-10,0)),(-8,-1,1,8)))
# {'contained': False, 'outside_corners': [[-8, 8]]}
```

The quad uses cyclic boundary order, rather than PyMuPDF's UL, UR, LL, LR
order. The rectangle is ordered, nonempty and axis-aligned. All coordinates
must be integers; both boundary orientations are accepted. The boundary is
included. Degenerate/nonconvex/noncyclic quads are rejected. Four corner tests
suffice because the rectangle is the convex hull of its corners and the
quad is convex. No arbitrary floating-point tolerance is inferred.

## Native replay

```sh
python -m pip install pymupdf==1.26.6
python -B replay_rect_quad.py
# Separately repeat with pymupdf==2.3 in an isolated environment.
python -S -B -m unittest test_rect_quad_receipt
```

On Python 3.12.16/Linux, for **each** released version:

| Region | Rectangles | Native Rect false positives | Rect.quad false positives | Exact checker mismatches |
| --- | ---: | ---: | ---: | ---: |
| Axis aligned | 1,296 | 0 | 0 | 0 |
| Diamond | 1,296 | 52 | 0 | 0 |
| Reversed diamond | 1,296 | 52 | 0 | 0 |
| Sheared parallelogram | 1,296 | 96 | 0 | 0 |

No false negatives in the chosen lattice. The exact reference solves affine
coordinates with rational arithmetic, independently of the edge-sign checker.
Both reports are captured: [1.26.6](quad-1.26.6.json), [2.3](quad-2.3.json).
There are 10,368 rectangle/quad comparisons across versions, 400 false positive
rectangle membership decisions; equivalent Rect.quad passed all sampled cases.
The original single issue witness is additional. Results do not establish
universal numeric behavior, PDF rendering equivalence or arbitrary concave
region containment. No PDF data or upstream changes are required.
