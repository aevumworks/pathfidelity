# Literal glyph sequence in bilingual formula SVGs

[Matplotlib issue #29173](https://github.com/matplotlib/matplotlib/issues/29173)
describes missing CJK characters in mathtext. We compared actual
Matplotlib 3.10.8 path parser output and exported SVG path references
against an independently approved glyph codepoint sequence. Six invented
labels and three simple formulas are tested with three ordered font lists.
All 54 SVGs have resolvable path references.

| Font list | Exact glyph sequence |
|---|---:|
| DejaVu Sans Mono alone | 3/18 |
| DejaVu Sans Mono, Noto Sans CJK JP | 3/18 |
| Noto Sans CJK JP, DejaVu Sans Mono | 18/18 |

In 30 cases CJK characters become dummy U+00A4 glyph references,
even though the references resolve and the dummy glyph exists. Reordering
the fonts preserves the expected characters on these fixtures, but changes
the Latin font and is not typographically equivalent. This is evidence for
the tested release/environment only; newer behavior is not established.

The [capture](mathtext-svg-glyphs-observed.json) gives the digest of all
54 full records and representative examples. The full native replay
requires Matplotlib 3.10.8 with the listed fonts installed; actual font
availability and file versions vary across computers. No fonts are bundled.

## Check a named generated path group before delivery

Use Matplotlib's `svg.fonttype = "path"` and set `gid="approved-label"`
on the text artist. For the simple label `数据 $x^2$`, the explicitly
approved glyph sequence is `数据 x2`, not TeX source.

```sh
python -S -B mathtext_svg_glyphs.py output.svg --group approved-label --expected '数据 x2'
python -S -B -m unittest test_mathtext_svg_glyphs
python -B mathtext_glyph_replay.py
```

The zero-dependency CLI checks the exact ordered scalar IDs encoded by
Matplotlib's path reference naming convention and unique path references.
Exit 0 match, 1 mismatch, 2 unavailable. It reads only the specified
UTF-8 SVG (at most 2 MiB), not remote resources. It is **not** a general
SVG renderer, a font-outline or visual identity proof, or a TeX parser.
Supply the expected glyph order independently; ligatures, layout, glyph
paths, font identity and visibility require separate checks. Only use
this contract on SVGs generated with the covered path convention.
