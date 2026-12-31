# Missing values in stacked-area chart geometry

A successful chart build can turn a masked reading into a large
reported value and destroy the effective scale of valid scientific data.
The ordinary plotting behavior is discussed in
[Matplotlib issue #32912](https://github.com/matplotlib/matplotlib/issues/32912).

## Independently reproduced

Matplotlib 3.10.8 and NumPy 2.3.5 performed 96 new native plots:
three layers, eight missing-value patterns (including no missingness,
boundary, alternating and whole-layer missingness), two numeric dtypes
and two missingness representations. The independent cumulative
integer/null plan predicts both contiguous runs and bounds at each x.
42 of 48 direct masked-array plots disagree; the six no-mask cases
agree. All 48 explicit NaN controls agree.

## Verify plotted collection geometry

The independently approved JSON is a nonempty rectangular list of
series, in stacking order. Each sample is a nonnegative integer or
`null`. Missingness in a lower layer makes higher layers undefined.
Example:

```json
[[1,2,null,4,5,6],[2,2,2,2,2,2],[1,1,1,1,1,1]]
```

Capture the actual returned plot collection geometry, not a fabricated
geometry reconstructed from the intended data:

```python
from stackplot_receipt import capture
import json
polys = ax.stackplot(x, *series, baseline="zero")
with open("plotted.json", "w", encoding="utf-8") as f:
    json.dump(capture(polys), f)
```

```sh
python -S -B stackplot_receipt.py approved.json plotted.json --require-approved-sha256 APPROVED_FILE_SHA256
```

The consumer compares path coverage runs and exact lower/upper
sample envelopes. Exit 0 = match; 1 = different; 2 = unavailable.
Pin the independently approved source before plotting. The Python
receiver does not need NumPy or Matplotlib; the actual capture
adapter reads the collections returned by the producer. For a
known mask, explicitly converting to a floating array with NaN
for the missing positions is a successful control in these tests.

Scope: zero baseline, nonnegative integer data, integer x indices
starting at 0, no step/interpolation, cumulative values up to
2^53-1. The receipt checks per-path sample envelopes in data
coordinates, not path command topology, intersections, display
transforms, raster output, colors, labels, or arbitrary scientific
data. It does not authenticate an arbitrary third-party JSON capture.

## Replay

```sh
python -S -B -m unittest test_stackplot_receipt
python -m pip install matplotlib==3.10.8 numpy==2.3.5
python -B stackplot_replay.py
```

The replay also checks six real CLI controls, including wrong
approval pin, missing layer, changed bound, and a bridged gap.
No upstream software was modified or contacted.
