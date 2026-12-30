# Group opacity cannot always be distributed to children

The [SVG 2 rendering model](https://www.w3.org/TR/SVG2/render.html)
distinguishes compositing a group from applying opacity to its
individual objects. Retaining exact path geometry alone is not
a sufficient guarantee of identical raster output.

## Actual renderer experiment

Five authored transparent 110×110 SVGs contain two red 40×40
axis-aligned fill rectangles. Each has an original version with
`<g opacity=".5">` and a candidate with the same rectangles individually
given opacity .5. No geometry, colors or paint ordering change.
Actual Inkscape 1.4 exports RGBA at the native size. Compare every
pixel, independently of the geometry calculation:

| Rectangle relationship | Interior overlap px² | Shared raster unit cells | Changed RGBA pixels |
| --- | ---: | ---: | ---: |
| Integer aligned overlap | 400 | 400 | 400 |
| Disjoint with substantial gap | 0 | 0 | 0 |
| Touch on integer pixel boundary | 0 | 0 | 0 |
| Touch on half-pixel boundary | 0 | 40 | 40 |
| Positive 0.1 px gap across a pixel interior | 0 | 40 | 40 |

The binary nonzero-alpha masks remain identical in all five cases.
Even strictly separated geometry can cover portions of the same
raster pixel; in this renderer the composition of that pixel changes.
This is a controlled compositing/antialias observation, not a claim
that Inkscape or an arbitrary optimizer has a defect.

```sh
python opacity_group_replay.py
python -m unittest test_opacity_group_replay -v
```

## Inspect potential shared raster-cell support before flattening

```sh
python opacity_pixel_support.py --rect 10.5 10 50.5 50 --rect 50.6 10 90.6 50
```

The command accepts 2–128 explicitly supplied rectangles in a common
**output-pixel** coordinate system; the four numbers are x0, y0, x1, y1.
It compares exact rational interiors and the integer cells potentially
covered by both rectangles. Exit 1 reports shared unit cells for review
(the example above reports 40 with zero geometric interior area);
exit 0 means no shared cells under this narrow model; exit 2 means
unsupported input. It does not parse SVG, infer opacity, apply transforms,
simulate pixel filtering, assess clipping, or certify that a rewrite is
safe. It does not modify files. Actual render comparison is still needed
when doing an appearance-preserving rewrite at a particular size.

## Exact footprint reuse

The integer raster footprint of each rectangle is now calculated once.
The pair report still uses the exact rational interior area and original
input-pair order, including zero-area interior contact. A separate unit
cell set oracle enumerates overlapping cells on small coordinate grids
for 20 generated rectangle sets, up to 128 rectangles each.

Local CPython 3.12 medians of five comparisons of 128 rectangles against
b9c234b (all complete reports identical): spatially separated 24.43→9.51 ms,
mixed 26.52→13.67 ms, dense 105.59→83.91 ms. These are geometry-witness
timings, not renderer performance. The actual five-case Inkscape 1.4
experiment also still passes.
