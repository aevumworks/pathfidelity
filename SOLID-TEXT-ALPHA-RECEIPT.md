# Solid text: prevent dark anti-aliased edges in transparent PNGs

Motivation: [Pillow #11230](https://github.com/python-pillow/Pillow/issues/11230). Render monochrome default-font labels into an isolated coverage plane and into transparent RGBA, with opaque flat paint. Actual Pillow 12.2.0 and 13.0.0 each rendered 36 combinations: 3 font sizes, 2 invented labels, 3 paint colors, both embedded-color settings. All 18 nonembedded controls match coverage and paint; all 18 embedded-color outputs have wrong visible edge color (4,596 darkened edge pixels summed per version) while every alpha sample remains correct. All 72 generated straight-alpha controls passed the independent receipt. This is a monochrome default-font study, not a claim about all color fonts, text shaping, or layered backgrounds.

Given independently approved single-channel 8-bit PNG coverage and explicit solid RGB, inspect the delivered straight-alpha RGBA:

```sh
python -B solid_text_alpha_receipt.py coverage.png title.png --rgb 35 150 240 --require-mask-sha256 APPROVED_MASK_SHA256
```

0 match, 1 mismatch, 2 unavailable. Invisible RGB is ignored, alpha must match on every pixel, and visible straight RGB must equal the opaque ink color. Single aligned PNGs only, 16M pixels / 32 MiB input. No font recognition, color management, animation, premultiplied delivery or arbitrary multicolor graphics.

To produce a correct transparent title layer directly from approved coverage:

```sh
python -B solid_text_alpha_export.py coverage.png --rgb 35 150 240 --require-mask-sha256 APPROVED_MASK_SHA256 --out title.png
```

The output is independently rechecked before a staged, flushed file is linked into the requested location without replacing an existing file. This requires a compatible local hard-link filesystem. Source file never modified. It is intentionally not a general embedded-color-font repair.

`python -B solid_text_alpha_native.py` replays native controls. `python -S -B -m unittest test_solid_text_alpha_receipt` checks raw coverage without external dependencies; install Pillow to test PNG delivery too.

## Try real native and corrected output files

Using the included [coverage](examples/solid-text-alpha/coverage.png), [native output](examples/solid-text-alpha/native.png) and [corrected output](examples/solid-text-alpha/corrected.png), use the same approved coverage hash for both:

```sh
python -B solid_text_alpha_receipt.py examples/solid-text-alpha/coverage.png examples/solid-text-alpha/native.png --rgb 35 150 240 --require-mask-sha256 f8ec37187cb08737d81ccb249ccb6a29ea0616f4684fa8f8a3b74c61ecd0e9af
python -B solid_text_alpha_receipt.py examples/solid-text-alpha/coverage.png examples/solid-text-alpha/corrected.png --rgb 35 150 240 --require-mask-sha256 f8ec37187cb08737d81ccb249ccb6a29ea0616f4684fa8f8a3b74c61ecd0e9af
```

The native title has 555 darkened edge pixels, with identical alpha; corrected title has zero paint or alpha errors. These are actual saved PNGs, not reconstructed screenshots.
