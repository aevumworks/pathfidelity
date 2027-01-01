# Bounds of the active triangle roster, rather than allocated geometry

A mesh preview may use an explicit `BufferGeometry.drawRange`, e.g. a
partially populated vertex buffer. The full allocated geometry is often a
poor reference for fitting the active subset into a preview. A longstanding
[Three.js issue #8690](https://github.com/mrdoob/three.js/issues/8690)
discusses this distinction. `Box3.setFromObject` gives whole-object bounds;
it is not claimed to have an active-draw-range contract.

This read-only receipt takes an independently approved position/index
snapshot, nonempty triangle-aligned draw range and column-major affine
world matrix. It visits referenced vertices only and computes the extrema
using exact rational values of the provided binary64 coordinates, then
rounds each reported coordinate once. The receiver bounds are compared
with a caller-supplied absolute coordinate tolerance (default zero).

```sh
python -S -B active_mesh_bounds.py examples/active-mesh/plan.json examples/active-mesh/whole-mesh.json --plan-sha256 13b24deda662bbdabc00edd08be6de32f9bd8eddb6428a4197384a626f8a402b
```

Exit 1 for whole allocated bounds, 0 if using `active-only.json`, 2 if
unavailable. The input is untouched. Capture actual stored position
values (e.g., float32 values read back from a BufferAttribute), not their
pre-conversion decimal approximations. This narrow contract excludes
material groups, morphs, skinning, instancing, clipping, shader effects,
camera-visible bounds and GPU rendering. It is not a survey or model
certification. The explicit triangle roster and affine world transform
must be chosen independently. The receiver values must be finite and
within the ordinary coordinate budget.

Two actual Three.js revisions (r187 and r188) each produced 24 CPU bounds
computations on synthetic indexed/nonindexed meshes, three draw ranges,
and four transforms (including reflection and shear). All 48 whole-object
bounds differed from the selected triangle contract; all 48 independently
trimmed geometry controls matched the exact receipt. No WebGL/WebGPU
render or visibility claim is made.

```sh
npm install --prefix /tmp/three --ignore-scripts three@0.188.0
python -B active_mesh_native.py /tmp/three/node_modules/three/build/three.module.js
python -S -B -m unittest test_active_mesh_bounds
```

Captures: [r187](active-mesh-187-observed.json),
[r188](active-mesh-188-observed.json).

## Capture the actual Three.js object

```js
import {snapshotActiveTriangleMesh} from './active_mesh_snapshot.mjs';
mesh.updateWorldMatrix(true, false); // caller chooses when to update
const plan = snapshotActiveTriangleMesh(mesh);
```

The optional snapshot helper does not modify the mesh; it obtains attribute
values via getters and captures the current world matrix. It resolves the
default unbounded draw count to the available range and rejects unsupported
material groups, normalized attributes, morphs, skinning and instances.
All 48 native plans were captured directly through this helper and checked
against the independently prepared synthetic rosters.

## Fit a fixed-direction orthographic preview

`active_mesh_frame.py` computes orthographic camera parameters using the
active extent. The camera looks along -Z with +Y up, and centers the
active XY bounds. It keeps the requested aspect and per-side viewport
padding (default 10%), and includes active depth in the clip range. This
is a fixed-direction framing helper, not automatic best-view selection.

```sh
python -S -B active_mesh_frame.py examples/active-mesh/plan.json --plan-sha256 13b24deda662bbdabc00edd08be6de32f9bd8eddb6428a4197384a626f8a402b --aspect 1.6 --padding 0.1
```

Use the resulting frame with `cameraFromActiveFrame(THREE, frame)` from
`active_mesh_projection.mjs`. `verifyActiveProjection(THREE, plan, camera,
frame.padding)` evaluates the actual selected vertices against the given
camera matrices in CPU normalized device coordinates; reject a result
that fails. The caller chooses when to update matrices. It is not a GPU
visibility, occlusion or depth-rasterization guarantee.

Across r187 and r188, 144 actual orthographic camera controls (24 meshes
× three aspects × two versions) tested 432 vertex projections. All
satisfied the 10% padding, with maximum absolute XY 0.8. All 144 shifted
camera controls were independently rejected.

![CPU-projected active triangle comparison](examples/active-mesh/frame-comparison.svg)

The sample is generated from real Three.js CPU projection points, not a
rendered WebGL screenshot. The same active triangle spans 2.3% × 1.9%
when using the full allocation and 80.0% × 64.0% with the active-triangle
frame. It intentionally depicts only the selected triangle.

```sh
python -B active_mesh_frame_native.py /tmp/three/node_modules/three/build/three.module.js
python -B active_mesh_preview.py /tmp/three/node_modules/three/build/three.module.js new-preview.svg
python -S -B -m unittest test_active_mesh_frame
```
