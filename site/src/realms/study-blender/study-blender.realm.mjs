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
// Light maps are encoded as (L/8)^(1/2.2) in sRGB WebP; ×8 undoes the range, ×π undoes three's Lambert 1/π.
const LM_SCALE = 8 * Math.PI;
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
    const period = bytes.period, q = new URLSearchParams(location.search);
    const scene = new T.Scene();
    // r09: lets the phone layout give the canvas the whole viewport (first-screen.css) only for this trial view.
    document.documentElement.dataset.studyBlender = '';
    const root = gltf.scene;
    scene.add(root);
    let glCam = null;
    root.traverse(node => {
      if (node.isCamera && !glCam) glCam = node;
      if (!node.isMesh) return;
      if (q.get('hide') && new RegExp(q.get('hide')).test(node.name)) node.visible = false;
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
        } else if (mat.name === 'WindowGlow') {
          // The warm backplate outside the window is an emission shader in Blender, which glTF flattening drops (black metal).
          mat.lightMap = null; mat.map = null; mat.color.setRGB(0, 0, 0); mat.metalness = 0; mat.roughness = 1;
          mat.emissive = new T.Color(1, .82, .6); mat.emissiveIntensity = +(q.get('win') ?? setup.periods[period].win ?? 1.6);
        } else if (/^Lamp(Shade|Bulb)/.test(node.name)) {
          // The shade's glow is transmitted light, which a diffuse bake does not hold. Blender bakes it (night, combined)
          // into the shade's emissive map (pleats and rim); here it is tinted warm orange and scaled per period.
          const bulb = /Bulb/.test(node.name), lamp = setup.periods[period].lamp;
          // Lamp off: the shade is plain paper lit by the light map. Lamp on: no light map (the bulb's hot spot would clip to white
          // under AgX); warm paper base plus the baked glow pattern tinted warm orange, kept moderate so it stays saturated.
          mat.lightMap = lamp > 0 && !bulb ? null : tex; mat.lightMapIntensity = LM_SCALE;
          mat.emissive = bulb ? new T.Color(1, .75, .45) : new T.Color(1, .26, .04);
          mat.emissiveIntensity = lamp * (bulb ? 3 : 2.2);
          if (!bulb && lamp > 0) {
            // AgX (applied in the output pass) pulls a bright emissive toward white, so the lit shade is a deep orange glow at
            // moderate strength, aimed at Blender's rendered shade (sRGB ≈ 226/134/76 at night), times the baked glow pattern.
            mat.color.setRGB(0, 0, 0);
            // r09: stronger than r08 (2.4; AgX compresses, so the nominal factor is 12 with a pleat curve), and two tones keyed on the baked glow: the bright middle of each pleat
            // reads warm white, the dimmer pleat edges and rim stay warm orange. Dusk is held near night so the shade beats the wall.
            mat.emissive.setRGB(1, 1, 1); mat.emissiveIntensity = +(q.get('shk') ?? 12) * Math.min(1, .35 + lamp / 1.9);
            mat.onBeforeCompile = sh => { sh.fragmentShader = sh.fragmentShader.replace('#include <emissivemap_fragment>',
              `#ifdef USE_EMISSIVEMAP
                float shG = texture2D(emissiveMap, vEmissiveMapUv).r;
                totalEmissiveRadiance *= pow(shG, 2.) * mix(vec3(1., .2, .02), vec3(1., .66, .36), smoothstep(.6, 1., shG));
              #endif`); };
            mat.customProgramCacheKey = () => 'shade-r09';
          }
        } else {
          mat.lightMap = tex; mat.lightMapIntensity = LM_SCALE * (q.get("lmk") ?? setup.periods[period].lm ?? 1);
          // Room shell: Blender culls the walls' outer faces (back wall runs past the window corner); glTF exports them double-sided.
          if (/^(painted_plaster_wall|wood_cabinet_worn_long|Wainscot)/.test(mat.name)) mat.side = T.FrontSide;
          // r09: at night only the pool under the lamp should stay lit; the plaster takes a per-period factor (scene.json `wall`).
          if (/^painted_plaster_wall/.test(mat.name)) mat.lightMapIntensity *= +(q.get('wall') ?? setup.periods[period].wall ?? 1);
          // r09: soften the wainscot's dark blotches: compress its light-map contrast (x^0.85) and trim it to ~0.9.
          if (/^(wood_cabinet_worn_long|Wainscot)/.test(mat.name) || /^Wainscot/.test(node.name)) {
            mat.lightMapIntensity *= .9 * (+(q.get('wsk') ?? 1)) * Math.sqrt(+(q.get('wall') ?? setup.periods[period].wall ?? 1));
            mat.onBeforeCompile = sh => { sh.fragmentShader = sh.fragmentShader.replace('vec3 lightMapIrradiance = lightMapTexel.rgb * lightMapIntensity;',
              'vec3 lightMapIrradiance = pow(max(lightMapTexel.rgb, vec3(1e-5)) * 8., vec3(.85)) / 8. * lightMapIntensity;'); };
            mat.customProgramCacheKey = () => 'wainscot-r09';
          }
          mat.envMapIntensity = /^Brass/.test(mat.name) ? setup.periods[period].env * 1.5 : 0;
          // glTF carries a pale flattened brass; use a deeper, saturated brass so the baked light reads gold rather than cream.
          if (/^BrassDark/.test(mat.name)) { mat.color.setRGB(.2, .08, .015); mat.metalness = .3; mat.roughness = .45; mat.lightMapIntensity *= .8; }
          else if (/^Brass/.test(mat.name)) { mat.color.setRGB(.42, .17, .025); mat.metalness = .3; mat.roughness = .34; mat.lightMapIntensity *= .8; }
        }
        if (new URLSearchParams(location.search).has('lmonly')) { mat.map = null; mat.color?.set(0xffffff); mat.normalMap = null; }
        mat.needsUpdate = true;
      }
    });
    if (new URLSearchParams(location.search).has('lmdebug')) { let n = 0, u = 0; root.traverse(o => { if (o.isMesh) { n++; if (o.geometry.attributes.uv1) u++; } });
      console.log('LMDEBUG meshes', n, 'with uv1', u, 'lm', tex.image?.width); root.traverse(o => { if (o.isMesh && new RegExp(q.get('lmdebug') || 'Shade|Lamp|Pleat', 'i').test(o.name + [].concat(o.material)[0].name)) { const m = [].concat(o.material)[0]; console.log('LMDEBUG2', o.name, m.name, 'map', !!m.map, 'mr', !!m.metalnessMap, 'nm', !!m.normalMap, 'vc', m.vertexColors, 'ao', !!m.aoMap, m.color.getHexString(), m.metalness, 'E', m.emissive?.getHexString(), m.emissiveIntensity, 'lm', !!m.lightMap, 'side', m.side, 'tr', m.transparent, m.opacity, 'vis', o.visible); } });
      root.traverse(o => { if (o.isMesh && /Lamp(Shade|Base|Stem)/.test(o.name)) { const a = o.geometry.attributes.uv1, m = [].concat(o.material)[0]; let x0=9,x1=-9,y0=9,y1=-9; for (let i=0;i<a.count;i++){x0=Math.min(x0,a.getX(i));x1=Math.max(x1,a.getX(i));y0=Math.min(y0,a.getY(i));y1=Math.max(y1,a.getY(i));}
        console.log('LMDEBUG', o.name, Object.keys(o.geometry.attributes).join(','), a.normalized, a.array.constructor.name, x0.toFixed(3),x1.toFixed(3),y0.toFixed(3),y1.toFixed(3), 'lm?', !!m.lightMap, m.type, m.name, 'metal', m.metalness, 'rough', m.roughness, 'color', m.color.getHexString(), 'emis', m.emissive?.getHexString(), m.emissiveIntensity, 'emisMap', !!m.emissiveMap, 'env', !!m.envMap); } }); }
    const pmrem = new T.PMREMGenerator(host.renderer);
    const room = new RoomEnvironment();
    const envTarget = ledger.track('renderTarget', pmrem.fromScene(room, .04));
    room.dispose?.(); pmrem.dispose();
    // Only metals get the room reflection; scene.environment would also add diffuse IBL on top of the baked light.
    root.traverse(node => { if (node.isMesh) for (const mat of [].concat(node.material))
      if (/^Brass/.test(mat.name)) { mat.envMap = envTarget.texture; mat.needsUpdate = true; } });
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
      dispose() { if (disposed) return; disposed = true; delete document.documentElement.dataset.studyBlender; root.removeFromParent(); scene.clear(); ledger.drain(); },
    };
  },
};
