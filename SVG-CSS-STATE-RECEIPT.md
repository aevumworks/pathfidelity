# SVG style minification must preserve the selected interactive states

[SVGO #2386](https://github.com/svg/svgo/issues/2386) reports
that minifyStyles drops modern CSS syntax. We built four invented
SVG swatches: nested hover, range media query, equivalent
traditional media query and ordinary hover. Actual SVGO 4.1.0
produced a minified version and a no-plugin preservation control.
Chrome for Testing 151.0.7922.34 rendered each source and both
outputs at two viewport widths (280 and 400 pixels), with the
pointer outside and inside the rectangle.

Across 16 source states and 48 actual browser renders, four
minified states differed in both actual computed fill and a
center screenshot RGB sample: nested hover at both viewports,
and range media at 400 pixels with or without hover. The
traditional min-width and ordinary hover controls matched.
All 16 no-plugin preservation controls matched. Blue
`rgb(35,90,160)` replaced the expected orange
`rgb(240,90,45)` in the four altered states. The local browser
blocked external network requests; no real user SVG or
external stylesheet was involved. This tests minifyStyles alone,
not all default optimizations or other CSS syntax.

A read-only independent receipt compares explicitly approved
and delivered state rosters, including observed computed fill and
RGB pixel sample. Supply JSON arrays of objects such as:

```json
[{"id":"swatch","width":400,"hovered":true,"fill":"rgb(240, 90, 45)","pixel":[240,90,45]}]
```

```sh
python -S -B svg_css_state_receipt.py approved.json observed.json
```

Exit 0 matches, 1 reports different or missing/extra states,
2 means unavailable evidence. Do not derive the approved
capture from the optimized output. The chosen pixel and property
do not prove whole-image, animation or CSS equivalence.

Replay with a local Chromium executable, Playwright and Pillow,
plus SVGO installed in a separate directory:
```sh
node capture_svg_css.mjs /path/to/npm-prefix
SVG_CHROME_PATH=/path/to/chrome python -B replay_svg_css.py
python -S -B -m unittest test_svg_css_state_receipt
```

[Actual optimizer output](svg-css-captured.json) ·
[Actual computed-style and screenshot samples](svg-css-render-observed.json).

## Compare a pair of SVG files directly, without manually capturing colors

The optional local-browser gate takes the original SVG, delivered SVG,
and an independently declared viewport/pointer/sample plan, then
checks computed fill and screenshot RGB at each selected state.
Both files must be trusted standalone UTF-8 SVG; the original
SHA-256 is independently specified. The browser uses fresh
non-persistent contexts with page JavaScript disabled, blocks
network requests, fixes device scale to one, and captures screenshots
with animations disabled. These are static/hover/media samples,
not animation playback or a full browser conformance test.

For example, save this explicit plan as `states.json`:

```json
[{"id":"hover","width":280,"height":160,"target":"swatch","pointer":[40,40],"sample":[50,40]}]
```

```sh
SVG_CHROME_PATH=/path/to/chrome python -B svg_visual_state_gate.py original.svg optimized.svg states.json --require-source-sha256 APPROVED_SHA256
```

The actual browser records whether the uniquely identified SVG
target is hovered, alongside property and sampled pixel. A changed
hover state is itself a state-roster difference. The command
returns 0 for matching selected states, 1 for observed mismatch,
2 for unavailable evidence. Pin mismatches refuse the comparison.
Runs are local; no existing SVG or browser profile is modified.
Specify the independent approved original before optimization,
rather than obtaining its digest from the producer's result.

The actual multi-pair experiment performs eight input-pair reviews
of the prior four synthetic fixture families (64 renders overall).
Two minified pairs fail, with the same four changed states, and
all four preservation pairs pass. In addition, the installed local
browser CLI is exercised for pass, mismatch and wrong-pin refusal;
both input SVG bytes remain unchanged.

```sh
SVG_CHROME_PATH=/path/to/chrome python -B svg_visual_state_native.py
python -S -B -m unittest test_svg_visual_state_gate
```

[Actual direct-gate capture](svg-visual-state-observed.json).
