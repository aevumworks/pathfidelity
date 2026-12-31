// Conservative geometric alpha witnesses for a filled untransformed rounded rect.
import {resolve} from "./rounded-rect-radius.mjs";
export function classify(plan,origin,px,py){
 const {rx100,ry100}=resolve(plan);
 if(!Array.isArray(origin)||origin.length!==2||!origin.every(v=>Number.isInteger(v)&&Math.abs(v)<=1000000)||
    !Number.isInteger(px)||!Number.isInteger(py)||Math.abs(px)>1000000||Math.abs(py)>1000000||rx100<=0||ry100<=0)
   throw Error("positive radii and bounded integral coordinates required");
 const rx=BigInt(rx100),ry=BigInt(ry100);
 const ax=BigInt(origin[0])*100n+rx,bx=BigInt(origin[0]+plan.rectangle[0])*100n-rx;
 const ay=BigInt(origin[1])*100n+ry,by=BigInt(origin[1]+plan.rectangle[1])*100n-ry;
 // One-pixel guard around the actual pixel, excluding edge-adjacent evidence.
 const l=BigInt(px-1)*100n,r=BigInt(px+2)*100n,t=BigInt(py-1)*100n,b=BigInt(py+2)*100n;
 const delta=(p,lo,hi)=>p<lo?lo-p:p>hi?p-hi:0n;
 const minGap=(a,b,lo,hi)=>b<lo?lo-b:a>hi?a-hi:0n;
 const max=(a,b)=>a>b?a:b;
 const test=(dx,dy)=>dx*dx*ry*ry+dy*dy*rx*rx;
 const limit=rx*rx*ry*ry;
 const maxValue=test(max(delta(l,ax,bx),delta(r,ax,bx)),max(delta(t,ay,by),delta(b,ay,by)));
 const minValue=test(minGap(l,r,ax,bx),minGap(t,b,ay,by));
 return maxValue<limit?"opaque":minValue>limit?"transparent":"boundary";
}
