# Preserve a mask when flattening supported SVG paths

Path geometry can be exact while rendering changes. An explicitly
user-space mask has two pieces that must remain aligned with the target:
its rectangular mask region, and the coordinate system of its contents.
The exact restricted mapping uses the target's composed affine matrix
`T` for both. Map the four region corners and take their x/y extrema;
wrap the original mask content in a group with transform `T`.

This implementation accepts only explicit decimal region coordinates,
positive extents, `maskUnits="userSpaceOnUse"` and
`maskContentUnits="userSpaceOnUse"`, and supported closed linear paths.
It refuses shear or other transforms that would make the region
non-axis-aligned: replacing a parallelogram with its bounding rectangle
would not preserve exact clipping. Diagonal scales, reflections, quarter
turns and translations remain supported.

```sh
python mask_map.py 'M20 20L80 20L80 80L20 80Z' --transform 'rotate(90 50 50)' --region 12 12 84 84
python mask_transform_replay.py
python -m unittest test_mask_map -v
```

Apply the returned `mask_region` to a dedicated mask and wrap its existing
children with `mask_content_group_transform`. Do not rewrite a shared
mask definition used by unrelated elements.

Inkscape 1.4, 120×120 authored SVG fixtures, explicit white/black/gray
mask rectangles: flattening only the path changed these RGBA pixel counts.
Mapping the region and mask contents gave exact agreement in each fixture.

| Transform | Naive changed RGBA pixels | Mapped |
|---|---:|---:|
| Translation | 1038 | 0 |
| Quarter turn | 1698 | 0 |
| Uniform scale | 2338 | 0 |
| Reflection | 1848 | 0 |

The independently rendered solid-fill controls also had zero differences;
the naive masked cases changed alpha. This is a native Inkscape fixture
result, not a general SVG equivalence proof or browser result. CSS,
percentage or object-bounding-box units, inherited/shared resources,
filters, animation and other effects are outside this scope.

An additional smaller-region control (30,25,40,35) under translation
showed zero differences when mapping content alone and when mapping both
region and content in this Inkscape build. Thus these raster results do
not independently establish region-clipping behavior. The exact rectangle
mapping is a separate geometric result, and refusing shear prevents
claiming that an axis-aligned bounding box is the same mapped region.
