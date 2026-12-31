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

## Review a producer's batch without installing PyMuPDF

The small captured bundle contains a plan of twelve named rectangles, real
producer outputs and an independent exact area oracle. The sample deliberately
includes six observed errors, so its error rate is not representative.

```sh
python -S -B rect_quad_review.py examples/rect-quad/plan.json \
  8e827729f1eb87bf2e45487c8d886fa4829fadf002e0f7b74227061b871c4446 \
  examples/rect-quad/native.json
# Exit 1; six mismatches, with outside corner coordinates.
python -S -B rect_quad_review.py examples/rect-quad/plan.json \
  8e827729f1eb87bf2e45487c8d886fa4829fadf002e0f7b74227061b871c4446 \
  examples/rect-quad/native-four-corner.json
# Exit 0; 12 matched.
```

For new input, independently approve the exact plan SHA-256 before running
the producer. The producer supplies one Boolean decision per named case and
references that same plan digest. The reviewer ignores order but rejects
unapproved plans, missing/duplicate/unknown IDs, malformed/unsupported
geometry, stale plan claims, duplicate object keys, nonfinite JSON and
non-Boolean decisions (exit 2). Inputs are bounded to 2 MiB each, 10,000
cases and integer coordinates of magnitude at most 10^15. It does not prove
that a producer genuinely ran a particular algorithm.

Reproduce on either PyMuPDF release using
`python -B capture_rect_quad_batch.py /tmp/rect-quad-full`.
The full grid includes a diamond, a non-parallelogram trapezoid and an
irregular strictly convex quad. Each real version produced 300 decisions.
The independent reference sums the absolute triangle areas around each
rectangle corner, checking closed inclusion without using edge signs or
the native membership operation. Per version, the legacy Rect path gave
60 false positives; all 300 equivalent Rect.quad decisions and all 300
exact-receipt decisions matched the area oracle. The full captures were
byte-identical between the two versions. The compact twelve-case sample
can be regenerated with `--sample` and compared to the committed bytes.

The CLI works on geometry supplied in the approved plan; it does not parse
PDF content, certify arbitrary measurements, or make floating-point or
rendering guarantees.

Related: [SVG 1.1 rounded-rectangle radius receipt](ROUNDED-RECT-RADIUS-RECEIPT.md) checks omitted radius conversion separately from containment.
