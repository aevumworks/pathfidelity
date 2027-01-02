# Text ink must fit its declared rectangle

A typesetter can report sensible dimensions, yet a rendered label can extend
outside the measured crop. This matters for subtitles, UI snapshots and image
exports that crop or position independently rendered labels.

## Native observations

Motivation: [Pillow #11215](https://github.com/python-pillow/Pillow/issues/11215).
On a 1024 × 160 grayscale canvas, render the default font at 10/12/18/24 px,
six ASCII labels, two anchors (`la`, `mm`), text modes `1` and `L`, and stroke
widths 0 and 1. Each run compares reported `textbbox` with actual nonzero
pixel bounds obtained by scanning the raw rendered bytes. Native `getbbox`
agrees with every independently scanned rectangle; no ink touches a canvas edge.

| Native release (FreeType) | `L` contained | `1` contained | `1` extends outside |
| --- | ---: | ---: | ---: |
| Pillow 11.3.0 (2.13.3) | 96/96 | 96/96 | 0/96 |
| Pillow 13.0.0 (2.14.3) | 96/96 | 80/96 | 16/96 |

Maximum observed overshoot was five pixels in the newer release. These are
384 actual isolated label renders and an independently measured pixel oracle,
not a universal font/renderer regression claim. FreeType versions differ too.

## Try actual PNGs

With Python 3.10+ and Pillow installed, use the two included real 13.0.0
renderings of “Hello” from the same canvas and measured rectangle. The
antialiased result fits; the monochrome result extends two pixels to the right.

```sh
python -B text_ink_receipt.py examples/text-ink/approved.json examples/text-ink/antialiased.png --require-approved-sha256 f771c7cea79b4164db2814a4e86a0cae79b1c1e2d0db457ee632e8191fb582c8
python -B text_ink_receipt.py examples/text-ink/approved.json examples/text-ink/monochrome.png --require-approved-sha256 f771c7cea79b4164db2814a4e86a0cae79b1c1e2d0db457ee632e8191fb582c8
```

![Actual monochrome pixels before and after the two crop methods](examples/text-ink/crop-comparison.svg)

The measured crop alone discards six of the 68 nonzero source pixels. The padded crop retains all 68. The magnified figure is generated from the real PNG, not re-typeset text.

The second command deliberately returns exit 1. Use an independently approved
plan with `width`, `height`, and `box` (left, top, right, bottom; half-open pixel
coordinates), preserving its byte digest. The reader decodes one opaque
8-bit grayscale PNG with Pillow; independent standard-library scanning measures
all nonzero coverage, including a value of 1. The receipt returns actual bounds,
four outward overflow distances and hashes. It treats empty images or ink
contacting the outer canvas as unavailable rather than claiming freedom from
clipping. Inputs are unchanged. Limits: 8192 per dimension, 16 million pixels,
32 MiB image bytes. Exit 0 = contained, 1 = outside, 2 = unavailable.

Use an isolated black-background white-ink coverage plane; ordinary color
images, arbitrary backgrounds, transparency, animations and text recognition
are not supported. A contained result doesn't prove typographic correctness
or that the whole intended phrase was rendered. To allocate a crop, measure
actual ink on a generously padded canvas before clipping, not after delivery.

```sh
python -S -B -m unittest test_text_ink_receipt
python -B -m unittest test_text_ink_receipt
python -B text_ink_capture.py
```

The standard-library tests include 400 seeded comparisons to a brute-force
pixel oracle. With Pillow, the additional real PNG cases cover bounds,
low coverage, edge contact, blank, wrong digest, incompatible mode, and the
native capture pair. The native CI replays both pinned releases and compares
captured bytes.

## Produce a padded crop instead of trusting the measured rectangle

The companion cropper keeps the union of the declared rectangle and the
measured actual ink, plus explicitly requested padding. It returns the source
crop coordinates as well as translated declared and ink rectangles in the
new image; it does not silently shift the label's original layout reference.

```sh
python -B text_ink_crop.py examples/text-ink/approved.json examples/text-ink/monochrome.png --require-approved-sha256 f771c7cea79b4164db2814a4e86a0cae79b1c1e2d0db457ee632e8191fb582c8 --padding 2 --out repaired.png
```

For the monochrome example, the source region is `[510,80,541,92]` and the
output is 31 × 12 pixels; a straightforward crop to the originally measured
box would discard real ink. The antialiased example yields 29 × 12. The adapter
refuses a blank/edge-touching source or insufficient canvas padding. It does
not invent/reconstruct pixels lost before the input arrived. An output PNG is
encoded and decoded to verify exact grayscale pixels before staging, then
linked to a new destination on a filesystem supporting hard links. Existing
paths (including the source file) are never replaced; unsupported filesystems
return unavailable rather than falling back to a potentially overwriting write.
The selected pixel plane is preserved, not source PNG metadata or profiles.

The same 384 native label renders were cropped using both the original measured
rectangle and the expanded crop. The naive crop lost coverage in all 16
observed 13.0.0 overflow cases. All 384 expanded/padded crops matched a native
Pillow crop byte-for-byte and retained every nonzero source pixel after actual
PNG encoding/decoding. The 11.3.0 originals needed no ink expansion.

```sh
python -B -m unittest test_text_ink_crop
python -B text_ink_crop_replay.py
```

Additional 400 seeded independent pixel mapping comparisons and actual CLI
output/no-overwrite controls are validated in CI.

## Quantify the loss, not merely the overflow distance

The same receipt also reports `ink_pixels`, `retained_ink_pixels` and
`outside_ink_pixels` for the proposed half-open crop. Each nonzero coverage
pixel counts once, even if it lies outside two sides at a corner. These
are occupancy counts, not opacity-weighted sums. The actual monochrome
fixture reports 68, 62 and 6 respectively; the antialiased control has
zero outside pixels.

The original 384 native renders now check these counts against Pillow's
independent histogram of the full rendered mask and actual cropped
mask, while preserving the old pinned bounds reports and pixel hashes.
A further 400 seeded rectangle/mask cases verify the count against a
per-pixel coordinate oracle. Blank or edge-touching ink remains
unavailable: a count cannot recover ink that was already clipped.

For a 2048 × 2048 synthetic sparse mask (297,600 ink pixels, 82,000
outside), the C-backed byte counts and row-slice rectangle review
matched per-pixel iteration exactly. One local Python 3.12 run took
0.014 s versus 0.371 s for the simple Python enumeration; actual time
depends on the mask and runtime. This is a supplementary diagnostic of
the existing crop receipt, not a new renderer or upstream fix.

## Measure the requested glyph mode before allocating the crop

An explicit-mode preflight is now available for callers who still control the
font and the rasterization. On both pinned releases, the helper measures the
font's explicit glyph mode using `font.getbbox(mode=...)`, separately renders
the ink on a padded scratch image, and scans the raw pixel bounds. This is
a preventive companion to the crop receipt, not a replacement for final-file
acceptance. A further 108 runs per release (6 labels, 3 sizes, 3 anchors, 2
glyph modes) show 14 underestimating advertised boxes in 13.0.0 and zero
in 11.3.0; all 216 explicit-mode boxes contain the independently scanned ink.
The size-10 “Hello, world” monochrome example at anchor lt has advertised
right edge 175, actual 180, and explicit-mode 181. Empty ink, edge contact,
or insufficient padding is refused. Trusted FreeType fonts, grayscale
single-line text and the listed anchors/modes only; no general shaping claim.

```sh
python -B text_ink_preflight.py
python -B -m unittest native_text_ink_checks
```
