# SVG pattern viewBox removal can change actual rendered tiles

[SVGO #2380](https://github.com/svg/svgo/issues/2380) reports that
the opt-in `removeViewBox` plugin can alter the pattern coordinate
system. [SVG 2 Patterns](https://www.w3.org/TR/SVG2/pservers.html#Patterns)
describes how the viewBox interacts with pattern content units.
The reporter has prepared a proposed upstream change; this is an
independent acceptance test, not a duplicate patch.

Six invented stripe fixtures were optimized by actual SVGO 4.1.0
and rendered at 100×20 with Inkscape 1.4. Pixel change counts:

| Pattern variant | Explicit removeViewBox | Default preset |
| --- | ---: | ---: |
| Object bounding-box content | 1000 | 0 |
| User-space content | 0 | 0 |
| Default tile units | 201 | 0 |
| Different viewBox dimensions | 0 | 0 |
| Offset viewBox | 0 | 0 |
| Rotated pattern | 1210 | 0 |

All three visible changes were from the opt-in plugin, not from a
reported defect in the default preset. The user-space case removes
a declaration without changing these pixels; the metadata check
below conservatively reports the removal anyway. The render counts
are local to this size and renderer, not a cross-renderer guarantee.

```sh
python -S -B -m unittest test_svg_pattern_viewbox_receipt
```

For an approved local UTF-8 SVG and its optimized candidate:
```sh
python -S -B svg_pattern_viewbox_receipt.py source.svg candidate.svg --source-sha256 SHA256
```

The checker reports missing/extra pattern IDs and exact changes in
explicit viewBox, units, dimensions, position, transforms, aspect
ratio and reference declarations. It does not render, follow
references, resolve inheritance, compare pattern content or prove
visual equivalence. Equivalent coordinate spelling or deliberate
ID renaming is a conservative difference; review with a renderer.
No files are changed. Exit 0 matches these declarations, 1 differs,
2 invalid/unavailable.

Native replay using a disposable npm directory with SVGO 4.1.0
and installed Inkscape/Pillow:
```sh
node capture_svgo_pattern.mjs /path/to/npm-project
python -B replay_svgo_pattern.py
```

[Actual optimized SVGs](svgo-pattern-captured.json) ·
[Actual Inkscape pixel counts](svgo-pattern-inkscape-observed.json).
CI reproduces the SVG outputs byte-for-byte and checks which test
fixtures change; pixel counts can vary with renderer versions.
