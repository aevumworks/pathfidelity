# Affine area and degeneracy receipt

Exact transformed corners do not establish the area or non-emptiness of a
flattened rectangle. For an integer rectangle and affine matrix
`[a,b,c,d,e,f]` (x'=ax+cy+e, y'=bx+dy+f), the independent reference computes
the determinant and absolute scaled source area, then cross-checks the
perimeter shoelace sum. Rank 0 and rank 1 transformations have zero area;
rank 2 retains positive area, even under reflection. This is a geometry
acceptance tool for synthetic/modeling coordinates, not a physical survey.

`python -S -B affine_area_receipt.py plan.json actual.json --plan-sha256 SHA`

The approved plan contains `rect` [x0,y0,x1,y1] and `matrix` above, bounded
integer values; the source rectangle must have positive area. Actual contains
`points` in UL,UR,LL,LR source order, `area` finite nonnegative numeric, and
`empty` boolean. Coordinates are exact; reported area comparison uses a
declared fixed relative tolerance 1e-9 and absolute tolerance 1e-8. Exit
0 = match, 1 = discrepancy, 2 = invalid evidence. Only trusted local JSON
up to 64 KiB.

## Native evidence

Motivated by [PyMuPDF #5401](https://github.com/pymupdf/PyMuPDF/issues/5401).
Each PyMuPDF 1.26.6 and 2.3 runs 96 ordinary synthetic transformations:
four rectangles × twelve linear matrices × two translations. Coordinates
match in all cases. All eight rank-zero cases match. For rank one, 32 of 40
have both incorrect nonemptiness and area; the eight axis-collapse controls
match. For rank two, all 48 are correctly nonempty, but 16 sheared cases
report a different area. This separates source geometry, degeneracy and
area; no PDF or external data is needed. Replay `python affine_area_native.py`
with the corresponding PyMuPDF release. Native area is recorded to nine
decimal places for stable comparison; integer reference arithmetic is exact.
