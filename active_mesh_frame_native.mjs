import {readFileSync} from 'node:fs';import {pathToFileURL} from 'node:url';import path from 'node:path';import assert from 'node:assert/strict';
import {cameraFromActiveFrame,verifyActiveProjection} from './active_mesh_projection.mjs';
const T=await import(pathToFileURL(path.resolve(process.argv[2])).href);
const rows=JSON.parse(readFileSync(0,'utf8'));let checks=0,maxXY=0,maxDepth=0,rejected=0;
for(const {plan,frame} of rows){
 const camera=cameraFromActiveFrame(T,frame);
 const r=verifyActiveProjection(T,plan,camera,frame.padding);
 assert(r.matched);checks+=r.checks;maxXY=Math.max(maxXY,r.maxXY);maxDepth=Math.max(maxDepth,r.maxDepth);
 // Move the camera viewport by twice its width; independent projection
 // verification must catch a bad camera even with plausible extent data.
 camera.position.x+=2*(camera.right-camera.left);camera.updateMatrixWorld(true);
 assert(!verifyActiveProjection(T,plan,camera,frame.padding).matched);rejected++;
}
console.log(JSON.stringify({revision:T.REVISION,cameras:rows.length,vertexChecks:checks,shiftedCameraRejected:rejected,maxXY,maxDepth}));
