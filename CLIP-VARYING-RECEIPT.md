# Perspective depth edits must preserve varying ownership

After a depth-only change to two projected line vertices, the screen position
and normalized depth may be perfectly preserved while the homogeneous clip
coordinate **w** changes relative to the other vertex. Perspective-correct
interpolation depends on reciprocal w:

`v(t) = ((1-t)*v0/w0 + t*v1/w1) / ((1-t)/w0 + t/w1)`.

The independent receipt calculates standard perspective projection from
declared camera parameters and positive in-range view-space depths. Two
expanded vertices provide a separate center-depth target and scalar varying.
The verifier compares normalized XY, normalized Z, the expected clip w, and
varying values at declared screen fractions. A common homogeneous scaling
preserves the varying but still violates this explicit depth-only w contract.
It is a CPU mathematical acceptance tool, not a rasterizer.

```sh
node clip_varying_receipt.mjs plan.json actual.json PLAN_SHA256
node --test clip_varying_receipt.test.mjs
```

Plan fields: near, far, fov (vertical degrees), aspect, depthRange
(webgl/webgpu), exactly two vertices (view: [x,y,z], centerDepth, varying),
samples (screen fractions in [0,1]). Actual: two [x,y,z,w] arrays. Trusted local
JSON up to 64 KiB; exit 0 matches, 1 differs, 2 invalid evidence.

## Native CPU matrix control

Motivated by [Three.js #36205](https://github.com/mrdoob/three.js/issues/36205).
The reporter proposed a fix. The release source of Line2NodeMaterial r187 and
r188 shifts clip z to endpoint NDC depth times w, then setupPosition uses
inverse projection and homogeneous normalization before reprojection.
Our test uses real Three.js PerspectiveCamera and Vector4 matrices, with
identity model/view transforms and invented already expanded vertices.
No browser, shader compilation, clipping, actual WebGL/WebGPU renderer, or
pixel output was exercised.

Per version, 96 cases per method (2 clip ranges × 2 near planes × 2 FOVs ×
2 aspects × 3 depth ratios × 2 vertex orders). Direct clip edit passes all 96;
inverse-project/normalize/reproject preserves all 96 NDC endpoints but changes
w and varying interpolation in 64/96. The 32 unchanged-depth controls match.
This demonstrates a mathematical cause under the selected contract, not
a complete reproduction or fix of the rendering bug. Replay:

```sh
npm install --ignore-scripts --no-audit --no-fund three@0.188.0
node three-clip-varying-native.mjs node_modules/three
```
