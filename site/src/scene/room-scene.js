import {
  CanvasTexture, DirectionalLight, HemisphereLight, MathUtils, AgXToneMapping, NoColorSpace,
  PCFShadowMap, PerspectiveCamera, Raycaster, RepeatWrapping, Scene, SRGBColorSpace, Texture,
  Vector2, Vector3, WebGLRenderer,
} from 'three';
import roomUrl from './assets/room-c2.glb?url';
import { playCue } from '../audio/site-audio.js';
import { createDemandFrames, sampleTransition } from './demand-frames.js';
import { createRoomOrbit, craneEase, overview } from './room-camera.js';
import { roomHotspots } from './room-hotspots.js';
import { parseSceneModel } from './scene-model.js';
import { disposeModel } from './dispose-model.js';
import { connectSceneLighting } from '../lighting/scene-lighting.js';
import { createDeskLamp } from '../lighting/desk-lamp.js';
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
  let latest = 0;
  let count = 0;
  let lastSize = '';
  const scene = new Scene();
  const camera = new PerspectiveCamera(36, 1, .03, 38);
  const lighting = new DirectionalLight();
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
    frames?.dispose();
    lightClock?.dispose();
    delete canvas.v13PaperOcclusion;
    sizeObserver?.disconnect();
    action = null;
    signal.removeEventListener('abort', dispose);
    canvas.removeEventListener('webglcontextlost', contextLost);
    disposeModel(model);
    disposeModel(deskLamp?.group);
    for (const tex of extraTextures) {
      tex?.dispose();
      tex?.image?.close?.();
    }
    extraTextures.length = 0;
    lighting.shadow.dispose();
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
    const lightChanged = lightClock.apply();
    if (lightChanged) {
      const { minute } = lightingStore.getSnapshot();
      const narrow = document.documentElement.clientWidth <= 600;
      const blend = narrow ? MathUtils.smoothstep(minute, 750, 900) *
        (1 - MathUtils.smoothstep(minute, 960, 1080)) : 0;
      for (const { material, original, gain } of surfaceTones)
        material.color.copy(original).multiplyScalar(1 + (gain - 1) * blend);
      canvas.dataset.roomAfternoonBlend = String(blend);
    }
    renderer.shadowMap.needsUpdate = !!pending || !count || lightChanged;
    try {
      renderer.render(scene, camera);
    } catch {
      fail('render-failed');
      return false;
    }
    if (context.isContextLost()) return false;
    lightClock.recordFrame();
    Object.assign(canvas.dataset, {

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
    return !!action || orbiting;
  }

  function move({ target, id, reduced, onSettled, cue }) {
    const to = target === 'overview' ? overview : roomHotspots[target];
    if (!to || disposed || id <= latest) return;
    latest = id;
    selected = target !== 'overview';
    quiet = reduced;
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

    const sky = new HemisphereLight();
    scene.add(sky, lighting);
    lighting.castShadow = true;
    lighting.shadow.mapSize.set(1024, 1024);
    Object.assign(lighting.shadow.camera, { left: -1.15, right: 1.15, top: 1.11, bottom: -1.11, near: .4, far: 4.5 });
    lighting.shadow.camera.updateProjectionMatrix();
    lighting.shadow.normalBias = .0015;
    lighting.shadow.bias = -.00025;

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
      node.castShadow = node.name !== 'Shadow_Sweep';
      node.receiveShadow = true;
      const mat = node.material;
      if (!mat || upgradedMats.has(mat)) return;
      upgradedMats.add(mat);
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
    scene.add(model);
    if (!workshop) {
      deskLamp = createDeskLamp();
      scene.add(deskLamp.group);
    }
    frames = createDemandFrames(draw, () => {
      if (action) action.last = null;
    }, visibility => { canvas.dataset.roomVisibility = visibility; });
    lightClock = connectSceneLighting({ kind: 'room', scene, sky, windowLight: lighting, canvas,
      invalidate: frames.invalidate, onLamp: deskLamp?.setGlow });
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
