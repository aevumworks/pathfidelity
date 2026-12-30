# Static CFF2: a successful glyph read may not close its contour

[OpenType.js issue #908](https://github.com/opentypejs/opentype.js/issues/908)
describes ordinary static CFF2 glyphs that cannot be read without a variation
store. We generated 36 original, complete OpenType fonts with FontTools
4.61.1 (18 CFF and 18 CFF2, two units-per-em settings, three glyph counts,
three translations). Each format has 54 nonempty selected glyphs containing
line and cubic segments. There is no variation store.

All fonts parsed in the actual 2.0.2 npm release, the pinned upstream source
`508edea4d5eb444baf044d0341bde7c88c17e101`, and the issue reporter's pinned
candidate `dcf8a342fc95c0f919f33dbdb2920fa403465827`. Actual glyph-path access:

| Route | CFF closed outlines | CFF2 coordinate commands | CFF2 closed outlines |
|---|---:|---:|---:|
| Release 2.0.2 | 54/54 | 0/54 (unavailable) | 0/54 |
| Upstream source | 54/54 | 0/54 (unavailable) | 0/54 |
| Reporter's candidate | 54/54 | 54/54 | 0/54 |

The third route restores coordinates, including a line back to the start, but
contains no explicit close-path command for the 54 CFF2 glyphs. The independent
FontTools outline includes the close command. This is a precise command-level
difference; no claim is made that filled pixels differ or that all equivalent
continuous geometries must have identical command sequences. The candidate is
not an accepted upstream fix and is not modified here.

## Check captured outline records without a font library

The approval and observation each contain the font SHA-256, units per em,
and a selected glyph list. Glyph records contain an integer glyph ID and
the command array, or an explicit nonempty error in an observation.
The receipt checks exact selected IDs, input identity, integer-coordinate
line/cubic command sequences and closed contours. A close command implies
a return line if not already explicit. An explicitly returned but open
contour is distinguished from a closed contour.

```json
{"sha256":"0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef","upem":1000,"glyphs":[{"id":1,"outline":[["moveTo",[[20,30]]],["lineTo",[[100,31]]],["lineTo",[[100,131]]],["closePath",[]]]}]}
```

```sh
python -S -B font_outline_receipt.py approved.json observed.json --require-approved-sha256 SHA256
python -S -B -m unittest test_font_outline_receipt
```

Exit 0 means exact scoped outline acceptance, 1 means nonmatching evidence, 2
means unavailable/invalid evidence. This is a read-only evidence comparison,
not a font parser, rasterizer, fill-rule validator, or general shape-similarity
checker. The font digest and approved commands must be independently pinned.

## Native replay

The native workflow generates fonts in a temporary workspace, verifies the
fixture bytes before use, and extracts the release and two exact source
revisions against the same fixture list. It compares the aggregate report
with `font-outline-observed.json`. No proprietary font files are included.

The complementary [shaped text advance receipt](FONT-ADVANCE-REVIEW.md) verifies selected layout behavior: native FontTools subsets with identical glyph geometry and metrics can differ after ligature or kerning features are omitted.
