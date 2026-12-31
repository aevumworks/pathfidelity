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

## Produce a verified overlay without a native dependency

Once the independently approved rounding policy is known, the
standalone converter can produce the packed output directly:

```sh
python -S -B raw_bgra_convert.py source.rgba overlay.bgra --width 128 --height 128 --rounding floor --require-source-sha256 APPROVED_SOURCE_SHA256
```

The converter processes constant-alpha blocks using a byte lookup
table; mixed-alpha blocks use the same exact integer table per pixel.
An independent receipt validates the complete result before publication.
The staged output is fsynced, checked and linked into the requested
destination without replacing any existing file. Filesystems without
hard-link support fail rather than substituting an overwrite. This
does not require MPV or ImageMagick and does not infer color space
or padding.

```sh
python -S -B -m unittest test_raw_bgra_convert test_raw_bgra_receipt
python -S -B benchmark_raw_bgra_convert.py
```

The benchmark compares complete bytes with a scalar reference in
three alternating runs. On a local one-million-pixel synthetic
uniform-region image, conversion alone was about 18× faster; the
983,040-pixel mixed grid was about 7× faster using smaller uniform
subblocks, and the 500,000-pixel random-alpha image was about 5%
slower than the scalar reference. Those are local
observations, not hardware guarantees or whole-publication speed.
