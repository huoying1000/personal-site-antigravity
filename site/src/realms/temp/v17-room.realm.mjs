import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {createCycloramaBackdrop} from '../../scene/room-cyclorama.js';
import {animateFrames} from '../host/freeze-cover.mjs';
import roomUrl from '../../scene/assets/room-c2.glb?url';

export {roomUrl};

// Invert x of cubic-bezier(.32,0,.18,1) to obtain the camera's eased travel.
function approachEase(x) {
  let lo=0, hi=1;
  for (let i=0;i<13;i++) {
    const t=(lo+hi)/2, u=1-t;
    if (3*u*u*t*.32 + 3*u*t*t*.18 + t**3 < x) lo=t; else hi=t;
  }
  const t=(lo+hi)/2;
  return t*t*(3-2*t);
}

export async function mountModel(id, bytes, signal, {ledger,host}, viewFor, configure) {
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  const gltf = await loader.parseAsync(bytes.model, './');
  const root=gltf.scene;
  const scene = new T.Scene();
  scene.add(root);
  const backdrop = createCycloramaBackdrop();
  scene.add(backdrop);
  const walls = new Set();
  scene.traverse(node => {
    if (!node.isMesh) return;
    ledger.track('geometry', node.geometry);
    for (const mat of [].concat(node.material)) {
      ledger.track('material',mat);
      for (const value of Object.values(mat)) if (value?.isTexture) ledger.track('texture',value);
      if (/^Backdrop/.test(mat.name) || /Back_Plaster|Left_Inset|Right_Inset/.test(node.name)) walls.add(mat);
    }
    node.castShadow = node.receiveShadow = node !== backdrop;
    if (/_Hit$|Shadow_Sweep/.test(node.name)) node.visible=false;
  });
  signal.throwIfAborted();
  const fitPlate=await configure?.({gltf,ledger,bytes,signal});
  signal.throwIfAborted();
  const camera = new T.PerspectiveCamera(36,1,.015,35);
  const key = new T.DirectionalLight();
  key.position.set(-2,3,2);
  key.castShadow=true;
  key.shadow.mapSize.set(1024,1024);
  const extent=id==='study'?1:1.6;
  Object.assign(key.shadow.camera,{left:-extent,right:extent,top:extent,bottom:-extent,near:.1,far:9});
  key.shadow.bias=-.00025;
  key.shadow.normalBias=.001;
  ledger.track('pass',key.shadow);
  host.renderer.shadowMap.needsUpdate=true;
  scene.add(key, new T.HemisphereLight(undefined,undefined,.78));
  let push = 0, direction = 1, disposed = false;
  const target = new T.Vector3(), right = new T.Vector3();
  let lastDominant;
  function draw() {
    if (disposed) return;
    const {renderer,canvas,palette} = host;
    const {dominant,support} = palette.current;
    if (lastDominant !== dominant) {
      for (const wall of walls) wall.color.set(dominant);
      backdrop.material.uniforms.inner.value.set(dominant);
      backdrop.material.uniforms.outer.value.set(dominant).multiplyScalar(.56);
      key.color.set(support);
      key.intensity = 2.25;
      lastDominant = dominant;
    }
    const width = Math.max(1,canvas.clientWidth), height = Math.max(1,canvas.clientHeight);
    const scale = Math.min(1, 1100/Math.max(width,height));
    const w = Math.round(width * scale), h = Math.round(height * scale);
    if (canvas.width !== w || canvas.height !== h) renderer.setSize(w,h,false);
    const spec=viewFor(width/height);
    fitPlate?.(width/height);
    camera.fov=spec.fov;
    camera.aspect=width/height;
    camera.position.fromArray(spec.eye);
    camera.up.fromArray(spec.up ?? [0,1,0]);
    target.fromArray(spec.at);
    camera.position.lerp(target,push*.083);
    right.subVectors(target,camera.position).cross(camera.up).normalize()
      .multiplyScalar(direction*push*.045*target.distanceTo(camera.position));
    target.add(right);
    camera.lookAt(target);
    camera.updateProjectionMatrix();
    renderer.render(scene,camera);
    return canvas;
  }
  return {id, root, camera, scene, draw, focusKey:id,
    goto() { push=0; draw(); },
    async approach(via, job) {
      direction=via==='archive'?1:-1;
      const duration=host.motionMs();
      const initial=push;
      await animateFrames(duration,job,t=>{
        push=duration ? initial+(1-initial)*approachEase(t) : 0;
        host.palette.advance(t*.55);
        draw();
      });
    },
    stop() {},
    dispose() { disposed=true; root.removeFromParent(); scene.clear(); ledger.drain(); },
  };
}

export function roomModule(id) {
  const overhead=id==='archive';
  return {mount(bytes,pose,signal,owner) {
    return mountModel(id,bytes,signal,owner,aspect=>{
      const portraitZoom = matchMedia('(orientation: portrait)').matches ? (overhead ? .85 : .88) : 1;
      const distance = (overhead ? 1.23 : 1.09) * Math.max(1, 1.32/aspect) * portraitZoom;
      const eye = overhead ? [.36,1.86,1.04] : [.20,.76,1.85];
      const at=[0,.20,-.035];
      return {at,eye:eye.map((v,i)=>at[i]+(v-at[i])*distance),fov:34};
    });
  }};
}
