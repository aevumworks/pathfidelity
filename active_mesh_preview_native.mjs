import {readFileSync} from 'node:fs';import {pathToFileURL} from 'node:url';import path from 'node:path';import {cameraFromActiveFrame,verifyActiveProjection} from './active_mesh_projection.mjs';
const T=await import(pathToFileURL(path.resolve(process.argv[2])).href);const {plan,frames}=JSON.parse(readFileSync(0,'utf8'));
console.log(JSON.stringify({revision:T.REVISION,frames:frames.map(frame=>verifyActiveProjection(T,plan,cameraFromActiveFrame(T,frame),frame.padding))}));
