# Equal glyph outlines and individual advance widths do not establish equal text layout

Font subsetting can change which OpenType layout features are retained, even if all selected glyphs and their individual horizontal metrics remain. Developer workflows that validate glyph outlines alone will miss shaping changes.

This actual reproducible experiment generates an **original synthetic font**, with six glyphs, a GPOS `kern` pair for `AV`, and a GSUB `liga` substitution for `fi`. Native FontTools 4.61.1 subsets the original with all layout features, kerning only, and no layout features while explicitly retaining the same six glyphs. Every subset has exactly the same selected glyph drawing commands and horizontal metrics. Pillow 13.0.0 with RAQM/HarfBuzz 14.5.0 shapes seven fixed ASCII text runs at 40, 100, and 200 px (nine subset/size combinations). The independent expected advances derive from the original font's explicitly authored metrics and feature adjustments, not from the candidate output.

| Subset mode, 100px | A | V | AV | fi | AVfi |
| --- | ---: | ---: | ---: | ---: | ---: |
| All approved features | 50 | 50 | 85 | 80 | 165 |
| Kerning only | 50 | 50 | 85 | 100 | 185 |
| No layout features | 50 | 50 | 100 | 100 | 200 |

All single-glyph advances match. Only 3/9 feature/size deliveries retain all seven approved text advances. This is a real native, intentional subsetting-policy distinction, not a FontTools bug or a claim of universal shaping equivalence. No proprietary font is used. [Observed cases](font-advance-observed.json).

```sh
python -B font_advance_replay.py
python -B font_advance_replay.py --capture received.ttf --plan approved.json --require-plan-sha256 HEX > observed.json
python -S -B font_advance_receipt.py approved.json observed.json --require-plan-sha256 HEX
python -S -B -m unittest test_font_advance_receipt
```

Capture requires Pillow with RAQM and a trusted bounded local font; the replay additionally requires FontTools. An independently approved plan might be `{"size_px":100,"runs":[{"id":"kerning-pair","text":"AV","advance_64":5440}]}`. The receipt verifies exact selected run IDs and integer 1/64-pixel advances at the explicit size. Capture uses default native shaping features, left-to-right English ASCII only, and a single font; no fallback fonts or alternate feature settings. The receipt reports changed/missing/extra run IDs, not actual text. It does not compare glyph sequence, glyph positions, rendered pixels, handwriting, bidirectional text or general accessibility behavior. Exit 0 means the selected advances match, 1 means different, 2 unavailable. No input is changed.
