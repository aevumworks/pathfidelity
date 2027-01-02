# Exact raster crop delivery, not just output dimensions

The [marker study](RASTER-OFFSET-RECEIPT.md) tests placement under explicitly
declared offset rounding. This follow-on checks actual rectangular color
content. Actual ImageMagick 7.1.1-43 cropped a coordinate-coded 12×12 P3
source in 27 decimal geometry cases (three size pairs, nine X/Y pairs).
All 27 matched the declared nearest-away size and toward-zero offset
policy, while 24 missed the nearest-away offset plan, changing 416
intended RGB pixels despite matching dimensions. All 54 explicit integral
crop controls passed the separate row-slicing comparison.

The read-only receiver accepts actual plain 8-bit P3 images up to 512×512,
with separately pinned source and plan. It checks an in-bounds rectangular
crop, no scaling, resampling, color conversion, or physical measurement.
Both size and offset rounding policies are explicit; coordinates are
nonnegative decimal strings. The included synthetic files are real
native outputs, with origin encoded in source RGB values.

```sh
python -S -B raster_crop_receipt.py examples/raster-crop/plan.json b8a56585aeff9f014ddbcd353683ec32d6f5c83712b6b7a11de7969863ade1f0 examples/raster-crop/source.ppm 52beb21ad4f0dc5fc1b4dd2877add279af4e3d8894446ebad9860d428bc91a5b examples/raster-crop/fractional.ppm
python -S -B raster_crop_receipt.py examples/raster-crop/plan.json b8a56585aeff9f014ddbcd353683ec32d6f5c83712b6b7a11de7969863ade1f0 examples/raster-crop/source.ppm 52beb21ad4f0dc5fc1b4dd2877add279af4e3d8894446ebad9860d428bc91a5b examples/raster-crop/explicit.ppm
```

Exit 1 then 0; 2 if evidence is invalid/unavailable. Check actual pixels,
not a claimed crop offset, page geometry, or metadata. For a native run:

```sh
python -B raster_crop_native.py
python -S -B -m unittest test_raster_crop_receipt
```

The recorded native output is `raster-crop-71143.json`. Offline CI checks
the actual included files, not a new installation of ImageMagick.

## Produce and verify a new RGB PNG

For actual local PNG images, the optional Pillow adapter uses the same
explicit geometry plan and accepts only a single 8-bit truecolor RGB PNG
without transparency (at most 512×512). It decodes RGB pixels, computes
explicit integral bounds, crops with Pillow, then independently verifies
the candidate and the newly written file against source row slices.
It creates a new output exclusively; existing files are never replaced.
A failed write may leave a partial file, which must not be accepted
without the independent check. Source and plan SHA256 pins are mandatory.

```sh
python -B raster_crop_png.py produce plan.json PLAN_SHA source.png SOURCE_SHA new.png
python -B raster_crop_png.py accept plan.json PLAN_SHA source.png SOURCE_SHA new.png
```

The check is exact decoded RGB pixel identity, not file-byte identity,
metadata, ICC interpretation, transparency, visual equivalence, or
resampling. The native test uses real synthetic PNG files and compares
the intended crop with a same-size shifted crop, rejects a wrong pin
and existing destination, and confirms source bytes unchanged. Both
Pillow 12.2.0 and 13.0.0 are tested.
