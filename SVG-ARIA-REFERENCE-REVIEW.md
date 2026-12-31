# SVG explicit text-alternative reference receipt

The same visible painting can lose the explicit text references used by
an accessibility consumer. This experiment uses an invented inline SVG
with two ordered title IDs, a description ID, an explicit img role and a
gradient paint link. The expected ordered literal texts and role come
from the fixture; ID spelling is not itself a requirement.

Whole native SVGO 4.1.0 default optimization removes the three ARIA
target IDs and the explicit role, but rewrites the gradient reference.
Preserving the three IDs (or disabling cleanupIds) retains the literal
text references, not the role. Adding the separate
`removeUnknownsAndDefaults.keepRoleAttr` override preserves the explicit
role as well. All five captures (source plus four configurations) render
the exact same 32x24 RGBA pixels in Inkscape 1.4. The checker reports
ordered simple title/desc references, unresolved IDs and role separately.

This is **static declaration and native raster evidence only**. Chromium
AX name, description, and role computation were not observed: the local
Chromium binary was missing and the official browser download failed.
No browser or assistive-technology equivalence is inferred from these
declarations. Scope: trusted synthetic SVGs, explicit root attributes
and simple title/desc references, not arbitrary HTML ARIA or host img
alternatives.

Run `python -S -B -m unittest test_svg_aria_reference_receipt` for the
independent tests. With SVGO 4.1.0 and Inkscape 1.4 installed,
`python -B replay_svg_aria.py /path/to/svgo/dist/svgo-node.cjs` regenerates
the observation. The checker does not change its input.
