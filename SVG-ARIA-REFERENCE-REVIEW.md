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

## Compare actual delivered SVG files

Use an independently approved original SVG with explicit root `role="img"`,
ordered nonempty label references and complete simple title/desc targets.
Record its SHA-256 separately and run:

```sh
python -S -B svg_aria_file_review.py approved.svg delivered.svg --require-approved-sha256 APPROVED_SHA256
```

Exit 0 means selected static text and role declarations match, 1 means a
difference, 2 means evidence is unavailable (including duplicate IDs,
invalid or incomplete original, unsupported XML or stale approval).
Exact ID spelling may change when references still resolve to the same
ordered text. The files are bounded trusted UTF-8 SVGs, at most 1 MiB each.
No pixel or browser AX claim is implied, and neither file is modified.
The offline file tests check renamed IDs, reversed label order, missing
description link, missing role, ambiguous ID and stale approval.

## Browser-computed AX observation

The separate `svg-aria-ax-native.yml` workflow runs the same five local
SVG variants as inline HTML in a real Chrome instance. It resolves the
SVG root's DOM backend node ID, then queries that node's Accessibility
tree, recording ignored state, computed role, name and description.
The source control must have role image, name "Delivery Receipt" and
description "Two checks"; the ID+role preservation variant must match
that control. Other variants are observations rather than presumed
browser outcomes. This check does not establish screen-reader behavior,
keyboard accessibility or general SVG accessibility compliance.

The local extraction tests use constructed CDP response objects; only
a successful native browser job establishes actual AX results.
