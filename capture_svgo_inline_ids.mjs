import { optimize } from 'svgo';
import assert from 'node:assert/strict';

function svg(id,colors) {
  return `<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24"><defs><linearGradient id="${id}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="${colors[0]}"/><stop offset="1" stop-color="${colors[1]}"/></linearGradient></defs><rect width="24" height="24" fill="url(#${id})"/></svg>`;
}
const source=[svg('red-gradient',['#e01818','#ff9020']),svg('blue-gradient',['#193dd7','#00beda'])];
const variants={source};
const paths=['light/badge.svg','dark/badge.svg'];
const run=(paths,prefixes)=>source.map((data,i)=>optimize(data,{
  path:paths[i],plugins:['cleanupIds',prefixes?{name:'prefixIds',params:{prefix:prefixes[i]}}:'prefixIds']
}).data);
variants.default_prefix=run(paths);
variants.explicit_prefix=run(paths,['light-badge','dark-badge']);
variants.normalized_basename=run(['icons/foo.bar.svg','icons/foo_bar.svg']);
const ids=values=>values.map(v=>[...v.matchAll(/\bid="([^"]+)"/g)].map(m=>m[1]));
for(const [name,values] of Object.entries(variants)){
  const found=ids(values);
  assert.ok(found.every(x=>x.length===1));
  values.forEach((v,i)=>assert.ok(v.includes(`url(#${found[i][0]})`)));
  assert.equal(found[0][0]===found[1][0],['default_prefix','normalized_basename'].includes(name));
}
console.log(JSON.stringify({variants,ids:Object.fromEntries(Object.entries(variants).map(([k,v])=>[k,ids(v)]))},null,2));
