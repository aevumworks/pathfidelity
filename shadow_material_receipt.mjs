// Compare an explicitly approved shadow-pass material draw roster.
// This is not a shader compiler, GPU benchmark, or renderer mutation.
const fields=['name','kind','map','alphaMap','displacementMap'];
function validate(rows){
 if(!Array.isArray(rows)||rows.length>4096) throw new Error('bounded draw roster required');
 for(const row of rows){
   if(row===null||typeof row!=='object'||typeof row.name!=='string'||!row.name||
      !['depth','distance'].includes(row.kind)||
      fields.slice(2).some(k=>typeof row[k]!=='boolean')) throw new Error('invalid shadow draw');
 }
}
export function reviewShadowDraws(approved,observed){
 validate(approved);validate(observed);
 const differences=[];
 for(let i=0;i<Math.max(approved.length,observed.length);i++){
   if(i>=approved.length||i>=observed.length){
     differences.push({index:i,fields:[i>=approved.length?'extra':'missing']});continue;
   }
   const mismatch=fields.filter(k=>approved[i][k]!==observed[i][k]);
   if(mismatch.length) differences.push({index:i,fields:mismatch});
 }
 return {matches:differences.length===0,approvedDraws:approved.length,observedDraws:observed.length,differences};
}
