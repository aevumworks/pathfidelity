import test from 'node:test';
import assert from 'node:assert/strict';
import {review,reference} from './clip_varying_receipt.mjs';
const plan={near:1,far:100,fov:90,aspect:1,depthRange:'webgl',vertices:[{view:[1,0,-2],centerDepth:2,varying:0},{view:[2,1,-4],centerDepth:4,varying:1}],samples:[0,.5,1]};
test('analytic perspective varying midpoint',()=>{
 const clips=reference(plan),r=review(plan,clips);
 assert.equal(r.matched,true);assert.equal(r.samples[1].expected,1/3);
});
test('identical NDC but wrong relative w changes varying',()=>{
 const actual=reference(plan).map((c,i)=>c.map(x=>x*(i+1)));
 const r=review(plan,actual);
 assert.equal(r.matched,false);assert.ok(r.components.every(c=>c.screen&&c.depth));assert.equal(r.samples[1].actual,1/5);assert.equal(r.samples[1].matched,false);
});
test('uniform scaling preserves variation but not contractual w',()=>{
 const r=review(plan,reference(plan).map(c=>c.map(x=>2*x)));
 assert.equal(r.matched,false);assert.ok(r.samples.every(s=>s.matched));
});
test('invalid and explicit WebGPU range',()=>{
 assert.throws(()=>reference({...plan,near:0}));assert.throws(()=>review(plan,[[1,2,3,0],[1,2,3,4]]));
 const p={...plan,depthRange:'webgpu'};assert.equal(review(p,reference(p)).matched,true);
});
import {mkdtempSync,writeFileSync,rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
import {spawnSync} from 'node:child_process';
test('CLI exact plan pin and explicit statuses',()=>{
 const d=mkdtempSync(join(tmpdir(),'clip-plan-'));
 try{
  const p=join(d,'plan.json'),a=join(d,'actual.json'),raw=JSON.stringify(plan);
  writeFileSync(p,raw);writeFileSync(a,JSON.stringify(reference(plan)));
  const pin=createHash('sha256').update(raw).digest('hex');
  const run=()=>spawnSync(process.execPath,[fileURLToPath(new URL('./clip_varying_receipt.mjs',import.meta.url)),p,a,pin],{encoding:'utf8'});
  assert.equal(run().status,0);
  writeFileSync(a,JSON.stringify(reference(plan).map((c,i)=>c.map(x=>x*(i+1)))));assert.equal(run().status,1);
  writeFileSync(p,raw+' ');assert.equal(run().status,2);
 }finally{rmSync(d,{recursive:true,force:true});}
});
