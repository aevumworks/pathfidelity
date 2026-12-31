// Exact narrow SVG 1.1 rounded-rectangle radius projection.
export function resolve(plan) {
  if (plan===null||typeof plan!=="object"||Array.isArray(plan)||
      Object.keys(plan).sort().join(",")!=="rectangle,rx,ry,viewport") throw Error("explicit radius parameters required");
  const dims=v=>Array.isArray(v)&&v.length===2&&v.every(x=>Number.isInteger(x)&&x>=1&&x<=1000000);
  if(!dims(plan.viewport)||!dims(plan.rectangle))throw Error("positive bounded integer dimensions required");
  function length(value,axis){
    if(value===null)return null;
    if(typeof value!=="object"||Array.isArray(value)||Object.keys(value).sort().join(",")!=="unit,value"||
       !Number.isInteger(value.value)||value.value<0||value.value>1000000||
       !["user","percent"].includes(value.unit))throw Error("nonnegative integer user units or percent required");
    return value.value*(value.unit==="percent"?plan.viewport[axis]:100);
  }
  let x=length(plan.rx,0),y=length(plan.ry,1);
  if(x===null&&y===null)x=y=0;
  else if(x===null)x=y;
  else if(y===null)y=x;
  return {rx100:Math.min(x,plan.rectangle[0]*50),ry100:Math.min(y,plan.rectangle[1]*50)};
}
export function review(plan,observed){
  const expected=resolve(plan);
  if(observed===null||typeof observed!=="object"||Array.isArray(observed)||
     Object.keys(observed).sort().join(",")!=="rx100,ry100"||
     ![observed.rx100,observed.ry100].every(x=>Number.isSafeInteger(x)&&x>=0))throw Error("explicit centi-user-unit radii required");
  return {match:expected.rx100===observed.rx100&&expected.ry100===observed.ry100,expected,observed};
}
