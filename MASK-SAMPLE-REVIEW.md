# Does the renderer honor alpha-only SVG masks?

The same grayscale SVG mask and target path can mean different things:
luminance mode combines brightness and opacity; alpha mode uses opacity
alone. See [CSS Masking Level 1](https://www.w3.org/TR/css-masking/#the-mask-type).

For a single interior sRGB grayscale patch over opaque target paint, no
overlap, edges, transforms, or filters, the reference computes an 8-bit
alpha value with round-half-up and accepts a one-level quantization
difference. It requires a resolved mode, not a guessed CSS cascade.

Native Inkscape 1.4 (e7c3feb100) exported 30 samples: opaque and half-opacity
black, gray 128 and white in five declarations.

| Declaration | Opaque alpha (black/gray/white) | Half opacity | Matched |
|---|---|---|---|
| Default | 0/128/255 | 0/64/128 | 6/6 |
| Luminance attribute | 0/128/255 | 0/64/128 | 6/6 |
| Luminance style | 0/128/255 | 0/64/128 | 6/6 |
| Alpha attribute | 0/128/255 | 0/64/128 | 2/6 |
| Alpha style | 0/128/255 | 0/64/128 | 2/6 |

For the last two rows the independently expected values are 255/255/255
and 128/128/128. Both declarations rendered like luminance in this
particular build. This is a limited native qualification report, not
a claim about all versions, browser behavior or arbitrary CSS masking.

```sh
python -S -B -m unittest test_mask_sample_receipt
python -B mask_sample_replay.py  # Inkscape + Pillow
```

Integrators can import `review(gray, opacity, mode, observed)` without
installing Pillow or Inkscape. The raster capture is a separate evidence
producer; retain the independently approved mode and patch coordinate.
