# Fractional raster placement needs an explicit rounding policy

[ImageMagick #9236](https://github.com/ImageMagick/ImageMagick/issues/9236)
reports fractional offsets being truncated rather than rounded.
Actual local ImageMagick 7.1.1-43 drew a one-pixel synthetic marker on an
11×11 raster under 36 signed decimal X/Y pairs. Independent inspection
of the actual PPM bytes agreed with toward-zero in all 36 cases, but
only 4 agreed with the separately declared nearest-away policy. Explicit
integer placement controls for both declared policies passed all 72.
This is a policy discrepancy, not a claim about every version or crop.

The read-only marker receipt takes a pinned plan with an odd square size,
explicit decimal strings and selected rounding policy (`nearest-away`:
nearest integer, halves away from zero; `toward-zero`: truncate).
It expects a plain P3 8-bit PPM synthetic diagnostic, black except for
exactly one white marker. Output compares actual pixel coordinates rather
than metadata or a reported geometry. No arbitrary image, crop or
real-world measurement claim.

The included PPM files are actual captures from the local producer:

```sh
python -S -B raster_offset_receipt.py examples/raster-offset/plan.json ebb9e630f14cedcaf31ca5524c90514840a02bd4d18551cfc7e88ff19d848569 examples/raster-offset/fractional.ppm
python -S -B raster_offset_receipt.py examples/raster-offset/plan.json ebb9e630f14cedcaf31ca5524c90514840a02bd4d18551cfc7e88ff19d848569 examples/raster-offset/explicit.ppm
```

Exit 1 then 0. Exit 2 is unavailable or invalid evidence. The inputs remain
unchanged. Reproduce with the native executable:

```sh
python -B raster_offset_native.py --magick magick
python -S -B -m unittest test_raster_offset_receipt
```

The local capture is `raster-offset-71143.json`. The offline CI checks
the independent receipt and included actual captures, not installation
of a different ImageMagick release.
