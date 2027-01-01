import {pathToFileURL} from 'node:url';
import path from 'node:path';
import {snapshotActiveTriangleMesh} from './active_mesh_snapshot.mjs';
import assert from 'node:assert/strict';
const T = await import(pathToFileURL(path.resolve(process.argv[2])).href);
const positions=[[-1,0,0],[2,1,0],[0,3,2],[10,10,10],[13,9,10],[11,12,13],[-90,20,7],[-80,15,9],[-85,25,6]];
const matrices=[
 [1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1],
 [2,0,0,0,0,-1,0,0,0,0,3,0,5,-3,9,1],
 [0,1,0,0,-1,0,0,0,0,0,1,0,7,2,-5,1],
 [-1,1,0,0,0,2,0,0,0,0,1,0,20,5,0,1]
];
const arr = b=>({min:b.min.toArray(),max:b.max.toArray()});
const rows=[];
for(const indices of [null,[3,5,4,6,8,7,0,2,1]])for(const start of [0,3,6])for(const matrix of matrices){
 const count=3;
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(positions.flat(),3));if(indices)g.setIndex(indices);g.setDrawRange(start,count);
 const mesh=new T.Mesh(g);mesh.matrixAutoUpdate=false;mesh.matrix.fromArray(matrix);mesh.updateMatrixWorld(true);
 const native=arr(new T.Box3().setFromObject(mesh,true));
 const active=(indices??positions.map((_,i)=>i)).slice(start,start+count);
 const controlG=new T.BufferGeometry();controlG.setAttribute('position',new T.Float32BufferAttribute(active.flatMap(i=>positions[i]),3));
 const controlMesh=new T.Mesh(controlG);controlMesh.matrixAutoUpdate=false;controlMesh.matrix.fromArray(matrix);controlMesh.updateMatrixWorld(true);
 const control=arr(new T.Box3().setFromObject(controlMesh,true));
 const plan=snapshotActiveTriangleMesh(mesh);
 assert.deepEqual(plan,{positions,indices,start,count,matrix});
 rows.push({plan,native,control});
}
const defaultG=new T.BufferGeometry();defaultG.setAttribute('position',new T.Float32BufferAttribute(positions.flat(),3));
const defaultMesh=new T.Mesh(defaultG);defaultMesh.updateMatrixWorld(true);
assert.equal(snapshotActiveTriangleMesh(defaultMesh).count,9);
defaultG.setIndex([0,1,2]);assert.equal(snapshotActiveTriangleMesh(defaultMesh).count,3);
defaultG.addGroup(0,3,0);assert.throws(()=>snapshotActiveTriangleMesh(defaultMesh));
console.log(JSON.stringify({revision:T.REVISION,rows}));
