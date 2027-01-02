# Deliver a real TV-L1 grayscale PNG with a numerical witness

The [TV-L1 reference](TVL1-REFERENCE.md) returns a float image and
numerical primal-dual gap. That gap is not necessarily the gap of the
8-bit PNG delivered to a user: quantization can increase or decrease
the objective. This tool independently recomputes the gap on the
actual decoded PNG before accepting delivery.

## Provide an approved source plan

Use a JSON file next to the original single-frame, opaque 8-bit
grayscale PNGs. It specifies the ordered file names and exact SHA-256
digests, the sum-L1 weight, and the maximum accepted numerical gap per
image pixel (normalized [0,1] objective units):

```json
{"frames":[{"name":"frame-1.png","sha256":"ACTUAL_SOURCE_SHA256"}],
 "weight":1,"max_gap_per_pixel":0.0003}
```

Replace the example hash and separately record the plan's real SHA-256.
The producer uses the independent reference and serializes a numerical
dual witness. It creates a new output folder only if the quantized
file passes the approved threshold.

```sh
python tvl1_png_delivery.py produce approved.json new-result --plan-sha256 APPROVED_DIGEST --iterations 700
python tvl1_png_delivery.py verify approved.json new-result --plan-sha256 APPROVED_DIGEST
```

No original source file or existing destination is overwritten. The new
folder contains result.png and dual.bin. The binary witness has exactly
(M+2) × H × W little-endian float64 values: horizontal and vertical dual
fields followed by M observation dual fields, in row-major order.
The independent verifier checks finite feasible dual variables, uses
a separate difference/adjoint expression on actual decoded pixels, and
recomputes the primal and numerical gap rather than relying on a saved
solver report. The CLI reports source-independent PNG and witness digests.

Exit 0 meets the declared threshold; 1 is a valid but insufficient
numerical result (no new directory in produce mode); 2 is unavailable
evidence, invalid pin, existing destination, infeasible witness or I/O
failure. A failed physical write may leave a partial new directory.
The numerical bound uses floating point, not directed-rounding interval
arithmetic or a formally certified global bound. No arbitrary denoising
quality, color/metadata preservation, or concurrent-write guarantee.
Same-size grayscale frame stacks bounded to one million input samples,
64 frames, 2,000 iterations. NumPy and Pillow only; no OpenCV required.

## Actual PNG controls

The independent file replay uses a constant median-optimum stack and
a nonconstant seeded 3×8×8 grayscale stack. A correctly generated PNG
is reopened and accepted. One changed pixel is rejected; an infeasible
dual witness, wrong plan digest, and existing output are refused.

For the particular nonconstant stack at 700 iterations, the floating
solution gap per pixel is approximately 0.000084605. The actual
quantized PNG gap is approximately 0.000153430. A threshold of 0.0001
would accept the floating candidate but the tool refuses the PNG and
creates no output directory. A threshold of 0.0003 accepts the same
quantized result. The changed-pixel control's gap is 0.03462128.
These are actual fixture-specific observations, not general quality or
quantization error bounds.

[Pillow 12.2.0 / NumPy 2.6.0](tvl1-png-cv4-observed.json) ·
[Pillow 13.0.0 / NumPy 2.6.0](tvl1-png-cv5-observed.json).
Seven distinct actual CLI scenarios each; both library pairs match.

```sh
python -B -m unittest tvl1_reference_checks tvl1_png_delivery_checks -v
python -B tvl1_png_delivery_native.py
```
