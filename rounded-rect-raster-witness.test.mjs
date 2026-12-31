import test from "node:test";
import assert from "node:assert/strict";
import {resolve} from "./rounded-rect-radius.mjs";
import {classify} from "./rounded-rect-raster-witness.mjs";
const plans=[{"viewport":[100,60],"rectangle":[60,30],"rx":{"unit":"percent","value":20},"ry":null},{"viewport":[60,100],"rectangle":[30,60],"rx":null,"ry":{"unit":"percent","value":20}},{"viewport":[100,100],"rectangle":[60,50],"rx":{"unit":"percent","value":20},"ry":null},{"viewport":[100,60],"rectangle":[60,30],"rx":{"unit":"percent","value":20},"ry":{"unit":"percent","value":20}},{"viewport":[200,50],"rectangle":[140,40],"rx":{"unit":"percent","value":20},"ry":null},{"viewport":[50,200],"rectangle":[40,140],"rx":null,"ry":{"unit":"percent","value":20}}];
test("guarded opacity witnesses agree with independent floating point sampled checks",()=>{
 let counts={opaque:0,transparent:0,boundary:0},checks=0;
 for(const plan of plans){
  const {rx100,ry100}=resolve(plan),rx=rx100/100,ry=ry100/100,w=plan.rectangle[0],h=plan.rectangle[1];
  const gap=(p,l,r)=>Math.max(l-p,0,p-r);
  for(let y=0;y<plan.viewport[1];y++)for(let x=0;x<plan.viewport[0];x++){
   const c=classify(plan,[10,10],x,y);counts[c]++;
   if(c==="boundary")continue;
   for(let dy=-1;dy<=2;dy++)for(let dx=-1;dx<=2;dx++){
    const n=(gap(x+dx,10+rx,10+w-rx)/rx)**2+(gap(y+dy,10+ry,10+h-ry)/ry)**2;
    assert.ok(c==="opaque"?n<1+1e-12:n>1-1e-12);
    checks++;
   }
  }
 }
 assert.deepEqual({counts,checks},{"counts":{"opaque":14724,"transparent":28644,"boundary":4632},"checks":693888});
});
test("reject zero radii and noninteger origins",()=>{
 assert.throws(()=>classify({...plans[0],rx:null,ry:null},[10,10],0,0));
 assert.throws(()=>classify(plans[0],[10.5,10],0,0));
});
