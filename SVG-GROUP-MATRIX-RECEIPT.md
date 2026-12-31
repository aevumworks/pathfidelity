# Verify inherited SVG contour transforms at font import

A group transform changes a child's coordinate system without changing
its original path data. Reordering artwork into a group can therefore
expose import differences even when the contour count stays unchanged.

This is a strict **geometry-only** local check: plain SVG root, nested
groups and simple closed linear M/L/Z paths, with one literal affine
matrix per transformed element. It independently evaluates parent and
child transforms in document order using exact rational arithmetic and
the existing PathFidelity closed-linear path parser. FontTools'
recording pen supplies the observed ordered vertices; structural and
coordinate equality are checked separately. Optional tolerance is per
coordinate (SVG user units), not a rendered-pixel tolerance.

```sh
python -m pip install fonttools==4.61.1
python -B svg_group_matrix_receipt.py original.svg --require-source-sha256 APPROVED_SHA256
```

Exit 0 means contour agreement in this profile, 1 means mismatch, 2
means unavailable/unsupported evidence. Exact equality is the default;
explicit `--tolerance 0.000001` may be appropriate for finite rounding.
No editing, rendering, font generation or external reference loading.
Viewport transforms, arbitrary path commands, CSS, non-path shapes, use
elements, effects, clipping and singular geometry are out of scope.

## Native experiment

Inspired by [FontTools issue #4618](https://github.com/fonttools/fonttools/issues/4618).
Two invented polygon paths and six nontrivial matrices are tested in
four forms: direct path transform, group transform, nested matrix
groups, and explicit coordinate baking via PathFidelity. Each of the
two native versions produces 48 pen captures: all 12 direct and 12
baked controls match, but the 12 group and 12 nested group cases do
not. Contour count and vertex roster remain equal in all 48. This
demonstrates a particular import limitation, not complete SVG support.

```sh
python -B svg_group_matrix_native.py
python -S -B -m unittest test_svg_group_matrix_receipt
```

[4.61.1 observations](svg-group-matrix-4611.json) ·
[4.69.1 observations](svg-group-matrix-4691.json).
