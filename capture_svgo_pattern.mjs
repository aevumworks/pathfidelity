// Invented pattern tiles; actual SVGO output, no user SVG or external assets.
import {createRequire} from 'node:module';
import {resolve} from 'node:path';
const req=createRequire(resolve(process.argv[2],'package.json'));
const {optimize}=req('svgo');
const fixtures=[
  ['object-content','patternUnits="userSpaceOnUse" patternContentUnits="objectBoundingBox" width="10" height="10" viewBox="0 0 10 10"','<rect width="5" height="10" fill="red"/>'],
  ['user-content','patternUnits="userSpaceOnUse" patternContentUnits="userSpaceOnUse" width="10" height="10" viewBox="0 0 10 10"','<rect width="5" height="10" fill="red"/>'],
  ['default-tile','patternContentUnits="userSpaceOnUse" width="1" height="1" viewBox="0 0 1 1"','<rect width=".5" height="1" fill="red"/>'],
  ['different-viewbox','patternUnits="userSpaceOnUse" patternContentUnits="objectBoundingBox" width="10" height="10" viewBox="0 0 20 20"','<rect width="10" height="20" fill="red"/>'],
  ['offset-viewbox','patternUnits="userSpaceOnUse" patternContentUnits="objectBoundingBox" width="10" height="10" viewBox="10 0 10 10"','<rect x="10" width="5" height="10" fill="red"/>'],
  ['transformed-tile','patternUnits="userSpaceOnUse" patternContentUnits="objectBoundingBox" width="10" height="10" viewBox="0 0 10 10" patternTransform="rotate(15)"','<rect width="5" height="10" fill="red"/>'],
];
const results=fixtures.map(([id,attrs,content])=>{
  const source='<svg xmlns="http://www.w3.org/2000/svg" width="100" height="20"><defs><pattern id="p" '+attrs+'>'+content+'</pattern></defs><rect width="100" height="20" fill="white"/><rect width="100" height="20" fill="url(#p)"/></svg>';
  return {id,source,remove:optimize(source,{plugins:['removeViewBox']}).data,default:optimize(source).data};
});
console.log(JSON.stringify(results,null,2));
