import * as T from 'three';

// The board, print and lettering share the hinge coordinate system. The print
// in the GLB is a four-vertex quad; split long triangle edges before shading.
function slicedPaper(mesh) {
  const source = mesh.geometry.clone().applyMatrix4(mesh.matrix);
  const {position, normal, uv} = source.attributes;
  const attributes = {position: [], normal: [], uv: []};
  function vertex(i) {
    return [position.getX(i), position.getY(i), position.getZ(i),
      normal.getX(i), normal.getY(i), normal.getZ(i), uv?.getX(i) || 0, uv?.getY(i) || 0];
  }
  function split(a,b,c) {
    const ab = Math.abs(a[2]-b[2]), bc = Math.abs(b[2]-c[2]), ca = Math.abs(c[2]-a[2]);
    if (Math.max(ab,bc,ca) > .009) {
      if (bc > ab && bc >= ca) return split(b,c,a);
      if (ca > ab && ca > bc) return split(c,a,b);
      const mid = a.map((v,i)=>(v+b[i])*.5);
      split(a,mid,c);
      split(mid,b,c);
      return;
    }
    for (const v of [a,b,c]) {
      attributes.position.push(...v.slice(0,3));
      attributes.normal.push(...v.slice(3,6));
      attributes.uv.push(...v.slice(6));
    }
  }
  const index = source.index;
  for (let i=0; i<(index?.count ?? position.count); i+=3) {
    split(...[i,i+1,i+2].map(k=>vertex(index ? index.getX(k) : k)));
  }
  const result = new T.BufferGeometry();
  for (const [name,data] of Object.entries(attributes)) {
    result.setAttribute(name,new T.Float32BufferAttribute(data,name==='uv' ? 2 : 3));
  }
  source.dispose();
  return result;
}

export function bindPageCurl(nodes) {
  const amplitude = {value:0};
  const depth = new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking});
  function bind(material) {
    const previous = material.onBeforeCompile;
    const key = material.customProgramCacheKey();
    material.customProgramCacheKey = ()=>key+'/hinged-cotton';
    material.onBeforeCompile = function(program, renderer) {
      previous.call(this,program,renderer);
      // Zero height and slope at the hinge and the rear pop-up mounting tongue.
      program.uniforms.turnBow = amplitude;
      program.vertexShader = 'uniform float turnBow;\n' + program.vertexShader
        .replace('#include <beginnormal_vertex>', `#include <beginnormal_vertex>
          float s = clamp(-position.z / .084, 0., 1.);
          objectNormal.z += objectNormal.y * turnBow * 37.39991 * sin(6.2831853 * s);`)
        .replace('#include <begin_vertex>', `#include <begin_vertex>
          float wave = sin(3.14159265 * clamp(-position.z / .084, 0., 1.));
          transformed.y += turnBow * wave * wave;`);
    };
  }
  bind(depth);
  for (const name of ['Illustrated card geometry','P110_Print','P110_Title']) {
    const mesh = nodes.get(name);
    const previous = mesh.geometry;
    mesh.geometry = slicedPaper(mesh);
    previous.dispose();
    mesh.position.set(0,0,0);
    mesh.quaternion.identity();
    mesh.scale.setScalar(1);
    mesh.updateMatrix();
    bind(mesh.material);
    mesh.customDepthMaterial = depth;
  }
  return {amplitude, dispose:()=>depth.dispose()};
}

export function pageDive(view, target, pageCenter, baseFov) {
  const start = new T.Vector3(), via = new T.Vector3(), end = new T.Vector3();
  const aim = new T.Vector3();
  return progress=>{
    const t = progress, q = 1-t;
    start.copy(view.position);
    end.copy(start).lerp(pageCenter,.28);
    via.copy(start).lerp(end,.50);
    via.y += .024;
    view.position.copy(start).multiplyScalar(q*q)
      .addScaledVector(via,2*q*t).addScaledVector(end,t*t);
    view.lookAt(aim.copy(target).lerp(pageCenter,t));
    const fov = baseFov - 3*t;
    if (fov !== view.fov) { view.fov=fov; view.updateProjectionMatrix(); }
  };
}
