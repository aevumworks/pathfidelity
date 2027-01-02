# PathFidelity

[Download the portable diagram acceptance kit](DIAGRAM-GATE.md#download-one-portable-kit): one command, four actual examples, no dependencies.

[Class title receipt](CLASS-TITLE-RECEIPT.md): verify generic types in actual Mermaid SVG files, with install-free examples.

[Gantt calendar preflight](GANTT-DATE-PREFLIGHT.md): reject impossible dates before a time-zone-dependent SVG render.

[TV-L1 numerical reference](TVL1-REFERENCE.md): bounded grayscale denoising with exact gradient adjoint and a numerical primal-dual gap.

[Text ink containment receipt](TEXT-INK-RECEIPT.md): check actual isolated grayscale PNG pixels against a declared text rectangle; 384 native rendering observations across two Pillow versions.

[ICC color-managed delivery receipt](ICC-COLOR-RECEIPT.md): distinguish correct profile conversion from relabeling unchanged pixels.

[![Measured color conversion versus relabeling, six synthetic grids](examples/icc-profiles/swatches.svg)](ICC-COLOR-RECEIPT.md)

[Formula SVG glyph sequence](MATHTEXT-SVG-GLYPHS.md): independently detect CJK dummy-glyph substitutions before delivering a bilingual mathematical figure.

[Circle containment receipt](CIRCLE-CONTAINMENT-RECEIPT.md) checks every vertex against a proposed circle with exact rational arithmetic.

[Raw BGRA overlay receipt](RAW-BGRA-RECEIPT.md) verifies exact opacity and premultiplied channels independently.
[Solid text straight-alpha receipt](SOLID-TEXT-ALPHA-RECEIPT.md) checks and produces verified monochrome transparent labels from approved coverage.

[Opaque gradient midpoint receipt](GRADIENT-SAMPLE-REVIEW.md): six actual Inkscape gradient samples separate sRGB from linear-light interpolation under an independently approved color contract.
[Recoloring interface receipt](PALETTE-CONTEXT-REVIEW.md): native multi-palette checks catch frozen colors and lost public context IDs.

[Owned raster frames](OWNED-RASTER-FRAMES.md): retain per-frame edits across metadata reads and decoder seeks; validated on four formats and two Pillow releases.

[Palette quantization receipt](QUANTIZATION-RECEIPT.md): 252 native Pillow cases distinguish assigned-pixel error from selected-palette loss without increasing the palette budget.

**An SVG path can stay the same size and move by the same amount, yet lose a hole.**

PathFidelity is a zero-dependency research prototype for precision reduction of
simple, closed, straight-line SVG paths. It compares fixed decimal rounding
with a local search that checks every candidate for contour contact, nesting,
winding, and a hard Euclidean vertex-displacement limit.

```sh
python3 -B -m unittest -q
python3 -B witness.py
python3 -B sweep.py | diff -u development-results.json -
python3 -B calibrate.py --budget .0071 'M1 0L9.0049 .0049L9 9.1054L1 9.1054ZM1.004 2L1.004 8L7.0054 8L7.0054 2Z'
```

## Evidence and counterexamples
* [Radial lens image-grid receipt](RADIAL-LENS-RECEIPT.md): two native OpenCV versions, verify 600 coordinate observations for creative lens mapping.
* [SVG pattern coordinate receipt](SVGO-PATTERN-VIEWBOX.md): actual SVGO outputs and Inkscape pixel comparisons for pattern viewBox removal.
* [SVG group matrix receipt](SVG-GROUP-MATRIX-RECEIPT.md): distinguish preserved contour structure from inherited coordinate transforms during font import.
* [Bounded WOFF2 triplet window](WOFF2-TRIPLET-WINDOW.md): 5,000 invented glyphs, identical native coordinates, vastly less cumulative array input; measured tradeoff on small glyph groups.
* [Affine area receipt](AFFINE-AREA-RECEIPT.md): exact determinant and shoelace cross-check distinguish collapsed and sheared quadrilateral area from matching vertices.
* [Perspective varying receipt](CLIP-VARYING-RECEIPT.md): two native Three.js CPU versions, each 96 depth-edit controls and 96 roundtrips; 64 roundtrips preserve NDC but change perspective interpolation.

* [Streamplot domain receipt](STREAMPLOT-DOMAIN-RECEIPT.md): 32 native plots expose 24 automatic/partial normalization mismatches and eight correct explicit controls.

* [Stacked histogram receipt](STACKED-HISTOGRAM-RECEIPT.md): 64 native histogram calls return the correct count matrix but 48 draw incorrect rectangles; 64 explicit bars match.

* [Stacked-area missingness receipt](STACKPLOT-RECEIPT.md): 96 native Matplotlib plots; 42 direct masked inputs misrepresent the independently approved sample envelopes.

* [Static CFF2 outline delivery](FONT-OUTLINE-RECEIPT.md): 36 generated complete fonts, 108 selected glyphs per parser; distinguish unavailable glyphs and explicit closure from matching coordinate commands.

* [Exact rectangle/convex-quad containment](RECT-QUAD-REPLAY.md): two native PyMuPDF releases, 10,368 lattice comparisons; four-corner receipt detects 400 false-positive native rectangle decisions.

* **Exact matched control.** At 46 ASCII path bytes, both encodings have squared
  maximum displacement `2401/50000000` and mean squared displacement
  `8233/400000000`. Yet two-decimal rounding joins the inner ring to the
  outside boundary. The manually matched local allocation retains the
  0.004-unit gap. It is a controlled witness, not the output of the greedy
  optimizer or a claim about compression of complete artwork.
* **Seeded development sweep.** At a common 0.0071-unit displacement limit,
  21 of 40 cases pass uniform two-decimal rounding; all 40 pass uniform three
  decimals and local search. Against the shortest passing uniform result per
  path (2, 3, or 4 decimals, or unchanged), local search wins on 35/40:
  1,859 versus 2,275 bytes. These are synthetic near-contact paths tuned for
  development. No claim of the same savings on arbitrary icons, gzip, or
  installed site bundles. Raw two-decimal totals include invalid paths and
  are not a quality-matched comparison.
* **Real asset, negative result for the proposed optimizer.** The first ring
  of [OSMIC's CC0 shelter icon](https://github.com/gmgeo/osmic/blob/94b418619c72fd2caa0edfa08c7a959ac3f48b2a/outdoor/shelter-14.svg)
  collapses when rounded to integers. At 0.49 units of permitted movement,
  one-decimal rounding and local search both return the same 21-byte valid
  path. The fixture normalizes the close command and omits its redundant
  final copy of the start vertex. This is one extracted ring, not the entire
  icon, and zero decimal places is deliberate stress, not a typical default.

* **Not visual equivalence.** On the [Bootstrap Icons v1.13.1 type-h1
  asset](https://github.com/twbs/icons/blob/ce0e49dd063243118a115f17ad1fe1fe7576d552/icons/type-h1.svg),
  we expanded the input to absolute linear commands and applied the same
  serializer to all outputs. In native coordinates, two decimals and
  local search tie at 163 bytes. In a separate stress case obtained by
  dividing coordinates by 16 before applying the same numeric limit,
  two decimals fail; local search passes at 122 bytes but turns a short
  horizontal segment into a vertical one. These are distinct error budgets
  in screen space. Do not infer that topology and vertex error protect
  directions or pixel fidelity.

## Optional replay: a complete three-contour icon

Download the [pinned Simple Icons source](https://github.com/simple-icons/simple-icons/blob/5a24a8d9a23d62363d58df84e54682efb53eaa7c/icons/paloaltonetworks.svg)
as raw bytes, not the GitHub HTML page. The replay runs offline and verifies
the file's SHA-256 before parsing it. No copy of the icon is in this repo.

```sh
curl -fLsS -o paloaltonetworks.svg https://raw.githubusercontent.com/simple-icons/simple-icons/5a24a8d9a23d62363d58df84e54682efb53eaa7c/icons/paloaltonetworks.svg
python3 -B replay_simple_icons.py paloaltonetworks.svg
```

Expected result (see [the full JSON](simple-icons-replay.json)):

| Encoding | Normalized path bytes | Topology |
| --- | ---: | --- |
| Source, all three contours | 205 | Valid |
| Uniform rounding to two decimals | 177 | Contours touch |
| Matched group (91 allocations) | 179 each | 4 valid, 64 contact only, 23 with a proper crossing |

The script expands relative lines and removes the redundant closing points
from each contour. It then starts with uniform two-decimal
rounding and enumerates all 378 ways to keep exactly two of the 28 changed
scalar coordinates at their source values. The reported group fixes both
size and error: 179 path bytes, maximum displacement 0.005, and mean
squared displacement `23/1600000` (RMS about 0.00379144). A proper crossing
means the interiors of two edges intersect transversely; that candidate may
also have contacts. It is the verifier's rejection, not a count of visually
missing shapes. These are exact comparisons at native coordinates using
one serializer. This is a selected case and a selected matched group, not
a compression benchmark, an optimizer result, a corpus estimate, or a
claim about rendering or perceived fidelity.

## Actual SVGO plugin comparison on the pinned icon

The earlier matched groups use our uniform serializer, not an SVGO run.
To test a real optimizer instead, use a disposable checkout with Node and
[SVGO 4.0.0](https://svgo.dev/docs/plugins/convertPathData/). The script
requires the exact same pinned asset SHA-256 as the earlier replay. It
runs only `convertPathData`, not the entire default preset, and does not
bundle or redistribute the icon:

```sh
npm install --no-save --ignore-scripts svgo@4.0.0
python3 -B replay_svgo.py paloaltonetworks.svg
```

Actual Node 24.24.0 / SVGO 4.0.0 results, with a separately stated vertex
movement limit of 0.02 input units:

| Plugin precision | Command options | Actual `d` bytes | Normalized bytes | Max squared movement | Topology |
| --- | --- | ---: | ---: | --- | --- |
| 2 | Ordinary plugin settings | 159 | 177 | `113/1000000` | Rings touch or cross |
| 2 | Forced absolute, no shorthand/collapse/useless removal | 177 | 177 | `113/1000000` | Rings touch or cross |
| 3 | Ordinary plugin settings | 192 | 205 | `0` | Valid |
| 3 | Forced absolute, no shorthand/collapse/useless removal | 205 | 205 | `0` | Valid |

All four outputs preserve the ring vertex counts (8, 4, 4), and their
maximum vertex movement stays within 0.02. The precision-two ordinary
and absolute cases have the same normalized length but different
coordinate allocations and mean squared movements. Neither preserves the
required ring separation; the precision-three outputs preserve the exact
source vertices. This does not establish that SVGO's ordinary default
precision fails, that the full optimizer has this behavior on arbitrary
SVGs, or that our optimizer is superior at equal budgets. It is a
specific stress comparison with explicit lower precision. The existing
exact topology check independently decodes the actual emitted line
commands; unsupported shapes or unequal vertex counts are refused.

## Optional raster observation: pixel checks answer a different question

The exact topology witness above does not establish the visual magnitude
of the change. On the same pinned icon and the ordinary plugin settings,
we separately rendered the original, precision-two and precision-three
outputs in Inkscape 1.4 (e7c3feb100). This optional experiment requires
Inkscape on PATH, the pinned SVGO package, and Python image dependencies:

```sh
python3 -m pip install Pillow==13.0.0 numpy==2.3.5 scipy==1.17.0
python3 -B replay_raster.py paloaltonetworks.svg
```

The script renders transparent-background PNGs in a temporary directory
with an isolated Inkscape profile. It prints aggregate alpha-mask
measurements only; no raster or icon is distributed. For the precision-two
path, compared to the original:

| Square raster size | Pixels with changed alpha | Pixels changed at alpha ≥128 | Largest alpha difference (0–255) |
| --- | ---: | ---: | ---: |
| 24 px | 54 | 0 | 8 |
| 96 px | 270 | 0 | 12 |
| 384 px | 2,152 | 29 | 50 |
| 1,536 px | 10,687 | 689 | 183 |

The precision-three control has identical alpha values at all four sizes.

### Connected components across large raster strips

For large alpha masks the local metric evaluator now labels horizontal
strips and reconciles their touching boundary components. Four-neighbor
and eight-neighbor seams use their respective adjacency; a merge reduces
the global count only when both components were previously distinct.
The live frontier retains connections between bottom-row labels, so
splits and rejoins across a strip boundary cannot be counted twice.
Small masks use the previous full-image native label operation. The
full alpha difference metrics and exact report schema are unchanged.

Local native NumPy 2.3.5 / SciPy 1.17.0, two invented 4096×4096 alpha
arrays with connected lines, isolated points, a noisy region and a
sparse modification: complete reports matched the previous full-frame
implementation byte-for-byte (84,092/84,959 four-neighbor, 7,947/8,820
eight-neighbor components). Separate Linux processes measured peak RSS
165,076 → 83,128 KiB (about 50% lower), while metric elapsed time
was 1.09→1.33 s. This is a memory/time tradeoff on this fixture,
not a universal speedup; each strip still holds at least one full
row and its boundary identities.

Reproduce against the trusted baseline at
`a31e5b5f0a5a7e305a8755c330f1c025ee18ac5c`:

```sh
python -B benchmark_raster_components.py old /path/to/baseline/replay_raster.py
python -B benchmark_raster_components.py new
python -B -m unittest test_raster_metrics
```

The native regression compares 512 binary 3×3 masks across four strip
budgets and both adjacency policies, plus randomized multi-strip
rejoins and transposed/reversed views, to SciPy's full-frame label.

Although precision two violates exact contour separation, the binary masks
at 24 and 96 px are identical. At 384 and 1,536 px the thresholded original
has one connected foreground component while precision two has two, using
either four- or eight-neighbor adjacency. The continuous source has three
separate simple rings; digital connectivity is a property of rendering,
resolution, threshold and adjacency, not the analytic fill topology.
Even equal binary masks do not imply equal antialiasing. This is one
renderer and one selected asset, not a perceptual metric, visual judgement,
or browser compatibility claim. The core exact verifier remains independent
of these optional packages and never asserts pixel equivalence.

The raster metrics now bound pixelwise scratch arrays to 262,144 pixels,
and label one full-size threshold mask at a time to preserve connectivity
across tile boundaries. A synthetic 2,000 × 2,000 uint8 pair (NumPy seed 12,
second image copied from the first with every fifth row/column intersection
set to 255) gave identical complete reports before and after the change.
With NumPy 2.3.5 and SciPy 1.17.0 and warmed imports, traced additional
allocation peak declined from 36,137,430 to 24,137,610 bytes (33%).
This is a traced allocation comparison, not total process RSS or a
constant-memory connected-component algorithm. The full-frame component
labels still scale with raster dimensions.

## Optional edge-direction checks

Run `python3 -B direction_witness.py` offline to reproduce both Bootstrap
cases, or add `--keep-directions` to `calibrate.py`. The switch applies to
all candidates in the report. It requires an exact horizontal or vertical
edge to stay on the same axis and each output edge to have positive dot
product with its original edge, including the closing one. The search moves
equal source x coordinates together and equal source y coordinates together,
even across contours. This can constrain unrelated vertices; it need not
produce shorter paths. Without the switch the original search is unchanged.

In the divided-by-16 stress case the short edge in the second ring becomes
`(.79,.28) → (.79,.278)` by default but `(.788,.28) → (.79,.28)` with
grouped moves, preserving its left-to-right direction. Both paths are 122
bytes with maximum squared vertex displacement `29/640000`. This is one
control, **not pixel fidelity**: diagonal edges may still rotate by less
than 90 degrees, edge lengths can change, and rendering is not measured.
Counts use expanded absolute-path serialization, not the original compact
SVG syntax. The adapted fixture and upstream MIT notice are in
[direction_witness.py](direction_witness.py).

## Boundaries

Input is a `d` attribute, not a full SVG file: closed uppercase M/L/Z
(including implicit lineto pairs), decimal coordinates, distinct vertices,
and non-touching simple rings only. Numbers are rational, not floating point.
The verifier compares the complete nesting matrix and signed winding, which
preserves the fill structure for both SVG evenodd and nonzero on this subset.
Same-winding nested contours do not necessarily form holes under nonzero.
Displacement is measured in input coordinate units, not screen pixels.
Curves, arcs, transforms, stroke joins, antialiasing, viewport clipping,
compression of full SVG documents, and joint global byte optimality are out
of scope. The local search can be slow on large rings and has no performance
guarantee; it can always keep the original when nothing shorter passes.

Relevant prior work: [SVG 2 fill rules](https://www.w3.org/TR/SVG2/painting.html#FillRuleProperty),
[SVGO convertPathData](https://svgo.dev/docs/plugins/convertPathData/),
and [JTS GeometryPrecisionReducer](https://locationtech.github.io/jts/javadoc/org/locationtech/jts/precision/GeometryPrecisionReducer.html).
The main matched-byte baseline is our same-serializer uniform rounding;
the optional SVGO replay above is a separate optimizer experiment. No JTS
run is claimed. The narrow claim is the matched byte/error counterexample
and this reproducible calibration, not a new general topology algorithm.

## Topology and displacement do not preserve filled area

The optional area audit measures exact **continuous** filled area in
path coordinate units squared, using the existing simple, non-touching
ring contract. It reports both SVG fill rules and per-ring area.
An exact rational signed shoelace area is weighted by the change in
inside/outside fill state at each ring; the nonzero rule uses ancestor
windings, while evenodd uses ancestor parity. No rasterizer or area
measurement from a drawing's stated engineering scale is involved.

```sh
python area_witness.py 'M0 0L.0149 0L.0149 1L0 1Z' 'M0 0L.01 0L.01 1L0 1Z' --budget .005 --keep-directions
```

This synthetic narrow rectangle passes topology, vertex movement,
and direction checks. The filled area nevertheless drops from
0.0149 to 0.0100 (exactly 49/149, about 32.9% loss). A separate
two-rectangle regression preserves total fill area while individual
ring areas change in opposite directions. Neither quantity alone
is a substitute for pixel fidelity or an engineering measurement.

The previously pinned Simple Icons experiment gives a real-asset
control. Reuse the downloaded raw icon from the matched-group study:

```sh
python replay_area.py paloaltonetworks.svg
```

All four valid candidates have the same 179 bytes, same maximum and
mean squared vertex displacement, and original topology. Their
filled area changes are not equal:

| Candidate multiplicity | Both fill rules' exact area change | Relative change (approx.) |
| --- | ---: | ---: |
| 1 | -13901/100000 | -0.0762% |
| 2 | -22651/200000 | -0.0621% |
| 1 | -7/80 | -0.0480% |

Source area for both rules: 2280951/12500. These are four selected
allocations in one existing matched group, not estimates of image
quality or typical compression. The audit is a separate read-only
report; it does not select area tolerances or modify the optimizer.

## Exact boundary equality after removing redundant vertices

The displacement verifier intentionally needs corresponding vertex counts
and order. An optimizer may instead remove intermediate collinear vertices
without moving the filled boundary at all. For the same validated simple,
disjoint polygonal rings, this separate zero-dependency check removes
only points exactly on the segment between their adjacent vertices,
chooses a canonical cyclic starting vertex and sorts rings. It validates
the original rings first, so it cannot silently simplify away a crossing,
touch or backtracking edge.

```sh
python boundary_equivalence.py \
  'M0 0L2 0L4 0L4 2L4 4L0 4L0 2ZM1 1L1 2L1 3L3 3L3 1Z' \
  'M0 0L4 0L4 4L0 4L0 2ZM1 1L1 3L3 3L3 1Z'
```

Actual SVGO 4.0.0 `convertPathData` on this original synthetic two-ring
SVG (viewBox 0 0 4 4, precision 3, ordinary plugin settings) emitted
`M0 0h4v4H0V2Zm1 1v2h2V1Z`. The second argument above is its exact
absolute M/L/Z expansion, not a new approximation. The ordinary
correspondence-based verifier refuses 12 versus 9 vertices; this check
finds eight identical directed corners in both. Inkscape 1.4 also
rendered the initial SVG, actual plugin output and manually expanded
absolute output into identical RGBA pixels at 24, 96 and 384 px in
this fixture. That raster comparison is additional evidence, not the
basis of the analytic test.

Exit 0 means exact directed boundary equality within the declared grammar,
1 means different canonical boundaries, and 2 means invalid input. Directed
winding is preserved; a reversal fails conservatively, even if an unchanged
even-odd fill would look identical. The check assumes the same fill rule
and no other changed presentation properties. It does not certify stroke,
markers, paths with arcs or curves, transforms, CSS, or general SVG
visual equivalence. The original precision-reduction verifier and its
vertex displacement contract remain unchanged.

The [exact bounding-box pruning replay](BOUNDING-BOX-PRUNE.md) measures
the topology-checking stage on separated rational-coordinate rings and checks
8,561 configurations against the original orientation-only predicate.
The strict rejection preserves endpoint contacts; it does not change
the compression objective or introduce a raster-quality guarantee.

The [explicit affine path flattener](AFFINE-PATH.md) composes selected
rational SVG transforms before linear path analysis, preserving the
exact directed vertices. The native raster control covers a nested
translation/scale/quarter-turn case, not arbitrary SVG documents.

## Equal filled boundaries can have different dash phase

An exact directed closed boundary may be serialized with a different
cyclic starting vertex. This does not change the continuous fill but
can change a dashed stroke. The [SVG dashing specification](https://www.w3.org/TR/SVG2/painting.html#StrokeDashing)
defines the alternating dash and gap along the path.

The separate optional `dash_phase.py` check is deliberately restricted
to one identical directed, axis-aligned simple polygon and two
positive exact dash/gap lengths, with unchanged zero dash offset,
no pathLength adjustment or transform. It finds the candidate's
starting point along the source boundary using exact rectilinear
arc length, and compares the shift modulo the dash period. If the
perimeter is not an integer multiple of the period it returns
unmeasured rather than claiming equivalence across the closing seam.

```sh
python dash_phase.py 'M0 0L20 0L20 10L0 10Z' 'M2 0L20 0L20 10L0 10L0 0Z' --dash 3 --gap 2
```

The invented rectangle's perimeter is exactly 60 and dash period
5. Actual Inkscape 1.4 rendered the same stroke style (black, width 1,
butt caps) at 240×140 px. All three paths have exactly the same
directed boundary:

| Start shift | Arc-length dash phase | RGBA pixels differing from source |
| ---: | --- | ---: |
| 0 | same | 0 |
| 5 | same | 0 |
| 2 | differs | 4,600 |

Exit 0 means equal arc-length phase within this subset; 1 means
different phase; 2 means unmeasured/unsupported. The equal-phase
verdict is **not** a general stroke rendering proof, and the
Inkscape result only corroborates the specific synthetic case.
The test uses unchanged paint, no markers, no arbitrary CSS, no
different transforms or cap/join properties. The primary boundary
and compression checks remain unchanged.

```sh
python -m unittest test_dash_phase -v
```

The optional raster test needs Inkscape and Pillow; the exact
phase calculation uses only Python's standard library.

## Vertex-marker positions: a geometry-preserving edit can remove a symbol

[SVG 2 vertex markers](https://www.w3.org/TR/SVG2/painting.html#MarkerProperties)
depend on the supplied vertices, not just the boundary of the shape.
For a single valid closed M/L/Z polygon, compare exact positions by
marker role (start, mid, end) before removing redundant points:

```sh
python marker_sites.py 'M0 0L10 0L20 0L20 10L0 10Z' 'M0 0L20 0L20 10L0 10Z'
```

This reports a missing mid marker at (10, 0). The actual paint may
have no marker there; this tool assumes the caller has established
which paint properties are relevant. It does not parse SVG/XML,
resolve CSS, orient markers, or certify visual equivalence.

Actual Inkscape 1.4, synthetic rectangle at 240×140 px, unchanged
black stroke, fixed-angle colored circle markers (start/mid/end):

| Geometry-preserving edit | Changed RGBA pixels without markers | With markers |
| --- | ---: | ---: |
| Equivalent command serialization | 0 | 0 |
| Remove intermediate collinear vertex | 0 | 344 |
| Move intermediate vertex along same edge | 0 | 688 |
| Rotate start to another corner | 0 | 1,512 |

The moved case preserves both marker count and directed boundary,
but not the marker locations. The rotated case changes role
assignments even when the set of vertices stays identical. These
are deliberately constructed cases; they are not evidence that a
particular SVG optimizer removes active markers.

Exit 0 means the role-labelled site sets agree, 1 means they differ,
and 2 means the input is outside this narrow contract. Multiple rings,
explicit duplicate closing points, zero-length segments, and
nonidentical directed boundaries are not accepted. Tests are
`python -m unittest test_marker_sites -v`; the renderer observation
requires Inkscape and Pillow.

## Gradient direction: even an identical alpha mask can miss a paint change

For one authored square, a quarter-turn about its center leaves the exact
filled boundary unchanged. Flattening the path coordinates and dropping
that transform also leaves all 3,600 opaque pixels in place, but the
object-bounding-box linear gradient no longer rotates with the original
shape. In a native Inkscape 1.4 render at 100 × 100 px we observed:

| Variant | Changed RGBA pixels vs. corresponding source | Changed alpha pixels |
| --- | ---: | ---: |
| Flattened gradient path, original paint mapping | 3,540 | 0 |
| Flattened path, explicit 90° gradient rotation about (.5, .5) | 0 | 0 |
| Flattened solid-color path | 0 | 0 |

The first result changes a vertical red-to-blue assignment into a
horizontal one. The analytical square coverage is 60 × 60, confirmed
independently from the rendered alpha channel. The corrected gradient
mapping in this fixture reproduces the RGBA result exactly. It does not
establish a general paint-transform algorithm for nonsquare bounds,
other gradient units, nested transforms, CSS, filters or patterns.

```sh
python gradient_transform_replay.py
python -m unittest test_gradient_transform_replay -v
```

The optional renderer test requires Inkscape and Pillow. This is a
specific counterexample to visual equivalence inferred only from geometry
or masks, not a claim that a particular optimizer performs this rewrite.

### Compute an exact object-bounding-box gradient mapping after flattening

The source-only `gradient_map.py` companion handles explicitly supplied
closed straight-line path geometry and affine transforms in the existing
`affine_path` subset. For a gradient already independently established as
`gradientUnits="objectBoundingBox"`, retain its coordinate mapping:

```sh
python gradient_map.py 'M20 20L80 20L80 60L20 60Z' --transform 'matrix(1 0 1 1 0 0)' --gradient-transform 'translate(.25 0)'
```

If `B` and `B'` map normalized bounding-box coordinates to the original
and flattened path bounds, `T` is the explicit path transform and `G`
the existing gradient transform, the new gradient transform is exactly
`B'⁻¹ T B G`. The example reports `matrix(.6 0 .4 1 .15 0)` and the
flattened path. Missing `--gradient-transform` means identity. Returned
rational coefficients are exact. If any coefficient cannot be represented
by a finite decimal, or the literal exceeds 2,048 characters,
`svg_gradient_transform` is null (exit 1); no
approximate SVG is silently emitted. Invalid or singular inputs exit 2.
This computes coordinates, not an XML rewrite, and does not resolve CSS,
paint servers, inheritance, viewport transforms, strokes, filters,
patterns, curve bounds or general visual equivalence. Keep all other
relevant presentation properties unchanged.

Native Inkscape 1.4 measured four authored linear-gradient controls at
180 × 180 pixels. Dropping the transform alone changed RGBA pixels;
the exact computed mapping restored byte-identical decoded RGBA in
these specific fixtures:

| Transform | Naive changed pixels | Corrected changed pixels |
| --- | ---: | ---: |
| Square quarter-turn | 3,540 | 0 |
| Nonsquare quarter-turn | 2,400 | 0 |
| Shear plus existing gradient translation | 2,140 | 0 |
| Reflection | 2,400 | 0 |

The independent rational point oracle verifies the nonsquare shear
mapping. A different rectangular shear requires coefficients 1/3 and 2/3;
that example reports the exact fractions but refuses finite decimal SVG
output. These are bounded linear-gradient render controls, not universal
renderer-conformance or radial-gradient rendering evidence.

```sh
python -m unittest test_gradient_map -v
```

### Opacity and subpixel support

[Group-opacity replay](OPACITY-GROUP-REPLAY.md) shows actual RGBA
differences after distributing group opacity onto unchanged rectangle
fills. Even a positive 0.1 px geometric gap can share 40 raster cells
and change 40 pixels in Inkscape. The exact shared-cell witness flags
this limited case without treating path geometry or a binary alpha mask
as proof of visual equivalence.


### An objectBoundingBox clip must follow the geometry coordinate change

A flattened target can keep exactly the same outline while changing
which portion is clipped. For a single explicitly declared straight-line
closed clip child in objectBoundingBox coordinates, the [clip mapping
calculator](clip_map.py) uses the same exact coordinate relation as the
gradient case: new box × mapped child = target transform × old box ×
original child. It outputs the mapped child transform (or no SVG literal
when the matrix requires a repeating decimal) and, when representable,
the already-flattened child path.

```sh
python -B clip_map.py "M20 20L80 20L80 80L20 80Z" "M0 0L.5 0L.5 1L0 1Z" --transform "rotate(90 50 50)"
python -B clip_transform_replay.py
```

Actual Inkscape 1.4 rendered four invented target/clip pairs at 150 × 100
pixels. The clip always starts as the left half of the source bounding
box. The solid unclipped positive controls matched pixel for pixel.
Without remapping, and with the calculated matrix on the clipPath
parent in this renderer, the clip differed even though the geometry
had been flattened exactly. Applying the matrix on the sole clip child
or baking it into that child's path restored exact RGBA equality in
all four fixtures.

| Transform | Naive alpha pixels changed | Matrix on clipPath parent | Matrix on clip child | Baked clip child |
| --- | ---: | ---: | ---: | ---: |
| Square, 90° | 1,800 | 1,800 | 0 | 0 |
| Rectangle, 90° | 900 | 900 | 0 | 0 |
| Reflection | 3,600 | 3,600 | 0 | 0 |
| Shear | 460 | 460 | 0 | 0 |

The parent-transform result is an observed Inkscape behavior, not a
claim about every renderer or a bug report. Do not alter the definition
of a shared clip in a real SVG without considering other references.
This is a calculator for one untransformed closed linear clip child;
it does not parse or rewrite SVG documents, handle nested clips, curves,
masks, multiple clip children, inheritance, or certify general rendering.
The optional raster replay requires Inkscape and Pillow.

## Symbol viewport mapping: a path can be correct but instantiated incorrectly

A declared SVG symbol viewBox is mapped into the instance's width and height
by preserveAspectRatio, before the instance's x/y placement. Copying just
the identical path and translating it by x/y loses that mapping.

Use the read-only, exact-rational mapping helper for a single explicit
symbol viewport (fixed-point numeric attributes only):

```sh
python symbol_map.py --viewbox "10 20 20 10" --aspect "xMidYMid meet" --x 15 --y 18 --width 80 --height 60
```

The six numbers are SVG affine matrix components represented as rational
strings, not necessarily direct SVG numeric syntax. The command does not
parse or expand arbitrary use references, resolve CSS or style inheritance,
map percentages, emulate an enclosing transform, or determine clipping.

Actual Inkscape 1.4, one synthetic asymmetrical straight path in a symbol
with explicit visible overflow, compared with the same path under the
computed explicit matrix at 120×100 RGBA pixels:

| preserveAspectRatio | Translation-only differing pixels | Exact mapping differing pixels |
| --- | ---: | ---: |
| xMidYMid meet | 1,410 | 0 |
| none | 2,162 | 0 |
| xMaxYMin slice | 2,000 | 0 |

For the slice control, adding an explicit viewport clip to the mapped
path changed 690 pixels relative to that visible-overflow instance.
Mapping coordinates does not establish clipping equivalence. Restrict
this evidence to the synthetic visible-overflow cases and renderer;
nested viewports, hidden overflow, paint servers, references and text
need separate checks.

```sh
python symbol_viewport_replay.py
python -m unittest test_symbol_map -v
```

## User-space patterns: preserve tile coordinates, not just path geometry

When flattening a path that uses an explicitly user-space pattern, the
unmodified paint server can stay anchored to the old coordinate system.
This is independent of geometric equality and alpha-mask equality.

The source-only [pattern mapping tool](pattern_map.py) assumes you have
already established `patternUnits="userSpaceOnUse"` and
`patternContentUnits="userSpaceOnUse"`, explicit tile dimensions,
no viewBox, and a static pattern with its own known existing transform.
For a supported linear path and an explicitly supplied transform list:

```sh
python pattern_map.py 'M20 20L80 20L80 80L20 80Z' --transform 'rotate(90 50 50)' --pattern-transform 'translate(2 3)'
```

The new pattern transform is the exact matrix product of the removed
path transform and the existing pattern transform, in that order.
The example returns `matrix(0 1 -1 0 97 2)` and the transformed path.
The tool returns exact matrix values and an SVG decimal literal if
representable; it refuses singular transforms and reports a null
literal when exact serializing is unavailable. If different paths use
the same original paint server, do not blindly mutate the shared
definition: each transformed instance may require its own mapping.

### Native rendering evidence

A 120×120 RGBA native Inkscape 1.4 replay used an invented rectangular,
multicolor opaque tile, an authored square, and four path transforms.
All solid controls matched the flattened path and all pattern alpha
channels agreed; the naïve unmapped version nevertheless changed
the following colors.

| Transform | RGBA pixels differing, unmapped | Mapped |
| --- | ---: | ---: |
| 90° rotation | 2,304 | 0 |
| Translation (7,3) | 2,700 | 0 |
| 90° rotation with existing pattern translation | 2,304 | 0 |
| Scale 1.25 | 4,062 | 0 |

```sh
python pattern_transform_replay.py
python -m unittest test_pattern_map -v
```

This is a fixed synthetic visual control, not a general optimizer
defect or an SVG rendering-conformance claim. The mapping does not
resolve inherited styles, object-bounding-box pattern units,
pattern viewBox, external references, nested viewports, arbitrary
content or filter/mask interactions. It does not modify source files.

- [Explicit user-space mask mapping](MASK-MAP.md): preserve both mask region and content when flattening axis-aligned affine maps; reject shear.

### A filter offset is a vector, but its filter region is not

For a closed linear filled path with one explicit
`filterUnits="userSpaceOnUse"`, `primitiveUnits="userSpaceOnUse"` filter
containing **only** `feOffset in="SourceGraphic"` and default primitive
subregion, the [offset mapping pilot](offset_filter_map.py) separates the
translation-free map of `(dx,dy)` from the coordinate map of the rectangular
filter region. It accepts positive axis-aligned scaling and translation
only; other transforms are refused.

```sh
python offset_filter_map.py 'M20 20L70 20L70 60L20 60Z' --transform 'scale(1.5 1.25)' --region 15 15 65 60 --offset 12 5
python offset_filter_replay.py
python -m unittest test_offset_filter_map -v
```

For example the mapped offset is (18, 6.25), and the explicit filter
region becomes (22.5,18.75,97.5,75). Translation changes the filter region
but not the offset vector. Native Inkscape 1.4 rendered authored
150×150 RGBA controls:

| Transform | Naive changed pixels | Offset-only | Map region and offset |
| --- | ---: | ---: | ---: |
| Translation | 600 | 600 | 0 |
| Positive nonuniform scale | 2598 | 2264 | 0 |
| Quarter turn (diagnostic candidate only) | 250 | 1392 | 1592 |
| Reflection (diagnostic candidate only) | 1000 | 2440 | 1560 |

All four unfiltered solid controls match exactly. The last two rows
deliberately test the geometric candidate outside the accepted
transformation family. It does **not** reproduce the reference raster
in this renderer, even though the vector and geometric region
calculations are exact. The CLI therefore refuses these transforms
rather than treating the geometry calculation as proof of filter
equivalence. The observations concern this Inkscape version and invented
fixtures, not all SVG engines. This is not a general filter optimizer,
document rewrite, rendering guarantee, or analysis of blur, CSS,
non-default primitive subregions, additional primitives or shared
filter references. Inspect actual rendered output before accepting any
transformation.

## Paint order can change colors without changing any filled-pixel support

A path's coordinates, winding, stroke and marker geometry can stay fixed
while the order of painting fill, stroke and markers changes its result.
The narrow [paint-order witness](paint_order_witness.py) compares explicit
lowercase SVG keyword declarations after completing missing keywords in
normal fill/stroke/markers order:

```sh
python paint_order_witness.py 'stroke' 'stroke fill markers'  # exit 0
python paint_order_witness.py 'stroke' 'normal'              # exit 1
```

Exit 0 means the explicit normalized order agrees, 1 means it differs,
2 means the input is unsupported. It does not resolve a CSS cascade,
inheritance, comments, variable expansion, computed style or whether
these paint layers actually overlap. An omitted argument in the Python
API means the assumed normal order, not an inferred inherited value.
Use only independently known literal declarations. The command never
changes an SVG and does not prove visual equivalence by itself.

A reproducible native raster experiment uses one closed square, a red
fill, green stroke and blue start marker at the corner. Inkscape 1.4
rendered `normal` and every one-, two- or three-keyword declaration
(16 total), each at 100×100. All 16 matched their completed order
pixel-for-pixel, yielding six distinct RGBA raster byte arrays:

| Completed order | RGBA pixels differing from normal | Nonzero-alpha support changed |
| --- | ---: | ---: |
| fill stroke markers | 0 | 0 |
| fill markers stroke | 156 | 0 |
| stroke fill markers | 659 | 0 |
| stroke markers fill | 703 | 0 |
| markers fill stroke | 159 | 0 |
| markers stroke fill | 806 | 0 |

A geometry-only or nonzero-alpha-mask check cannot distinguish these
paint-order choices. This is a synthetic controlled single-renderer
result, not a claim that every such reorder affects a real graphic or
that other renderers have identical antialiasing. The fixture uses no
external resources and only writes temporary SVG/PNG files.

```sh
python -B paint_order_replay.py
python -B -m unittest test_paint_order_witness -v
```

### Static SVG rotation origin: explicit reference box matters

A percentage transform origin is relative to a reference box, not
necessarily the page origin. For an independently known box in the same
user-coordinate system, resolve a static CSS rotation to the numeric
SVG rotation attribute:

```sh
python rotation_origin_witness.py --box 20 20 40 20 --origin-percent 50 50 --angle 90
# {"origin": ["40", "30"], "transform": "rotate(90 40 30)"}
```

This narrow decimal calculator requires an explicit resolved box. It does
not parse CSS, infer fill/stroke/view boxes, implement transform lists,
flatten nested transforms, preserve animated CSS, or mutate an SVG.
Replace only the independently known single static rotation when its
reference box and percentage origin are established.

A 100×100 authored rectangle path (20,20) to (60,40) has a fill-box
center (40,30) and its synthetic root view-box center (50,50). Both
CSS forms claim a 90-degree rotation. Explicit SVG attributes produce
different correct geometric controls:

| Variant | Expected alpha bounds (x0,y0,x1,y1) |
| --- | --- |
| Unrotated | 20,20,60,40 |
| Explicit rotation about fill box | 30,10,50,50 |
| Explicit rotation about view box | 60,20,80,60 |
| Dropped origin (0,0) | outside canvas |

Actual **Inkscape 1.4 (e7c3feb100)** exported both CSS forms unrotated in
this fixture, with 800 and 1600 differing RGBA pixels versus their
explicit attribute controls, respectively. Both explicit attributes
matched the independently calculated bounds. This is an observed
renderer/version limitation, not a claim about all CSS or Inkscape versions.

```sh
python rotation_origin_replay.py
python -m unittest test_rotation_origin_witness -v
python replay_rotation_origin_browser.py
```

The final command is a separate native Chrome raster check of the
same generated fixtures, with a predeclared contract that CSS and its
explicit attribute equivalent have identical RGBA pixels. Its actual
browser result is measured by the required CI step, not assumed from
Inkscape or the offline arithmetic. No user assets are modified.

The [actual hosted Chrome 159.0.8154.58 replay](https://github.com/aevumworks/pathfidelity/actions/runs/51963565467/job/160662101444)
confirmed the CSS fill-box and view-box outputs at the independently
computed bounds (30,10,50,50 and 60,20,80,60). Both CSS variants differed
by **zero RGBA pixels** from their explicit SVG attribute equivalents.
This cross-renderer control isolates the observed Inkscape 1.4 behavior:
the numeric attribute worked in both tested renderers, while CSS
rotation was ignored in the Inkscape fixture. [Actual Chrome observations](observed-rotation-origin.json)
are validated offline by the predeclared verifier.

## Linked image delivery: unchanged SVG, changed rendering

A real Inkscape 1.4 / Pillow 13.0.0 replay generates a 64 × 48 SVG with a local
`xlink:href="assets/tile%20one.png"` image covering 32 × 32 pixels.
We deliver identical SVG bytes to three fresh directories, with the
independently approved PNG, no PNG, or a different same-length PNG.
A fourth control embeds the approved image as a data URI instead.

| Delivery | SVG bytes match reference | Renderer exit | Changed RGBA pixels |
| --- | --- | ---: | ---: |
| Approved linked PNG | Yes | 0 | 0 |
| Missing link | Yes | 0 | 1,024 |
| Same-size substitute PNG (3,172 bytes) | Yes | 0 | 1,024 |
| Embedded approved PNG | No | 0 | 0 |

All three linked cases have the same SHA-256 for the SVG; the
substitution has the same resource file length but a different SHA-256.
Embedded data reproduces the approved raster exactly on this renderer.
Two consecutive runs generated byte-identical [observations](linked-image-observed.json).

```sh
python -m pip install Pillow==13.0.0
python -B linked_image_replay.py
python -B -m unittest test_linked_image_replay -v
```

This is a local synthetic PNG delivery experiment, not a general SVG
resource resolver or browser conformance test. It does not infer what
resource should have been delivered from the candidate itself.
For reproducible delivery, independently freeze the document and its
local image resources (including path and SHA-256), or explicitly choose
and validate an embedded-image export. Do not treat exit 0, SVG digest,
or resource length as proof of raster fidelity.

The companion [PackReceipt direct SVG image manifest review](https://github.com/aevumworks/packreceipt/blob/7226e417aeded7c8e7ef3647b37d1599b8709d8d/examples/SVG-IMAGE-MANIFEST-REVIEW.md) turns this into a scoped delivery check using independently approved SVG and resource receipts, with no URI fetching. Its three new checks ran successfully on Linux and Windows in [hosted CI](https://github.com/aevumworks/packreceipt/actions/runs/51990488563). It verifies recorded file identity, not rendered pixels or general SVG dependencies.

### Inline SVG namespace replay (browser verification)

Two separately optimized assets can retain correct local references
but share an ID when used inline in one HTML document. The actual pinned
SVGO 4.0.0 `cleanupIds` + `prefixIds` capture uses two authored 24×24
gradients. Equal basenames `light/badge.svg`, `dark/badge.svg` produce
`badge_svg__a` for both; distinct basenames `foo.bar.svg`, `foo_bar.svg`
also collide after normalization. Explicit distinct prefixes keep the
definitions and their fill references paired.

```sh
npm install --no-save --ignore-scripts svgo@4.0.0
node capture_svgo_inline_ids.mjs > capture.json
python -m pip install selenium==4.37.0 Pillow==13.0.0
python -B replay_inline_ids_browser.py capture.json
```

The browser gate tests separate `img` renders versus inline rendering,
captures both 24×24 screenshot regions and live document ID counts,
and compares against the original independent images. A swapped-order
collision and an identical repeated instance are separate controls.
The latter may duplicate an ID without changing pixels. A duplicate
ID is a structural observation, not necessarily a visual mismatch.
The first native Chrome 159.0.8154.58 [run](https://github.com/aevumworks/pathfidelity/actions/runs/52040266208)
produced exact standalone controls, and the equal-basename and
normalized-basename inline cases each changed all 576 pixels of the
second region; the explicit namespaces matched both regions. However,
our initial swapped/repeated controls reused reference crops from the
other screen position. The identical repeated control unexpectedly
differed by 132 pixels, so the gate failed. We retain the
[initial observations](inline-ids-initial-observed.json) rather than
discarding the failure. The corrected experimental design renders the
reference asset at each exact target position and records position-only
differences separately, with an additional identical-artwork,
distinct-instance-ID control.

The [corrected run](https://github.com/aevumworks/pathfidelity/actions/runs/52040568720)
used the same Chrome 159.0.8154.58. The diagnostic measured **120 blue
pixels** when comparing the same asset right to left and **132 red
pixels** left to right. These exactly account for the initial control
differences. With position-matched reference crops, all seven standalone
pairs match (0/0 changed pixels); inline results are:

| Actual inline case | Left changed RGB pixels | Right changed RGB pixels | Duplicate ID |
| --- | ---: | ---: | --- |
| Original distinct IDs | 0 | 0 | No |
| Same basename default prefix | 0 | 576 | Yes |
| Normalized basename collision | 0 | 576 | Yes |
| Explicit distinct namespaces | 0 | 0 | No |
| Swapped default-prefix order | 0 | 576 | Yes |
| Identical repeated asset | 0 | 0 | Yes |
| Identical artwork, distinct instance IDs | 0 | 0 | No |

The [corrected observed JSON](inline-ids-observed.json) is a measured
fixture, not a general cross-browser promise. The hosted gate reruns
the actual optimizer and renderer; if Chrome's version is the same,
it also compares the complete observed result. A different version
must satisfy structural/control invariants but is not represented as
an exact replay of the archived version. A source-path-based explicit
namespace avoids the tested basename collision; repeat instances
with distinct definitions still need an appropriate distinct scope.
The capture is limited to simple gradient-fill references, not
arbitrary SVG/CSS/ARIA/JavaScript namespacing or all browser behavior.
See [SVGO cleanupIds guidance](https://svgo.dev/docs/plugins/cleanupIds/)
for the independent-optimization collision warning.

**Try without installing anything:** [download the standalone HTML demo](inline-ids-demo.html)
and open it locally in a browser. Three isolated rows show separate
images, colliding inline identifiers, and explicit namespaces.
The generated page uses the captured SVGs, no scripts or remote assets.
The CI checks the exact generated file and samples the visible colors
in all six swatches in Chrome; this enlarged demo is not the original
24×24 exact-pixel experiment.

### Identical PNG compressed samples can change the rendered SVG image

The [PNG specification](https://www.w3.org/TR/png/) defines separate
colour-space declarations. [This native replay](png_gamma_replay.py)
constructs three invented static PNGs with the same IHDR and exact
compressed IDAT payload: untagged, gAMA 45455 and gAMA 100000.
Pillow's raw RGB decode is identical. Embedded in SVG and drawn on
an sRGB canvas in Chrome 151, the linear declaration changed all four
sample pixels (the RGB 32 grey became RGB 99). Inkscape 1.4 exported
the same four pixels for all three configurations in this run.
This is observed renderer-specific behaviour, not a PNG-conformance,
universal colour-fidelity or monitor-colour claim.

```sh
python -B png_gamma_replay.py
python -B png_gamma_replay.py --inkscape
```

ChromeDriver/Selenium and Pillow are needed for browser replay;
Playwright with `--playwright --browser /path/to/chrome` is an alternative.
The [retained local evidence](observed-png-gamma.json) includes the actual
RGBA samples, raw RGB, selected chunk receipts and the optional native
Inkscape result. The no-dependency receipt can instead compare selected
source declarations:

```sh
python -B png_colour_receipt.py approved.png delivered.png
```

This compares CRC-checked static PNG IHDR, concatenated compressed IDAT,
palette/transparency and selected standard colour chunks (gAMA, cHRM,
sRGB, iCCP, cICP, mDCV, cLLI) by raw payload identity. Exit 0 means those
selected bytes agree, 1 means difference, 2 means unavailable. It
refuses APNG, oversized inputs, malformed chunk boundaries, unknown
critical chunks and duplicate/misplaced selected chunks. It does not
decode arbitrary PNGs, validate embedded colour profiles, establish
pixel equivalence across different compressions, compare ignored
metadata, or assert that equal declarations imply equal display
appearance.

### Real PNG save pipelines: samples preserved, appearance lost

The [Pillow PNG save options](https://pillow.readthedocs.io/en/stable/handbook/image-file-formats.html#png)
include explicit ancillary metadata. [ImageMagick documents](https://imagemagick.org/command-line-options/#strip)
that stripping can remove colour declarations. The
[actual save replay](png_save_gamma_replay.py) starts with the invented
linear PNG above and writes it through real Pillow 13.0.0 and
ImageMagick 7.1.1-43. Their outputs are embedded in SVG and decoded by
native Chrome 151. The [observations](observed-png-save-gamma.json)
distinguish raw sample bytes, compressed IDAT bytes, declared colour
metadata, and actual canvas samples:

| Tested pipeline | Same raw RGB | Same IDAT | Same selected colour declarations | Same Chrome RGBA |
| --- | --- | --- | --- | --- |
| Pillow default save | yes | yes | no | no |
| Pillow explicit gAMA, compression 0 | yes | no | yes | yes |
| ImageMagick PNG24 write | yes | no | no | no |
| ImageMagick PNG24 with strip | yes | no | no | no |

These are the observed settings and fixture, not universal claims about
versions or all images. The explicit metadata control is appropriate
for this deliberately known gamma; do not invent or copy a gamma tag
onto arbitrary image samples without independent approval.

```sh
python -B png_sample_receipt.py approved.png received.png
python -B png_save_gamma_replay.py
python -B png_save_gamma_replay.py --magick magick
```

The new optional Pillow receipt accepts opaque noninterlaced RGB8 PNGs
up to 4096 per axis and four million pixels (same bounded CRC checks as
the chunk receipt). It compares decoded raw RGB identity and selected
colour declaration identity independently of compressed stream identity;
it performs no colour conversion. Exit 0 means the compared samples
and selected declarations agree, 1 means difference, 2 unavailable.
Other metadata, monitor profile, colour-managed pixel identity on
every renderer, and non-RGB8 images are outside the accepted claim.

### Identical SVG delivery can have different appearance in an image context

The [native loopback replay](svg_style_context_replay.py) serves three
fictional 32×32 SVGs to Chrome, each loaded once in an iframe and once
as an HTML image. It records the actual served SVG SHA-256, style
request and every pixel of the native element screenshot (all pixels
must have the expected uniform RGBA). The external stylesheet
is present and reachable in both cases.

| Style declaration | iframe document | image |
| --- | --- | --- |
| External XML stylesheet | red, CSS fetched | blue, no CSS request |
| Inline equivalent | red | red |
| No stylesheet | blue | blue |

In the [six observed cases](observed-svg-style-context.json) Chrome
151.0.7922.34 renders the exact same external-stylesheet SVG differently;
all 1,024 pixels change. Inline and unstyled controls agree. This is
consistent with SVG 2's [processing modes](https://www.w3.org/TR/SVG/latest/conform.html),
which limit external resources in image contexts; it is not a Chrome bug.
Accept a delivered asset in its actual embedding context, rather than
only inspecting its source or opening the SVG in a browser tab.
For this specific static stylesheet, the inline control preserves the
target appearance; this is not general safe CSS inlining guidance.

Run locally with Chrome, ChromeDriver, Pillow and Selenium installed:

```sh
python -B svg_style_context_replay.py
```

The optional `--playwright --browser /path/to/chrome` replay needs
Playwright instead of Selenium. No remote resources, arbitrary SVG
inputs, disabled browser security or private files are needed.

## A clip hole can disappear while every path coordinate stays unchanged

Clipping is not fill painting. [SVG 1.1's clip-rule definition](https://www.w3.org/TR/SVG11/masking.html#ClipRuleProperty)
applies the rule to the graphics that define the clip, not the
referencing element. In an original 100 × 100 SVG fixture, two nested
same-direction square rings form the sole clipping child; the target
is one opaque full-viewport rectangle.

| Explicit declaration | Continuous clip area | Nontransparent pixels (Inkscape 1.4) |
| --- | ---: | ---: |
| Child clip-rule=evenodd | 5500 | 5500 |
| Same child rule, identical control | 5500 | 5500 |
| Child fill-rule=evenodd instead | 6400 | 6400 |
| clip-rule=evenodd only on referencing rectangle | 6400 | 6400 |
| No clip-rule | 6400 | 6400 |

All clip paths have the exact same directed coordinates, target fill and
viewport. Both actual native render and exact-rational contour witness
find the 900-area/pixel hole loss. The separate
[read-only SVG receipt](clip_rule_receipt.py) checks this explicit child
rule and the referenced geometry without running the SVG:

```sh
python -B clip_rule_receipt.py approved.svg received.svg --require-approved-sha256 "$APPROVED_SHA256"
python -B -m unittest test_clip_rule_receipt -v
```

The input must be a single local userSpaceOnUse clip definition with
one closed straight-line path of individually simple non-touching rings
inside an identity viewport, and one opaque full-viewport rectangular
target directly referencing it. It compares directed boundaries, explicit
clip-child rule, viewport, fill and exact continuous clipped area; a
renamed but correctly referenced clip ID is fine. Exit 0 matches, 1
differs, 2 unavailable. No inherited parent clip rules, transformed
children, CSS, external resources, masks, multiple children, path curves
or general raster equivalence are inferred. Both artifacts are
read-only and the optional approved-file pin compares exact bytes.

### Merging separate clip children is not the same as changing one fill rule

The [SVG clipping specification](https://www.w3.org/TR/SVG11/masking.html#ClipPathElement)
combines separate clipping children by union. Merging their outlines
into a compound path can instead apply a winding or parity rule across
the outlines. Two overlapping rectangular clip children with unchanged
coordinates make this distinction observable.

| Actual Inkscape rendering at 100 × 100 | Clipped area / nontransparent pixels |
| --- | ---: |
| Separate path children, same direction | 4600 |
| Separate rectangle children | 4600 |
| Separate path children, opposite directions | 4600 |
| Merged path, same direction and nonzero | 4600 |
| Merged path, evenodd | 3700 |
| Merged path, opposite directions and nonzero | 3700 |

The overlap is 900 square units. The two merged negative controls
discard exactly those 900 previously visible pixels. A separate
translation control retains identical area but moves 70 units in and
70 units out, which an area-only comparison misses.

The [rectangular clip-coverage receipt](clip_union_receipt.py) evaluates
the exact rational rectangular arrangement and the union of each
child's interpreted shape. It independently compares covered regions
and reports continuous removed and added area, not merely total area.

```sh
python -B clip_union_receipt.py approved.svg received.svg --require-approved-sha256 "$APPROVED_SHA256"
python -B -m unittest test_clip_union_receipt -v
```

The bounded scope is one explicit user-space clip with up to 32
axis-aligned rectangles (rectangle elements or four-corner closed
linear path rings), within an identity viewport over an opaque
full-viewport rectangle. Child rules are explicit/default nonzero
or evenodd; inherited rules, transforms, CSS, other shapes and
external resources are unavailable. The command is read-only, checks
exact geometry coverage rather than renderer antialiasing and returns
0 for match, 1 for difference, 2 when unavailable. The test suite
also compares 64 arrangements to an independent integer-cell oracle.

#### See the changed region, not just a number

The same receipt optionally creates a standalone SVG overlay of the exact
rectangular difference. Teal shows the common region, red the removed
region and blue the added region. It embeds only newly generated geometry
and fixed text, never the original SVG's XML, styling, links or scripts.

![Exact clip coverage report: common teal, lost overlap red](examples/clip-coverage-diff.svg)

Download the invented [approved clip](examples/clip-coverage-approved.svg)
and [merged candidate](examples/clip-coverage-candidate.svg) to try it:

```sh
python -B clip_union_receipt.py examples/clip-coverage-approved.svg examples/clip-coverage-candidate.svg --diff-svg report.svg
```

The exit code is 1 because the exact approved coverage differs, but the
report is still written. The output must be a new .svg path; existing
files (including either input) are never overwritten. The original
JSON receipt remains unchanged. The image is a continuous geometric
difference, not the source artwork or a perceptual renderer comparison.
An equal-area translation also reveals both loss and gain: real Inkscape
rendering of the generated overlay counts 70 red and 70 blue pixels.

## Percentage dash lengths depend on the nested viewport

A horizontal path can retain the same continuous geometry, stroke width,
outer canvas and coordinates after an SVG viewport changes. Yet percentage
dash lengths are relative to the normalized diagonal of the current viewport,
not the path length. The [SVG stroke-dashing specification](https://www.w3.org/TR/SVG2/painting.html#StrokeDashing)
defines this percentage basis. The new exact local receipt compares the
resolved dash and gap, offset and painted intervals:

```sh
python -B viewport_dash_receipt.py approved.svg delivered.svg
```

One synthetic 80-unit black horizontal path with a 4-unit butt stroke was
rendered in actual Inkscape 1.4 at an unchanged 160 × 160 root size. The
reference nested viewport is 100 × 100, dash/gap 10% and offset 0.

| Delivery | Resolved dash/gap | Removed/added centerline length | Differing RGBA pixels |
| --- | --- | --- | ---: |
| 140 × 20 viewport, same percentages | 10/10 | 0/0 | 0 |
| 140 × 140 viewport, same percentages | 14/14 | 16/18 | 136 |
| 140 × 140, absolute 10/10 | 10/10 | 0/0 | 0 |
| 100 × 100, offset 5% | 10/10 | 20/20 | 160 |
| 140 × 140, absolute 10/10 and offset 5 | 10/10 | 20/20 | 160 |
| Full-period offset | 10/10 | 0/0 | 0 |

The 140 × 20 viewport has the same normalized diagonal as 100 × 100.
The five-unit phase shift changes placement with the same total painted
length. Both an equivalent absolute declaration and an equivalent
percentage basis are accepted. Two offset representations render the
same full raster despite different viewport and declaration syntax.

The scope is deliberately exact and narrow: one root canvas, one nested
literal viewport (no viewBox, transforms, CSS or inherited paint), one
canonical increasing horizontal M/H path, black opaque butt stroke,
two positive dash/gap lengths, signed offset, no clipping. Percentage
resolution requires an exactly rational normalized diagonal; otherwise
the receipt returns 2 (unavailable). It compares 1-D visible stroke
intervals only, not arbitrary SVG or raster equivalence. The actual
native replay independently checks each fully painted column and every
differing RGBA pixel on these integer-coordinate fixtures.

```sh
python -B -m unittest test_viewport_dash_receipt -v
```

### Highlight exactly what moved

A phase change can preserve *total* painted length while moving half the
dashes. Generate a standalone geometric overlay:

```sh
python -B viewport_dash_receipt.py examples/viewport-dash-approved.svg examples/viewport-dash-candidate.svg --diff-svg report.svg
```

[Approved fixture](examples/viewport-dash-approved.svg) ·
[Shifted candidate](examples/viewport-dash-candidate.svg) ·
[Exact overlay](examples/viewport-dash-diff.svg)

Teal is common coverage; red is removed; blue is added. No original SVG
XML, scripts or styles are embedded. The overlay uses exact finite decimal
coordinates on the original canvas, even for fractional dash lengths.
The command retains its JSON and exit status (0 matching, 1 different,
2 unavailable). It requires a new SVG output path and never overwrites
either input or an existing report.

In the example, 20 units are removed and 20 added: a 4-unit stroke
therefore changes 160 pixels in the integer-coordinate Inkscape replay.
The native tests render overlays for all seven fixtures and verify every
visible RGBA pixel and transparent location against the independent
approved/delivered raster masks (invisible RGB is ignored).
This is a scoped continuous-geometry diagnostic, not arbitrary SVG
rendering equivalence.

### SVG grayscale mask-mode qualification

[Mask sample review](MASK-SAMPLE-REVIEW.md): native Inkscape 1.4 rendered 8 of 30 interior alpha samples differently from the declared-mode reference.

### Filter color space and component transfer

[Inkscape interior-pixel replay](FILTER-SAMPLE-REVIEW.md): 40 native
samples; explicit filter/primitive color-space selection changes
pixels, and six local linear samples exceed the fixed analytic
two-level tolerance.

[Exact shaped font mask receipt](FONT-RASTER-RECEIPT.md): equal outlines and advances can still render different text.

[SVG text-alternative reference receipt](SVG-ARIA-REFERENCE-REVIEW.md): actual SVGO 4.1.0 optimizer and Inkscape raster controls distinguish identical pixels from lost explicit ARIA references and roles. Static declarations only; browser AX was not observed.

[Constant grayscale intensity](CONSTANT-INTENSITY-RECEIPT.md) · verify actual 8/16-bit PNG levels independently of conversion status; saturating adapter for constant code values.

- [Active triangle bounds receipt](ACTIVE-MESH-BOUNDS.md): exact selected-vertex affine geometry extent rather than full allocated mesh, independently tested against actual Three.js CPU bounds.

- [Camera-clipped picking](CLIPPED-PICK-RECEIPT.md): finite near-to-far mesh ray and independent ordered selection receipt.

[SVG CSS state receipt](SVG-CSS-STATE-RECEIPT.md) compares captured viewport and hover colors with actual browser pixels; modern nesting and range syntax can be lost during minification.

- [Exact PowerPoint polygon delivery](PPTX-POLYGON-RECEIPT.md): create and verify slide-space integer EMU vertices without rounding or coordinate-unit ambiguity.

- [Editable SVG polygon layers in PowerPoint](SVG-PPTX-POLYGON.md): exact centered vector conversion, independent geometry and color review, actual downloadable PPTX example.
