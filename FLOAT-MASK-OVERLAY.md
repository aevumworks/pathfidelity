# Exact float raster overlay

[Pillow #11229](https://github.com/python-pillow/Pillow/issues/11229) reports absent wide outlines on float images. On ordinary invented 48 × 48 F32 rasters with a constant 0.25 initial value, actual Pillow 12.2.0 and 13.0.0 each executed 18 combinations of polygon, regular polygon and rectangle; widths 1–3, inks −2.5 and 7.25. Eight direct native draws per version dropped the entire expected outline, a total of 1,774 intended changed pixels per version. Every mask-based replacement preserved all nonmask values and matched expected painted bits in actual saved float TIFFs. The independent reference is the binary L-mode outline mask, not a vector-geometry oracle.

Supply an independently approved source F TIFF and binary L PNG mask (0/255), a finite ink value, and delivered F TIFF:

```sh
python -B float_mask_overlay.py source.tif mask.png delivered.tif --ink 7.25 --require-source-sha256 SOURCE_SHA256 --require-mask-sha256 MASK_SHA256
```

Exit 0 exact masked replacement, 1 mismatch, 2 unavailable. Every unchanged pixel must match its decoded float32 bits (including signed zero); every mask pixel must match the explicit finite ink rounded to float32. Single aligned images only, 16M pixels and 64 MiB each. No geometry reconstruction, scanning, calibration, physical measurement or anti-aliased masks. Use `apply_mask(source,mask,ink)` on local Pillow images to generate a separately verified copy without changing the source.

```sh
python -B float_mask_overlay_native.py
python -S -B -m unittest test_float_mask_overlay
python -B -m unittest test_float_mask_overlay
```

## Multiple overlapping layers

A successful per-layer draw does not prove the final raster's overlap order.
For actual local TIFF/PNG files use the read-only stack verifier:

```sh
python -B float_mask_overlay_stack.py source.tif SOURCE_SHA256 delivered.tif \
  --layer bottom.png BOTTOM_SHA256 -2.5 \
  --layer middle.png MIDDLE_SHA256 7.25 \
  --layer top.png TOP_SHA256 -0.0
```

Layer order is independently approved, bottom to top. The verifier checks each
mask digest and records the final owner of every pixel (index 0 is background).
It verifies final float32 bits, including negative zero, and reports mismatch
counts by final owner. Empty masks are permitted in this ordered plan. Bounds:
1 million pixels, at most 32 binary masks, single aligned images. The caller
must supply the complete approved order; no inference of drawing geometry,
alpha blending, metadata identity, or producer execution history.
The tests use 160 seeded independent overlays plus actual TIFF/PNG files with
reversed overlap order, omitted layer and altered untouched signed zero.
