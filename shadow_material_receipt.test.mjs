import test from 'node:test';
import assert from 'node:assert/strict';
import {reviewShadowDraws} from './shadow_material_receipt.mjs';
const row={name:'mesh',kind:'depth',map:false,alphaMap:false,displacementMap:false};
test('explicit sampler roster',()=>{
 assert.equal(reviewShadowDraws([row],[row]).matches,true);
 assert.deepEqual(reviewShadowDraws([row],[{...row,map:true}]).differences,[{index:0,fields:['map']}]);
 assert.deepEqual(reviewShadowDraws([row],[]).differences,[{index:0,fields:['missing']}]);
 assert.deepEqual(reviewShadowDraws([],[row]).differences,[{index:0,fields:['extra']}]);
 assert.throws(()=>reviewShadowDraws([row],[{...row,map:null}]));
});
