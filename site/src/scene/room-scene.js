import {
  CanvasTexture, DirectionalLight, HemisphereLight, MathUtils, AgXToneMapping, NoColorSpace,
  PCFShadowMap, PointLight, PerspectiveCamera, Raycaster, RepeatWrapping, Scene, SRGBColorSpace, Texture,
  Vector2, Vector3, WebGLRenderer,
} from 'three';
import roomUrl from './assets/room-c2.glb?url';
import { playCue } from '../audio/site-audio.js';
import { createDemandFrames, sampleTransition } from './demand-frames.js';
import { createRoomCyclorama, fitWindowSky } from './room-cyclorama.js';
import { createRoomOrbit, craneEase, overview } from './room-camera.js';
import { roomHotspots } from './room-hotspots.js';
import { parseSceneModel } from './scene-model.js';
import { disposeModel } from './dispose-model.js';
import { connectSceneLighting } from '../lighting/scene-lighting.js';
import { createDeskLamp, createLampVolume } from '../lighting/desk-lamp.js';
import { PropertyBinding } from 'three';
import { lightingStore } from '../lighting/lighting-store.js';

const roomV17Url = import.meta.env.BASE_URL + 'v17/room-v17.glb';

function isLowQuality() {
  try { return localStorage.getItem('v12:desk-quality:1') === 'low'; } catch { return false; }
}

function createCottonBumpTexture() {
  const c = document.createElement('canvas');
  c.width = 256;
  c.height = 256;
  const ctx = c.getContext('2d');
  if (!ctx) return null;
  const img = ctx.createImageData(256, 256);
  let seed = 51029;
  for (let i = 0; i < img.data.length; i += 4) {
    seed = (seed * 1664525 + 1013904223) >>> 0;
    const g = 120 + ((seed >>> 24) & 31);
    img.data[i] = img.data[i + 1] = img.data[i + 2] = g;
    img.data[i + 3] = 255;
  }
  ctx.putImageData(img, 0, 0);
  const tex = new CanvasTexture(c);
  tex.colorSpace = NoColorSpace;
  tex.wrapS = tex.wrapT = RepeatWrapping;
  tex.repeat.set(3, 3);
  tex.needsUpdate = true;
  return tex;
}

async function loadRoomTexture(url, { srgb = false, repeat = 2, maxAniso = 4, signal }) {
  const res = await fetch(url, { signal });
  if (!res.ok) return null;
  const blob = await res.blob();
  signal.throwIfAborted();
  const bitmap = await createImageBitmap(blob);
  if (signal.aborted) { bitmap.close?.(); return null; }
  const tex = new Texture(bitmap);
  tex.flipY = false;
  tex.colorSpace = srgb ? SRGBColorSpace : NoColorSpace;
  tex.wrapS = tex.wrapT = RepeatWrapping;
  tex.repeat.set(repeat, repeat);
  tex.anisotropy = maxAniso;
  tex.needsUpdate = true;
  return tex;
}

const afternoonSurfaces = {
  Workbench_Top: 1.10, Chest_Top: 1.08, Under_Drawer_Rail: .82,
  'Bench_Side_-0.202': .84, 'Bench_Side_0.202': .84,
  Chest_Side_0: .85, Chest_Side_1: .85, Chest_Skirt: .86,
};


const actions = {
  now: { node: 'Calendar_Pivot', property: 'rotation', axis: 'x', closed: 0, open: -2.56 },
  interest: { node: 'Screen_Cloth', property: 'scale', axis: 'y', closed: .11, open: 1 },
  thought: { node: 'Notebook_Spine', property: 'rotation', axis: 'z', closed: 0, open: 2.98 },
  make: { node: 'Drawer_Travel', property: 'position', axis: 'z', closed: 0, open: .229 },
  together: { node: 'Board_Left_Hinge', property: 'rotation', axis: 'y', closed: 0, open: -2.71 },
  unfinished: { node: 'Small_Drawer_Travel', property: 'position', axis: 'z', closed: .024, open: .119 },
};
const ids = Object.keys(actions);
const cueMarks = { now: .08, interest: .08, make: .12 };

function openAmount(target, value) {
  const { closed, open } = actions[target];
  return (value - closed) / (open - closed);
}

export async function mountRoomScene(canvas, { signal, onFailure }) {
  signal.throwIfAborted();
  const context = canvas.getContext('webgl2', { antialias: true, alpha: false });
  if (!context) throw new Error('webgl-unavailable');
  let renderer, model, sizeObserver, frames, action, parts, lightClock, deskLamp;
  let disposed = false;
  let volume, studio, skyCard;
  const reducedMedia = matchMedia('(prefers-reduced-motion: reduce)');
  const motionChange = () => frames?.invalidate();
  let hovered = null;
  let hoverTime = null;
  const hoverParts = new Map();
  const replacedMaterials = new Set();
  let latest = 0;
  let count = 0;
  let lastSize = '';
  const scene = new Scene();
  const camera = new PerspectiveCamera(36, 1, .03, 38);
  const lighting = new DirectionalLight();
  const sky = new HemisphereLight();
  const focusLight = new PointLight('#ffc794', 0, .56, 2);
  scene.add(focusLight);
  const orbit = createRoomOrbit();
  let orbiting = false, selected = false, quiet = false;
  const pose = { ...overview, framing: 0, amounts: Object.fromEntries(ids.map(id => [id, actions[id].closed])) };
  const ray = new Raycaster();
  const pointer = new Vector2();
  const center = new Vector3();
  const pickGroups = new Map();
  const surfaceTones = [];
  const extraTextures = [];

  function dispose() {
    if (disposed) return;
    disposed = true;
    reducedMedia.removeEventListener('change', motionChange);
    frames?.dispose();
    lightClock?.dispose();
    delete canvas.v13PaperOcclusion;
    sizeObserver?.disconnect();
    action = null;
    signal.removeEventListener('abort', dispose);
    canvas.removeEventListener('webglcontextlost', contextLost);
    const attachedTextures = new Set();
    const activeMaterials = new Set();
    model?.traverse(node => {
      if (!node.material) return;
      for (const mat of [node.material].flat()) {
        activeMaterials.add(mat);
        for (const value of Object.values(mat)) {
          if (value?.isTexture) attachedTextures.add(value);
        }
      }
    });
    if (model && model.parent !== scene) disposeModel(model);
    disposeModel(scene);
    for (const material of replacedMaterials) if (!activeMaterials.has(material)) material.dispose();
    for (const tex of extraTextures) {
      if (attachedTextures.has(tex)) continue;
      tex?.dispose();
      tex?.image?.close?.();
    }
    extraTextures.length = 0;
    lighting.shadow.dispose();
    if (renderer) canvas.dataset.roomReleased = JSON.stringify(renderer.info.memory);
    renderer?.dispose();
    context.getExtension('WEBGL_lose_context')?.loseContext();
  }

  function fail(error) {
    dispose();
    onFailure(error);
  }

  function contextLost(event) {
    event.preventDefault();
    fail('webgl-lost');
  }

  function size() {
    const { clientWidth: width, clientHeight: height } = canvas;
    if (!width || !height) { lastSize = ''; return; }
    const pixelRatio = lightClock.fit();
    const key = [width, height, pixelRatio].join(':');
    if (lastSize === key) return;
    lastSize = key;
    renderer.setPixelRatio(pixelRatio);
    renderer.setSize(width, height, false);
    camera.aspect = width / height;
    camera.fov = width < 500 ? 43 : 34;
    camera.updateProjectionMatrix();
    frames.invalidate();
  }

  function draw(time) {
    if (!lastSize || !canvas.clientWidth || disposed) return false;
    const startSubmit=performance.now();
    const pending = action;
    const mark = pending?.cue && cueMarks[pending.target];
    const prior = mark ? openAmount(pending.target, pose.amounts[pending.target]) : 0;
    let finished = false;
    if (pending) {
      sampleTransition(pending, time);
      const u = pending.duration ? Math.min(1, pending.elapsed / pending.duration) : 1;
      const mix = craneEase(u);
      const delay = pending.target === 'overview' ? 0 : 120;
      const travel = pending.duration ? MathUtils.smoothstep(pending.elapsed, delay, pending.duration) : 1;
      pose.framing = MathUtils.lerp(pending.from.framing, selected ? 1 : 0, mix);
      for (const id of ids) {
        const modelAction = actions[id];
        const goal = pending.target === id ? modelAction.open : modelAction.closed;
        pose.amounts[id] = MathUtils.lerp(pending.from.amounts[id], goal, travel);
      }
      for (const key of ['eye', 'at']) {
        pose[key] = pending.from[key].map((value, i) => MathUtils.lerp(value, pending.to[key][i], mix));
      }
      // Swing out toward the open front and lift over the silhouette between marks.
      const rise = 4 * mix * (1-mix) * pending.arc;
      pose.eye[1] += rise;
      pose.eye[2] += rise * .65;
      finished = u === 1;
    }
    if (orbiting) orbiting = orbit.step(time, quiet, pose);
    for (const id of ids) {
      const { property, axis } = actions[id];
      parts.motion[id][property][axis] = pose.amounts[id];
    }
    parts.hem.position.y = -.302 * pose.amounts.interest;
    parts.roll.rotation.x = -pose.amounts.interest * 9;
    parts.rightWing.rotation.y = -pose.amounts.together;
    camera.position.set(...pose.eye);
    camera.lookAt(...pose.at);
    const shift = canvas.closest('[data-drawer="open"]') && matchMedia('(min-width:1024px)').matches
      ? .24 * pose.framing : 0;
    // Asymmetric frustum shifts the principal point without changing optical depth.
    if (camera.projectionMatrix.elements[8] !== shift) {
      camera.projectionMatrix.elements[8] = shift;
      camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert();
    }
    const dt = hoverTime === null ? 16 : Math.min(48, time - hoverTime);
    let hoverMoving = false;
    let hoverMoved = false;
    for (const [id, part] of hoverParts) {
      const target = id === hovered ? .0055 : 0;
      const prior = part.lift;
      // Critically damped spring in closed form, independent of frame rate.
      const error = prior - target;
      const w = .023;
      const step = (part.velocity + w * error) * dt;
      const decay = Math.exp(-w * dt);
      part.lift = target + (error + step) * decay;
      part.velocity = (part.velocity - w * step) * decay;
      const moving = Math.abs(part.lift - target) > .000035 || Math.abs(part.velocity) > .000001;
      if (!moving) { part.lift = target; part.velocity = 0; }
      hoverMoving ||= moving;
      hoverMoved ||= prior !== part.lift;
      part.node.position.y = part.y + part.lift;
      for (const material of part.materials) material.emissiveIntensity = .075 * (part.lift / .0055);
    }
    hoverTime = hoverMoving ? time : null;
    const lightChanged = lightClock.apply();
    const shaftDensity = studio.illuminate(lightingStore.getSnapshot().gallery, reducedMedia.matches || quiet, renderer.getPixelRatio(), time);
    const drifting = studio.advance(time, lightChanged || !!pending || orbiting || hoverMoving);
    lightClock.focus(pose.framing);
    focusLight.position.set(pose.at[0] + .055, pose.at[1] + .19, pose.at[2] + .162);
    focusLight.intensity = .30 * pose.framing;
    if (lightChanged) {
      const { minute, light } = lightingStore.getSnapshot();
      if (skyCard) skyCard.emissiveIntensity = .04 + .30 * MathUtils.smoothstep(light.window.intensity, .26, 1.36);
      const narrow = document.documentElement.clientWidth <= 600;
      const blend = narrow ? MathUtils.smoothstep(minute, 750, 900) *
        (1 - MathUtils.smoothstep(minute, 960, 1080)) : 0;
      for (const { material, original, gain } of surfaceTones)
        material.color.copy(original).multiplyScalar(1 + (gain - 1) * blend);
      canvas.dataset.roomAfternoonBlend = String(blend);
    }
    renderer.shadowMap.needsUpdate = !!pending || hoverMoved || !count || lightChanged;
    try {
      renderer.render(scene, camera);
    } catch {
      fail('render-failed');
      return false;
    }
    if (context.isContextLost()) return false;
    lightClock.recordFrame();
    Object.assign(canvas.dataset, {

      beam: String(shaftDensity), dust: String(shaftDensity > .001 ? 24 : 0),
      roomHover: hovered ?? '',
      roomLift: JSON.stringify(Object.fromEntries([...hoverParts].map(([id, part]) => [id, part.lift]))),
      roomFocus: pose.framing.toFixed(4), roomAmbient: sky.intensity.toFixed(5),
      roomGlow: String(!!volume?.mesh.visible),
      roomGeometries: renderer.info.memory.geometries, roomTextures: renderer.info.memory.textures,
      roomFrames: String(++count), roomTriangles: String(renderer.info.render.triangles),
      roomCalls:renderer.info.render.calls, roomSubmitMs:(performance.now()-startSubmit).toFixed(2),
      roomCloth: pose.amounts.interest.toFixed(4), roomDrawer: pose.amounts.make.toFixed(4),
      roomEye: pose.eye.map(value => value.toFixed(4)).join(','),
    });
    const meters = { now: 'calendarAngle', thought: 'notebookAngle', together: 'boardAngle', unfinished: 'smallDrawer' };
    for (const [id, name] of Object.entries(meters)) canvas.dataset[`room${name[0].toUpperCase()}${name.slice(1)}`] = pose.amounts[id].toFixed(4);
    for (const [name, mesh] of Object.entries(parts.landmarks)) {
      mesh.getWorldPosition(center).project(camera);
      canvas.dataset[`room${name[0].toUpperCase()}${name.slice(1)}`] =
        [(center.x + 1) / 2, (1 - center.y) / 2].map(value => value.toFixed(5)).join(',');
    }
    if (mark && pending.duration && prior < mark && openAmount(pending.target, pose.amounts[pending.target]) >= mark) {
      playCue(pending.cue);
    }
    if (finished && action === pending) {
      action = null;
      pending.onSettled();
    }
    return !!action || orbiting || hoverMoving || drifting;
  }

  function move({ target, id, reduced, onSettled, cue }) {
    const to = target === 'overview' ? overview : roomHotspots[target];
    if (!to || disposed || id <= latest) return;
    latest = id;
    selected = target !== 'overview';
    quiet = reduced;
    hovered = null;
    if (quiet) {
      for (const part of hoverParts.values()) {
        part.node.position.y = part.y;
        part.lift = part.velocity = 0;
        for (const material of part.materials) material.emissiveIntensity = 0;
      }
    }
    orbit.reset();
    orbiting = false;
    const distance = Math.hypot(...pose.eye.map((value,i) => value-to.eye[i]));
    const alreadyHome = !selected && distance < .0001 &&
      ids.every(key => Math.abs(pose.amounts[key]-actions[key].closed) < .0001);
    action = {
      target, arc: Math.min(.19, distance * .19), from: { ...pose, amounts: { ...pose.amounts } }, to, onSettled, cue, elapsed: 0, last: null,
      duration: reduced || alreadyHome ? 0 : to.duration,
    };
    frames.invalidate();
  }

  function pick(x, y) {
    if (!count || disposed) return null;
    const rect = canvas.getBoundingClientRect();
    pointer.set((x - rect.left) * 2 / rect.width - 1, 1 - (y - rect.top) * 2 / rect.height);
    ray.setFromCamera(pointer, camera);
    const hit = ray.intersectObjects(deskLamp ? [model, deskLamp.group] : [model], true)[0]?.object;
    return pickGroups.get(hit) ?? null;
  }

  signal.addEventListener('abort', dispose, { once: true });
  canvas.addEventListener('webglcontextlost', contextLost);
  try {
    renderer = new WebGLRenderer({ canvas, context });
    renderer.outputColorSpace = SRGBColorSpace;
    renderer.toneMapping = AgXToneMapping;
    renderer.toneMappingExposure = 1.38;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = PCFShadowMap;
    renderer.shadowMap.autoUpdate = false;
    const info = context.getExtension('WEBGL_debug_renderer_info');
    canvas.dataset.roomRenderer = context.getParameter(info?.UNMASKED_RENDERER_WEBGL ?? context.RENDERER);

    scene.add(sky, lighting);
    lighting.castShadow = true;
    lighting.shadow.mapSize.set(1024, 1024);
    Object.assign(lighting.shadow.camera, { left: -1.15, right: 1.15, top: 1.11, bottom: -1.11, near: .4, far: 4.5 });
    lighting.shadow.camera.updateProjectionMatrix();
    lighting.shadow.normalBias = .00105;
    lighting.shadow.bias = -.00017;

    async function load(url) {
      const response = await fetch(url, { signal });
      if (!response.ok) throw new Error('model-http');
      const buffer = await response.arrayBuffer();
      signal.throwIfAborted();
      return (await parseSceneModel(buffer)).scene;
    }
    let workshop = true;
    try {
      model = await load(roomV17Url);
      if (!model.getObjectByName('V17_C1_Room_workshop')) throw new Error('workshop-contract');
    } catch {
      disposeModel(model);
      model = null;
      signal.throwIfAborted();
      workshop = false;
      model = await load(roomUrl);
    }
    canvas.dataset.roomAsset = workshop ? 'v17' : 'c2';
    if (disposed) {
      disposeModel(model);
      throw new Error('scene-cancelled');
    }
    function requireNode(name) {
      const entry = model.getObjectByName(name);
      if (!entry) throw new Error(`model-contract: ${name}`);
      return entry;
    }
    const landmarks = { papers: requireNode('Revealed_Paper_5') };
    const motion = {};
    for (const id of ids) {
      const { group, hit } = roomHotspots[id];
      landmarks[id] = requireNode(hit);
      motion[id] = requireNode(actions[id].node);
      requireNode(group).traverse(child => {
        if (child.isMesh) pickGroups.set(child, id);
      });
    }
    parts = { landmarks, motion, hem: requireNode('Screen_Hem'), roll: requireNode('Screen_Roll'),
      rightWing: requireNode('Board_Right_Hinge') };
    const lowQuality = isLowQuality();
    const maxAniso = Math.min(4, renderer.capabilities.getMaxAnisotropy?.() || 1);
    let pbr = null;
    if (!lowQuality) {
      const [oakNormal, oakOrm, oakEnd, clothBase] = await Promise.all([
        loadRoomTexture('./v13/oak-face-normal.png', { srgb: false, repeat: 2, maxAniso, signal }).catch(() => null),
        loadRoomTexture('./v13/oak-face-orm.png', { srgb: false, repeat: 2, maxAniso, signal }).catch(() => null),
        loadRoomTexture('./v13/oak-end-base.png', { srgb: true, repeat: 2, maxAniso, signal }).catch(() => null),
        loadRoomTexture('./v13/cloth-base.png', { srgb: false, repeat: 3, maxAniso, signal }).catch(() => null),
      ]);
      if (disposed) {
        for (const t of [oakNormal, oakOrm, oakEnd, clothBase]) { t?.dispose(); t?.image?.close?.(); }
        throw new Error('scene-cancelled');
      }
      const cottonBump = createCottonBumpTexture();
      for (const t of [oakNormal, oakOrm, oakEnd, clothBase, cottonBump]) {
        if (t) extraTextures.push(t);
      }
      pbr = { oakNormal, oakOrm, oakEnd, clothBase, cottonBump };
    }
    const upgradedMats = new Set();
    model.traverse(node => {
      if (!node.isMesh) return;
      node.castShadow = node.name !== 'Shadow_Sweep' && node.material?.name !== 'Glazing';
      if (node.name === 'Shadow_Sweep') node.visible = false;
      if (/Sky beyond glass|Unbleached voile/.test(node.material?.name ?? '')) node.castShadow = false;
      node.receiveShadow = true;
      const mat = node.material;
      if (!mat || upgradedMats.has(mat)) return;
      upgradedMats.add(mat);
      if (mat.name.startsWith('Sky beyond glass')) {
        fitWindowSky(mat);
        skyCard = mat;
      }
      if (mat.name === '拉丝铜') {
        mat.metalness = 0.62;
        mat.roughness = 0.36;
        mat.needsUpdate = true;
      }
      if (!pbr) return;
      if (mat.name === '浅橡木') {
        if (pbr.oakNormal) {
          mat.normalMap = pbr.oakNormal;
          mat.normalScale = new Vector2(0.28, 0.28);
        }
        if (pbr.oakOrm) {
          mat.roughnessMap = pbr.oakOrm;
          mat.roughness = 0.92;
        }
        mat.needsUpdate = true;
      } else if (mat.name === '木口') {
        if (pbr.oakEnd && !mat.map) mat.map = pbr.oakEnd;
        if (pbr.oakNormal) {
          mat.normalMap = pbr.oakNormal;
          mat.normalScale = new Vector2(0.20, 0.20);
        }
        mat.needsUpdate = true;
      } else if (mat.name === '暖白卡纸') {
        if (pbr.cottonBump) {
          mat.bumpMap = pbr.cottonBump;
          mat.bumpScale = 0.0022;
        }
        mat.needsUpdate = true;
      } else if (mat.name === '亚麻幕布') {
        if (pbr.clothBase) {
          mat.bumpMap = pbr.clothBase;
          mat.bumpScale = 0.0024;
          mat.roughness = 0.95;
        }
        mat.needsUpdate = true;
      }
    });
    canvas.dataset.roomPbr = lowQuality ? 'low' : 'v13-pbr';
    for (const [name, gain] of Object.entries(afternoonSurfaces)) {
      const surface = requireNode(PropertyBinding.sanitizeNodeName(name));
      const material = surface.material.clone();
      surfaceTones.push({ material, original: material.color.clone(), gain });
      surface.material = material;
    }
    for (const [id, { group }] of Object.entries(roomHotspots)) {
      const node = requireNode(group);
      const clones = new Map();
      node.traverse(child => {
        if (!child.isMesh) return;
        const tint = material => {
          if (!material.emissive || material.emissive.getHex() !== 0) return material;
          if (!clones.has(material)) {
            const clone = material.clone();
            clone.emissive.set('#f3ae66');
            clone.emissiveIntensity = 0;
            clones.set(material, clone);
            replacedMaterials.add(material);
          }
          return clones.get(material);
        };
        child.material = Array.isArray(child.material) ? child.material.map(tint) : tint(child.material);
      });
      hoverParts.set(id, { node, y: node.position.y, lift: 0, velocity: 0, materials: [...clones.values()] });
    }
    scene.add(model);
    studio = createRoomCyclorama(scene);
    reducedMedia.addEventListener('change', motionChange);
    volume = createLampVolume();
    scene.add(volume.mesh);
    const shade = [...upgradedMats].find(material => material.name === 'Flax linen');
    if (shade) {
      shade.emissive.set('#ffb261');
      shade.emissiveIntensity = 0;
    }
    if (!workshop) {
      deskLamp = createDeskLamp();
      scene.add(deskLamp.group);
    }
    frames = createDemandFrames(draw, () => {
      if (action) action.last = null;
      hoverTime = null;
      hovered = null;
    }, visibility => { canvas.dataset.roomVisibility = visibility; });
    lightClock = connectSceneLighting({ kind: 'room', scene, sky, windowLight: lighting, canvas,
      invalidate: frames.invalidate, onLamp: strength => {
        deskLamp?.setGlow(strength);
        volume.illuminate(strength);
        if (shade) shade.emissiveIntensity = .72 * MathUtils.smoothstep(strength, .18, .42);
      } });
    if(new URLSearchParams(location.search).has('v13proof'))canvas.v13PaperOcclusion=()=>{
      parts.landmarks.papers.getWorldPosition(center).project(camera);
      pointer.set(center.x,center.y);
      ray.setFromCamera(pointer,camera);
      const hits=ray.intersectObject(model,true).slice(0,4).map(({object})=>object.name);
      return {hits,drawer:pose.amounts.make};
    };
    sizeObserver = new ResizeObserver(size);
    sizeObserver.observe(canvas);
    size();
    return { move, pick, dispose,
      hover(id) {
        const next = !quiet && !selected && !action && !orbiting ? id : null;
        if (next === hovered) return;
        hovered = next;
        frames.invalidate();
      },
      orbit(dx, dy) {
        if (selected || action || quiet) return;
        orbit.drag(dx, dy);
        orbiting = true;
        frames.invalidate();
      },
      zoom(factor) {
        if (selected || action) return;
        orbit.zoom(factor);
        orbiting = true;
        frames.invalidate();
      },
    };
  } catch (error) {
    dispose();
    throw error;
  }
}
