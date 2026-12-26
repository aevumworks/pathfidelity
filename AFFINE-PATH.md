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

### An exact necessary condition for a single flattened stroke width

For an ordinary solid centered stroke on a straight nonzero edge with
direction vector `t`, let `A` be the linear part of its explicit affine
transform. The squared ratio between transformed middle-edge width and
original width is

```
r² = det(A)² * (t · t) / ((A t) · (A t)).
```

This follows by comparing the area of the transformed parallelogram to
the transformed edge length. Translation cannot change it. If different
edges yield different ratios, no single constant stroke width can
preserve all of their middle widths after flattening the centerline.

```sh
python stroke_width_witness.py 'M20 20L60 20L60 60L20 60Z' --transform 'matrix(1 0 1 1 0 0)'
```

The result lists exact rational **squared** scales (not rounded pixel
widths), `1, 1/2, 1, 1/2` in this example, so the command exits 1.
Exit 0 means all nonzero edges agree on a single squared scale (a
necessary condition only); exit 2 means unsupported input.
The command uses the existing bounded closed-linear-ring parser and
explicit affine transform subset. It does not generate stroke outlines,
validate joins, dashes, caps, vector-effect/non-scaling-stroke or paint;
equal edge widths do not in general prove RGBA equivalence. In particular,
a nonuniform transform can have equal factors on a limited set of
directions without being a similarity.

The independent oracle transformed perpendicular offset points and
projected them onto the transformed edge normals, checking 688
edge/matrix combinations with exact arithmetic. All matched. Inkscape
1.4 rendered a synthetic sheared rectangle:

| Variant | Alpha samples differing from the original |
| --- | ---: |
| Keep flattened centerline and width 4 | 320 |
| Keep flattened centerline and width 3 | 478 |
| Transform the known original rectangle stroke outline | 0 |

This is separate from the earlier nonuniform scaling experiment. The
outline was exact for the authored miter-joined rectangle only. No
general outline conversion is claimed.

```sh
python -m unittest test_stroke_width_witness -v
```

### Negative control: real SVGO keeps nonuniform stroked transforms

The exact-width witness does not imply that an existing optimizer is
broken. Using actual SVGO 4.0.0's `convertPathData` plugin alone, we
compared the same four integer-coordinate synthetic stroke fixtures
with `applyTransformsStroked` enabled and disabled. Native Inkscape 1.4
decoded all eight outputs with **zero differing RGBA pixels** from
their corresponding originals.

| Explicit transform | Stroked transform enabled | Disabled |
| --- | --- | --- |
| Uniform scale 2 | Flattened, width 8 | Retained, width 4 |
| Nonuniform scale (2,1) | Retained, width 4 | Retained, width 4 |
| Shear | Retained, width 4 | Retained, width 4 |
| 90° rotation | Flattened, width 4 | Retained, width 4 |

The two retain/flatten decisions in the enabled mode agree with the
exact necessary middle-edge width condition on this rectangle. The
disabled mode conservatively retains all four. This is a specific
positive/negative control, not proof of all SVGO configurations,
stroke styles or renderers. No upstream bug or comparative accuracy
claim is made.

In a disposable source checkout with Node 24, Inkscape and Pillow,
install the pinned optional optimizer and run:

```sh
npm install --no-save --ignore-scripts --no-audit svgo@4.0.0
python stroke_optimizer_replay.py
python -m unittest test_stroke_optimizer_replay -v
```

The script prints explicit transform retention, width, witness result
and differing pixels. It generates temporary original SVGs; no artwork
is downloaded. The additional native test skips if the pinned optimizer
or renderer is unavailable.

## Non-scaling stroke must survive a responsive viewport change

The middle-edge width witness above assumes an ordinary stroke unless
the caller explicitly supplies the already-resolved vector effect:

```sh
python stroke_width_witness.py 'M20 20L60 20L60 60L20 60Z' --transform 'scale(2 1)' --vector-effect non-scaling-stroke
python non_scaling_stroke_replay.py
python -m unittest test_non_scaling_stroke_replay -v
```

For this explicit mode the bounded centerline is still flattened, but
the required scale-squared for the declared non-scaling stroke width is
1, with the vector effect preserved, rather than the ordinary stroke's
affine width ratio. This is a necessary middle-edge width condition
under the same host viewport semantics, not a full CSS/SVG cascade,
stroke outline, dash, marker or renderer-equivalence proof.

Native Inkscape 1.4 synthetic miter rectangle, `scale(2 1)`, width 4,
unchanged viewBox and two actual SVG viewport sizes:

| Viewport | Flattened candidate | Vertical / horizontal middle width | RGBA pixels different from native non-scaling source |
| --- | --- | --- | ---: |
| 180 × 150 | Effect preserved | 4 / 4 | 0 |
| 180 × 150 | Effect dropped | 4 / 4 | 0 |
| 360 × 300 | Effect preserved | 4 / 4 | 0 |
| 360 × 300 | Effect dropped | 8 / 8 | 1,920 |

An ordinary transformed-stroke control additionally differs at both
sizes. This changes the SVG width/height rather than just the raster
export resolution. One approved-size screenshot can therefore miss a
responsive stroke regression in this concrete fixture. Preserve the
resolved effect and check separately chosen destination viewport sizes;
the evidence does not establish behavior in arbitrary SVG renderers,
cascades or complex paths.

The same generated SVG fixtures can also be checked in a real Chrome
image renderer (via SVG image decode and canvas pixel readback):

```sh
python -B replay_non_scaling_browser.py
```

This command records actual browser pixel observations before checking
the fixed rectangle's expected controls. It is included in the existing
hosted browser workflow; script syntax checks alone are not renderer
evidence. The CSS width and height of the SVG images change, as in the
Inkscape fixture, rather than simply increasing export resolution.

Actual hosted [Chrome 159.0.8154.58 run](https://github.com/aevumworks/pathfidelity/actions/runs/51957592367)
matched the Inkscape fixture's eight width/difference measurements exactly:
zero RGBA differences for preserving the effect in both viewports, and
1,920 differences when dropping it at the larger viewport. The ordinary
source controls differed by 320 and 3,200 pixels. The [captured browser
observation](non-scaling-browser-observed.json) records the measured
source commit, workflow run and job. These are two native-renderer controls,
not a guarantee of equivalence in other SVG contexts.
