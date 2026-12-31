// Native Three.js CPU matrices on invented vertices, not GPU/renderer output.
import {pathToFileURL} from 'node:url';
import {resolve} from 'node:path';
import {review} from './clip_varying_receipt.mjs';
import {createHash} from 'node:crypto';
const T=await import(pathToFileURL(resolve(process.argv[2],'build/three.module.js')).href);
const rows=[];
for(const depthRange of ['webgl','webgpu'])for(const near of [.1,.5])for(const fov of [60,90])for(const aspect of [1,1.5])for(const ratio of [1,1.05,1.25])for(const direction of [false,true]){
 const camera=new T.PerspectiveCamera(fov,aspect,near,100);
 camera.coordinateSystem=depthRange==='webgl'?T.WebGLCoordinateSystem:T.WebGPUCoordinateSystem;camera.updateProjectionMatrix();
 const vertices=[{view:[-.1,.2,-1],centerDepth:ratio,varying:0},{view:[.4,-.1,-4],centerDepth:4/ratio,varying:10}];
 if(direction)vertices.reverse();
 const plan={near,far:100,fov,aspect,depthRange,vertices,samples:[.1,.25,.5,.75,.9]};
 const direct=vertices.map(v=>{const c=new T.Vector4(...v.view,1).applyMatrix4(camera.projectionMatrix);const center=new T.Vector4(0,0,-v.centerDepth,1).applyMatrix4(camera.projectionMatrix);c.z=center.z/center.w*c.w;return c;});
 const reproj=direct.map(c=>{const view=c.clone().applyMatrix4(camera.projectionMatrixInverse);view.divideScalar(view.w);return view.applyMatrix4(camera.projectionMatrix);});
 for(const [method,clips] of [['direct',direct],['roundtrip',reproj]]){
  const r=review(plan,clips.map(v=>v.toArray()));
  rows.push({depthRange,near,fov,aspect,ratio,direction,method,screenDepth:r.components.every(c=>c.screen&&c.depth),w:r.components.every(c=>c.w),varying:r.samples.every(s=>s.matched),matched:r.matched});
 }
}
const counters=method=>{const r=rows.filter(x=>x.method===method);return {cases:r.length,screenDepth:r.filter(x=>x.screenDepth).length,wMismatches:r.filter(x=>!x.w).length,varyingMismatches:r.filter(x=>!x.varying).length,matches:r.filter(x=>x.matched).length};};
console.log(JSON.stringify({three:T.REVISION,direct:counters('direct'),roundtrip:counters('roundtrip'),rowsSha256:createHash('sha256').update(JSON.stringify(rows)).digest('hex')},null,2));
