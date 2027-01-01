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
with all 176 saturation controls accepted. Output header depth and decoded pixel values are checked separately.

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

It uses the PNG header and decoded sample readback, not a displayed preview,
and returns 0 match, 1 difference, 2 unavailable. Scope is bounded
single-frame opaque grayscale PNG, not color-space interpretation.

```sh
python -S -B -m unittest test_constant_intensity_receipt
python -B -m unittest constant_intensity_native_checks
python -B constant_intensity_native.py
```

## No-install acceptance using actual PNGs

The reader now decodes the supported grayscale PNG scanlines with Python's
standard library (all five standard row filters, bounded output) and no
Pillow installation. The 352 native/control files from the two original
imageio replays match an independent Pillow decoder in every reported
sample count and extrema. Only the conversion adapter requires NumPy.

Four actual synthetic files from imageio 2.39.0 plus the explicitly
approved scalar plans are available in `examples/constant-intensity-demo`:
one native and one saturated image for each of 8 and 16 bits. In particular,
the 8-bit 300-code input wraps to 44 under native conversion but is
correctly saturated to 255 in the control. The 16-bit 70,000 input wraps
to 4,464 instead of 65,535. Use:

```sh
python -S -B -m unittest test_constant_png_decode
```

No dependencies or image writes. This tests actual file CLI exit statuses
and independently constructed ordinary valid scanlines for each filter.

For example, these two commands report the actual wrapped and corrected
8-bit deliveries, exiting 1 and 0 respectively:

```sh
python -S -B constant_intensity_receipt.py examples/constant-intensity-demo/plan-8.json examples/constant-intensity-demo/native-8.png --plan-sha256 a8ee86e524438ab2881e10e8d00bfb376107941cfe236850cf27ea0a5ce9cb51
python -S -B constant_intensity_receipt.py examples/constant-intensity-demo/plan-8.json examples/constant-intensity-demo/saturated-8.png --plan-sha256 a8ee86e524438ab2881e10e8d00bfb376107941cfe236850cf27ea0a5ce9cb51
```

## Generate a known-level reference image without dependencies

For synthetic code-value controls, the standard-library reference writer
creates a new 8- or 16-bit grayscale PNG from the same independently
pinned plan, checks every delivered sample before publishing, and refuses
to replace the plan or any existing output. For example:

```sh
python -S -B constant_intensity_export.py examples/constant-intensity-demo/plan-16.json --plan-sha256 b0d362df3bb5d4a6b4577a9a4d1cca7ca7eb42c8802ada35b86a5c48ebd7a892 --out reference-16.png
```

The 60 seeded actual PNG shape/level controls are also read independently
by Pillow in the optional native suite. The output is a digital reference
level, not physical calibration or color-response certification. The new
file publication uses a same-directory staged file and a non-overwriting
hard link (unsupported filesystems report unavailable).
