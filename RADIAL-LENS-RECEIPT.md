# Check radial lens distortion for a synthetic compositing grid

![Ideal and measured warped synthetic grid](examples/radial-lens/grid.svg)

For combining rendered and filmed imagery, an ideal screen coordinate
and the radially distorted pixel coordinate are not the same.
[Three.js #36238](https://github.com/mrdoob/three.js/issues/36238)
proposes a distortion-aware creative camera addon. The reporter already
has a prototype. This independent study implements an image-coordinate
acceptance receipt, not a renderer, new upstream camera, calibration
procedure, or certified measurement.

Given explicitly supplied pixel scales `fx, fy`, center `cx, cy`,
and three radial coefficients `k1,k2,k3`, let
`x=(u-cx)/fx`, `y=(v-cy)/fy`, `r²=x²+y²`.
The forward radial factor is `1+k1*r²+k2*r⁴+k3*r⁶`.
The output multiplies normalized coordinates by this factor and restores
the supplied pixel scales and center. Each decimal operation in the
reference is exact rational arithmetic. This is the radial-only part
of the [documented OpenCV model](https://docs.opencv.org/3.4.20/d9/d0c/group__calib3d.html).
No tangential, fisheye, rational denominator, sensor tilt, inverse warp,
overscan or interpolation guarantee is made.

Two actual OpenCV versions, 4.13.0 and 5.1.0 with NumPy 2.6.0,
projected invented unit-depth planar coordinates using three different
pixel-scale/center combinations and four radial coefficient sets.
Each version evaluated 12 grids of 25 distinct points (600 native
points total). All matched the independent forward map within
0.000001 pixel per axis for these synthetic cases. An intentionally
unchanged identity grid failed at 216 noncentral samples per version;
the zero-distortion controls matched. These are creative projection
fixtures, not real camera calibration or measurement results.
The displayed grid is rendered from the actual 25 points; connectors
are straight-line illustrations, not a real resampled image.

## Try actual captured coordinates without installing anything

```sh
python -S -B try_radial_lens.py
python -S -B -m unittest test_radial_lens_receipt
```

The 5,348-byte captured grid is byte-identical across both OpenCV
versions and is independently SHA-pinned. The trial checks the captured
native grid and rejects the unchanged identity control.

For your own independently measured output:
```sh
python -S -B radial_lens_receipt.py plan.json actual.json --plan-sha256 SHA256
```
The approved plan has `fx,fy,cx,cy,k` (three decimals), `atol`
(pixel-axis tolerance) and a `points` list of unique
`{"id":"p","xy":[u,v]}` ideal coordinates. The observation contains
a `points` list with measured output `xy` for those IDs. Use finite
decimal numbers or strings. See [actual sample](radial-lens-demo.json).
The scope is a bounded normalized grid, positive pixel scales, forward
radial mapping only. Report mismatched, missing or extra IDs and maximum
axis error; exit 0 matches, 1 differs, 2 unavailable/invalid. This
is not verification of an inverse mapping or a claim about actual
camera parameters. No file is modified.

Optional native replay in a disposable environment:
```sh
python -m pip install opencv-python-headless==5.1.0.95 numpy==2.6.0
python -B radial_lens_native.py
python -B radial_lens_native.py --demo
python -S -B render_radial_lens_figure.py
```
[OpenCV 4.13](radial-lens-413-observed.json) ·
[OpenCV 5.1](radial-lens-51-observed.json).
