import {
  DirectionalLight, HemisphereLight, MathUtils, AgXToneMapping, PCFSoftShadowMap,
  PerspectiveCamera, Raycaster, Scene, SRGBColorSpace, Vector2, Vector3, WebGLRenderer,
} from 'three';
import roomUrl from './assets/room-c2.glb?url';
import { playCue } from '../audio/site-audio.js';
import { createDemandFrames, sampleTransition } from './demand-frames.js';
import { roomHotspots } from './room-hotspots.js';
import { parseSceneModel } from './scene-model.js';
import { disposeModel } from './dispose-model.js';
import { connectSceneLighting } from '../lighting/scene-lighting.js';
import { createDeskLamp } from '../lighting/desk-lamp.js';
import { PropertyBinding } from 'three';
import { lightingStore } from '../lighting/lighting-store.js';

const afternoonSurfaces = {
  Workbench_Top: 1.10, Chest_Top: 1.08, Under_Drawer_Rail: .82,
  'Bench_Side_-0.202': .84, 'Bench_Side_0.202': .84,
  Chest_Side_0: .85, Chest_Side_1: .85, Chest_Skirt: .86,
};

const overview = { eye: [1.13, 1.065, 1.74], at: [0, .191, -.035], duration: 490 };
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
  const pose = { ...overview, amounts: Object.fromEntries(ids.map(id => [id, actions[id].closed])) };
  const ray = new Raycaster();
  const pointer = new Vector2();
  const center = new Vector3();
  const pickGroups = new Map();
  const surfaceTones = [];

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
      const mix = sampleTransition(pending, time);
      for (const id of ids) {
        const modelAction = actions[id];
        const goal = pending.target === id ? modelAction.open : modelAction.closed;
        pose.amounts[id] = MathUtils.lerp(pending.from.amounts[id], goal, mix);
      }
      for (const key of ['eye', 'at']) {
        pose[key] = pending.from[key].map((value, i) => MathUtils.lerp(value, pending.to[key][i], mix));
      }
      finished = mix === 1;
    }
    for (const id of ids) {
      const { property, axis } = actions[id];
      parts.motion[id][property][axis] = pose.amounts[id];
    }
    parts.hem.position.y = -.302 * pose.amounts.interest;
    parts.roll.rotation.x = -pose.amounts.interest * 9;
    parts.rightWing.rotation.y = -pose.amounts.together;
    camera.position.set(...pose.eye);
    camera.lookAt(...pose.at);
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
    return !!action;
  }

  function move({ target, id, reduced, onSettled, cue }) {
    const to = target === 'overview' ? overview : roomHotspots[target];
    if (!to || disposed || id <= latest) return;
    latest = id;
    action = {
      target, from: { ...pose, amounts: { ...pose.amounts } }, to, onSettled, cue, elapsed: 0, last: null,
      duration: reduced ? 0 : Math.round(to.duration * (canvas.clientWidth < 500 ? .79 : 1)),
    };
    frames.invalidate();
  }

  function pick(x, y) {
    if (!count || disposed) return null;
    const rect = canvas.getBoundingClientRect();
    pointer.set((x - rect.left) * 2 / rect.width - 1, 1 - (y - rect.top) * 2 / rect.height);
    ray.setFromCamera(pointer, camera);
    const hit = ray.intersectObjects([model, deskLamp.group], true)[0]?.object;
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
    renderer.shadowMap.type = PCFSoftShadowMap;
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

    const response = await fetch(roomUrl, { signal });
    if (!response.ok) throw new Error('model-http');
    const buffer = await response.arrayBuffer();
    signal.throwIfAborted();
    model = (await parseSceneModel(buffer)).scene;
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
    model.traverse(node => {
      if (!node.isMesh) return;
      node.castShadow = node.name !== 'Shadow_Sweep';
      node.receiveShadow = true;
    });
    for (const [name, gain] of Object.entries(afternoonSurfaces)) {
      const surface = requireNode(PropertyBinding.sanitizeNodeName(name));
      const material = surface.material.clone();
      surfaceTones.push({ material, original: material.color.clone(), gain });
      surface.material = material;
    }
    deskLamp = createDeskLamp();
    scene.add(model, deskLamp.group);
    frames = createDemandFrames(draw, () => {
      if (action) action.last = null;
    }, visibility => { canvas.dataset.roomVisibility = visibility; });
    lightClock = connectSceneLighting({ kind: 'room', scene, sky, windowLight: lighting, canvas,
      invalidate: frames.invalidate, onLamp: deskLamp.setGlow });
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
    return { move, pick, dispose };
  } catch (error) {
    dispose();
    throw error;
  }
}
