# A proposed enclosing circle must actually contain each vertex

[OpenCV #32122](https://github.com/opencv/opencv/issues/32122) reports
a scale-sensitive failure of minEnclosingCircle for small triangles.
Our local OpenCV 4.12.0 experiment uses four invented three-point
shapes (equilateral, acute, right, collinear), six scales and two
routes: native input unchanged, and explicitly normalized input with
the native result mapped back into original units.

Out of 48 actual native calls, four of 24 unnormalized calls return
a circle leaving at least one original vertex outside; all 24
normalized controls contain the points. These are fixture controls,
not a general guarantee of normalization. The exact binary values
of float32 input and returned center/radius are captured as rational
strings; an independent receiver compares squared distances without
a floating-point tolerance.

```sh
python -S -B -m unittest test_circle_containment_receipt
# Optional native replay:
python -m pip install numpy==2.2.6 opencv-python-headless==4.12.0.88
python -B circle_containment_replay.py
```

Plan: JSON array of points as pairs of decimal or fraction strings.
Circle output: {"center":["1/2","0"],"radius":"1/2"}.

```sh
python -S -B circle_containment_receipt.py points.json circle.json --require-points-sha256 APPROVED_HEX
```

Exit 0 all points within or on circle; 1 some outside; 2 unavailable.
This verifies containment, not minimal radius or the optimal center,
and makes no surveying, physical measurement or source authorization
claim. Read-only local inputs.

## Producing a certified containment proposal

With the optional native dependencies above, use the same approved point
file to propose a new circle (stdout only; choose the output file yourself):

```sh
python -B circle_containment_convert.py points.json --require-points-sha256 APPROVED_HEX > circle.json
python -S -B circle_containment_receipt.py points.json circle.json --require-points-sha256 APPROVED_HEX
```

The converter translates and scales with exact rational arithmetic before
converting to float32. It maps the native proposal back exactly and checks
the maximum original squared distance. If needed, it expands the radius
conservatively to the next multiple of the span divided by 2^32. It does
not promise a globally minimum circle. Degenerate sets need no native
dependency. Unsupported or unrepresentable rational output fails rather
than emitting uncertified geometry.

The pinned native test covers all 24 original point sets, each at three
offsets (0 and ±10^25), plus an intentionally undersized candidate.
