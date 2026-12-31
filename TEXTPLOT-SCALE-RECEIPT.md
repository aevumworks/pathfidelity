# Exact finite binary64 samples on an integer plot grid

[SymPy #32111](https://github.com/sympy/sympy/issues/32111) reports
that midpoint overflow can remove valid finite textplot points.
An independent local experiment with SymPy 1.14.0 used eight invented
finite ranges and three grid heights, with endpoints and midpoint as
each sample roster. Nine of 24 native rescale calls differ from the
exact nearest-integer mapping: six same-sign extreme ranges returned
only missing points; three spanning -1e308 to 1e308 collapsed all
points to the middle. The other 15 controls agree.

The receiver parses the approved decimal strings as binary64 values and
uses their exact rational representations. Grid coordinates are
round((x-low)*(height-1)/(high-low)), with ties to even. This avoids
intermediate overflow in midpoint and extent calculations. It is a
one-axis mapping contract (low maps to 0), not a full textplot renderer,
arbitrary precision decimal parser, or proof of general plotting correctness.
It rejects degenerate ranges, missing/nonfinite inputs and samples
outside the approved range.

Example plan:
```json
{"range":["-1e308","1e308"],"points":["-1e308","0","1e308"],"height":5}
```

```sh
python -S -B textplot_scale_receipt.py plan.json --require-plan-sha256 APPROVED_SHA256
python -S -B textplot_scale_receipt.py plan.json observed.json --require-plan-sha256 APPROVED_SHA256
python -S -B -m unittest test_textplot_scale_receipt
# Optional native replay, after separately installing sympy==1.14.0:
python -B textplot_scale_replay.py
```

The first command outputs [0,2,4]. The second compares an independently
recorded vector of integer indices or null and reports missing and
different positions. Exit 0 match, 1 mismatch, 2 unavailable.
