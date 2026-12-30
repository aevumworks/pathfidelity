# Identical gradient stops do not establish identical coverage beyond those stops

[SVG gradient spread](https://www.w3.org/TR/SVG11/pservers.html#LinearGradientElementSpreadMethodAttribute) distinguishes endpoint padding, repetition and reflection. When a renderer paints beyond the gradient's defined segment, preserving endpoint colors and geometry alone is not enough to preserve the outer region.

Native Inkscape 1.4 rendered two original two-stop opaque sRGB palettes in an explicit user-space 40-unit segment, using omitted/default, pad, repeat and reflect. Six pixel centers per variant correspond to rational positions −3/4, −1/4, 1/4, 3/4, 5/4, 7/4. **48/48** native samples match the independent rational folding and color reference within two channel levels. A negative control treats the actual pad samples outside the segment as though repetition or reflection had been approved; all 16 such comparisons fail. On black to white at −3/4, padding gives black, repeating approximately 64, and reflecting approximately 191. Interior samples agree despite differing outer samples. [Native observations](gradient-spread-observed.json). These are specified rendering semantics, not an Inkscape defect.

```sh
python -S -B gradient_spread_receipt.py approved.json observation.json --require-plan-sha256 HEX
python -B gradient_spread_replay.py
python -S -B -m unittest test_gradient_spread_receipt
```

Example independently approved plan:

```json
{"start":"#000000","end":"#ffffff","t":"-3/4","color_interpolation":"sRGB","tolerance":2,"spread_method":"reflect"}
```

The observation is one opaque RGBA sample, for example `[191,191,191,255]`. The receipt folds the signed rational position into the unit interval before applying the existing two-stop color contract. The exact mathematical repeat convention maps integral positions to zero; the raster experiment intentionally samples away from discontinuities. It does not parse SVG, determine the correct sample location, claim boundary pixel behavior, compare multi-stop or translucent gradients, or prove a complete render matches. Exit 0 means this declared sample matches, 1 means differs, 2 means unavailable. No image is edited or uploaded.
