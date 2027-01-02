# SVG polygon layers as editable PowerPoint objects

![Original five-layer geometry](svg-pptx-demo/mountain.svg)

[Download the actual editable five-shape PowerPoint](svg-pptx-demo/mountain.pptx).
The file is generated with python-pptx and its native editable freeforms,
not an embedded raster or SVG image. The separate SVG is the approved
source. This is a narrow, loss-refusing converter, not a generic SVG
importer or pixel-render comparison.

## Supported input

- UTF-8 SVG with only a root viewBox, direct polygon elements, unique
  ASCII IDs, decimal point pairs, explicit six-digit RGB fill and
  stroke="none".
- Fit centered within a 16:9 slide without stretching. Exact rational
  arithmetic maps the viewBox to integral EMU coordinates. Reject
  nonintegral targets instead of silently rounding.
- Preserve native freeform vertex order, shape roster/z-order,
  explicit RGB/no-stroke declarations. No CSS, transforms, gradients,
  groups, curves, masks, clipping, text, opacity, invisible elements,
  scripts, or external resource access. It does not certify visual
  pixels or theme effects.

## Create or accept a file

```sh
python -m pip install python-pptx==1.0.2
python -B svg_pptx_polygon.py svg-pptx-demo/mountain.svg editable.pptx --svg-sha256 83f4ee81487033cdb5c659274355cf47f307c48a586cddbe78beec307b374ec4 --create
python -S -B svg_pptx_polygon.py svg-pptx-demo/mountain.svg editable.pptx --svg-sha256 83f4ee81487033cdb5c659274355cf47f307c48a586cddbe78beec307b374ec4
```

Second command uses standard library only. Source and delivered
document remain separate. Create verifies the candidate before
exclusive publication, refuses an existing path, and independently
checks the actual written file. Exit 0 accepted, 1 changed result,
2 unsupported/unavailable. Downloaded demo SHA-256: `28dfffcc6db2b9d53f9c3876174f116b510d384cedd112c34f0af52c789b80b8`.

Native 0.6.22 and 1.0.2 each generated two sample presentations and
eight modified copies (20 actual packages total): correct files
accepted, all 16 changes to color, vertex, order or roster rejected.
The square viewBox test checks centered fit and fractional input
coordinates. Four standard-library tests, plus native captures
replayed in CI. No visual-renderer or actual Microsoft PowerPoint
UI claim.

## Portable read-only trial

[Download the 44.3 KiB ZIP](svg-pptx-kit.zip), extract, and follow
`TRY.txt`. It includes the editable five-layer PowerPoint, original
SVG, deliberately different-color approval SVG and a dependency-free
`verify.pyz`. Three CLI outcomes: matching source (0), changed moon
color with the same five correct geometries (1), and invalid pin (2).
Python 3.10+ only; no third-party modules, Office or API. The zipapp
cannot create or edit files and verifies actual stored geometry.

ZIP SHA-256: `8846cfec06a9037bd106fda2ca48a79464e511961ff3ecacac8a031a9acf4b71`.
The deterministic builder uses the fixed source and PPTX pins; tests
rebuild the same bytes and execute an isolated extracted copy.
