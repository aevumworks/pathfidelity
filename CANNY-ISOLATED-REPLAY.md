# Extreme signed gradients and exact high-threshold ties in Canny

[OpenCV issue #32084](https://github.com/opencv/opencv/issues/32084)
reports missing Canny edges from extreme signed 16-bit supplied
gradients. We independently reproduce the isolated-pixel part
using actual Linux CPU OpenCV wheels 4.14.0.94 and 5.1.0.95.
The narrow fixture is a 5-row image with one nonzero interior
gradient, all other supplied derivative pixels zero. It is not an
image-derived gradient, multi-pixel direction test or full Canny
implementation.

The independent integer oracle checks a **strict** strong-edge
threshold, using unbounded signed arithmetic:
L1 is `abs(dx)+abs(dy)>threshold`, L2 is
`dx*dx+dy*dy>threshold*threshold`. With zero neighbors and common
low/high thresholds, a strictly strong isolated pixel is sufficient
for the observed position and exactly one output edge. We separately
retain exact-threshold ties as their own comparison case.

For even gradient/threshold inputs, exact halving preserves both
strict comparisons without rounding, and avoids the extreme signed
16-bit magnitude. It is a controlled preflight/rescaling experiment:

```python
from canny_isolated_receipt import expected, scaled
print(expected(-32768,-32768,30000,True)) # True
print(scaled(-32768,-32768,30000,True))   # (-16384,-16384,15000)
```

The helper rejects odd gradients or thresholds, values outside signed
16-bit range, L2 thresholds above 32766, and unsupported threshold
types. It is not a general safe rescaling policy for arbitrary real
images, edge graphs or multi-pixel hysteresis.

## Real backend comparison

Six even gradient component values from −32768 to +32766, three
thresholds per norm, three widths (5/32/65), two norms, three process
backend modes: 1,944 isolated cases per OpenCV release. Each case uses a
native gradient pair and an exactly halved control. We explicitly set
one CPU thread and record whether IPP is enabled. The toggles apply only
inside the diagnostic script.

| Mode, per release | Native cases | Native differs | Halved control differs |
| --- | ---: | ---: | ---: |
| Optimizations off, IPP off | 648 | 55 | 0 |
| Optimized, IPP enabled | 648 | 15 | 12 |
| Optimized, IPP off | 648 | 55 | 0 |

Both releases yielded the same counts on the tested cloud CPU.
Across them, 250 of 3,888 native outputs differ from the strict
oracle. All 2,592 IPP-off halved controls match. The 24 remaining
IPP-enabled halved-control mismatches are **exact L2 threshold ties**
(the observed IPP path admits the boundary while the strict reference
excludes it). We therefore do not present halving as a universal fix.
The oracle and actual backend behavior should be kept distinct;
this test does not establish a universal OpenCV specification for
threshold equality, nor the exact cause of native errors.
No upstream patch or duplicate issue is submitted.

```sh
python -m pip install opencv-python-headless==5.1.0.95 numpy==2.3.5
python -B replay_canny_isolated.py
python -S -B -m unittest test_canny_isolated_receipt
```

Repeat in an isolated environment for 4.14.0.94. Full observed
reports: [4.14.0](canny-4.14.json), [5.1.0](canny-5.1.json).
Native counts can depend on the CPU/backend dispatch, so the CI
requires the explicit IPP-off control, not an identical count of
overflow failures on every host.
