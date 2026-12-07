import * as T from 'three';
import {mountModel} from './realm-model.mjs';

// The three batches retain the original triangles. Paper and wood sample the
// full photograph, while the book uses its occupied rectangle in the same camera.
async function projectDesk({gltf,ledger,bytes,signal,host}) {
  const film=ledger.track('material',new T.ShaderMaterial({
    uniforms:{plate:{value:null}, projection:{value:new T.Matrix4()}, crop:{value:new T.Vector4(0,0,1,1)}},
    side:T.DoubleSide,toneMapped:false,
    vertexShader:`uniform mat4 projection; varying vec4 photo;
      void main(){vec4 world=modelMatrix*vec4(position,1.);
      photo=projection*world;gl_Position=projectionMatrix*viewMatrix*world;}`,
    fragmentShader:`uniform sampler2D plate; uniform vec4 crop; varying vec4 photo;void main(){
      vec2 uv=clamp(photo.xy/photo.w*.5+.5,0.,1.);
      gl_FragColor=texture2D(plate,(uv-crop.xy)/crop.zw);
      #include <colorspace_fragment>
    }`,
  }));
  const bookFilm=ledger.track('material',film.clone());
  const plate=gltf.scene.getObjectByName('plate');
  plate.material=film; plate.castShadow=false;
  gltf.scene.getObjectByName('book').material=bookFilm;
  const lifetime=ledger.track('abort',new AbortController());
  const textures=new Map();
  async function decode(blobs,job) {
    const pair=[];
    for(const blob of blobs) {
      const image=await createImageBitmap(blob,{imageOrientation:'flipY'});
      if (job.aborted || lifetime.signal.aborted) {
        image.close();
        throw new DOMException('Study released','AbortError');
      }
      const texture=ledger.track('texture',new T.Texture(image));
      texture.colorSpace=T.SRGBColorSpace;
      texture.generateMipmaps=false; texture.minFilter=T.LinearFilter; texture.needsUpdate=true;
      pair.push(texture);
    }
    return pair;
  }
  textures.set(bytes.fit,await decode(bytes.images,signal));
  const loading=new Set();
  let last;
  return aspect=>{
    let fit=aspect<1?'narrow':'wide';
    if (!textures.has(fit)) {
      const requested=fit;
      if (!loading.has(requested)) {
        loading.add(requested);
        bytes.loadImages(requested,lifetime.signal).then(blobs=>decode(blobs,lifetime.signal)).then(pair=>{
          if (!lifetime.signal.aborted) { textures.set(requested,pair); host.scheduler.invalidate(); }
        }).catch(()=>{}).finally(()=>loading.delete(requested));
      }
      fit=bytes.fit;
    }
    if(last===fit)return;
    last=fit;
    const view=bytes.setup.views[fit];
    const anchor=new T.PerspectiveCamera(view.fov,view.canvas[0]/view.canvas[1],.025,12);
    anchor.position.fromArray(view.camera.position); anchor.up.fromArray(view.camera.up);
    anchor.lookAt(...view.camera.target); anchor.updateMatrixWorld();
    film.uniforms.projection.value.multiplyMatrices(anchor.projectionMatrix,anchor.matrixWorldInverse);
    bookFilm.uniforms.projection.value.copy(film.uniforms.projection.value);
    bookFilm.uniforms.crop.value.fromArray(view.bookUV);
    [film.uniforms.plate.value,bookFilm.uniforms.plate.value]=textures.get(fit);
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
