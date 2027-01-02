# Exact slide-space polygon delivery

[python-pptx #1156](https://github.com/scanny/python-pptx/issues/1156)
reports distorted freeforms. The public
[build_freeform contract](https://python-pptx.readthedocs.io/en/latest/api/shapes.html#pptx.shapes.shapetree.SlideShapes.build_freeform)
describes rounded **local** coordinates. Passing fractional inches as
local units and then mixing absolute starts with relative endpoints does
not represent the requested polygon. This is a coordinate-contract
mistake, not proof of a library regression.

Actual 0.6.22 and 1.0.2 each saved 12 PPTX files (four shapes, three
input strategies). An independent ZIP/XML reader reconstructs each
vertex using the stored offset, extent and path coordinate extent, with
exact rational arithmetic.

| Strategy | 0.6.22 exact | 1.0.2 exact |
|---|---:|---:|
| Mixed relative fractional inches | 0/4 | 0/4 |
| Absolute fractional inches at one local unit per inch | 1/4 | 1/4 |
| Absolute integer EMU at scale 1 | 4/4 | 4/4 |

The last path preserves even sub-inch coordinates because all vertices
share the same integer slide coordinate system.

## Create a verified new single-slide PowerPoint

The approved plan gives ordered absolute integer EMU vertices (914400
EMU per inch), an explicit shape name and the package slide member
number (slide1.xml here; not presentation ordering). The generator
uses python-pptx, independently verifies the in-memory candidate,
creates the output exclusively, then verifies the written file.

```sh
python -B pptx_polygon_native.py --plan pptx-polygon-demo/plan.json --output polygon.pptx --plan-sha256 135d58d334cfc848b66acd92f6b211114210d95389ed0bd2c7ceac72396124a0
python -S -B pptx_polygon_receipt.py pptx-polygon-demo/plan.json polygon.pptx --plan-sha256 135d58d334cfc848b66acd92f6b211114210d95389ed0bd2c7ceac72396124a0
```

The receipt uses Python's standard library only: exit 0 exact, 1
different, 2 invalid or unavailable. It checks ordered straight
vertices and closure, not visual raster output, styling, rotation,
group placement, other slide members or arbitrary DrawingML paths.
A target must be individually named, top-level, single closed
straight contour with positive extents. The writer only creates a
new single-slide file and refuses existing destinations.

For native experiments, run `python -B pptx_polygon_native.py`
with either pinned release. Captures preserve reconstructed coordinates.
