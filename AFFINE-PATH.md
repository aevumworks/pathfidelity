# Flatten explicit affine transforms without rounding linear paths

SVG transform order matters. A simple path may contain the same local
coordinates while an enclosing group changes where its vertices land.
The [SVG coordinate-system specification](https://www.w3.org/TR/SVG11/coords.html)
defines how nested transformation matrices accumulate. This source-only
tool makes a narrow exact conversion before path analysis:

```sh
python affine_path.py 'M1 1L3 1L3 2L1 2Z' --transform 'translate(5 3) scale(2)' --transform 'rotate(90 2 2)'
```

The result has exact matrix `[0,2,-2,0,13,3]` and the equivalent
flattened path `M11 5 11 9 9 9 9 5Z`. Each repeated option describes
an explicit ancestor or path transform, from outermost to innermost.
Within a list, matrices are post-multiplied in document order.

Supported syntax: separated plain decimal parameters for `matrix`,
`translate`, `scale`, and rotations by exact multiples of 90 degrees
with optional pivot. Exact Fraction arithmetic preserves finite
decimal coordinates. The original and transformed path must satisfy
the existing disjoint simple-ring contract; singular matrices and
unsupported syntax are rejected without approximating. The limit is
256 vertices and 16 transform operations.

In the actual local Inkscape 1.4 control at 32 × 32, the nested
translation/scale/pivot rotation and its exact flattened path
produce identical RGBA bytes. Reversing the translation and scale
produces different pixels, as expected. This is a controlled
synthetic path, not a general raster equivalence proof.

```sh
python -m unittest test_affine_path -v
```

The tool receives explicit path data and transform lists only; it
does not parse an SVG document or infer CSS, viewport mapping,
stroke paint, clip paths, filters, arbitrary-angle trigonometry
or external resources. Flattened path data is in the chosen local
coordinate system and is not automatically a complete SVG replacement.
No input file is changed.
