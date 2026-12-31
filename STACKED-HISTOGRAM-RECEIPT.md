# Histogram counts and actual bar delivery

A plotted stacked histogram may return the right cumulative count
matrix while actually drawing different bars. The ordinary issue is
discussed in [Matplotlib #32901](https://github.com/matplotlib/matplotlib/issues/32901).

## Native evidence

Matplotlib 3.10.8, NumPy 2.3.5: 64 actual stacked histogram calls cover
2/3 series, zero/positive/negative/per-bin offsets, horizontal and
vertical orientations, bar and barstacked, and optional nonnegative
integer weights. All 64 returned the exact independently calculated
cumulative counts. 48 had incorrect rectangles (440 rectangles in
total). The 16 zero-offset native cases passed. A further 64 explicit
bar/barh drawing controls all match approved rectangle geometry.
The tested out-of-range values, rightmost included boundary, and
zero weights are handled by an independent per-bin counting oracle.

## Check your own actual result

Approve explicit integer bin edges, samples, integer weights (use 1
for unweighted), and one bottom per bin. For example:

```json
{"edges":[0,2,5],"groups":[[-1,0,2,5,6],[1,2]],"weights":[[9,2,3,4,9],[0,1]],"bottom":[3,-2]}
```

Capture actual histogram result and bar geometry:

```python
import json
from stacked_hist_receipt import capture
counts, edges, containers = ax.hist(groups, bins=bins, weights=weights,
                                    stacked=True, bottom=bottom, rwidth=1)
with open("observed.json", "w", encoding="utf-8") as f:
    json.dump(capture(counts, containers, "vertical"), f)
```

For horizontal plots use "horizontal". The capture uses actual
rectangle artists, not the returned count array to infer them.

```sh
python -S -B stacked_hist_receipt.py approved.json observed.json --require-approved-sha256 APPROVED_FILE_SHA256
```

Exit 0 = both agree; 1 = different (separate count/geometry verdicts);
2 = unavailable. The receiver is stdlib-only, read-only and does not
authenticate an arbitrary observation. Pin the source data before
plotting. Each rectangle consists of bin origin, bin width, value-axis
base and signed extent in native data coordinates. Exact bounded
integer inputs, nonnegative integral weights, full-bin width,
stacked count mode only (no density/cumulative mode, no log,
non-integer bins or other alignment). Does not certify display
transforms or raster appearance. The explicit-bar control uses
independent bin counts, not an independent histogram return value.

## Replay

```sh
python -S -B -m unittest test_stacked_hist_receipt
python -m pip install matplotlib==3.10.8 numpy==2.3.5
python -B stacked_hist_replay.py
```

Six CLI controls exercise real native geometry, explicit correct
geometry, changed counts, wrong bin position, missing layer, wrong
approval pin. No external asset or upstream code changes.
