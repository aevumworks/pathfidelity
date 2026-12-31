# An SVG can look correct and no longer be recolorable

A first-palette screenshot is not a delivery contract for a reusable vector.
[SVG 2 use inheritance](https://www.w3.org/TR/SVG2/struct.html#UseStyleInheritance)
and [paint-server inheritance](https://www.w3.org/TR/SVG2/pservers.html)
are distinct. The first instance's ink and the shared gradient's ancestor
color can be separately controlled.

This deliberately tiny original asset declares two public IDs,
`palette-ink` and `palette-gradient`. The approved four-state plan varies
their colors independently; the second instance's ink remains amber.
The receipt checks:

* The exact candidate digest and its required unique SVG context IDs and tags.
* The complete state/sample roster, including the digest of each derived
  rendering input after the two declared attribute changes.
* Exact opaque RGBA interior samples against independently approved colors.

The receipt reviews **recorded observations**, not evidence of a renderer's
honesty or a full pixel/animation comparison. The companion replay actually
renders each context through Inkscape and resvg. No external references,
user artwork, or browser embedding assumptions are involved.

## Actual results

Inkscape 1.4 and resvg-py 0.6.0 each rendered 24 original/control states.
A complete first-palette flatten passed the first state but disagreed in
2, 1 and 3 swatches in the other states. A control coupling the shared
gradient to instance ink failed two swatches in every state.

SVGO 4.1.0 was then applied **once** to the original per configuration.
Default output still rendered the right colors when the context elements
were located structurally, but it removed both IDs. It therefore fails the
declared interface contract. Disabling `cleanupIds` retains the IDs and
passes every palette in both renderers. This is expected optimizer
configuration behavior, not an allegation of an upstream bug.

The committed acceptance replay uses the original, actual default optimizer
output, actual preserved-ID output and an ID-preserving flattened negative.
The default is rejected before rendering; the other three each run four
contexts through both renderers (24 renders). The flat negative has six
wrong samples per renderer despite a correct first palette. All four original
and four preserved states match per renderer.

## Try the committed observations without render dependencies

```sh
python -S -B -m unittest test_palette_context_receipt -v
```

To make new observations, install Pillow and resvg-py plus Inkscape, then
run `python -B palette_context_replay.py`. Optimize once with the pinned
SVGO package using `capture_svgo_palette.mjs`.

For your own compatible plan and capture, use the standard-library CLI:
```sh
python -S -B palette_context_receipt.py plan.json candidate.svg observed.json --require-plan-sha256 APPROVED_SHA
```
The observation shape is `{"asset_sha256":"…","states":{"state-id":{"input_sha256":"…","samples":{"sample-id":[R,G,B,A]}}}}`.
The plan contains an explicit context-node ID/tag map, sample coordinates,
and states with complete color assignments and expected opaque hex colors.
Exit 0: exact contract match; 1: mismatch; 2: invalid or unavailable evidence.
Use an independently approved plan; do not infer it from the candidate.
