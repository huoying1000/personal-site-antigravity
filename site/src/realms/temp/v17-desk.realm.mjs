import * as T from 'three';
import {mountModel} from './v17-room.realm.mjs';

// Project the original V17 baked photograph onto its matching static meshes;
// the book takes its baked light from the matching full frame on its own geometry.
async function projectDesk({gltf,ledger,bytes,signal}) {
  const uniforms={plate:{value:null}, projection:{value:new T.Matrix4()}};
  const film=ledger.track('material',new T.ShaderMaterial({
    uniforms,side:T.DoubleSide,toneMapped:false,
    vertexShader:`uniform mat4 projection; varying vec4 photo;
      void main(){vec4 world=modelMatrix*vec4(position,1.);
      photo=projection*world;gl_Position=projectionMatrix*viewMatrix*world;}`,
    fragmentShader:`uniform sampler2D plate; varying vec4 photo;void main(){
      gl_FragColor=texture2D(plate,clamp(photo.xy/photo.w*.5+.5,0.,1.));
      #include <colorspace_fragment>
    }`,
  }));
  const bookFilm=ledger.track('material',film.clone());
  const textures={};
  for(const fit of ['wide','narrow','bookWide','bookNarrow']) {
    const image=await createImageBitmap(bytes[fit],{imageOrientation:'flipY'});
    const tex=ledger.track('texture',new T.Texture(image));
    signal.throwIfAborted();
    tex.colorSpace=T.SRGBColorSpace;
    tex.generateMipmaps=false;
    tex.minFilter=T.LinearFilter;
    tex.needsUpdate=true;
    textures[fit]=tex;
  }
  const staticNames=new Set(bytes.setup.staticDepthNodes);
  gltf.scene.traverse(object=>{
    const index=gltf.parser.associations.get(object)?.nodes;
    const name=gltf.parser.json.nodes[index]?.name;
    if(name==='Book_Pivot') object.traverse(mesh=>{if(mesh.isMesh) mesh.material=bookFilm;});
    if(staticNames.has(name)){
      object.traverse(mesh=>{if(mesh.isMesh && !/^Backdrop/.test(mesh.material.name)){
        mesh.material=film;
        mesh.castShadow=false;
      }});
    }
  });
  let last;
  return aspect=>{
    const fit=aspect<1?'narrow':'wide';
    if(last===fit)return;
    last=fit;
    const view=bytes.setup.views[fit];
    const anchor=new T.PerspectiveCamera(view.fov,view.canvas[0]/view.canvas[1],.025,12);
    anchor.position.fromArray(view.camera.position);
    anchor.up.fromArray(view.camera.up);
    anchor.lookAt(...view.camera.target);
    anchor.updateMatrixWorld();
    uniforms.projection.value.multiplyMatrices(anchor.projectionMatrix,anchor.matrixWorldInverse);
    uniforms.plate.value=textures[fit];
    bookFilm.uniforms.projection.value.copy(uniforms.projection.value);
    bookFilm.uniforms.plate.value=textures[fit==='narrow'?'bookNarrow':'bookWide'];
  };
}
export const deskModule = {
  mount(bytes, pose, signal, owner) {
    return mountModel('study',bytes,signal,owner,aspect=>{
      const view = bytes.setup.views[aspect < 1 ? 'narrow' : 'wide'];
      return {eye:view.camera.position, at:view.camera.target, up:view.camera.up, fov:view.fov};
    },projectDesk);
  },
};
