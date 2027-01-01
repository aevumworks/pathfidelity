# Independent rectangle masks for float raster delivery

The existing [exact float mask overlay](FLOAT-MASK-OVERLAY.md)
accepts a binary mask approved independently of the drawing.
To avoid requiring another rasterizer for a simple rectangle,
this tool creates an exact binary PNG using integer row spans.
The geometry is explicit: inclusive integer pixel corners,
inward outline width, no antialiasing, no subpixel or transformed
coordinates, no arbitrary polygon, and no outside-image clipping.

Example plan:

```json
{"size":[16,16],"box":[2,3,12,10],"width":2}
```

```sh
python -S -B rectangle_mask_plan.py plan.json mask.png
```

It returns the selected pixel count and PNG SHA-256, never
overwrites an existing file, and does not require Pillow.
Use the mask and hash with the existing float TIFF review.
A given mask plan is not evidence of user-approved geometry;
approve its coordinates before producing the image.

This extends [Pillow #11229](https://github.com/python-pillow/Pillow/issues/11229)
with an analytic integer-rectangle reference rather than relying
on a second native drawing path. Actual Pillow 12.0.0 and 13.0.0
each ran 48 ordinary float32 draws (three boxes, four widths,
two finite fractional inks, polygon and rectangle).
18 wide-polygon draws lost all 1,572 expected pixels in each
version; no non-mask pixels differed. Native L-mode masks agreed
with every integer plan, all 48 explicit mask replacements passed
exact saved TIFF acceptance per version.

This is a bounded raster operation (at most 4M pixels), not an
arbitrary vector rasterizer or a physical measurement.
Native replay: `python -B rectangle_mask_native.py`.
[12.0.0](rectangle-mask-1200-observed.json) ·
[13.0.0](rectangle-mask-1300-observed.json).
