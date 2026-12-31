# Streamplot normalization-domain receipt

A positive scientific color grid can have the expected broad domain,
but the actual plotted normalization may autoscale using the first
arrow only. An apparently successful plot can use a collapsed or
clipped color range. See the ordinary plotting issue
[Matplotlib #32913](https://github.com/matplotlib/matplotlib/issues/32913).

## Native evidence

Matplotlib 3.10.8 and NumPy 2.3.5: 32 native synthetic streamplots
cover 2 grid sizes, 2 positive fields, linear and logarithmic
normalization, and four modes (automatic, either single explicit
bound, both explicit). All 24 automatic/partially explicit domains
differ from their approved full-grid policy; all eight both-explicit
controls match. A representative [2,13] domain collapses to
[4.341463414634147,4.341463414634147] with one observed arrow
face color instead of 22 in the explicit control. Color counts
are a diagnostic, not a complete visual/color-map test.

## Check the actual normalization of your plot

The independent JSON plan provides canonical Python `float.hex()`
tokens for the finite source-grid values. A null bound requires
full-grid minimum or maximum, respectively. A finite token means
an explicitly approved bound; intentional narrower domains are
not mistaken for accidental clipping. Log normalization requires
positive source values; constant domains are valid if intended.

```json
{"normalization":"linear","values_hex":["0x1.0000000000000p+1","0x1.a000000000000p+3"],"vmin_hex":null,"vmax_hex":null}
```

Capture actual line artist normalization and diagnostics (before
adding a colorbar or otherwise mutating the artist):

```python
from streamplot_domain_receipt import capture
import json
sp = ax.streamplot(x, y, U, V, color=C, norm=norm)
with open("observed.json", "w", encoding="utf-8") as f:
    json.dump(capture(sp.lines.norm, [p.get_facecolor() for p in ax.patches]), f)
```

Use fresh axes containing only this plot if arrow diagnostics matter.

```sh
python -S -B streamplot_domain_receipt.py approved.json observed.json --require-approved-sha256 APPROVED_FILE_SHA256
```

Exit 0 = selected domain and normalization agree, 1 = difference,
2 = invalid/unavailable evidence. The receiver is stdlib-only and
compares exact finite binary64 numerical values (signed zeros equal).
It does not authenticate arbitrary capture files, infer intended
bounds from the artist, validate trajectory sampling, actual visual
colors, colorbar behavior, masks, nonlinear custom normalization,
or raster fidelity. Arrow counts are diagnostics independent of
the domain verdict.

## Reproduce

```sh
python -S -B -m unittest test_streamplot_domain_receipt
python -m pip install matplotlib==3.10.8 numpy==2.3.5
python -B streamplot_domain_replay.py
```

Five actual CLI controls cover collapsed domain, corrected domain,
wrong norm, missing bound and wrong approval pin. All files are
synthetic and no external service or upstream code modification is required.
