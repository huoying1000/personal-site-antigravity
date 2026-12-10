import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';

// Trial (not merged): the Blender-made study main view. Geometry and textures come from one GLB exported by Blender;
// lighting is a baked diffuse light map per period (TEXCOORD_1), encoded as (L/4)^(1/2.2) in an sRGB WebP,
// so lightMapIntensity = 4π undoes the /4 and three's Lambert 1/π. The plant has no light-map texels (too many islands)
// and takes a flat per-period level instead. Metals pick up a dim room environment for their highlights.
const base = import.meta.env?.BASE_URL ?? './';
export const blenderBase = base + 'v18/study-blender/';
const NO_LM = /^potted_plant_01_(leaves|pebbles|stem)/;

export const studyBlenderModule = {
  async mount(bytes, pose, signal, {ledger, host}) {
    const setup = bytes.setup;
    const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
    const gltf = await loader.parseAsync(bytes.model, bytes.resourcePath);
    signal.throwIfAborted();
    const tex = new T.Texture(await createImageBitmap(bytes.lightmap, {imageOrientation: 'none'}));
    tex.flipY = false; tex.colorSpace = T.SRGBColorSpace; tex.channel = 1; tex.needsUpdate = true;
    ledger.track('texture', tex);
    const period = bytes.period;
    const scene = new T.Scene();
    const root = gltf.scene;
    scene.add(root);
    let glCam = null;
    root.traverse(node => {
      if (node.isCamera && !glCam) glCam = node;
      if (!node.isMesh) return;
      ledger.track('geometry', node.geometry);
      for (const mat of [].concat(node.material)) {
        ledger.track('material', mat);
        for (const value of Object.values(mat)) if (value?.isTexture) {
          value.anisotropy = Math.min(8, host.renderer.capabilities.getMaxAnisotropy());
          ledger.track('texture', value);
        }
        if (NO_LM.test(node.name)) {
          mat.lightMap = null; mat.emissive = new T.Color(1, 1, 1); mat.emissiveMap = mat.map;
          mat.emissiveIntensity = setup.periods[period].plant; mat.envMapIntensity = 0;
        } else if (/^Lamp(Shade|Bulb)/.test(node.name)) {
          // The shade's glow is transmitted light, which a diffuse bake does not hold: give it a warm emissive per period.
          mat.lightMap = tex; mat.lightMapIntensity = 4 * Math.PI;
          mat.emissive = new T.Color(1, .56, .26); mat.emissiveIntensity = setup.periods[period].lamp * (/Bulb/.test(node.name) ? 3 : 1.8);
        } else {
          mat.lightMap = tex; mat.lightMapIntensity = 4 * Math.PI;
          mat.envMapIntensity = mat.metalness > .5 && !mat.metalnessMap ? setup.periods[period].env : 0;
        }
        if (new URLSearchParams(location.search).has('lmonly')) { mat.map = null; mat.color?.set(0xffffff); mat.normalMap = null; }
        mat.needsUpdate = true;
      }
    });
    if (new URLSearchParams(location.search).has('lmdebug')) { let n = 0, u = 0; root.traverse(o => { if (o.isMesh) { n++; if (o.geometry.attributes.uv1) u++; } });
      console.log('LMDEBUG meshes', n, 'with uv1', u, 'lm', tex.image?.width);
      root.traverse(o => { if (o.isMesh && /table|Lamp/.test(o.name)) { const a = o.geometry.attributes.uv1, m = [].concat(o.material)[0]; let x0=9,x1=-9,y0=9,y1=-9; for (let i=0;i<a.count;i++){x0=Math.min(x0,a.getX(i));x1=Math.max(x1,a.getX(i));y0=Math.min(y0,a.getY(i));y1=Math.max(y1,a.getY(i));}
        console.log('LMDEBUG', o.name, Object.keys(o.geometry.attributes).join(','), a.normalized, a.array.constructor.name, x0.toFixed(3),x1.toFixed(3),y0.toFixed(3),y1.toFixed(3), 'lm?', !!m.lightMap, m.type, m.emissive?.getHexString(), m.emissiveIntensity); } }); }
    const pmrem = new T.PMREMGenerator(host.renderer);
    const room = new RoomEnvironment();
    const envTarget = ledger.track('renderTarget', pmrem.fromScene(room, .04));
    room.dispose?.(); pmrem.dispose();
    // Only metals get the room reflection; scene.environment would also add diffuse IBL on top of the baked light.
    root.traverse(node => { if (node.isMesh) for (const mat of [].concat(node.material))
      if (mat.metalness > .5 && !mat.metalnessMap && mat.lightMap) { mat.envMap = envTarget.texture; mat.needsUpdate = true; } });
    scene.background = new T.Color(0x0b0d12);
    const camera = new T.PerspectiveCamera(30, 1, .03, 30);
    const shadowKey = new T.DirectionalLight();
    let disposed = false;
    const baseFov = glCam ? glCam.fov : 30, baseAspect = glCam ? glCam.aspect || 1.6 : 1.6;
    function render() {
      const {canvas} = host;
      const width = Math.max(1, canvas.clientWidth), height = Math.max(1, canvas.clientHeight);
      const aspect = width / height;
      if (glCam) { glCam.updateMatrixWorld(true); camera.position.setFromMatrixPosition(glCam.matrixWorld); camera.quaternion.setFromRotationMatrix(glCam.matrixWorld); }
      // Keep Blender's horizontal coverage on wide screens; on portrait keep ~62 % of it (desk, book and lamp stay in).
      const hTan = Math.tan(T.MathUtils.degToRad(baseFov) / 2) * baseAspect * (aspect < 1 ? .62 : 1);
      camera.fov = T.MathUtils.radToDeg(2 * Math.atan(hTan / aspect));
      camera.aspect = aspect; camera.updateProjectionMatrix();
      host.pipeline.render(scene, camera, shadowKey, width, height);
      return canvas;
    }
    function draw() { if (disposed) return; return host.monitor.measure(render); }
    return {id: 'study', root, camera, scene, draw, focusKey: 'study', fgNodes: [],
      goto() { draw(); },
      async approach(via, job) { const d = host.motionMs(); await host.scheduler.animate(d, job, t => { host.palette.advance(t * .55); draw(); }); },
      stop() {},
      dispose() { if (disposed) return; disposed = true; root.removeFromParent(); scene.clear(); ledger.drain(); },
    };
  },
};
