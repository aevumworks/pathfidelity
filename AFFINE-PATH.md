# Flatten explicit affine transforms without rounding linear paths

SVG transform order matters. A simple path may contain the same local
coordinates while an enclosing group changes where its vertices land.
The [SVG coordinate-system specification](https://www.w3.org/TR/SVG11/coords.html)
defines how nested transformation matrices accumulate. This source-only
tool makes a narrow exact conversion before path analysis:

```sh
python affine_path.py 'M1 1L3 1L3 2L1 2Z' --transform 'translate(5 3) scale(2)' --transform 'rotate(90 2 2)'
```

The result has exact matrix `[0,2,-2,0,13,3]` and the equivalent
flattened path `M11 5 11 9 9 9 9 5Z`. Each repeated option describes
an explicit ancestor or path transform, from outermost to innermost.
Within a list, matrices are post-multiplied in document order.

Supported syntax: separated plain decimal parameters for `matrix`,
`translate`, `scale`, and rotations by exact multiples of 90 degrees
with optional pivot. Exact Fraction arithmetic preserves finite
decimal coordinates. The original and transformed path must satisfy
the existing disjoint simple-ring contract; singular matrices and
unsupported syntax are rejected without approximating. The limit is
256 vertices and 16 transform operations.

In the actual local Inkscape 1.4 control at 32 × 32, the nested
translation/scale/pivot rotation and its exact flattened path
produce identical RGBA bytes. Reversing the translation and scale
produces different pixels, as expected. This is a controlled
synthetic path, not a general raster equivalence proof.

```sh
python -m unittest test_affine_path -v
```

The tool receives explicit path data and transform lists only; it
does not parse an SVG document or infer CSS, viewport mapping,
stroke paint, clip paths, filters, arbitrary-angle trigonometry
or external resources. Flattened path data is in the chosen local
coordinate system and is not automatically a complete SVG replacement.
No input file is changed.

## Exact centerline geometry does not preserve ordinary strokes

A separate synthetic control isolates painted stroke from path geometry.
The source rectangle is `M20 20L60 20L60 60L20 60Z` with width 4,
miter joins, no fill, and `scale(2 1)`. Its centerline is flattened
exactly by this module to the rectangle from (40,20) to (120,60).
Yet the original rendered horizontal edge is 4 px thick and the
vertical edge is 8 px thick. No single unchanged or rescaled scalar
stroke width on the flattened path can reproduce both.

```sh
python stroke_transform_replay.py
python -m unittest test_stroke_transform_replay -v
```

The replay needs Inkscape and Pillow; the pure integer-geometry test
does not. Observed with Inkscape 1.4 and Pillow 13.0.0, a 180 × 150
transparent raster at one pixel per SVG unit:

| Nonuniform scale case | Horizontal thickness | Vertical thickness | Differing alpha pixels |
| --- | ---: | ---: | ---: |
| Original transformed stroke | 4 | 8 | 0 |
| Exact path, scalar width 4 | 4 | 4 | 320 |
| Exact path, scalar width 6 | 6 | 6 | 472 |
| Exact path, scalar width 8 | 8 | 8 | 640 |
| Flattened explicit stroke outline | 4 | 8 | 0 |

The thickness samples are taken midway along straight edges, away
from joins. Independent sets of integer pixels inside the analytic
outer rectangle and outside the inner rectangle reproduce all three
reported difference counts exactly. For the last control we explicitly
construct the source width-four **mitered rectangle outline** and
transform both rings, then render the resulting even-odd fill; it
matches the original alpha values. A uniform `scale(2)` control
with width scaled to 8 also matches all alpha values. These controls
are not a general stroke-outline conversion algorithm. Curves, joins
other than these simple mitered rectangle corners, dash arrays,
vector effects, markers and other rendering properties remain outside
the guarantee. This is one controlled raster, not visual equivalence
for every scale or renderer. No external asset is used or altered.
