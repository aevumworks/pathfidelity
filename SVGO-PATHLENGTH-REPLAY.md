# SVG length calibration can disappear in a default optimizer pipeline

The [previous three-renderer experiment](PATHLENGTH-RENDER-REPLAY.md)
showed a real Chrome raster difference from removing `pathLength`
while Inkscape and resvg did not exhibit that difference for the
original calibrated path. We next investigated the actual optimizer
output on seven original primitive shapes. This complements the
already open [SVGO circle issue #2310](https://github.com/svg/svgo/issues/2310);
it is not a claim of newly discovering that upstream issue.

## Actual published package comparison

Node 24.24.0, published SVGO versions 4.0.0 and 4.1.0 were installed
separately with package scripts disabled. Each test used identical
original stroke styling, `pathLength="50"` and dash array 10/10.
Five policies were evaluated for each of path, line, rect, circle,
ellipse, polyline, polygon. Two separate executions of each version
returned byte-identical reports, 35 cases per version.

| Policy | 4.0.0 retained value 50 | 4.1.0 retained value 50 |
| --- | ---: | ---: |
| Default | 1/7 (path only) | 1/7 (path only) |
| Default multipass | 1/7 (path only) | 1/7 (path only) |
| removeUnknownsAndDefaults only | 1/7 (path only) | 1/7 (path only) |
| Default preset disabling removeUnknownsAndDefaults | 7/7 | 7/7 |
| Deliberate removeAttrs control | 0/7 | 0/7 |

For both default packages, the original line is converted to a path
with the same straight centerline and dashed stroke but without
`pathLength`. The isolated plugin also drops it without converting
the line, identifying the attribute-removal boundary in these examples.

These are attribute-preservation checks on synthetic inputs, not a
full raster comparison of all seven optimized shapes. Disabling an
optimizer plugin is a useful control, **not proof that every other
property or image remains equivalent**. The earlier actual Chrome
path experiment explains why a renderer-aware follow-up is needed.
Do not file a duplicate issue based on the known attribute removal.

## Reproduce

Install each specified SVGO version in its own empty directory,
with scripts disabled. Run this source as an ES module. It prints
only the invented SVG outputs and retained calibration values.

```js
import {optimize} from 'svgo';
import assert from 'node:assert/strict';

const shapes = {
  path: '<path d="M 10 20 H 110"/>',
  line: '<line x1="10" y1="20" x2="110" y2="20"/>',
  rect: '<rect x="10" y="10" width="100" height="20"/>',
  circle: '<circle cx="60" cy="20" r="15"/>',
  ellipse: '<ellipse cx="60" cy="20" rx="40" ry="12"/>',
  polyline: '<polyline points="10,20 60,20 110,30"/>',
  polygon: '<polygon points="10,20 60,10 110,30"/>'
};
const policies = [
  ['default', {}],
  ['multipass', {multipass:true}],
  ['unknown-default-only', {plugins:['removeUnknownsAndDefaults']}],
  ['keep-unknown-defaults', {plugins:[{name:'preset-default',params:{overrides:{removeUnknownsAndDefaults:false}}}]}],
  ['deliberate-removal', {plugins:[{name:'removeAttrs',params:{attrs:'pathLength'}}]}],
];
for (const [name,shape] of Object.entries(shapes)) {
  const before = '<svg xmlns="http://www.w3.org/2000/svg" width="120" height="40">' +
    shape.replace('/>',' pathLength="50" fill="none" stroke="black" stroke-width="4" stroke-dasharray="10 10"/>') +
    '</svg>';
  for (const [label,config] of policies) {
    const after = optimize(before,config).data;
    const values = [...after.matchAll(/\bpathLength="([^"]+)"/g)].map(m=>m[1]);
    if(label==='deliberate-removal') assert.equal(values.length,0);
    console.log(JSON.stringify({shape:name,policy:label,values,after}));
  }
}

```

## Actual browser comparison of captured optimizer outputs

The [capture script](capture_svgo_pathlength.mjs) generates the
[28 synthetic SVG inputs and outputs](svgo-pathlength-captured.json)
with SVGO 4.1.0. All 21 optimized alternatives were verified
byte-identical to the previous actual optimizer outputs, not
hand-written approximations.

    python replay_svgo_pathlength_browser.py --browser google-chrome

The dedicated Chrome CI job compares alpha pixels of the original,
default result, isolated attribute-removal result, and the
attribute-preserving default override, for each of the seven shapes.
It also compares the default output to the isolated attribute
removal. Nonempty rendering and the seven-shape coverage are
required; the changed-pixel counts are observations, not hardcoded
expected visual results. Browser output is pending until the real
job has been inspected.

### Real Chrome results

The exact captured fixture at commit `e1814b542799269589958afeb23cde1a9d4fbb46`
ran in [hosted Chrome 159.0.8154.58](https://github.com/aevumworks/pathfidelity/actions/runs/51756500463/job/160001393996)
and the job succeeded. Counts below are the number of differing alpha
pixels out of 4,800 in the original 120×40 image for each shape.

| Shape | Default vs original | Only attribute-removal plugin vs original | Keep override vs original | Default vs isolated plugin |
|---|---:|---:|---:|---:|
| path | 0 | 0 | 0 | 0 |
| line | 200 | 200 | 0 | 0 |
| rect | 480 | 480 | 0 | 0 |
| circle | 320 | 320 | 0 | 0 |
| ellipse | 575 | 575 | 0 | 0 |
| polyline | 275 | 275 | 0 | 0 |
| polygon | 625 | 625 | 0 | 0 |

For this exact fixture and version, default optimization changes visible
alpha on six of seven shapes. Moreover the **entire alpha masks** of the
default and isolated attribute-removal outputs agree for every shape:
the isolated plugin reproduces the observed default difference. The
attribute-preserving override matches the approved original alpha mask
for all seven shapes. These actual browser results are narrower than
semantic or cross-renderer equivalence; RGB colors, animated states,
filters and other SVG content are not measured. Do not generalize the
workaround to other optimization contracts without testing them.
