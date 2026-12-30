# Equal SVG geometry and stops can still produce the wrong gradient colors

The [SVG 1.1 painting specification](https://www.w3.org/TR/SVG11/painting.html#ColorInterpolationProperty)
distinguishes component interpolation in sRGB from interpolation in linear
light followed by conversion back to sRGB. A black–white midpoint is
approximately 128 in the former convention and 188 in the latter.

The receipt tests a narrow, independently approved color sample:
two opaque six-digit sRGB endpoints, rational interpolation position,
explicit interpolation convention, and a 0–3 channel tolerance. For
example, save this as an approved plan:

```json
{"start":"#000000","end":"#ffffff","t":"1/2","color_interpolation":"linearRGB","tolerance":2}
```

Save an independently located opaque RGBA raster observation as
`[188,188,188,255]`. Review without any dependency:

```sh
python -S -B gradient_sample_receipt.py approved.json observed.json --require-plan-sha256 APPROVED_SHA256
```

Exit 0 means matches, 1 means different, 2 unsupported or unavailable.
The tool does not parse SVG or establish which pixel is the gradient's
midpoint; that location, endpoints and interpolation policy must be
approved independently. It does not simulate alpha compositing, CSS
inheritance, transform geometry, ICC profiles, arbitrary stops, or
full-document rendering.

## Actual native raster experiment

Six original, opaque 101-pixel-wide gradient bands, each sampled at the
center pixel, were rendered using Inkscape 1.4 (e7c3feb100). Three palettes
use each explicit convention:

| Palette | Expected sRGB / linearRGB midpoint | Observed Inkscape midpoint in both modes |
| --- | --- | --- |
| Black to white | [128,128,128] / [188,188,188] | [128,128,128] |
| Red to blue | [128,0,128] / [188,0,188] | [128,0,128] |
| Blue-cyan to yellow | [128,145,128] / [188,168,188] | [128,145,128] |

All three sRGB controls match; all three linearRGB cases differ by at
least one channel by 60. This is a measured renderer/version limitation
on the fixtures, not a claim about every renderer. Local Chromium was
unavailable, so no browser rendering claim is made.

```sh
python -B gradient_sample_replay.py
python -S -B -m unittest test_gradient_sample_receipt
```

[Native observations](gradient-sample-observed.json) are retained
independently of the checker. CI rechecks the fixed capture and ideal
reference, and runs the local native raster replay requiring the sRGB
controls. Another Inkscape version may legitimately
produce different values. If a different renderer supports the property,
the linearRGB samples should pass rather than being treated as regressions.

For samples beyond the gradient segment, the [gradient spread receipt](GRADIENT-SPREAD-REVIEW.md) checks explicit padding, repetition and reflection independently of the interior color sample.
