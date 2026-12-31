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
