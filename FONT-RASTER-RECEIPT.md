# Equal individual outlines and advances do not establish equal rendered text

An original synthetic TrueType font maps A to a rectangular glyph and B
to a triangular glyph; both advance 500 units. FontTools creates two
variants with identical all-glyph outlines and horizontal metrics:
swap the Unicode associations or omit B from the Unicode map. Native
Pillow 13.0.0 / RAQM shapes A, B and AB at 40, 100 and 200 pixels in all
three fonts. All 27 selected advances agree. All three reference
mask bundles match and the six changed bundles fail an independent mask
comparison. This is intentional mapping modification, not a library
defect or a proprietary-font comparison.

```sh
python -B font_raster_replay.py
python -O -S -B -m unittest test_font_raster_receipt
python -B font_raster_receipt.py approved.json received.ttf --require-plan-sha256 APPROVED_PLAN_SHA256
```

Capture an approved report through `font_raster_receipt.capture` using
the original trusted font, explicit pixel size and selected ASCII runs;
retain the resulting JSON and digest separately. The receiver compares
the renderer identity (Pillow, FreeType, HarfBuzz, RAQM versions), size,
advance, mask geometry/offset and exact grayscale-mask SHA-256. This
is exact reproducibility for same-renderer selected text, not general
font equivalence, pixel tolerance, color glyph rendering, fallback
fonts, multilingual layout, or proof of font origin. Exit 0 means exact
selected mask match, 1 disagreement, 2 unavailable/unsupported. It
does not change input files. [Native relative verdicts](font-raster-observed.json).
