# Camera-clipped picking for static mesh editors

A normal Three.js raycaster intersects geometry along a ray; that is not
the same contract as selecting geometry between the camera's near and far
planes. [Three.js #28026](https://github.com/mrdoob/three.js/issues/28026)
notes the distinction, including orthographic cameras with negative near
values.

The optional `clippedPickRay(THREE, ndc, camera)` builds a finite
camera segment by unprojecting NDC z=-1 and z=+1. It supports standard
finite WebGL perspective/orthographic cameras, including negative
orthographic near distances. Update the camera's world/projection
matrices first. It does not change the camera or execute a renderer.

```js
const ray = clippedPickRay(THREE, {x: 0.2, y: -0.3}, camera);
const intersections = ray.intersectObjects(staticMeshes, false);
```

The method does not model raster visibility, material discard, clipping
planes on individual objects, occlusion, sprite/line thresholds, alpha,
GPU deformation, or exact floating-point boundary contacts. The CPU
receipt below applies to known camera-parallel plane samples at distinct
depths away from exact near/far contacts.

```sh
python -S clipped_pick_receipt.py examples/clipped-pick/plan.json examples/clipped-pick/clipped.json --plan-sha256 df3377ecf4ca3d682ab469b6b114492c2225f81d82f209badad47bae86997504
```

The default observed roster fails the declared near-to-far selection
contract. The clipped roster passes. The independently approved plan
contains the depth interval and plane labels; the receipt computes the
required ordered identity list without Three.js.

## Actual native CPU experiment

In actual Three.js r187 and r188, 18 cases per release cover perspective,
positive-near orthographic and negative-near orthographic cameras,
three cursor coordinates and two camera transforms. All 36 default
raycaster rosters differ from the declared finite clip-segment contract;
all 36 clipped raycaster rosters match the independent depth oracle.
These are real CPU mesh intersections, not render/occlusion tests or
claims of a general library defect. Reproduce with
`node clipped_pick_native.mjs node_modules/three`.
