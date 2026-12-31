# Raw overlay alpha and color acceptance

A premultiplied BGRA overlay has a separate opacity plane and color
channels scaled by that opacity. A straight-alpha export can retain
perfect alpha yet still deliver incorrect premultiplied colors.
[ImageMagick #9224](https://github.com/ImageMagick/ImageMagick/issues/9224)
reports an alpha regression in newer versions. Our available native
version (7.1.1-43 Q16) predates that report, so this is a baseline
experiment, not a reproduction of that regression.

Actual local ImageMagick export of 65,536 synthetic pixels, covering
every 8-bit channel/alpha pair with nonidentical RGB channels:

- Associate + floor reference: zero alpha and RGB discrepancies.
- Associate + nearest reference: 64,078 pixels differed in RGB by
  at most 1, alpha intact.
- Straight-alpha export: 65,280 RGB mismatches, alpha intact.
- Deliberate opaque-output negative control: 65,280 alpha mismatches
  with associated RGB unchanged.

The receiver checks channels separately and allows the reviewer to
select floor or nearest explicitly; it never guesses the intended
conversion from output. The capture includes a small real raw
sample in addition to the full grid summary. The test replays the
sample and exercises the exact integer grid, without a native
ImageMagick install.

```sh
python -S -B -m unittest test_raw_bgra_receipt
# Optional actual native replay (your installed magick):
python -B raw_bgra_replay.py
```

For trusted contiguous RGBA8 source and BGRA8 destination bytes:
```sh
python -S -B raw_bgra_receipt.py source.rgba delivered.bgra --width 128 --height 128 --rounding floor --require-source-sha256 APPROVED_SOURCE_SHA256
```

Dimensions are explicitly supplied, no row padding, color-space
conversion, compression, display compositing, hardware or MPV playback
claim. Exit 0 exact match, 1 mismatch, 2 unavailable. Files read only.
