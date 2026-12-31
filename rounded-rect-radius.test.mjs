import test from "node:test";
import assert from "node:assert/strict";
import {resolve,review} from "./rounded-rect-radius.mjs";

test("resolve present percentage against its own viewport axis before copying and clamping",()=>{
  const p={viewport:[100,60],rectangle:[60,30],rx:{unit:"percent",value:20},ry:null};
  assert.deepEqual(resolve(p),{rx100:2000,ry100:1500});
  assert.equal(review(p,{rx100:2000,ry100:1200}).match,false);
  assert.deepEqual(resolve({...p,rx:null,ry:null}),{rx100:0,ry100:0});
  assert.throws(()=>resolve({...p,rx:{unit:"percent",value:-1}}));
  assert.throws(()=>review(p,{rx100:2000,ry100:12.5}));
});
test("independent arithmetic and wrong-copy controls over 9216 synthetic cases",()=>{
 const dims=[1,3,20,100],radii=[null,{unit:"user",value:0},{unit:"user",value:3},{unit:"percent",value:0},{unit:"percent",value:20},{unit:"percent",value:90}];
 let n=0,one=0,wrong=0;
 for(const vw of dims)for(const vh of dims)for(const w of dims)for(const h of dims)for(const rx of radii)for(const ry of radii){
   const p={viewport:[vw,vh],rectangle:[w,h],rx,ry};
   const val=(r,axis)=>r===null?0:r.unit==="user"?r.value:r.value*[vw,vh][axis]/100;
   const x=rx===null?val(ry,1):val(rx,0),y=ry===null?val(rx,0):val(ry,1);
   assert.equal(review(p,{rx100:Math.round(Math.min(x,w/2)*100),ry100:Math.round(Math.min(y,h/2)*100)}).match,true);
   n++;
   if((rx===null)!==(ry===null)){
     const p0=rx??ry;
     if(p0.unit==="percent"){
       one++;
       if(!review(p,{rx100:Math.round(Math.min(val(p0,0),w/2)*100),ry100:Math.round(Math.min(val(p0,1),h/2)*100)}).match)wrong++;
     }
   }
 }
 assert.deepEqual({n,one,wrong},{n:9216,one:1536,wrong:544});
});
