# Shadow-pass sampler declaration receipt

An ordinary shadow pass can receive textures that do not contribute to its
declared alpha or displacement calculation. A read-only draw-roster receipt
checks explicitly approved material kind, name and map/alphaMap/displacementMap
presence at the draw boundary. It does not change material state, compile
shaders, measure GPU work, or infer actual texture fetches or rendered pixels.

[Three.js issue #36214](https://github.com/mrdoob/three.js/issues/36214)
raises this material-assignment concern and includes a proposed upstream fix.
This is a separate offline acceptance experiment, not an upstream patch.
Actual Three.js r182 and r187 both execute the published WebGLShadowMap
implementation using ordinary native Three.js lights, materials, geometries,
scene and textures. The renderer draw/GL boundary is a deterministic test
double; no WebGL context or GPU is invoked.

Each version submits 8 directional depth and 48 point-light distance draws.
The explicit expected sampler policy keeps alpha-cutout and active
displacement controls, while requiring no sampler for opaque alpha or
zero-scale/zero-bias displacement controls. Each version differs in 21
draws (3 directional and 18 point), and the inactive and plain controls share
the same material object within each light. The other 35 draw observations
match the roster; the untextured control had no map at the observed boundary.
This does not prove a stale GPU program or quantify performance.

```sh
npm install --ignore-scripts three@0.187.0
node three-shadow-material-native.mjs ./node_modules/three
node --test shadow_material_receipt.test.mjs
```
