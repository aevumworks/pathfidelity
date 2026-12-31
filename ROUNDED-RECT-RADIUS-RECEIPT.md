# Exact SVG 1.1 rounded rectangle radius receipt

CairoSVG issue [#462](https://github.com/Kozea/CairoSVG/issues/462) describes
a difference when the omitted radius is treated as another percentage.
The SVG 1.1 [rectangle rules](https://www.w3.org/TR/SVG11/shapes.html#RectElement)
and [viewport percentage units](https://www.w3.org/TR/SVG11/coords.html#Units)
motivate a narrow, exact user-space projection. Do not assume this is
an SVG 2/CSS rule or an assertion about all renderers.

Given integer viewport dimensions, integer rectangle dimensions in the
same user space, and explicit nonnegative integer radii in user units
or percent (null = omitted), resolve the specified radius against its
own axis, copy its resolved length if the other is absent, then clamp
each independently to half the rectangle dimension. Both absent is zero.
Results are exact integer hundredths of a user unit. No SVG parsing,
CSS, transformations, invalid attributes, physical units or pixel
coverage are inferred.

```js
import {resolve,review} from "./rounded-rect-radius.mjs";
const plan={viewport:[100,60],rectangle:[60,30],
            rx:{unit:"percent",value:20},ry:null};
console.log(resolve(plan)); // {rx100:2000, ry100:1500}
console.log(review(plan,{rx100:2000,ry100:1200}).match); // false
```

Executed in the hosted JavaScript runtime: 9,216 synthetic combinations
checked against a separate arithmetic formulation. In the 1,536 cases
with one omitted radius and a percentage, a simulated incorrect
copy-before-unit-resolution algorithm differed in 544 cases. Those
numbers describe only the finite grid, not actual renderer incidence.
No native renderer was available during this local check.

```sh
node --test rounded-rect-radius.test.mjs
```

The optional native replay generates four original SVG fixtures and
compares the alpha coverage of implicit versus explicitly resolved
radii with CairoSVG. The workflow records actual pixel differences;
no native results are claimed until it completes.

```sh
node rounded-rect-replay.mjs | python rounded-rect-native.py
```

## Actual native observation

The [pinned CairoSVG 2.9.1 job](https://github.com/aevumworks/pathfidelity/actions/runs/53028797525)
completed: implicit versus explicit resolved radii differed at 178 alpha
pixels for rx-only and 177 for ry-only. Square-viewport and both-percent
controls had zero differing pixels. These are four synthetic cases, not a
general renderer conformance claim.

## Independent guarded raster witness

The follow-up checks geometric alpha occupancy rather than relying solely
on agreement between two renderings. For the positive-radii, opaque-filled,
untransformed rectangle contract, an exact integer ellipse-distance
test classifies the entire pixel square expanded by a one-pixel guard.
Strictly interior guarded pixels require alpha 255, strictly exterior
guarded pixels require alpha 0. The others are deliberately not judged,
to avoid antialiasing and boundary ambiguity. Coordinates are signed
integer user units; transforms, strokes, clipping, masks, opacity and
color are not inferred.

Hosted JavaScript checked 48,000 pixel locations: 14,724 opaque witnesses,
28,644 transparent witnesses and 4,632 excluded boundary pixels.
693,888 independent floating point point samples agree with the exact
classifier. This is geometric evidence, not a native pixel observation.

The [initial native guarded comparison](https://github.com/aevumworks/pathfidelity/actions/runs/53029143955)
showed zero disagreement at every guarded witness in the four initial
cases, despite the earlier 178/177 differing alpha edge pixels. This is
a meaningful limitation, not proof of full-image equality. Two further
wide/tall fixtures exercise a larger geometric radius discrepancy; the
simulated incorrect model differs from the correct model at eight cells
each that are confidently classified by both. The [six-case native job](https://github.com/aevumworks/pathfidelity/actions/runs/53029256839) actually observed 136 nonzero-alpha exterior witnesses in each wider/taller implicit case (272 total), while all 43,368 guarded witnesses of the explicitly resolved cases matched. This is evidence that the larger defect survives the conservative guard; it does not say the original small defects are absent.

```sh
node --test rounded-rect-raster-witness.test.mjs
node rounded-rect-raster-replay.mjs | python rounded-rect-raster-native.py
```

The second command checks the actual native alpha channels on six original
SVGs. It reports separate opaque/exterior failures for implicit and explicit
radii. The [observed native report](rounded-rect-raster-observed.json) records the completed six-case output. A passing
guarded sample set is not a guarantee of equality of edge pixels.
