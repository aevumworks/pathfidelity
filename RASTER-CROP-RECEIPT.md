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
