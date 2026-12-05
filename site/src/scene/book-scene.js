import {
  Box3, CanvasTexture, DirectionalLight, HemisphereLight, MathUtils, AgXToneMapping,
  PCFShadowMap, PerspectiveCamera, Raycaster, RepeatWrapping, Scene, SRGBColorSpace, Spherical, Vector2, Vector3, WebGLRenderer,
} from 'three';
import { mountBookDisplay, mountBookPaper } from './book-display.mjs';
import { parseSceneModel } from './scene-model.js';
import { disposeModel } from './dispose-model.js';
import { playCue } from '../audio/site-audio.js';
import { createDemandFrames, sampleTransition } from './demand-frames.js';
import bookUrl from './assets/book-p110.glb?url';
import { BOOK_STORY_ID } from './useBookStory.js';
import { connectSceneLighting } from '../lighting/scene-lighting.js';

const OVERVIEW = { eye: [.207, .358, .411], at: [.017, .021, .009] };
const CLOSE = { eye: [.225, .300, .365], at: [.052, .036, .010] };
const ANCHORS = {
  overview: { angle: 0, camera: 0, duration: 0 },
  focus: { angle: 16, camera: .45, duration: 120 },
  opening: { angle: 64, camera: 1, duration: 530 },
  reading: { angle: 64, camera: 1, duration: 0 },
  returning: { angle: 0, camera: 0, duration: 480 },
};

export async function mountBookScene(canvas, { signal, reducedMotion = false, onSettled, onFailure }) {
  signal.throwIfAborted();
  const context = canvas.getContext('webgl2', { antialias: true, alpha: true });
  if (!context) throw new Error('webgl-unavailable');

  let renderer;
  let model;
  let hinge;
  let paper;
  let foldPaper;
  let windowLight;
  let lightClock;
  let resize;
  let disposed = false;
  let frames;
  let frameCount = 0;
  let latestIntent = -1;
  let transition = null;
  let quiet = reducedMotion;
  let lastSize = '';
  let mobile = false;
  const pose = { angle: 0, camera: 0 };
  const scene = new Scene();
  const camera = new PerspectiveCamera(36, 1, .015, 32);
  const fromEye = new Vector3(...OVERVIEW.eye);
  const endEye = new Vector3(...CLOSE.eye);
  const fromAt = new Vector3(...OVERVIEW.at);
  const endAt = new Vector3(...CLOSE.at);
  const lookAt = new Vector3();
  const orbit = new Spherical();
  const orbitOffset = new Vector3();
  const inspect = { yaw: 0, pitch: 0, targetYaw: 0, targetPitch: 0 };
  let priorTime;
  function rotate(yaw, pitch) {
    inspect.targetYaw = MathUtils.clamp(yaw, -28, 28);
    inspect.targetPitch = MathUtils.clamp(pitch, -12, 12);
    frames?.invalidate();
  }
  function approachOrbit(time) {
    const dt = priorTime == null ? 1/60 : MathUtils.clamp((time-priorTime)/1000,0,.05);
    priorTime = time;
    const weight = quiet ? 1 : 1-Math.exp(-dt*18);
    inspect.yaw = MathUtils.lerp(inspect.yaw,inspect.targetYaw,weight);
    inspect.pitch = MathUtils.lerp(inspect.pitch,inspect.targetPitch,weight);
    if (Math.abs(inspect.targetYaw-inspect.yaw) + Math.abs(inspect.targetPitch-inspect.pitch) > .025) return true;
    inspect.yaw=inspect.targetYaw;
    inspect.pitch=inspect.targetPitch;
    priorTime=null;
    return false;
  }
  const ray = new Raycaster();
  const pointer = new Vector2();
  const cardCenter = new Vector3();

  let paperGrainTexture = null;
  function createCottonPaperGrain() {
    const c = document.createElement('canvas');
    c.width = c.height = 256;
    const ctx = c.getContext('2d');
    if (!ctx) return null;
    const img = ctx.createImageData(256, 256);
    const d = img.data;
    let seed = 1337;
    const rand = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };
    for (let i = 0; i < d.length; i += 4) {
      const px = (i >> 2) & 255;
      const py = (i >> 10) & 255;
      const fibre = Math.sin(px * 0.18 + py * 0.04) * 4 + Math.cos(py * 0.22 - px * 0.05) * 3;
      const v = Math.max(0, Math.min(255, 128 + (rand() - 0.5) * 22 + fibre));
      d[i] = d[i + 1] = d[i + 2] = v;
      d[i + 3] = 255;
    }
    ctx.putImageData(img, 0, 0);
    const tex = new CanvasTexture(c);
    tex.wrapS = tex.wrapT = RepeatWrapping;
    tex.repeat.set(5, 5);
    tex.needsUpdate = true;
    return tex;
  }

  function dispose() {
    if (disposed) return;
    disposed = true;
    frames?.dispose();
    lightClock?.dispose();
    transition = null;
    resize?.disconnect();
    signal.removeEventListener('abort', dispose);
    canvas.removeEventListener('webglcontextlost', onContextLost);
    disposeModel(scene);
    if (model && model.parent !== scene) disposeModel(model);
    paperGrainTexture?.dispose();
    paperGrainTexture = null;
    windowLight?.shadow.dispose();
    if (renderer) canvas.dataset.bookReleased = JSON.stringify(renderer.info.memory);
    renderer?.dispose();
    // The preview mounts on demand, so release the context as well as its objects.
    context.getExtension('WEBGL_lose_context')?.loseContext();
    canvas.dataset.bookState = 'disposed';
  }

  function fail(reason) {
    dispose();
    onFailure?.(reason);
  }

  function onContextLost(event) {
    event.preventDefault();
    fail('webgl-lost');
  }

  function setSize() {
    const width = canvas.clientWidth;
    const height = canvas.clientHeight;
    if (!width || !height) return;
    mobile = window.innerWidth <= 600;
    const scale = lightClock.fit();
    const key = `${width}:${height}:${scale}`;
    if (key === lastSize) return;
    lastSize = key;
    renderer.setPixelRatio(scale);
    renderer.setSize(width, height, false);
    canvas.dataset.bookDpr = String(scale);
    camera.aspect = width / height;
    camera.fov = mobile ? 42 : camera.aspect < 1.45 ? 41 : 36;
    camera.updateProjectionMatrix();
    if (frameCount > 0 && !disposed) render(performance.now());
    else frames?.invalidate();
  }

  function applyPose() {
    const angle = MathUtils.degToRad(pose.angle);
    if (hinge.rotation.x !== angle) {
      hinge.rotation.x = angle;
      foldPaper(pose.angle);
      renderer.shadowMap.needsUpdate = true;
    }
    camera.position.lerpVectors(fromEye, endEye, pose.camera);
    lookAt.lerpVectors(fromAt, endAt, pose.camera);
    orbit.setFromVector3(orbitOffset.copy(camera.position).sub(lookAt));
    orbit.theta += MathUtils.degToRad(inspect.yaw);
    orbit.phi += MathUtils.degToRad(inspect.pitch);
    camera.position.setFromSpherical(orbit).add(lookAt);
    camera.lookAt(lookAt);
  }

  function render(time) {
    if (disposed || document.hidden || !lastSize) return;
    const turning = approachOrbit(time);
    const action = transition;
    let finished = false;
    const previousAngle = pose.angle;
    if (action) {
      const eased = sampleTransition(action, time);
      pose.angle = MathUtils.lerp(action.from.angle, action.to.angle, eased);
      pose.camera = MathUtils.lerp(action.from.camera, action.to.camera, eased);
      finished = eased === 1;
    }

    try {
      applyPose();
      if (lightClock.apply()) renderer.shadowMap.needsUpdate = true;
      renderer.render(scene, camera);
      if (context.isContextLost()) return;
      lightClock.recordFrame();
      const activeShadow = canvas.dataset.lightShadowMap?.match(/:(\d+)x/)?.[1];
      canvas.dataset.bookShadowSize = activeShadow || String(windowLight.shadow.mapSize.x);
      canvas.dataset.bookOrbit = JSON.stringify([inspect.yaw,inspect.pitch]);
      canvas.dataset.bookResources = JSON.stringify(renderer.info.memory);
      canvas.dataset.bookState = 'rendered';
      canvas.dataset.bookFrames = String(++frameCount);
      canvas.dataset.bookTriangles = String(renderer.info.render.triangles);
      canvas.dataset.bookAngle = pose.angle.toFixed(2);
      hinge.localToWorld(cardCenter.set(0, .00148, -.047)).project(camera);
      canvas.dataset.bookHitX = ((cardCenter.x + 1) / 2).toFixed(5);
      canvas.dataset.bookHitY = ((1 - cardCenter.y) / 2).toFixed(5);
    } catch {
      fail('render-failed');
      return;
    }

    const cueAngle = ANCHORS.opening.angle * .08;
    if (action?.duration && action.intent.cue && previousAngle < cueAngle && pose.angle >= cueAngle) {
      playCue(action.intent.cue);
    }
    if (finished && transition === action) {
      transition = null;
      onSettled?.(action.intent);
    }
    return turning || Boolean(transition);
  }

  function move(intent) {
    const anchor = ANCHORS[intent.phase];
    if (disposed || intent.storyId !== BOOK_STORY_ID || !anchor ||
        !Number.isSafeInteger(intent.transitionId) || intent.transitionId <= latestIntent) return false;
    latestIntent = intent.transitionId;
    const duration = quiet ? 0 : Math.round(anchor.duration * (mobile ? .63 : 1));
    transition = { intent, from: { ...pose }, to: anchor, duration, elapsed: 0, last: null };
    frames?.invalidate();
    return true;
  }

  function cancel() {
    transition = null;
    frames?.stop();
  }

  function setReducedMotion(next) {
    quiet = next;
    if (quiet && transition) {
      transition.duration = 0;
      frames?.invalidate();
    }
  }

  function hitCard(clientX, clientY) {
    if (disposed || !paper || !frameCount) return false;
    const rect = canvas.getBoundingClientRect();
    pointer.set((clientX - rect.left) * 2 / rect.width - 1, 1 - (clientY - rect.top) * 2 / rect.height);
    ray.setFromCamera(pointer, camera);
    return ray.intersectObject(paper, true).length > 0;
  }

  canvas.addEventListener('webglcontextlost', onContextLost);
  signal.addEventListener('abort', dispose, { once: true });
  try {
    renderer = new WebGLRenderer({ canvas, context, alpha: true });
    renderer.outputColorSpace = SRGBColorSpace;
    renderer.toneMapping = AgXToneMapping;
    renderer.toneMappingExposure = 1.04;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = PCFShadowMap;
    renderer.shadowMap.autoUpdate = false;
    renderer.shadowMap.needsUpdate = true;
    const info = context.getExtension('WEBGL_debug_renderer_info');
    canvas.dataset.bookRenderer = info
      ? context.getParameter(info.UNMASKED_RENDERER_WEBGL)
      : context.getParameter(context.RENDERER);

    const sky = new HemisphereLight();
    windowLight = new DirectionalLight();
    windowLight.castShadow = true;
    const shadowPx = window.innerWidth > 600 ? 1536 : 1024;
    windowLight.shadow.mapSize.set(shadowPx, shadowPx);
    windowLight.shadow.radius = window.innerWidth > 600 ? 2.4 : 2.0;
    canvas.dataset.bookShadowSize = String(shadowPx);
    Object.assign(windowLight.shadow.camera, { left: -.49, right: .49, bottom: -.49, top: .49, near: .2, far: 1.8 });
    windowLight.shadow.camera.updateProjectionMatrix();
    windowLight.shadow.normalBias = .00055;
    windowLight.shadow.bias = -.00012;
    scene.add(sky, windowLight);

    const source = await fetch(bookUrl, { signal });
    if (!source.ok) throw new Error('model-http');
    const data = await source.arrayBuffer();
    signal.throwIfAborted();
    const parsed = await parseSceneModel(data);
    if (disposed) {
      disposeModel(parsed.scene);
      throw new Error('scene-cancelled');
    }
    model = parsed.scene;
    hinge = model.getObjectByName('P110_Card_Hinge');
    paper = model.getObjectByName('P110_UpperCard_Stock');
    if (!hinge || !paper || !parsed.animations.some(clip => clip.name === 'P110_OpenReturn')) throw new Error('model-contract');
    const oldDesk = model.getObjectByName('Oak_Table');
    if (oldDesk) oldDesk.visible = false;
    const bounds = new Box3().setFromObject(model.getObjectByName('Book_Pivot') ?? model);
    if (bounds.isEmpty() || ![...bounds.min, ...bounds.max].every(Number.isFinite)) throw new Error('model-bounds');
    paperGrainTexture = createCottonPaperGrain();
    model.traverse(node => {
      if (!node.isMesh) return;
      node.castShadow = node.name !== 'P110_UpperCard_Art';
      node.receiveShadow = true;
      if (paperGrainTexture && node.name !== 'P110_UpperCard_Art') {
        const mats = Array.isArray(node.material) ? node.material : [node.material];
        for (const mat of mats) {
          if (!mat || !/paper|stock|page|sheet/i.test(`${node.name} ${mat.name || ''}`)) continue;
          if (!mat.bumpMap) {
            mat.bumpMap = paperGrainTexture;
            mat.bumpScale = 0.00055;
            if (typeof mat.roughness === 'number') mat.roughness = Math.max(mat.roughness, 0.90);
            mat.needsUpdate = true;
          }
        }
      }
    });
    scene.add(model);
    mountBookDisplay(scene, bounds);
    foldPaper = mountBookPaper(model);
    foldPaper(pose.angle);
    resize = new ResizeObserver(setSize);
    resize.observe(canvas);
    frames = createDemandFrames(render, () => {
      priorTime = null;
      if (transition) transition.last = null;
    }, visibility => { canvas.dataset.bookVisibility = visibility; });
    lightClock = connectSceneLighting({ kind: 'book', scene, sky, windowLight, canvas, invalidate: frames.invalidate });
    canvas.dataset.bookShadowSize = String(windowLight.shadow.mapSize.x);
    setSize();
    return { move, cancel, setReducedMotion, hitCard, rotate, getOrbit: () => [inspect.yaw,inspect.pitch], dispose };
  } catch (error) {
    dispose();
    throw error;
  }
}
