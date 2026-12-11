import {cameraIntroSearch} from '../intro-boot.mjs';
import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {FX, parseEffects, createSteam, createClock} from './effects.mjs';
import {LAMP, lampLevel, INTRO, introBack, introEligible, projectRect, sameRect, HOTSPOTS} from './interact.mjs';
import {buildAtlas, lightsFromPeriod, createLightmapUniforms, attachLightmap, sunDirection, windowDrift} from './lightmap.mjs';

// V18 20.1a · 境一书房「穿过书架」. Real 3D: the modelled room, desk, lamp and two Rijksmuseum prints,
// lit by a low sun through the window grid. The foreground bookcase is drawn on layer 1 into a
// reduced target, blurred, and composited as the nearest plane of the same frame (cheap defocus that
// keeps one renderer, one pipeline and real canvas depth).
const FG = 1;
const base = import.meta.env?.BASE_URL ?? './';
export const studyCModel = base + 'v18/study-c/study-c.glb';
export const studyCScene = base + 'v18/study-c/scene.json';

// Invert x of cubic-bezier(.32,0,.18,1) to obtain the camera's eased travel (as the V17 realms).
function approachEase(x) {
  let lo = 0, hi = 1;
  for (let i = 0; i < 13; i++) {
    const t = (lo + hi) / 2, u = 1 - t;
    if (3 * u * u * t * .32 + 3 * u * t * t * .18 + t ** 3 < x) lo = t; else hi = t;
  }
  const t = (lo + hi) / 2;
  return t * t * (3 - 2 * t);
}

const quadVertex = `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`;
// 9-tap Gaussian on premultiplied colour, so the defocused silhouette fades into the room behind it.
const blurFragment = `uniform sampler2D map; uniform vec2 step; varying vec2 vUv;
  void main(){
    vec4 c = texture2D(map,vUv)*.2270270270;
    c += (texture2D(map,vUv+step*1.3846153846)+texture2D(map,vUv-step*1.3846153846))*.3162162162;
    c += (texture2D(map,vUv+step*3.2307692308)+texture2D(map,vUv-step*3.2307692308))*.0702702703;
    gl_FragColor=c;
  }`;

let introSpent = false; // the push-in plays at most once per page life
export function narrowFor(width, height) { return width < height; }
// Pose key for a canvas box: landscape → wide; portrait → narrow (390 class) or narrow360 (< 375 css px).
// Falls back to narrow when a scene.json predates narrow360.
export function poseKey(width, height) { return width >= height ? 'wide' : width < 375 ? 'narrow360' : 'narrow'; }

export const studyCModule = {
  async mount(bytes, pose, signal, {ledger, host}) {
    const setup = bytes.setup;
    const manager = new T.LoadingManager();
    // Phones take the 600 px prints; the modelled frames are < 300 css px wide there.
    // Their cotton/linen relief is under a pixel at that size, so both normal maps share the 6.6 KB laid-paper
    // normal already in the set (keeps the phone first screen inside 0.85 MB).
    if (bytes.narrow) manager.setURLModifier(url => url.replace(/-1200\.webp$/, '-600.webp')
      .replace(/(paper-cotton|linen)-normal-512\.webp$/, 'paper-laid-normal-512.webp'));
    // GLTFLoader resolves with a missing texture left null; an untextured study is not a frame we show.
    // Fail the mount instead so the host lands on the readable fault page (assets404).
    const missing = [];
    manager.onError = url => missing.push(url);
    const loader = new GLTFLoader(manager).setMeshoptDecoder(MeshoptDecoder);
    let gltf;
    try { gltf = await loader.parseAsync(bytes.model, bytes.resourcePath); }
    catch (error) { manager.onError = () => {}; throw error; }
    if (missing.length) {
      gltf.scene.traverse(node => { if (!node.isMesh) return; node.geometry.dispose();
        for (const m of [].concat(node.material)) { for (const v of Object.values(m)) if (v?.isTexture) v.dispose(); m.dispose(); } });
      throw Error('Realm asset unavailable: ' + missing.map(u => u.split('/').pop()).join(', '));
    }
    signal.throwIfAborted();
    const scene = new T.Scene();
    const root = gltf.scene;
    // 20.1b lighting mode (?lm=). one (default) = one baked lightmap + the seven-period table; off = the fixed afternoon of 20.1a;
    // rt = live lights from the table with a real shadow map (reference, used by the acceptance comparison).
    const query = new URLSearchParams(globalThis.location?.search);
    let beat = 0, disposed = false;
    const mode = query.get('lm') ?? 'one';
    const periodId = query.get('lp') ?? globalThis.document?.documentElement.dataset.period ?? 'afternoon';
    const table = mode !== 'off' ? (setup.periods?.[periodId] ?? setup.periods?.afternoon) : null;
    const baked = mode === 'one';
    let atlas = null;
    if (baked) { root.updateMatrixWorld(true); atlas = buildAtlas(root, {size: setup.lightmap.size, fg: [...setup.nodes.foreground, 'Lamp_Shade']}); }
    scene.add(root);
    const names = setup.nodes;
    const fgNodes = [];
    root.traverse(node => {
      if (!node.isMesh) return;
      ledger.track('geometry', node.geometry);
      for (const mat of [].concat(node.material)) {
        ledger.track('material', mat);
        for (const value of Object.values(mat)) if (value?.isTexture) {
          value.anisotropy = Math.min(8, host.renderer.capabilities.getMaxAnisotropy());
          ledger.track('texture', value);
        }
      }
      const group = node.parent?.name && node.parent !== root ? node.parent.name : node.name;
      const fg = names.foreground.some(n => node.name.startsWith(n) || group.startsWith(n));
      node.castShadow = !fg && !names.noShadowCast.some(n => node.name.startsWith(n) || group.startsWith(n));
      node.receiveShadow = true;
      if (fg) { node.layers.set(FG); node.castShadow = false; }
    });
    for (const name of names.foreground) { const n = root.getObjectByName(name); if (n) fgNodes.push(n); }
    const gapL = root.getObjectByName('FG_GapL'), gapR = root.getObjectByName('FG_GapR');

    // Environment: a dim neutral room so metal and paper pick up soft reflections.
    const pmrem = new T.PMREMGenerator(host.renderer);
    const room = new RoomEnvironment();
    const envTarget = ledger.track('renderTarget', pmrem.fromScene(room, setup.environment.sigma));
    room.dispose?.(); pmrem.dispose();
    scene.environment = envTarget.texture;
    scene.environmentIntensity = setup.environment.intensity * (table?.env ?? 1);
    signal.throwIfAborted();

    // Lights (all layers so the bookcase is lit identically on its own pass).
    const L = table ? lightsFromPeriod(setup.lights, table) : setup.lights;
    const v3 = a => new T.Vector3(...a);
    const key = new T.DirectionalLight(L.sun.color, L.sun.intensity);
    key.position.copy(v3(L.sun.position)); key.target.position.copy(v3(L.sun.target));
    const sc = key.shadow.camera, e = L.sun.shadow.extent;
    Object.assign(sc, {left: -e, right: e, top: e, bottom: -e, near: L.sun.shadow.near, far: L.sun.shadow.far});
    key.shadow.bias = L.sun.shadow.bias; key.shadow.normalBias = L.sun.shadow.normalBias;
    key.castShadow = true; key.shadow.mapSize.set(1024, 1024);
    ledger.track('pass', key.shadow);
    const point = d => { const p = new T.PointLight(d.color, d.intensity, d.distance, d.decay); p.position.copy(v3(d.position)); return p; };
    const lampLight = point(L.lamp), lampBase = L.lamp.intensity;
    const lights = [key, key.target, new T.HemisphereLight(L.hemisphere.sky, L.hemisphere.ground, L.hemisphere.intensity),
      point(L.fill), lampLight, point(L.shelf), point(L.floorBounce)];
    for (const l of lights) { l.layers.enableAll(); scene.add(l); }
    host.renderer.shadowMap.needsUpdate = true;
    // Baked modes: no shadow map. The pipeline still wants a key light to toggle, so it gets a detached stand-in.
    let shadowKey = key;
    const lmUniforms = createLightmapUniforms();
    if (baked) {
      key.castShadow = false; shadowKey = new T.DirectionalLight();
      lmUniforms.uSunDir.value.copy(sunDirection(L.sun.position, L.sun.target));
      const tex = bytes.lightmap ? new T.Texture(await createImageBitmap(bytes.lightmap, {imageOrientation: 'flipY'})) : await new T.TextureLoader().loadAsync(base + setup.lightmap.one);
      if (bytes.lightmap) { tex.flipY = false; tex.needsUpdate = true; }
      signal.throwIfAborted();
      ledger.track('texture', tex);
      attachLightmap(atlas, tex, lmUniforms, setup.lightmap.ao);
    }

    // Sunbeam dust along the window shaft.
    const dir = new T.Vector3().subVectors(key.target.position, key.position).normalize();
    {
      const r = (s => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; })(99), pts = [];
      for (let i = 0; i < setup.dust.count; i++) {
        const p = new T.Vector3(-1.75, .95 + 1.6 * r(), -2.2 + 1.3 * r()).addScaledVector(dir, .3 + r() * 2.2);
        pts.push(p.x, p.y, p.z);
      }
      const g = ledger.track('geometry', new T.BufferGeometry());
      g.setAttribute('position', new T.Float32BufferAttribute(pts, 3));
      const c = document.createElement('canvas'); c.width = c.height = 32;
      const ctx = c.getContext('2d'), grd = ctx.createRadialGradient(16, 16, 0, 16, 16, 16);
      grd.addColorStop(0, 'rgba(255,240,210,1)'); grd.addColorStop(1, 'rgba(255,240,210,0)');
      ctx.fillStyle = grd; ctx.fillRect(0, 0, 32, 32);
      const dot = ledger.track('texture', new T.CanvasTexture(c)); dot.colorSpace = T.SRGBColorSpace;
      const m = ledger.track('material', new T.PointsMaterial({map: dot, size: setup.dust.size, transparent: true,
        opacity: setup.dust.opacity, blending: T.AdditiveBlending, depthWrite: false}));
      const dust = new T.Points(g, m); dust.frustumCulled = false; scene.add(dust);
    }

    // Tea steam and wall clock (20.1b step 2). Not in the 20.1a fixed-afternoon mode (?lm=off).
    // Still under reduced motion, a restricted tier (lite/read/save-data) or ?steam=still / ?clock=freeze.
    const restricted = () => host.tier === 'lite' || host.tier === 'read' || !!navigator.connection?.saveData;
    const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const fx = mode === 'off' ? {steam: 'off', clock: 'off', steamLive: false, clockLive: false} : parseEffects(globalThis.location?.search, {reduced, restricted: restricted()});
    const steam = fx.steam !== 'off' ? createSteam(ledger) : null;
    if (steam) scene.add(steam.points);
    const clock = fx.clock !== 'off' ? createClock(ledger) : null;
    if (clock) { scene.add(clock.mesh); clock.update(new Date(), fx.clockLive); }
    const drifting = baked && !reduced && query.get('drift') !== '0';
    // The host draws on demand: one heartbeat (200 ms with live steam, else 1 s) redraws what moves.
    if (drifting || fx.steamLive || fx.clockLive) {
      beat = setInterval(() => {
        if (disposed || document.hidden || host.active?.id !== 'study' || restricted()) return;
        const changed = clock && fx.clockLive ? clock.update(new Date(), true) : false;
        if (fx.steamLive || drifting || changed) draw();
      }, fx.steamLive ? 200 : 1000);
    }

    // Foreground defocus targets.
    const targetOpts = {type: T.HalfFloatType, depthBuffer: true};
    const fgTarget = ledger.track('renderTarget', new T.WebGLRenderTarget(1, 1, targetOpts));
    const blurA = ledger.track('renderTarget', new T.WebGLRenderTarget(1, 1, {type: T.HalfFloatType, depthBuffer: false}));
    const blurB = ledger.track('renderTarget', new T.WebGLRenderTarget(1, 1, {type: T.HalfFloatType, depthBuffer: false}));
    const quad = ledger.track('geometry', new T.PlaneGeometry(2, 2));
    const blur = ledger.track('material', new T.ShaderMaterial({uniforms: {map: {value: null}, step: {value: new T.Vector2()}},
      vertexShader: quadVertex, fragmentShader: blurFragment, depthTest: false, depthWrite: false}));
    const blurScene = new T.Scene(), blurMesh = new T.Mesh(quad, blur), ortho = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    blurMesh.frustumCulled = false; blurScene.add(blurMesh);
    const tint = new T.Vector3(...setup.focus.tint);
    const composite = ledger.track('material', new T.ShaderMaterial({uniforms: {map: {value: blurA.texture}, tint: {value: tint}},
      vertexShader: quadVertex,
      fragmentShader: `uniform sampler2D map; uniform vec3 tint; varying vec2 vUv;
        void main(){ vec4 c=texture2D(map,vUv); gl_FragColor=vec4(c.rgb*tint,c.a);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }`,
      transparent: true, depthTest: false, depthWrite: false, premultipliedAlpha: true,
      blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor}));
    const fgPlane = new T.Mesh(quad, composite);
    fgPlane.frustumCulled = false; fgPlane.renderOrder = 1e6; scene.add(fgPlane);


    // ---- 20.2 interaction: lamp switch, magazine hotspot, first-visit push-in ----
    const shadeMat = [].concat(root.getObjectByName('Lamp_Shade')?.material ?? []), bulbMat = [].concat(root.getObjectByName('Lamp_Bulb')?.material ?? []);
    const emissiveBase = [...shadeMat, ...bulbMat].map(m => m.emissiveIntensity);
    let lampOn = true, lampRaf = 0, back = 0, introRaf = 0, introState = 'off';
    function setLamp(level) {
      lampLight.intensity = lampBase * level;
      [...shadeMat, ...bulbMat].forEach((m, i) => { m.emissiveIntensity = emissiveBase[i] * (LAMP.glowOff + (1 - LAMP.glowOff) * level); });
    }
    function toggleLamp() {
      lampOn = !lampOn;
      cancelAnimationFrame(lampRaf);
      for (const b of hot.querySelectorAll('[data-hot=lamp]')) b.setAttribute('aria-pressed', String(lampOn));
      page.dataset.lamp = lampOn ? 'on' : 'off';
      const t0 = performance.now(), ms = lampOn ? LAMP.onMs : LAMP.offMs;
      if (reduced) { setLamp(lampOn ? 1 : 0); draw(); return; }
      const step = now => {
        if (disposed) return;
        const t = (now - t0) / ms;
        setLamp(lampLevel(lampOn, t)); draw();
        if (t < 1) lampRaf = requestAnimationFrame(step);
      };
      lampRaf = requestAnimationFrame(step);
    }
    const page = host.canvas.closest('.realm-page') ?? host.canvas.parentElement;
    const hot = document.createElement('div');
    hot.className = 'study-hot';
    const worldBoxes = new Map();
    for (const spec of HOTSPOTS) {
      const box = new T.Box3();
      for (const name of spec.nodes) { const n = root.getObjectByName(name); if (n) box.expandByObject(n); }
      if (box.isEmpty()) continue;
      worldBoxes.set(spec.id, box);
      const button = document.createElement('button');
      button.type = 'button'; button.className = 'study-hot-btn'; button.dataset.hot = spec.id;
      button.setAttribute('aria-label', spec.label);
      if (spec.toggle) button.setAttribute('aria-pressed', 'true'); else button.dataset.focusKey = 'hot-' + spec.id;
      button.addEventListener('click', () => {
        if (spec.toggle) toggleLamp();
        else window.dispatchEvent(new CustomEvent('v18:visit', {detail: {id: spec.id, key: 'hot-' + spec.id}}));
      });
      hot.append(button);
    }
    page.dataset.lamp = 'on';
    page.append(hot);
    const hotRects = new Map();
    function placeHotspots(width, height) {
      for (const button of hot.children) {
        const rect = projectRect(worldBoxes.get(button.dataset.hot), camera, width, height);
        if (sameRect(rect, hotRects.get(button))) continue;
        hotRects.set(button, rect);
        Object.assign(button.style, {left: rect.left + 'px', top: rect.top + 'px', width: rect.width + 'px', height: rect.height + 'px'});
      }
    }
    // First visit only: the camera comes in from behind the bookcase gap toward the magazine; any input ends it at once.
    const intro = introEligible({search: cameraIntroSearch(globalThis.location?.search), reduced, restricted: restricted(), webdriver: !!navigator.webdriver,
      seen: (() => { try { return !!localStorage.getItem(INTRO.key); } catch { return false; } })(), inSite: !!history.state?.v18Origin, spent: introSpent});
    const poster = page.querySelector('[data-v18-poster]');
    const cancels = [];
    function endIntro(state) {
      if (introState !== 'armed' && introState !== 'running') return;
      introState = state; page.dataset.intro = state;
      cancelAnimationFrame(introRaf); back = 0;
      for (const c of cancels.splice(0)) c();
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
        back = introBack(t); draw();
        if (t < 1) introRaf = requestAnimationFrame(step); else endIntro('done');
      };
      introRaf = requestAnimationFrame(step);
    }
    if (intro) {
      introState = 'armed'; page.dataset.intro = 'armed'; back = INTRO.back;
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
      const fallback = setTimeout(() => tryPlay(true), 2500);
      cancels.push(() => { watch.disconnect(); clearTimeout(fallback); clearTimeout(late); });
    }

    const gapAdd = +query.get('gapr') || 0; // acceptance preview only: opens the right bookcase gap onto the cup
    const camera = new T.PerspectiveCamera(34, 1, .05, 30);
    let push = 0, direction = 1;
    const target = new T.Vector3(), right = new T.Vector3(), clear = new T.Color();
    function poseFor(width, height) { return setup.poses[poseKey(width, height)] ?? setup.poses.narrow; }
    function renderForeground(w, h) {
      const r = host.renderer, dpr = Math.min(globalThis.devicePixelRatio || 1, 2), scale = setup.focus.scale * dpr;
      const fw = Math.max(1, Math.round(w * scale)), fh = Math.max(1, Math.round(h * scale));
      if (fgTarget.width !== fw || fgTarget.height !== fh) { fgTarget.setSize(fw, fh); blurA.setSize(fw, fh); blurB.setSize(fw, fh); }
      const prevTarget = r.getRenderTarget(), prevAlpha = r.getClearAlpha(); r.getClearColor(clear);
      const bg = scene.background; scene.background = null; fgPlane.visible = false;
      camera.layers.set(FG);
      r.setRenderTarget(fgTarget); r.setClearColor(0x000000, 0); r.clear(); r.render(scene, camera);
      camera.layers.set(0);
      // Blur radius follows the frame height so the defocus reads the same at 360 and 1440.
      const px = setup.focus.blurPx * (Math.max(h, w * .62) / 900) * scale;
      blurMesh.material.uniforms.map.value = fgTarget.texture; blur.uniforms.step.value.set(px / fw, 0);
      r.setRenderTarget(blurA); r.render(blurScene, ortho);
      blur.uniforms.map.value = blurA.texture; blur.uniforms.step.value.set(0, px / fh);
      r.setRenderTarget(blurB); r.render(blurScene, ortho);
      blur.uniforms.map.value = blurB.texture; blur.uniforms.step.value.set(px * .6 / fw, 0);
      r.setRenderTarget(blurA); r.render(blurScene, ortho);
      blur.uniforms.map.value = blurA.texture; blur.uniforms.step.value.set(0, px * .6 / fh);
      r.setRenderTarget(blurB); r.render(blurScene, ortho);
      composite.uniforms.map.value = blurB.texture;
      r.setRenderTarget(prevTarget); r.setClearColor(clear, prevAlpha);
      scene.background = bg; fgPlane.visible = true;
    }
    function render() {
      const {canvas} = host;
      const width = Math.max(1, canvas.clientWidth), height = Math.max(1, canvas.clientHeight);
      const spec = poseFor(width, height);
      camera.fov = spec.fov; camera.aspect = width / height;
      camera.position.fromArray(spec.eye);
      target.fromArray(spec.at);
      camera.position.lerp(target, push * .083);
      camera.position.z += back;
      right.subVectors(target, camera.position).cross(camera.up).normalize()
        .multiplyScalar(direction * push * .045 * target.distanceTo(camera.position));
      target.add(right);
      camera.lookAt(target);
      camera.updateProjectionMatrix();
      if (gapL) gapL.position.x = spec.gapShift[0];
      if (gapR) gapR.position.x = spec.gapShift[1] + gapAdd;
      renderForeground(width, height);
      if (steam) { steam.uniforms.uTime.value = fx.steamLive && !restricted() ? performance.now() / 1000 : FX.steam.stillTime;
        steam.uniforms.uPx.value = height * Math.min(globalThis.devicePixelRatio || 1, 2) * .5 * camera.projectionMatrix.elements[5]; }
      if (baked && query.get('drift') !== '0') windowDrift(performance.now() / 1000, lmUniforms.uWinShift.value);
      host.pipeline.render(scene, camera, shadowKey, width, height);
      placeHotspots(width, height);
      return canvas;
    }
    function draw() { if (disposed) return; return host.monitor.measure(render); }
    return {id: 'study', root, camera, scene, draw, focusKey: 'study', fgNodes,
      goto() { push = 0; draw(); },
      async approach(via, job) {
        endIntro('skipped');
        direction = via === 'archive' ? 1 : -1;
        const duration = host.motionMs(), initial = push;
        await host.scheduler.animate(duration, job, t => {
          push = duration ? initial + (1 - initial) * approachEase(t) : 0;
          host.palette.advance(t * .55);
          draw();
        });
      },
      stop() {},
      dispose() { if (disposed) return; disposed = true; clearInterval(beat); cancelAnimationFrame(lampRaf); cancelAnimationFrame(introRaf); for (const c of cancels.splice(0)) c(); hot.remove(); delete page.dataset.intro; delete page.dataset.lamp; root.removeFromParent(); scene.clear(); ledger.drain(); },
    };
  },
};
