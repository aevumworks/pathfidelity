# Interior SVG filter color-space sample

A filter can have the same geometry and coefficients but different
RGB output depending on its resolved color space. SVG
[color-interpolation-filters](https://www.w3.org/TR/filter-effects-1/#color-interpolation-filters-property)
defaults to linearRGB, unlike many ordinary RGB paint operations.

Actual Inkscape 1.4 renders 40 original opaque flat-color rectangles:
four colors, two component-transfer slopes (1/2 and 3/4), and five
combinations of filter-level and primitive-level color-space
declarations. A separate reference calculates the sRGB transfer curve
and applies slope in either encoded or linear space, then converts
to an expected 8-bit sRGB interior sample. Alpha must remain 255.
No edges, text, images, external references or copyrighted assets.

For the white sample at slope 1/2 the actual sRGB result is
(128,128,128); the actual linear result is (187,187,187). The
analytic linear result rounds to (188,188,188). All eight
color/slope pairs in the local run have distinct sRGB versus
linearRGB output; default equals explicit linearRGB; a primitive
override matches the explicit resolved mode even when the filter's
declaration is different.

The fixed per-channel tolerance is two 8-bit levels: 34/40 actual
samples meet it. Six local samples (two color/slope cases over
three resolved-linear declarations) are outside tolerance, with
maximum difference six levels. E.g. #204080 at slope 3/4 yields
(21,55,111) versus the analytic (27,55,112).
These are observed interior errors against an analytic reference,
not a claimed renderer defect, color-management audit, or
universal precision guarantee. Native CI checks the inheritance
and mode distinctions on its actual renderer rather than requiring
identical pixels across different Inkscape versions.

```sh
python -B filter_sample_replay.py
python -B -m unittest test_filter_sample_receipt
```

For a selected independently approved sample, use a JSON plan
`{"color":"#ffffff","slope":"1/2","mode":"linearRGB"}` and a captured
RGBA array such as `[187,187,187,255]`:

```sh
python -S -B filter_sample_receipt.py approved.json observed.json
```

This bounded check supports only opaque constant 8-bit color,
component-transfer slopes 1/2 or 3/4 with no intercept, and an
explicit resolved color space. It neither parses SVG cascade nor
matches arbitrary filters or pixels, and never modifies input.
Exit 0 within tolerance, 1 known mismatch, 2 unavailable.
[Captured native results](filter-sample-observed.json).
