import * as T from 'three';
import {mountModel} from './realm-model.mjs';

// The three batches retain the original triangles. Paper and wood sample the
// full photograph, while the book uses its occupied rectangle in the same camera.
async function projectDesk({gltf,ledger,bytes,signal,host,backdrop}) {
  const film=ledger.track('material',new T.ShaderMaterial({
    uniforms:{plate:{value:null}, projection:{value:new T.Matrix4()}, crop:{value:new T.Vector4(0,0,1,1)}},
    side:T.DoubleSide,toneMapped:false,
    vertexShader:`uniform mat4 projection; varying vec4 photo;
      void main(){vec4 world=modelMatrix*vec4(position,1.);
      photo=projection*world;gl_Position=projectionMatrix*viewMatrix*world;}`,
    fragmentShader:`uniform sampler2D plate; uniform vec4 crop; varying vec4 photo;void main(){
      vec2 uv=photo.xy/photo.w*.5+.5;
      if(any(lessThan(uv,vec2(0.))) || any(greaterThan(uv,vec2(1.)))) discard;
      gl_FragColor=texture2D(plate,(uv-crop.xy)/crop.zw);
      #include <colorspace_fragment>
    }`,
  }));
  const bookFilm=ledger.track('material',film.clone());
  const plate=gltf.scene.getObjectByName('plate');
  plate.material=film; plate.castShadow=false;
  // 19.4a B: the lit `floor` slab lies behind the opaque plate and is never seen inside the photographed frame.
  // Wherever the frame does not cover the viewport (portrait tablets, 1024 wide, short landscape) it surfaced as
  // hard-edged coloured wedges. Hidden, the cyclorama wall below carries the paper tone there. Same in every tier.
  const floor=gltf.scene.getObjectByName('floor');
  if(floor)floor.visible=false;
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
  // The original photograph ends at the camera border. Extend its edge light
  // across the cyclorama so the composed frame has a continuous plaster wall.
  const wall=backdrop.material;
  Object.assign(wall.uniforms,{
    plate:{value:null}, frame:{value:new T.Vector4()}, paper:{value:new T.Color()},
  });
  wall.fragmentShader=`varying vec2 coord; uniform sampler2D plate; uniform vec4 frame; uniform vec3 paper;
    void main(){
      vec2 uv=(coord-frame.xy)/frame.zw;
      vec2 nearest=clamp(uv,0.,1.);
      float distanceToPlate=length((uv-nearest)*frame.zw);
      vec3 edge=texture2D(plate,nearest).rgb;
      gl_FragColor=vec4(mix(edge,paper,smoothstep(0.,.075,distanceToPlate)),1.);
      #include <colorspace_fragment>
    }`;
  return (width,height,camera)=>{
    const aspect=width/height;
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
    const view=bytes.setup.views[fit];
    const narrow=aspect<1;
    const frameHeight=height*(narrow ? .58 : 1);
    const frameWidth=frameHeight*view.canvas[0]/view.canvas[1];
    const left=narrow ? (width-frameWidth)/2 : width*.43;
    const top=narrow ? height*.46 : 0;
    camera.setViewOffset(frameWidth,frameHeight,-left,-top,width,height);
    wall.uniforms.frame.value.set(left/width,1-(top+frameHeight)/height,frameWidth/width,frameHeight/height);
    wall.uniforms.paper.value.set(host.palette.current.paper);
    if(last===fit)return;
    last=fit;
    wall.uniforms.plate.value=textures.get(fit)[0];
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
