/** Construct a finite near-to-far camera ray for static mesh editor selection.
 * The caller must supply current camera projection/world matrices.
 * Not a renderer, occlusion test, material visibility or general picking policy.
 */
export function clippedPickRay(THREE, coords, camera) {
  if (!(camera.isPerspectiveCamera || camera.isOrthographicCamera) ||
      camera.coordinateSystem !== THREE.WebGLCoordinateSystem || camera.reversedDepth ||
      !Number.isFinite(camera.near) || !Number.isFinite(camera.far) ||
      camera.near >= camera.far || (camera.isPerspectiveCamera && camera.near <= 0) ||
      !Number.isFinite(coords.x) || !Number.isFinite(coords.y) ||
      Math.abs(coords.x)>1 || Math.abs(coords.y)>1) {
    throw new Error("ordinary finite WebGL camera and in-viewport NDC required");
  }
  const origin = new THREE.Vector3(coords.x, coords.y, -1).unproject(camera);
  const end = new THREE.Vector3(coords.x, coords.y, 1).unproject(camera);
  const delta = end.sub(origin);
  const length = delta.length();
  if (!(length>0) || !Number.isFinite(length)) throw new Error("invalid camera segment");
  const ray = new THREE.Raycaster(origin,delta.divideScalar(length),0,length);
  ray.camera=camera;
  return ray;
}
