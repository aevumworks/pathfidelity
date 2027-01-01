// CPU projection verification for a known active triangle snapshot.
// Accept the caller's actual Three.js namespace and OrthographicCamera.
export function cameraFromActiveFrame(T, frame) {
  const camera=new T.OrthographicCamera(...frame.frustum);
  camera.position.fromArray(frame.position);
  camera.updateMatrixWorld(true);
  return camera;
}
export function verifyActiveProjection(T, plan, camera, padding, tolerance=1e-10) {
  if (!camera.isOrthographicCamera || !Number.isFinite(padding) || padding<0 || padding>=.49 || !Number.isFinite(tolerance)||tolerance<0) throw Error('ordinary orthographic camera and tolerance required');
  const matrix=new T.Matrix4().fromArray(plan.matrix);
  const indices=(plan.indices??plan.positions.map((_,i)=>i)).slice(plan.start,plan.start+plan.count);
  if(indices.length!==plan.count||!indices.length)throw Error('incomplete active range');
  let maxXY=0,maxDepth=0;const points=[];
  for(const i of indices){
    const v=new T.Vector3().fromArray(plan.positions[i]).applyMatrix4(matrix).project(camera);
    if(![v.x,v.y,v.z].every(Number.isFinite))throw Error('nonfinite projected position');
    maxXY=Math.max(maxXY,Math.abs(v.x),Math.abs(v.y));maxDepth=Math.max(maxDepth,Math.abs(v.z));points.push(v.toArray());
  }
  return {checks:points.length,maxXY,maxDepth,matched:maxXY<=1-2*padding+tolerance&&maxDepth<=1+tolerance,points};
}
