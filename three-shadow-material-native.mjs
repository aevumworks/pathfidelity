import {pathToFileURL} from 'node:url';
import {resolve} from 'node:path';
import {reviewShadowDraws} from './shadow_material_receipt.mjs';
const path=resolve(process.argv[2]);
const T=await import(pathToFileURL(path+'/src/Three.js'));
const {WebGLShadowMap}=await import(pathToFileURL(path+'/src/renderers/webgl/WebGLShadowMap.js'));
let rows=[];
const noop=()=>{};
const objects={update:o=>o.geometry};
const props=new WeakMap();
let captured=[];
let groups=new WeakMap(),nextGroup=0;
const renderer={
  getRenderTarget:()=>null,getActiveCubeFace:()=>0,getActiveMipmapLevel:()=>0,
  state:{setBlending:noop,setScissorTest:noop,viewport:noop,buffers:{depth:{getReversed:()=>false,setTest:noop},color:{setClear:noop}}},
  setRenderTarget:noop,clear:noop,localClippingEnabled:false,properties:{get(o){if(!props.has(o))props.set(o,{});return props.get(o);}},
  renderBufferDirect(camera,scene,geometry,material,object){
    if(!groups.has(material))groups.set(material,nextGroup++);
    captured.push({materialGroup:groups.get(material),name:object.name,map:!!material.map,alphaMap:!!material.alphaMap,
      displacementMap:!!material.displacementMap,alphaTest:material.alphaTest,displacementScale:material.displacementScale,
      kind:material.isMeshDepthMaterial?'depth':material.isMeshDistanceMaterial?'distance':'other'});
  }
};
for(const lightKind of ['directional','point']){
 const scene=new T.Scene(), camera=new T.PerspectiveCamera(50,1,0.1,100);
 camera.position.set(0,2,8);camera.updateMatrixWorld();
 const light=lightKind==='point'?new T.PointLight():new T.DirectionalLight();
 light.position.set(3,5,3);light.castShadow=true;scene.add(light);
 const tex=new T.DataTexture(new Uint8Array([255,255,255,255]),1,1);
 const cases=[['opaque_map',{map:tex}],['opaque_alpha',{alphaMap:tex}],['zero_displacement',{displacementMap:tex,displacementScale:0,displacementBias:0}],
 ['active_map',{map:tex,alphaTest:.5}],['active_alpha',{alphaMap:tex,alphaTest:.5}],['active_displacement',{displacementMap:tex,displacementScale:1,displacementBias:0}],
 ['alpha_coverage',{map:tex,alphaToCoverage:true}],['plain',{}]];
 for(const [name,params] of cases){
  const g=new T.BoxGeometry();if(name==='plain')g.deleteAttribute('uv');
  const o=new T.Mesh(g,new T.MeshStandardMaterial(params));o.name=name;o.castShadow=true;o.frustumCulled=false;scene.add(o);
 }
 scene.updateMatrixWorld(true);
 const shadow=new WebGLShadowMap(renderer,objects,{maxTextureSize:4096});shadow.enabled=true;captured=[];groups=new WeakMap();nextGroup=0;
 shadow.render([light],scene,camera);
 const expected=[];
 const kind=lightKind==='point'?'distance':'depth';
 const explicit={
   opaque_map:[false,false,false],opaque_alpha:[false,false,false],zero_displacement:[false,false,false],
   active_map:[true,false,false],active_alpha:[false,true,false],active_displacement:[false,false,true],
   alpha_coverage:[true,false,false],plain:[false,false,false]
 };
 for(let i=0;i<(lightKind==='point'?6:1);i++){
   for(const [name,flags] of Object.entries(explicit)){
     expected.push({name,kind,map:flags[0],alphaMap:flags[1],displacementMap:flags[2]});
   }
 }
 const result=reviewShadowDraws(expected,captured);
 const group=captured[0].materialGroup;
 const sharedUnused=captured.filter(x=>['opaque_map','opaque_alpha','zero_displacement','plain'].includes(x.name))
   .every(x=>x.materialGroup===group);
 rows.push({light:lightKind,captures:captured,receipt:result,sharedUnused});
}
console.log(JSON.stringify({version:T.REVISION,scope:'native_shadow_material_mock_draw_boundary',rows}));
