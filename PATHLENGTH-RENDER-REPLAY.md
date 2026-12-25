# A negative renderer control for SVG path-length calibration

The SVG 2 [path distance specification](https://www.w3.org/TR/SVG2/paths.html#PathLengthAttribute) describes author-supplied length calibration for distance-along-path operations, including stroke operations. A centerline check alone cannot cover these presentation semantics.

We used original horizontal 100-unit path fixtures, transparent 120×40 output, a butt-ended black 4-unit stroke, and compared actual alpha masks. The four fixtures vary only the length calibration or numeric dash lengths: pathLength 50 + 10/10 dash; omitted pathLength + 10/10 dash; explicit 20/20 dash without calibration; neutral pathLength 100 + 10/10 dash.

Actual results on Inkscape 1.4 and @resvg/resvg-js 2.6.2:

| Fixture | Inkscape painted center-row runs | resvg painted center-row runs |
|---|---|---|
| calibrated (50) | five 10-pixel runs | five 10-pixel runs |
| omitted | five 10-pixel runs | five 10-pixel runs |
| explicit 20/20 | three 20-pixel runs | three 20-pixel runs |
| neutral (100) | five 10-pixel runs | five 10-pixel runs |

In **both tested renderer builds**, the calibrated mask was byte-identical to the omitted-attribute mask and differed from the explicit 20/20 positive control. The neutral mask matched the omitted mask. Inkscape was tested twice with identical outcomes. This is a negative control: these builds did not exhibit the intended calibration difference for this fixture. A successful screenshot comparison in either build therefore would not establish that removing the attribute is safe in another renderer. A local Chromium executable was unavailable; no browser outcome is claimed. This is not a general SVG conformance determination, a recommendation to remove the attribute, or an animation fidelity test.

## Reproduce the Inkscape control

Python with Pillow and Inkscape on PATH. Each generated original SVG and raster is temporary. Center-row runs use alpha >127; masks are compared in full, not by run count alone.

```python
"""Original pathLength stroke calibration replay; no external artwork."""
import json
from pathlib import Path
import subprocess
import tempfile
from PIL import Image


def svg(path, calibration, dash):
    pl = "" if calibration is None else f' pathLength="{calibration}"'
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="120" height="40" viewBox="0 0 120 40"><path d="M 10 20 H 110"{pl} fill="none" stroke="black" stroke-width="4" stroke-linecap="butt" stroke-dasharray="{dash}"/></svg>',encoding="utf-8")


def alpha(path):
    with Image.open(path) as im:
        return im.convert("RGBA").getchannel("A")


def runs(mask):
    y=20
    on=[x for x in range(mask.width) if mask.getpixel((x,y))>127]
    if not on:
        return []
    result=[]
    start=last=on[0]
    for x in on[1:]:
        if x!=last+1:
            result.append([start,last+1])
            start=x
        last=x
    result.append([start,last+1])
    return result


def render(dir, name, calibration, dash):
    source=dir/(name+".svg")
    image=dir/(name+".png")
    svg(source, calibration, dash)
    subprocess.run(["inkscape",str(source),"--export-area-page",f"--export-filename={image}"],
                   check=True,capture_output=True)
    return alpha(image)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        dir=Path(tmp)
        original=render(dir,"calibrated",50,"10 10")
        omitted=render(dir,"omitted",None,"10 10")
        explicit=render(dir,"explicit",None,"20 20")
        same=render(dir,"neutral",100,"10 10")
        print(json.dumps({"calibrated_runs":runs(original),"omitted_runs":runs(omitted),
                          "explicit_runs":runs(explicit),"neutral_runs":runs(same),
                          "calibrated_matches_omitted":original.tobytes()==omitted.tobytes(),
                          "calibrated_matches_explicit":original.tobytes()==explicit.tobytes(),
                          "neutral_matches_omitted":same.tobytes()==omitted.tobytes()}))


if __name__ == "__main__":
    main()
```

## Reproduce resvg

In a separate empty directory install `@resvg/resvg-js@2.6.2` with npm scripts disabled, save the following as `resvg.mjs` and run it. It writes four original PNGs into that empty directory. Apply the same alpha-mask and center-row sampling functions above to the four PNG paths.

```js
import { Resvg } from '@resvg/resvg-js';
import {writeFileSync} from 'node:fs';
for(const [name,cal,dash] of [['calibrated',50,'10 10'],['omitted',null,'10 10'],['explicit',null,'20 20'],['neutral',100,'10 10']]){
 const attr=cal===null?'':` pathLength="${cal}"`;
 const svg=`<svg xmlns="http://www.w3.org/2000/svg" width="120" height="40" viewBox="0 0 120 40"><path d="M 10 20 H 110"${attr} fill="none" stroke="black" stroke-width="4" stroke-linecap="butt" stroke-dasharray="${dash}"/></svg>`;
 writeFileSync(name+'.png',new Resvg(svg).render().asPng());
}
```

## Real browser replay (separate from rasterizer controls)

Run the original [local browser fixture](pathlength-browser-fixture.html) with an installed Chrome executable:

    python replay_pathlength_browser.py --browser google-chrome

The script loads only the authored fixture and compares actual RGBA-derived
alpha masks in a browser canvas. The omitted, explicit-dash and neutral
positive/negative controls must pass. The calibrated result is reported
as observed rather than asserted in advance. A dedicated Ubuntu GitHub
Actions job runs this check. Browser results are not claimed until the
actual job output has been inspected.

### Observed Chrome result, independently hosted

The actual [hosted Chrome job](https://github.com/aevumworks/pathfidelity/actions/runs/51754483458/job/159994791865)
ran commit `d9fe952406d99123f6403d11a3fcbea9d3c00c3d` with Google Chrome
159.0.8154.58 and exited successfully. Unlike the two offline renderers,
Chrome painted the calibrated fixture as three 20-pixel runs at
[10,30), [50,70), [90,110). The full alpha mask matched the explicit
20/20 control and **did not** match the omitted-attribute mask. The
neutral and all other controls passed.

Thus the same `pathLength` removal appears harmless in the tested
Inkscape/resvg rasterizations but changes the rendered result in the
actual tested Chrome build. These measurements are within each renderer
on this original straight path, not a universal cross-renderer
conformance statement. In particular, matching pixels in an export
engine that ignores a presentation feature cannot justify deleting it
from an SVG intended for a browser.
