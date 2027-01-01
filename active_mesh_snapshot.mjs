// Capture actual BufferAttribute values for an ordinary static Mesh.
// Supply a current matrixWorld; this helper does not update/render the mesh.
export function snapshotActiveTriangleMesh(mesh) {
  if (!mesh?.isMesh || mesh.isInstancedMesh || mesh.isSkinnedMesh || mesh.isBatchedMesh || Array.isArray(mesh.material))
    throw Error('ordinary single-material static mesh required');
  const g=mesh.geometry,p=g?.getAttribute('position');
  if (!p || p.itemSize!==3 || p.normalized || p.count<3 || p.count>100000 || g.groups.length || g.morphAttributes.position?.length)
    throw Error('ordinary unnormalized position attribute required');
  const positions=Array.from({length:p.count},(_,i)=>[p.getX(i),p.getY(i),p.getZ(i)]);
  const index=g.getIndex();
  if(index&&(index.count>300000||index.itemSize!==1||index.normalized))throw Error('index budget or format');
  const indices=index?Array.from({length:index.count},(_,i)=>index.getX(i)):null;
  const total=indices?.length??positions.length;
  const start=g.drawRange.start;
  const count=g.drawRange.count===Infinity?total-start:Math.min(g.drawRange.count,total-start);
  const matrix=mesh.matrixWorld.toArray();
  if(!Number.isInteger(start)||!Number.isInteger(count)||start<0||count<3||start%3||count%3)throw Error('nonempty triangle-aligned draw range required');
  if(positions.some(p=>p.some(v=>!Number.isFinite(v)||Math.abs(v)>1e12))||indices?.some(i=>!Number.isInteger(i)||i<0||i>=positions.length)||matrix.some(v=>!Number.isFinite(v)||Math.abs(v)>1e12)||[matrix[3],matrix[7],matrix[11],matrix[15]].some((v,i)=>v!==[0,0,0,1][i]))throw Error('invalid affine triangle roster');
  return {positions,indices,start,count,matrix};
}
