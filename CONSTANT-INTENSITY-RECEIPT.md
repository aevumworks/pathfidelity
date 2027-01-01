# Constant grayscale intensity delivery

Image intensity conversion should not silently wrap around the target
integer range. This matters when a flat measurement, dark frame or
saturated calibration image is exported. Motivation: [imageio #1335](https://github.com/imageio/imageio/issues/1335).

This study explicitly chooses **code-value saturation** (not automatic
normalization): clamp the approved scalar to 0..255 or 0..65535 and
truncate any fractional remainder. The source is a homogeneous signed
integer or float image, excluding float values in the normalized [0,1]
branch of imageio. Do not apply this contract to normalized, high-bit
unsigned or varying-range imagery without independently choosing its
intended conversion.

In 88 actual grayscale PNG deliveries per imageio build (2.37.4,
2.39.0; four input dtypes, two bit depths and eleven signed/unbounded
code values), 48 native converted images per build have incorrect
intensity, all 15 pixels in each. Direct saturation controls preserve
the approved value in every file and leave source arrays unchanged.
96/176 wrong native PNG files and 1,440 wrong pixels are observed,
with all 176 saturation controls accepted. Output header depth and
native Pillow decoded pixel values are checked separately.

## Apply to your constant image

```python
from constant_intensity_receipt import saturate_constant
output = saturate_constant(source, 8)
```

The optional adapter requires NumPy, refuses nonconstant or nonfinite
input and creates a new array. It does not modify the original or
guess a transfer function.

For a separately approved plan `{"width":5,"height":3,"bitdepth":8,"value":300}`,
inspect the actual PNG without modifying it:

```sh
python -B constant_intensity_receipt.py plan.json delivered.png --plan-sha256 APPROVED_SHA256
```

It uses the PNG header and Pillow readback, not a displayed preview,
and returns 0 match, 1 difference, 2 unavailable. Scope is bounded
single-frame opaque grayscale PNG, not color-space interpretation.

```sh
python -S -B -m unittest test_constant_intensity_receipt
python -B -m unittest constant_intensity_native_checks
python -B constant_intensity_native.py
```
