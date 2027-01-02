# A bounded TV-L1 reference with a numerical certificate

[Produce and verify actual PNG outputs](TVL1-PNG-DELIVERY.md) with approved frame hashes, a stored feasible numerical witness, and a decoded-pixel gap threshold.

[OpenCV #32114](https://github.com/opencv/opencv/issues/32114) reports
an unstable multi-observation denoise_TVL1 iteration. For constant
images with one zero outlier and at least two 128 observations, the
unique per-pixel median 128 is also a global minimizer of the isotropic
TV plus sum-L1 fidelity objective: its gradient is zero.

We provide an independent, NumPy-only small-image reference for the
explicit objective

```text
minimize TV(x) + weight * sum_i ||x - observation_i||_1
subject to 0 <= x <= 1
```

It takes a bounded uint8 grayscale stack, normalizes to float64, uses
forward differences with zero outgoing boundary differences, their exact
adjoint, separate primal and extrapolated primal arrays, and the bound
||K||² <= 8 + M for M data terms. Both step sizes are
0.99/sqrt(8+M); the step product bound is 0.9801.

```python
import numpy as np
from tvl1_reference import solve

frames = np.full((20, 8, 8), 128, dtype=np.uint8)
frames[0] = 0
image, report = solve(frames, iterations=500)
pixels = np.rint(image * 255).astype(np.uint8)
print(report["gap"])
```

The returned image is a float64 array in [0,1], not quantized. The
report gives the primal objective and the feasible-dual lower bound:
for P projected to the isotropic unit disk and Q to the ±weight box,
with A = grad-adjoint(P) + sum(Q),

```text
dual_lower_bound = -sum(Q * observations) + sum(min(A, 0))
gap = primal - dual_lower_bound
```

These are floating-point numerical bounds, not formally rounded
certificates. Return after a fixed number of iterations; inspect the
gap before accepting a result. Bounding works for this explicitly
box-constrained normalized objective only. This is a reference solver,
not a drop-in OpenCV API, arbitrary denoising quality guarantee, or
production acceleration claim. Maximum 64 observations, one million
input pixel samples and 2,000 iterations; grayscale only.

## Reproducible actual-library experiments

Four observation counts (3,5,10,20), two outlier positions and nine
iteration counts (28–32, 500, 501, 1000, 1001), on actual 8×8 arrays. Two
installed OpenCV versions each executed 72 real denoiser calls.

| OpenCV | Calls differing from exact median | Largest pixel error | NumPy reference controls |
|---|---:|---:|---:|
| [4.14.0](tvl1-cv4-observed.json) | 70/72 | 128 | 8/8 exact |
| [5.1.0](tvl1-cv5-observed.json) | 70/72 | 128 | 8/8 exact |

The reference controls use 500 iterations and finish at the analytical
median (within 0.01 pixel units), with measured primal-dual gap below
1e-5. Even at the four longer iteration settings, 31/32 native calls per
version differ from the analytical median (maximum 110 pixel units).
For the 20-frame first-outlier case, the actual center pixel at 500/501
iterations is 38/222 and at 1000/1001 is 74/213. This is not a universal
convergence claim across other inputs or iterations.

A separate nonconstant random-stack fixture reduced the reference
numerical gap from about 22.75 at 10 iterations to 0.00327 at 1,000.
Independent dot-product tests check the gradient adjoint on rectangular
and one-pixel-wide boundaries; an analytical constant optimum checks the
dual bound. No private or external image data is used.

```sh
python -B -m unittest tvl1_reference_checks -v
python -B tvl1_native.py
```

The reference needs NumPy only; actual comparison needs OpenCV as well.
