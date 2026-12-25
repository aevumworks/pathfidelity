import {optimize} from 'svgo';
import assert from 'node:assert/strict';

const shapes = {
  path: '<path d="M 10 20 H 110"/>',
  line: '<line x1="10" y1="20" x2="110" y2="20"/>',
  rect: '<rect x="10" y="10" width="100" height="20"/>',
  circle: '<circle cx="60" cy="20" r="15"/>',
  ellipse: '<ellipse cx="60" cy="20" rx="40" ry="12"/>',
  polyline: '<polyline points="10,20 60,20 110,30"/>',
  polygon: '<polygon points="10,20 60,10 110,30"/>'
};
const policies = [
  ['default', {}],
  ['multipass', {multipass:true}],
  ['unknown-default-only', {plugins:['removeUnknownsAndDefaults']}],
  ['keep-unknown-defaults', {plugins:[{name:'preset-default',params:{overrides:{removeUnknownsAndDefaults:false}}}]}],
  ['deliberate-removal', {plugins:[{name:'removeAttrs',params:{attrs:'pathLength'}}]}],
];
const captured = [];
for (const [name,shape] of Object.entries(shapes)) {
  const before = '<svg xmlns="http://www.w3.org/2000/svg" width="120" height="40">' +
    shape.replace('/>',' pathLength="50" fill="none" stroke="black" stroke-width="4" stroke-dasharray="10 10"/>') +
    '</svg>';
  const outputs={};
  for (const [label,config] of policies) {
    const after = optimize(before,config).data;
    const values = [...after.matchAll(/\bpathLength="([^"]+)"/g)].map(m=>m[1]);
    if(label==='deliberate-removal') assert.equal(values.length,0);
    outputs[label]=after;
  }
  captured.push({shape:name,source:before,default:outputs.default,attributeOnly:outputs["unknown-default-only"],keep:outputs["keep-unknown-defaults"]});
}
console.log(JSON.stringify(captured,null,2));

