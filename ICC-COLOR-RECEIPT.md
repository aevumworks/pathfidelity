# ICC color-managed delivery receipt: assign is not convert

The same stored RGB channels can produce different target-space values when
a wide-gamut image is mislabeled. Conversely a proper color conversion changes
stored RGB values while preserving the chosen target-space result. This
read-only comparison is intended for trusted, local, single-frame 8-bit RGB
PNGs with embedded ICC profiles.

```sh
python -B icc_color_receipt.py approved.png candidate.png \
  --target-profile examples/icc-profiles/sRGB-v4.icc \
  --require-approved-sha256 APPROVED_SHA256 \
  --require-profile-sha256 c56e1685d888f5edb92fe07f2750f387f8fe8e91b32ff8fb0b56bfbbb9458353 \
  --max-channel-error 1
```

Requires Pillow with ImageCms (LittleCMS). It transforms both images into the
explicitly pinned RGB comparison profile with relative colorimetric intent,
compares every channel, and reports maximum channel deviation, rational mean
absolute channel deviation, changed pixels and pixels beyond the explicitly
chosen code-value tolerance. Wrong pins, missing embedded profiles, unsupported
formats or insufficient evidence are unavailable (exit 2); mismatch is 1,
match is 0. No automatic assumption of sRGB. The reference and candidate files
are never rewritten. Size and profile budgets are enforced on trusted local
inputs; no alpha, animated, HDR or non-RGB images.

This is target-space 8-bit code comparison, **not** a color difference in
perceptual units, monitor measurement or proof that out-of-gamut colors survive
clipping. Tolerance 1 is a deliberately declared demonstration value, not a
universal production tolerance.

## Actual native conversion and independent matrix check

![Largest measured channel-code differences for the six invented grids](examples/icc-profiles/swatches.svg)

The source figure chooses the largest observed difference in each entire grid (ties use the first pixel, or mid-grid for the neutral control). [Selected pixel records](examples/icc-profiles/swatches.json). Rebuild or verify with `python -B icc_color_swatches.py --check`; it recalculates the chosen samples from the pinned profiles and actual native transform. Rendered locally using Inkscape; the twelve center swatch pixels exactly matched their recorded sRGB codes. This illustration is not a claim about average or perceptual error.

The [two CC0 fixture profiles](examples/icc-profiles/README.md) are pinned.
Six invented 64×64 color grids: full RGB cube, warm, cool, midtones, near
black, and neutral. Pillow 13.0.0 and ImageCms transform to sRGB, and a
separate simple D65 matrix / transfer-function / clipping calculation uses
the mathematical color space definition (not a CMS call). Across 24,576
pixels the maximum channel deviation between the analytical clipped model
and native transform is 1 code value. This calculation is not CSS perceptual
gamut mapping.

26 actual CLI checks: 6 unchanged-profile and 6 correctly converted images,
5 colored grids relabeled without conversion (all reject), 1 neutral relabel
(matches), 6 untagged candidates and 2 wrong-pin controls (all unavailable).
The rejected relabels have maximum channel deltas 115, 80, 115, 90 and 23;
the neutral control has zero. The numeric pixels in the relabeled candidates
remain exactly the original RGB values, yet the managed result changes.
The optional local ImageMagick 7.1.1-43 Q16 with LCMS delegate also agreed
within one code value across all six grids (same CMS family, distinct
frontend, not an independent color-management engine).

```sh
python -m pip install Pillow==13.0.0
python -B icc_color_replay.py
# Optional second frontend, if already installed:
python -B icc_color_replay.py /path/to/magick
```

[Observed native results](icc-color-observed.json). Sources:
[Pillow ImageCms](https://pillow.readthedocs.io/en/stable/reference/ImageCms.html),
[CSS Color Level 4 sample color-space matrices](https://www.w3.org/TR/css-color-4/#color-conversion-code).
