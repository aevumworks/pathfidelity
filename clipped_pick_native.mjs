import { pathToFileURL } from 'node:url';
import { resolve } from 'node:path';
import { clippedPickRay } from './clipped_pick_ray.mjs';

const THREE=await import(pathToFileURL(resolve(process.argv[2],'build/three.module.js')).href);
const cases=[];
for (const kind of ['perspective','ortho-positive','ortho-negative']) {
  const near=kind==='ortho-negative'?-2:1, far=8;
  for (const rotated of [false,true]) {
    const camera=kind==='perspective'?new THREE.PerspectiveCamera(55,1.4,near,far):new THREE.OrthographicCamera(-3,3,2,-2,near,far);
    if(rotated) {
      camera.position.set(4,-2,7);
      camera.rotation.set(.3,-.6,.2);
    }
    camera.updateProjectionMatrix();
    camera.updateMatrixWorld(true);
    for (const [x,y] of [[-.6,-.4],[0,0],[.5,.7]]) {
      const coords={x,y};
      const depths=[near-.3,near+.2,(near+far)/2,far-.2,far+.3];
      const meshes=depths.map((d,i)=>{
        // Independent analytic view-space placement of centers, not unprojection.
        const scale=kind==='perspective'?d*Math.tan(55*Math.PI/360):1;
        const px=kind==='perspective'?x*scale*1.4:x*3;
        const py=kind==='perspective'?y*scale:y*2;
        const m=new THREE.Mesh(new THREE.PlaneGeometry(.4,.4),new THREE.MeshBasicMaterial({side:THREE.DoubleSide}));
        m.name='plane-'+i;
        m.position.set(px,py,-d).applyMatrix4(camera.matrixWorld);
        m.quaternion.copy(camera.quaternion);
        m.updateMatrixWorld(true);
        return m;
      });
      const names=ray=>[...new Set(ray.intersectObjects(meshes,false).map(h=>h.object.name))];
      const normal=new THREE.Raycaster();
      normal.setFromCamera(coords,camera);
      const actual=names(normal), corrected=names(clippedPickRay(THREE,coords,camera));
      const expected=depths.map((d,i)=>({d,name:'plane-'+i})).filter(p=>p.d>near&&p.d<far).map(p=>p.name);
      cases.push({kind,rotated,coords,near,far,depths,expected,actual,corrected});
      meshes.forEach(m=>{m.geometry.dispose();m.material.dispose()});
    }
  }
}
console.log(JSON.stringify({version:THREE.REVISION,cases},null,2));
