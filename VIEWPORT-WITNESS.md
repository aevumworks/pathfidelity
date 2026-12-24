# Identical SVG paths can scale differently

A preserving optimizer can leave every path unchanged but change the
coordinate mapping at another viewport size. An intrinsic-size
render alone can miss this. The optional helper compares the exact
root viewBox-to-viewport scale and translation at user-declared
positive viewport dimensions, separately from path geometry.

## Actual renderer and optimizer replay

SVGO 4.0.0 provides an explicit
[removeViewBox plugin](https://svgo.dev/docs/plugins/removeViewBox/)
which has a documented scaling caveat. It was removed from
[preset-default in SVGO 4](https://svgo.dev/docs/migrations/migration-from-v3-to-v4/).
The following is a deliberately configured negative control, not a
claim of a defect in the default optimizer.

Create a tiny fictional SVG in a scratch directory:

```xml
<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24"><path d="M2 2H20V20H2Z" fill="#1766aa"/></svg>
```

Save as original.svg. With SVGO 4.0.0 installed locally in the scratch
directory, run its public API selecting only removeViewBox:

```js
import { optimize } from "svgo";
import fs from "node:fs";
fs.writeFileSync("removed.svg", optimize(
  fs.readFileSync("original.svg", "utf8"),
  {plugins:["removeViewBox"]}
).data);
```

The output has the exact same path and fill but lacks viewBox.
For each original/candidate, create separate scratch copies with
root width and height set to 12, 24 and 48, leaving their other
attributes unchanged. Render each declared page size with Inkscape
1.4 using its export-area-page PNG option. Do not use an export
pixel-width option alone, which may resize an already laid-out page.

| Viewport | Original vs candidate nontransparent pixels | Different RGBA pixels |
| --- | ---: | ---: |
| 12 × 12 | 81 vs 100 | 53 |
| 24 × 24 | 324 vs 324 | 0 |
| 48 × 48 | 1296 vs 324 | 1108 |

This is a real standalone renderer experiment with explicit changed
root dimensions; it is not a browser CSS-resize result. The original
shape scales with the declared viewport, while the candidate's
unchanged user-coordinate shape gets clipped or stays at its original
pixel scale. The native-size pixel comparison passes but both resized
controls disagree.

## Run the attribute-only witness

```sh
python viewport_witness.py original.svg removed.svg --viewport 12 12 --viewport 24 24 --viewport 48 48
python -m unittest test_viewport_witness -v
```

The reported four exact fractions are scale-x, scale-y, translate-x,
translate-y, based on the
[SVG viewport mapping rules](https://www.w3.org/TR/SVG/coords.html).
In the example the original scales by 1/2, 1, 2; the candidate is
identity in each case. Exit 0 means the declared mappings agree at
all selected viewport sizes; 1 means some differ; 2 means an
unsupported/invalid comparison.

The helper reads only root attributes on trusted UTF-8 SVGs up to
1 MiB, with bounded fixed-point numbers and standard explicit
preserveAspectRatio alignments including meet/slice/none. It refuses
root style or transform attributes and document type/entity declarations.
It assumes supplied viewport dimensions are already resolved and their
origin is (0,0). It does not process CSS, scripts, external resources,
nested SVGs, clipping, content edits or visual appearance. Equal
root mappings do not prove equivalent rendering, and different
root mappings may be compensated by other deliberate edits. No
input files are modified, and no original customer asset was used.
