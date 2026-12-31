import {resolve} from "./rounded-rect-radius.mjs";
const percent=value=>({unit:"percent",value});
const cases=[
 {name:"rx-only-nonsquare",viewport:[100,60],rectangle:[60,30],rx:percent(20),ry:null},
 {name:"ry-only-nonsquare",viewport:[60,100],rectangle:[30,60],rx:null,ry:percent(20)},
 {name:"square-viewport-control",viewport:[100,100],rectangle:[60,50],rx:percent(20),ry:null},
 {name:"both-percent-control",viewport:[100,60],rectangle:[60,30],rx:percent(20),ry:percent(20)},
];
const attr=(key,value)=>value===null?"":` ${key}="${value.value}${value.unit==="percent"?"%":""}"`;
const svg=(p,radii)=>`<svg xmlns="http://www.w3.org/2000/svg" width="${p.viewport[0]}" height="${p.viewport[1]}"><rect x="10" y="10" width="${p.rectangle[0]}" height="${p.rectangle[1]}" fill="green"${radii}/></svg>`;
console.log(JSON.stringify(cases.map(({name,...p})=>{
 const e=resolve(p);
 return {name,expected:e,implicit:svg(p,attr("rx",p.rx)+attr("ry",p.ry)),explicit:svg(p,` rx="${e.rx100/100}" ry="${e.ry100/100}"`)};
})));
