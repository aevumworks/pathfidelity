# Palette quantization acceptance: separate selection from assignment

Palette size alone does not prove image preservation. A quantizer can choose
a reduced palette, then assign an input pixel farther away than another color
already used in that output. A different failure is loss of source colors
despite sufficient requested capacity. This experiment separates these two
effects using a deliberately explicit squared RGB distance (not a perceptual
color metric). Motivation: [Pillow #11199](https://github.com/python-pillow/Pillow/issues/11199).

Six ordinary synthetic RGB/grayscale patterns, seven requested palette sizes,
and three method choices were run on native released Pillow **12.2.0** and
**13.0.0**. Dithering is disabled and only colors actually used by the decoded
output are eligible for the fixed-palette control.

Both releases produced these totals (42 cases per method per version):

| Method | Non-nearest assignments (pixels) | Cases with non-nearest pixels | Loss despite sufficient capacity |
|---|---:|---:|---:|
| Default | 0 | 0 | 0/19 |
| MEDIANCUT | 0 | 0 | 0/19 |
| FASTOCTREE | 850 | 13 | 2/19 |

The grayscale ramp with 256 requested entries returned 16 under explicit
FASTOCTREE and 256 under the stable default/median routes. Across these inputs,
the octree squared-RGB error total was 63,903,066. Reassigning each pixel to
the nearest used palette color lowered that total to 27,430,974 without adding
any new colors. That separates assignment loss from palette-selection loss:
reassignment cannot recover the missing grayscale levels. The independent
control is an optional post-processing policy, not a universal definition of
correct quantization, a perceptual quality claim, or an upstream patch.
The development-branch default described in the issue was **not** tested;
the data are explicit methods on the two released packages.

Run `python -S -B -m unittest test_quantization_receipt` for the independent
receipt tests, or in a separate environment with one pinned Pillow version,
`python -B quantization_replay.py`. The two checked-in JSON captures record
all 252 cases. Only RGB triples in equal-size decoded pixel rosters are
supported; alpha, color management, transparency and animation are outside
this receipt.

## Apply the receipt to two actual PNG files

An optional read-only file adapter checks the approved source byte digest,
dimensions and decoded output color count before applying one or both
explicit quality policies. Supply the SHA-256 from an independently approved
source, not a hash copied from an unreviewed output.

```sh
python -B quantization_file_review.py source.png output.png \
  --source-sha256 APPROVED_DIGEST --colors 16 \
  --require-nearest --require-exact-if-fits
```

Choose `--require-nearest` for nearest **used** palette assignment under
squared RGB, `--require-exact-if-fits` to demand exact pixel identity when
the original color count fits the declared budget, or both. Exact-if-fits
alone is unavailable when the source exceeds the budget; it does not silently
claim a passing check. Exit 0 means the selected active policies pass, 1
means a measured difference (including dimension or palette-size mismatch),
and 2 means the requested evidence is unavailable. Reports include byte
digests and numeric metrics; do not share them for sensitive images.

Install Pillow in an isolated environment for the file adapter. Use only
trusted ordinary 8-bit RGB/L/P PNGs: single-frame, without transparency or
embedded ICC profiles. The read-only adapter bounds source and output to
8 MiB each and 262,144 pixels each. It compares encoded RGB values, not color
managed display, and does not modify or produce an image.

`python -B quantization_file_replay.py` generates synthetic images in a
temporary Chinese/space path, invokes the actual CLI in ten cases and
verifies both inputs remain byte-identical. Actual Pillow 12.2.0 and 13.0.0
each yielded 3 passes, 4 measured differences, 3 unavailable results. The
gray octree output passes nearest-only but fails exact-when-capacity-fits;
this is why the two policies stay independent.
