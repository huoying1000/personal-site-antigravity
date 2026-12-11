import {cameraIntroSearch} from '../intro-boot.mjs';
import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {KTX2Loader} from 'three/addons/loaders/KTX2Loader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {FX, parseEffects, createSteam, createClock, createCalendar} from './effects.mjs';
import {HOTSPOTS, projectPoints, sameRect, worldPoints} from './hotspots.mjs';
import {LAMP, lampLevel, INTRO, introOffset, introEligible, lampDefaultOn, lampRef, poolWeights, POOL} from './interact.mjs';

// The Blender-made study main view (desktop default; phones are sent to the magazine by the host).
// Geometry and textures come from one GLB exported by Blender (table, plaster, wainscot and frame maps are KTX2/Basis);
// lighting is a baked diffuse light map per period (TEXCOORD_1, 4096², OIDN-denoised), stored sRGB-encoded as L / range
// in a WebP, so lightMapIntensity = range · π (three's Lambert divides by π). No contrast or saturation is baked in:
// the look comes from the tone curve below, sampled from Blender's own AgX "Medium High Contrast" view (OCIO, 4.5.17).
const base = import.meta.env?.BASE_URL ?? './';
export const blenderBase = base + 'v18/study-blender/';
const FRAME_LIFT = .03; // the star-chart frame rises 3 cm, clear of the lamp shade
const NO_LM = /^potted_plant_01_(leaves|pebbles|stem)/;
// Blender scene exposure (+0.35 EV) and its AgX + Medium High Contrast grey response, re-expressed on three's AgX log axis
// (log2 range −12.47…+4.03), as the per-channel curve between the AgX inset and outset matrices (r10/agxlut.py).
const EXPOSURE = 2 ** 0.35;
const AGX_MHC = [0,0,0,0,0,.00057,.00333,.00661,.01037,.01463,.01946,.02493,.03112,.03813,.04609,.05515,.0655,.07736,.091,.10676,
  .12501,.14624,.17097,.19984,.23353,.2728,.31823,.37024,.42879,.49078,.55116,.6079,.6602,.70782,.7509,.78968,.82446,.85563,
  .88358,.90866,.93118,.95144,.96971,.98617,1,1,1,1];
function installBlenderAgX() {
  const chunk = T.ShaderChunk.tonemapping_pars_fragment, stub = 'vec3 CustomToneMapping( vec3 color ) { return color; }';
  if (!chunk.includes(stub)) return;
  T.ShaderChunk.tonemapping_pars_fragment = chunk.replace(stub, `
float studyAgxCurve(float v) { float x = clamp(v, 0., 1.) * 47.;
  // piecewise linear over the 48 samples, as a branch chain (no arrays, so it also compiles as GLSL ES 1.00)
  ${AGX_MHC.slice(0, -1).map((v, i) => `if (x < ${i + 1}.) return mix(${v.toFixed(5)}, ${AGX_MHC[i + 1].toFixed(5)}, x - ${i}.);`).join('\n  ')}
  return 1.; }
vec3 CustomToneMapping( vec3 color ) {
  const mat3 inset = mat3(vec3(0.856627153315983, 0.137318972929847, 0.11189821299995), vec3(0.0951212405381588, 0.761241990602591, 0.0767994186031903), vec3(0.0482516061458583, 0.101439036467562, 0.811302368396859));
  const mat3 outset = mat3(vec3(1.1271005818144368, -0.1413297634984383, -0.14132976349843826), vec3(-0.11060664309660323, 1.157823702216272, -0.11060664309660294), vec3(-0.016493938717834573, -0.016493938717834257, 1.2519364065950405));
  color *= toneMappingExposure * ${EXPOSURE.toFixed(5)};
  color = inset * (LINEAR_SRGB_TO_LINEAR_REC2020 * color);
  color = (log2(max(color, 1e-10)) + 12.47393) / 16.5;
  color = vec3(studyAgxCurve(color.r), studyAgxCurve(color.g), studyAgxCurve(color.b));
  color = outset * color;
  color = pow(max(vec3(0.), color), vec3(2.2));
  return clamp(LINEAR_REC2020_TO_LINEAR_SRGB * color, 0., 1.);
}`);
}

// Window light breathes: the sun patches of a baked light map are modulated a few percent along a slow travelling wave, as if
// cloud and leaves passed the window. Only texels that are bright in the map (sun / lamp pool) move; shade and unlit texels do not.
// It is a brightness drift, not a moving edge: baked shadows cannot slide. Amplitude is per period (0 at night); uniform shared by all room materials.
const shimmerUniform = {value: new T.Vector2(0, 0)};
// Lamp pool: the lamp's reach over a baked room. uPool = (cut, add, radius, core); uLampPos = shade centre. A lamp that is lit in its
// period has its pool in the light map, so switching it off cuts the map near the shade (cut). A lamp that is dark in its period
// (morning, noon) gets a warm pool added (add). Both use the same falloff and are weighted per frame by the switch level.
const lampPoolUniform = {value: new T.Vector4(0, 0, POOL.radius, POOL.core)};
const lampPosUniform = {value: new T.Vector3(0, 0, 0)};
function withRoomLight(mat) {
  if (mat.userData.roomLight) return;
  mat.userData.roomLight = true;
  const previous = mat.onBeforeCompile;
  mat.onBeforeCompile = (shader, renderer) => {
    previous?.(shader, renderer);
    shader.uniforms.uShimmer = shimmerUniform;
    shader.uniforms.uPool = lampPoolUniform;
    shader.uniforms.uLampPos = lampPosUniform;
    shader.vertexShader = shader.vertexShader.replace('void main() {', 'varying vec3 vRoomWP;\nvoid main() {')
      .replace('#include <project_vertex>', '#include <project_vertex>\n  vRoomWP = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    shader.fragmentShader = shader.fragmentShader.replace('void main() {', 'uniform vec2 uShimmer;\nuniform vec4 uPool;\nuniform vec3 uLampPos;\nvarying vec3 vRoomWP;\nvoid main() {')
      .replace('#include <lights_fragment_maps>', T.ShaderChunk.lights_fragment_maps.replace(
        'vec3 lightMapIrradiance = lightMapTexel.rgb * lightMapIntensity;',
        `float shLum = dot(lightMapTexel.rgb, vec3(.2126, .7152, .0722));
        float shWave = .6 * sin(uShimmer.y + vLightMapUv.x * 21. + vLightMapUv.y * 13.) + .4 * sin(uShimmer.y * .61 - vLightMapUv.x * 9. + vLightMapUv.y * 27.);
        vec3 lightMapIrradiance = lightMapTexel.rgb * lightMapIntensity * (1. + uShimmer.x * shWave * smoothstep(.12, .45, shLum));
        float poolD = distance(vRoomWP, uLampPos);
        float poolX = max(0., 1. - poolD / uPool.z);
        float poolF = poolX * poolX / (1. + (poolD / uPool.w) * (poolD / uPool.w));
        lightMapIrradiance = lightMapIrradiance * (1. - uPool.x * poolF) + vec3(1., .62, .30) * (uPool.y * poolF);`));
  };
  mat.customProgramCacheKey = () => (mat.userData.progKey ?? '') + 'room-r12';
}

// A soft warm halo under the shade (additive sprite), so the lit lamp reads as a light source without a bloom pass.
function glowSprite(ledger) {
  const c = document.createElement('canvas'); c.width = c.height = 128;
  const g = c.getContext('2d'), grad = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  grad.addColorStop(0, 'rgba(255,255,255,1)'); grad.addColorStop(.25, 'rgba(255,255,255,.45)'); grad.addColorStop(.6, 'rgba(255,255,255,.1)'); grad.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = grad; g.fillRect(0, 0, 128, 128);
  const map = ledger.track('texture', new T.CanvasTexture(c));
  const mat = ledger.track('material', new T.SpriteMaterial({map, color: new T.Color(1, .55, .25), blending: T.AdditiveBlending, depthWrite: false, transparent: true}));
  return new T.Sprite(mat);
}

let introSpent = false; // the push-in plays at most once per page life

export const studyBlenderModule = {
  async mount(bytes, pose, signal, {ledger, host}) {
    const setup = bytes.setup, period = bytes.period, q = new URLSearchParams(location.search);
    const P = setup.periods[period];
    const renderer = host.renderer;
    const ktx2 = new KTX2Loader().setTranscoderPath(blenderBase + 'basis/').detectSupport(renderer);
    const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).setKTX2Loader(ktx2);
    let gltf;
    try { gltf = await loader.parseAsync(bytes.model, bytes.resourcePath); } finally { ktx2.dispose(); }
    signal.throwIfAborted();
    const tex = new T.Texture(await createImageBitmap(bytes.lightmap, {imageOrientation: 'none'}));
    tex.flipY = false; tex.colorSpace = T.SRGBColorSpace; tex.channel = 1; tex.needsUpdate = true;
    ledger.track('texture', tex);
    installBlenderAgX();
    const LM = (P.lmr ?? 8) * Math.PI * +(q.get('lmk') ?? 1);
    const scene = new T.Scene();
    document.documentElement.dataset.studyBlender = '';
    const root = gltf.scene;
    scene.add(root);
    let glCam = null, shade = null, ktxCount = 0, wall = null;
    const lampShade = [], lampBulb = [];
    const frame = root.getObjectByName('hanging_picture_frame_02');
    if (frame) frame.position.y += FRAME_LIFT;
    root.updateMatrixWorld(true);
    const brass = [];
    root.traverse(node => {
      if (node.isCamera && !glCam) glCam = node;
      if (!node.isMesh) return;
      if (node.name === 'WallBack') wall = node;
      if (q.get('hide') && new RegExp(q.get('hide')).test(node.name)) node.visible = false;
      ledger.track('geometry', node.geometry);
      for (const mat of [].concat(node.material)) {
        ledger.track('material', mat);
        for (const value of Object.values(mat)) if (value?.isTexture) {
          value.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
          if (value.isCompressedTexture) ktxCount++;
          ledger.track('texture', value);
        }
        if (NO_LM.test(node.name)) {
          mat.lightMap = null; mat.emissive = new T.Color(1, 1, 1); mat.emissiveMap = mat.map;
          mat.emissiveIntensity = P.plant; mat.envMapIntensity = 0;
        } else if (mat.name === 'WindowGlow') {
          // The warm backplate outside the window is an emission shader in Blender, which glTF flattening drops.
          mat.lightMap = null; mat.map = null; mat.color.setRGB(0, 0, 0); mat.metalness = 0; mat.roughness = 1;
          mat.emissive = new T.Color(1, .82, .6); mat.emissiveIntensity = +(q.get('win') ?? P.win ?? 1.6);
        } else if (/^Lamp(Shade|Bulb)/.test(node.name)) {
          // Both the lit and the dark shade stay in one material: diffuse (baked) fades out as the switch level rises while the
          // shade's own glow (night bake, 1024²) fades in, so the lamp can be switched either way in any period.
          const bulb = /Bulb/.test(node.name), ref = lampRef(P);
          if (!bulb) shade = node;
          mat.lightMap = tex; mat.lightMapIntensity = LM;
          mat.userData.base = {color: mat.color.clone()};
          if (bulb) mat.emissive = new T.Color(1, .75, .45);
          else {
            mat.emissive = new T.Color(1, 1, 1);
            // r11: the blue channel of the lit shade comes down 12 % at full lamp (night), proportionally less when the lamp is dimmer.
            const shadeBlue = 1 - .12 * Math.min(1, ref / 1.9);
            mat.onBeforeCompile = sh => { sh.fragmentShader = sh.fragmentShader.replace('#include <emissivemap_fragment>',
              `#ifdef USE_EMISSIVEMAP
                float shG = texture2D(emissiveMap, vEmissiveMapUv).r;
                totalEmissiveRadiance *= pow(shG, 2.) * mix(vec3(1., .22, .03), vec3(1., .68, .40), smoothstep(.55, 1., shG)) * vec3(1., 1., ${shadeBlue.toFixed(3)});
              #endif`); };
            mat.customProgramCacheKey = () => 'shade-r12-' + shadeBlue.toFixed(3);
          }
          (bulb ? lampBulb : lampShade).push(mat);
        } else if (/^Brass/.test(mat.name)) {
          // Real metal: no diffuse, so no light map; it reflects the study itself (captured below from the lamp base).
          const dark = /^BrassDark/.test(mat.name);
          mat.lightMap = null; mat.map = null; mat.metalness = 1;
          mat.color.setRGB(...(dark ? [.40, .25, .09] : [.78, .53, .22])); mat.roughness = dark ? .42 : .3;
          brass.push({node, mat});
        } else {
          mat.lightMap = tex; mat.lightMapIntensity = LM; mat.envMapIntensity = 0;
          withRoomLight(mat);
          // Room shell: Blender culls the walls' outer faces; glTF exports them double-sided.
          if (/^(painted_plaster_wall|wood_cabinet_worn_long|Wainscot)/.test(mat.name)) mat.side = T.FrontSide;
        }
        if (q.has('lmonly')) { mat.map = null; mat.color?.set(0xffffff); mat.normalMap = null; }
        mat.needsUpdate = true;
      }
    });
    let glow = null;
    if (shade) {
      const box = new T.Box3().setFromObject(shade), c = box.getCenter(new T.Vector3()), s = box.getSize(new T.Vector3());
      glow = glowSprite(ledger);
      glow.position.set(c.x, box.min.y + s.y * .15, c.z);
      glow.scale.setScalar(Math.max(s.x, s.z) * 2.4);
      glow.userData.base = +(q.get('glow') ?? setup.glow ?? .22) * Math.min(1, lampRef(P) / 1.9);
      glow.material.opacity = 0;
      lampPosUniform.value.set(c.x, c.y, c.z);
      glow.renderOrder = 2;
      scene.add(glow);
    }
    scene.background = new T.Color(0x0b0d12);
    // Brass reflections: one cube capture of the baked room from the lamp base (brass hidden), prefiltered with PMREM.
    if (brass.length) {
      const box = new T.Box3(); for (const {node} of brass) box.expandByObject(node);
      const at = box.getCenter(new T.Vector3());
      const cubeTarget = new T.WebGLCubeRenderTarget(256, {type: T.HalfFloatType});
      const cube = new T.CubeCamera(.02, 20, cubeTarget); cube.position.copy(at);
      for (const {node} of brass) node.visible = false;
      if (glow) glow.visible = false;
      const prevTarget = renderer.getRenderTarget();
      cube.update(renderer, scene);
      renderer.setRenderTarget(prevTarget);
      for (const {node} of brass) node.visible = true;
      if (glow) glow.visible = true;
      const pmrem = new T.PMREMGenerator(renderer);
      const env = ledger.track('renderTarget', pmrem.fromCubemap(cubeTarget.texture));
      pmrem.dispose(); cubeTarget.dispose();
      for (const {mat} of brass) { mat.envMap = env.texture; mat.envMapIntensity = +(q.get('env') ?? 1); mat.needsUpdate = true; }
    }
    if (q.has('lmdebug')) {
      let n = 0, u = 0, faces = 0; root.traverse(o => { if (o.isMesh) { n++; if (o.geometry.attributes.uv1) u++; faces += (o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count) / 3; } });
      root.traverse(o => { if (o.isMesh && /wooden_table_02|painted_plaster|Wainscot|frame/i.test(o.name + [].concat(o.material)[0].name)) { const m = [].concat(o.material)[0]; console.log('LMDEBUG2', o.name, m.name, 'map', m.map?.isCompressedTexture, m.map?.colorSpace, m.map?.format, 'nm', m.normalMap?.colorSpace, m.color.getHexString(), 'rough', m.roughness, 'metal', m.metalness); } });
      console.log('LMDEBUG meshes', n, 'uv1', u, 'faces', Math.round(faces), 'ktx2 textures', ktxCount, 'lm', tex.image?.width, 'period', period, 'LM', LM, 'lmr', P.lmr);
    }
    // ---- props and small motion: wall calendar and clock (lit by the wall's own light-map texels), tea steam, window light ----
    const restricted = () => host.tier === 'lite' || host.tier === 'read' || !!navigator.connection?.saveData;
    const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const fx = parseEffects(globalThis.location?.search, {reduced, restricted: restricted()});
    const steam = fx.steam !== 'off' ? createSteam(ledger) : null;
    if (steam) { steam.uniforms.uOpacity.value *= Math.min(1, .45 + P.env * 1.3); scene.add(steam.points); }
    const clock = fx.clock !== 'off' && wall ? createClock(ledger, wall, tex, LM) : null;
    if (clock) { scene.add(clock.mesh); clock.update(new Date(), fx.clockLive); }
    const calendar = wall ? createCalendar(ledger, wall, tex, LM, setup.text, new Date()) : null;
    if (calendar) { calendar.mesh.layers.enableAll(); scene.add(calendar.mesh); }
    const shimmerLive = !!P.shimmer && !reduced && q.get('drift') !== '0';
    shimmerUniform.value.set(shimmerLive ? P.shimmer : 0, 0);
    let beat = 0;
    const camera = new T.PerspectiveCamera(30, 1, .03, 30);
    const shadowKey = new T.DirectionalLight();
    let disposed = false;
    // ---- lamp switch (not saved: every visit starts from the period's own lamp) ----
    const lampDefault = lampDefaultOn(P);
    let lampOn = lampDefault, lampRaf = 0, lampLevelNow = lampDefault ? 1 : 0, back = 0, rise = 0, introRaf = 0, introState = 'off';
    function setLamp(level) {
      lampLevelNow = level;
      const lit = Math.min(1, Math.max(0, level)), ref = lampRef(P);
      const shadeK = +(q.get('shk') ?? setup.shade ?? 6) * Math.min(1, .4 + ref / 1.9);
      for (const m of lampShade) { m.color.copy(m.userData.base.color).multiplyScalar(1 - lit); m.emissiveIntensity = shadeK * level; }
      for (const m of lampBulb) m.emissiveIntensity = ref * 3 * level;
      if (glow) glow.material.opacity = glow.userData.base * level;
      const w = poolWeights(P, level);
      lampPoolUniform.value.x = w.cut; lampPoolUniform.value.y = w.add;
    }
    setLamp(lampLevelNow);
    const page = host.canvas.closest('.realm-page') ?? host.canvas.parentElement;
    page.dataset.lamp = lampOn ? 'on' : 'off';
    function toggleLamp() {
      lampOn = !lampOn;
      cancelAnimationFrame(lampRaf);
      for (const b of hot.querySelectorAll('[data-hot=lamp]')) b.setAttribute('aria-pressed', String(lampOn));
      page.dataset.lamp = lampOn ? 'on' : 'off';
      const from = lampLevelNow, to = lampOn ? 1 : 0, t0 = performance.now(), ms = lampOn ? LAMP.onMs : LAMP.offMs;
      if (reduced) { setLamp(to); draw(); return; }
      const step = now => {
        if (disposed) return;
        const t = Math.min(1, (now - t0) / ms);
        // the eased 0..1 of the study-c curve, mapped between where the lamp was and where it goes (overshoot only when lighting)
        const k = lampLevel(to === 1, t);
        setLamp(to === 1 ? from + (1 - from) * Math.min(k, 1) + (k > 1 ? k - 1 : 0) : from * k);
        draw();
        if (t < 1) lampRaf = requestAnimationFrame(step); else setLamp(to), draw();
      };
      lampRaf = requestAnimationFrame(step);
    }
    // Hotspots: real buttons over the canvas (keyboard + pointer), one per object, grown to 44 css px.
    const hot = document.createElement('div'); hot.className = 'study-hot';
    const hotPoints = new Map();
    for (const spec of HOTSPOTS) {
      const points = worldPoints(spec.nodes, scene);
      if (!points.length) continue;
      hotPoints.set(spec.id, points);
      const button = document.createElement('button');
      button.type = 'button'; button.className = 'study-hot-btn'; button.dataset.hot = spec.id;
      button.setAttribute('aria-label', setup.text.labels[spec.id]);
      if (spec.toggle) button.setAttribute('aria-pressed', String(lampOn));
      else button.dataset.focusKey = 'hot-' + spec.id;
      button.addEventListener('click', () => {
        if (spec.toggle) toggleLamp();
        else window.dispatchEvent(new CustomEvent('v18:visit', {detail: {id: spec.route, key: 'hot-' + spec.id}}));
      });
      hot.append(button);
    }
    page.append(hot);
    // ---- first visit: push-in from far to the desk, with a skip button; revisits and reduced motion never get it ----
    const intro = introEligible({search: cameraIntroSearch(globalThis.location?.search), reduced, restricted: restricted(), webdriver: !!navigator.webdriver,
      seen: (() => { try { return !!localStorage.getItem(INTRO.key); } catch { return false; } })(), inSite: !!history.state?.v18Origin, spent: introSpent});
    const poster = page.querySelector('[data-v18-poster]');
    const cancels = [];
    let skipBtn = null;
    function endIntro(state) {
      if (introState !== 'armed' && introState !== 'running') return;
      introState = state; page.dataset.intro = state;
      cancelAnimationFrame(introRaf); back = 0; rise = 0;
      for (const c of cancels.splice(0)) c();
      // Fade the button out instead of pulling it from the DOM inside the very pointerdown that ended the intro, so its click still lands.
      const gone = skipBtn; skipBtn = null;
      if (gone) { gone.classList.add('is-leaving'); gone.tabIndex = -1; setTimeout(() => gone.remove(), 240); }
      if (!disposed) draw();
    }
    function playIntro() {
      if (introState !== 'armed') return;
      introState = 'running'; page.dataset.intro = 'running';
      introSpent = true;
      try { localStorage.setItem(INTRO.key, '1'); } catch { /* Storage is optional. */ }
      const t0 = performance.now();
      const step = now => {
        if (disposed || introState !== 'running') return;
        const t = (now - t0) / INTRO.ms;
        ({back, rise} = introOffset(t)); draw();
        if (t < 1) introRaf = requestAnimationFrame(step); else endIntro('done');
      };
      introRaf = requestAnimationFrame(step);
    }
    if (intro) {
      introState = 'armed'; page.dataset.intro = 'armed'; ({back, rise} = introOffset(0));
      skipBtn = document.createElement('button');
      skipBtn.type = 'button'; skipBtn.className = 'study-skip'; skipBtn.textContent = setup.text.skip ?? '跳过';
      skipBtn.setAttribute('aria-label', setup.text.skipLabel ?? '跳过入场镜头，直接到书桌');
      skipBtn.addEventListener('click', () => endIntro('skipped'));
      hot.append(skipBtn); // inside the scene-height overlay, so it sits in the first screen, not at the bottom of a tall page
      for (const type of ['pointerdown', 'keydown', 'wheel', 'touchstart']) {
        const on = () => endIntro('skipped');
        window.addEventListener(type, on, {capture: true, passive: true}); cancels.push(() => window.removeEventListener(type, on, {capture: true}));
      }
      // First-screen C opens on a cover: the push-in belongs to leaving it. Wait for the cover to go, then for the Poster seam.
      const covered = () => document.documentElement.hasAttribute('data-v18-cover');
      let late = 0;
      const tryPlay = force => {
        if (introState !== 'armed' || covered()) return;
        if (force || poster?.hasAttribute('data-revealed')) { watch.disconnect(); playIntro(); }
      };
      const watch = new MutationObserver(() => { if (covered()) return; tryPlay(false); if (!late && introState === 'armed') late = setTimeout(() => tryPlay(true), 900); });
      if (poster) watch.observe(poster, {attributes: true, attributeFilter: ['data-revealed']});
      watch.observe(document.documentElement, {attributes: true, attributeFilter: ['data-v18-cover']});
      const fallback = setTimeout(() => tryPlay(true), INTRO.skipWaitMs);
      cancels.push(() => { watch.disconnect(); clearTimeout(fallback); clearTimeout(late); });
    }
    const hotRects = new Map();
    function placeHotspots(width, height) {
      for (const button of hot.querySelectorAll("[data-hot]")) {
        const rect = projectPoints(hotPoints.get(button.dataset.hot), camera, width, height);
        if (sameRect(rect, hotRects.get(button))) continue;
        hotRects.set(button, rect);
        Object.assign(button.style, {left: rect.left + 'px', top: rect.top + 'px', width: rect.width + 'px', height: rect.height + 'px'});
      }
    }
    const prevToneMapping = renderer.toneMapping;
    const baseFov = glCam ? glCam.fov : 30, baseAspect = glCam ? glCam.aspect || 1.6 : 1.6;
    function render() {
      const {canvas} = host;
      const width = Math.max(1, canvas.clientWidth), height = Math.max(1, canvas.clientHeight);
      const aspect = width / height;
      host.renderer.toneMapping = T.CustomToneMapping;
      if (glCam) { glCam.updateMatrixWorld(true); camera.position.setFromMatrixPosition(glCam.matrixWorld); camera.quaternion.setFromRotationMatrix(glCam.matrixWorld); }
      if (back || rise) { camera.translateZ(back); camera.position.y += rise; } // first-visit push-in: behind and above, gliding to the pose
      // Keep Blender's horizontal coverage on wide screens.
      const hTan = Math.tan(T.MathUtils.degToRad(baseFov) / 2) * baseAspect;
      camera.fov = T.MathUtils.radToDeg(2 * Math.atan(hTan / aspect));
      camera.aspect = aspect; camera.updateProjectionMatrix();
      if (steam) { steam.uniforms.uTime.value = fx.steamLive && !restricted() ? performance.now() / 1000 : FX.steam.stillTime;
        steam.uniforms.uPx.value = height * Math.min(globalThis.devicePixelRatio || 1, 2) * .5 * camera.projectionMatrix.elements[5]; }
      shimmerUniform.value.y = shimmerLive && !restricted() ? performance.now() / 1000 * .5 : 0;
      host.pipeline.render(scene, camera, shadowKey, width, height);
      placeHotspots(width, height);
      return canvas;
    }
    function draw() { if (disposed) return; return host.monitor.measure(render); }
    // The host draws on demand: one heartbeat redraws what moves (200 ms with live steam, else 500 ms with the window light, else 1 s for the clock).
    if (shimmerLive || fx.steamLive || fx.clockLive) {
      beat = setInterval(() => {
        if (disposed || document.hidden || host.active?.id !== 'study' || restricted()) return;
        const changed = clock && fx.clockLive ? clock.update(new Date(), true) : false;
        if (fx.steamLive || shimmerLive || changed) draw();
      }, fx.steamLive ? 200 : shimmerLive ? 500 : 1000);
    }
    return {id: 'study', root, camera, scene, draw, focusKey: 'study', fgNodes: [],
      goto() { draw(); },
      async approach(via, job) { endIntro('skipped'); const d = host.motionMs(); await host.scheduler.animate(d, job, t => { host.palette.advance(t * .55); draw(); }); },
      stop() {},
      dispose() {
        if (disposed) return; disposed = true; clearInterval(beat); cancelAnimationFrame(lampRaf); cancelAnimationFrame(introRaf);
        for (const c of cancels.splice(0)) c(); skipBtn?.remove(); delete page.dataset.intro; delete page.dataset.lamp;
        lampPoolUniform.value.set(0, 0, POOL.radius, POOL.core); hot.remove(); shimmerUniform.value.set(0, 0);
        if (host.renderer) host.renderer.toneMapping = prevToneMapping === T.CustomToneMapping ? T.AgXToneMapping : prevToneMapping;
        delete document.documentElement.dataset.studyBlender; root.removeFromParent(); scene.clear(); ledger.drain();
      },
    };
  },
};
