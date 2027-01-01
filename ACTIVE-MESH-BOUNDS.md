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
