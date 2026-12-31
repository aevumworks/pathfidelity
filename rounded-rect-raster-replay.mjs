import {resolve} from "./rounded-rect-radius.mjs";
import {classify} from "./rounded-rect-raster-witness.mjs";
const plans=[{"viewport":[100,60],"rectangle":[60,30],"rx":{"unit":"percent","value":20},"ry":null},{"viewport":[60,100],"rectangle":[30,60],"rx":null,"ry":{"unit":"percent","value":20}},{"viewport":[100,100],"rectangle":[60,50],"rx":{"unit":"percent","value":20},"ry":null},{"viewport":[100,60],"rectangle":[60,30],"rx":{"unit":"percent","value":20},"ry":{"unit":"percent","value":20}},{"viewport":[200,50],"rectangle":[140,40],"rx":{"unit":"percent","value":20},"ry":null},{"viewport":[50,200],"rectangle":[40,140],"rx":null,"ry":{"unit":"percent","value":20}}];
const names=["rx-only-nonsquare","ry-only-nonsquare","square-control","both-percent-control","rx-only-wide","ry-only-tall"];
const attr=(k,v)=>v===null?"":` ${k}="${v.value}${v.unit==="percent"?"%":""}"`;
const svg=(p,attrs)=>`<svg xmlns="http://www.w3.org/2000/svg" width="${p.viewport[0]}" height="${p.viewport[1]}"><rect x="10" y="10" width="${p.rectangle[0]}" height="${p.rectangle[1]}" fill="green"${attrs}/></svg>`;
const output=plans.map((p,i)=>{
 const expected=resolve(p),[w,h]=p.viewport,opaque=[],transparent=[];
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){
   const c=classify(p,[10,10],x,y);
   if(c==="opaque")opaque.push(y*w+x);
   else if(c==="transparent")transparent.push(y*w+x);
 }
 return {name:names[i],w,h,expected,opaque,transparent,implicit:svg(p,attr("rx",p.rx)+attr("ry",p.ry)),
 explicit:svg(p,` rx="${expected.rx100/100}" ry="${expected.ry100/100}"`)};
});
console.log(JSON.stringify(output));
