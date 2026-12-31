// Independent perspective depth-only edit contract. No renderer or GPU required.
import { openSync,readSync,closeSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { pathToFileURL } from 'node:url';
const finite=x=>typeof x==='number'&&Number.isFinite(x);
const vector=(x,n)=>Array.isArray(x)&&x.length===n&&x.every(finite);
const close=(a,b)=>Math.abs(a-b)<=1e-9*Math.max(1,Math.abs(a),Math.abs(b));
const keys=(x,n)=>x&&typeof x==='object'&&!Array.isArray(x)&&Object.keys(x).sort().join('|')===n.slice().sort().join('|');
export function reference(plan){
  if(!keys(plan,['near','far','fov','aspect','depthRange','vertices','samples']))throw Error('explicit perspective plan');
  const {near,far,fov,aspect,depthRange,vertices,samples}=plan;
  if(![near,far,fov,aspect].every(finite)||near<=0||far<=near||far>10000||near<0.001||fov<=10||fov>=170||aspect<0.1||aspect>10||!['webgl','webgpu'].includes(depthRange)||!Array.isArray(vertices)||vertices.length!==2||!Array.isArray(samples)||samples.length<1||samples.length>64||samples.some(t=>!finite(t)||t<0||t>1))throw Error('bounded camera and samples');
  const sy=1/Math.tan(fov*Math.PI/360),sx=sy/aspect;
  const zNdc=w=>depthRange==='webgl'?(far+near)/(far-near)-2*far*near/((far-near)*w):far/(far-near)-far*near/((far-near)*w);
  const clips=vertices.map(v=>{
    if(!keys(v,['view','centerDepth','varying'])||!vector(v.view,3)||!finite(v.centerDepth)||!finite(v.varying)||Math.abs(v.varying)>1e6||v.centerDepth<near||v.centerDepth>far)throw Error('bounded vertex');
    const [x,y,z]=v.view,w=-z;
    if(w<near||w>far||Math.abs(x)>10000||Math.abs(y)>10000)throw Error('positive in-range clip w');
    return [x*sx,y*sy,zNdc(v.centerDepth)*w,w];
  });
  return clips;
}
export function review(plan,actual){
  const expected=reference(plan);
  if(!Array.isArray(actual)||actual.length!==2||actual.some(v=>!vector(v,4)||v[3]<1e-9||v[3]>1e8||v.some(x=>Math.abs(x)>1e12)))throw Error('two finite positive-w clip vertices required');
  const ndc=v=>v.slice(0,3).map(x=>x/v[3]);
  const components=expected.map((v,i)=>({screen:ndc(v).slice(0,2).every((x,j)=>close(x,ndc(actual[i])[j])),depth:close(ndc(v)[2],ndc(actual[i])[2]),w:close(v[3],actual[i][3])}));
  const interp=(clips,t)=>{const a=(1-t)/clips[0][3],b=t/clips[1][3];return (a*plan.vertices[0].varying+b*plan.vertices[1].varying)/(a+b);};
  const samples=plan.samples.map(t=>{const a=interp(expected,t),b=interp(actual,t);return {t,expected:a,actual:b,matched:close(a,b)};});
  return {components,samples,matched:components.every(v=>v.screen&&v.depth&&v.w)&&samples.every(s=>s.matched)};
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
  try{
    if(process.argv.length!==5)throw Error('plan.json actual.json plan-sha256');
    const read=path=>{const fd=openSync(path,'r');try{const b=Buffer.alloc(65537);let n=0;while(n<b.length){const count=readSync(fd,b,n,b.length-n,null);if(!count)break;n+=count;}if(n>65536)throw Error('byte budget');return b.subarray(0,n);}finally{closeSync(fd);}};
    const raw=read(process.argv[2]),other=read(process.argv[3]);
    if(createHash('sha256').update(raw).digest('hex')!==process.argv[4])throw Error('plan pin');
    const result=review(JSON.parse(raw),JSON.parse(other));
    console.log(JSON.stringify(result));process.exitCode=result.matched?0:1;
  }catch(e){console.error('clip evidence unavailable');process.exitCode=2;}
}
