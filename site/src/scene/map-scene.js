import {
  CanvasTexture, DirectionalLight, Group, HemisphereLight, MathUtils, AgXToneMapping, NoColorSpace, PCFShadowMap,
  PerspectiveCamera, Raycaster, RepeatWrapping, Scene, SRGBColorSpace, Vector2, Vector3, WebGLRenderer,
} from 'three';
import { createDemandFrames } from './demand-frames.js';
import { disposeModel } from './dispose-model.js';
import { createMapCard, createMapTable } from './map-model.js';
import { corkSurface, createMapStudio, dressMapWood } from './map-craft.mjs';
import { lightingStore } from '../lighting/lighting-store.js';
import { animateYarn, focusYarn, closestTie, createTieBoard, tieCamera } from './a32-tie-board.mjs';
import { connectSceneLighting } from '../lighting/scene-lighting.js';

const flightMs=500;
const personEdges=[0,1], eventEdges=[1,2];
const peoplePositions = [[-.50, -.187, -.075], [0, -.216, .035], [.50, -.160, .082], [-.257, .165, .061], [.273, .173, -.066]];

export function mountMapScene(canvas, signal, onFailure) {
  const context = canvas.getContext('webgl2', { antialias: true, alpha: false });
  if (!context) throw new Error('webgl-unavailable');
  const renderer = new WebGLRenderer({ canvas, context });
  renderer.outputColorSpace = SRGBColorSpace;
  renderer.toneMapping = AgXToneMapping;
  renderer.toneMappingExposure = 1.38;
  renderer.shadowMap.type = PCFShadowMap;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.autoUpdate = false;

  const scene = new Scene();
  const camera = new PerspectiveCamera(35, 1, .03, 12);
  const fill = new HemisphereLight();
  const sunlight = new DirectionalLight();
  sunlight.castShadow = true;
  sunlight.shadow.mapSize.set(1024, 1024);
  Object.assign(sunlight.shadow.camera, { left: -1.33, right: 1.33, top: 1.15, bottom: -1.15, near: .1, far: 6 });
  sunlight.shadow.camera.updateProjectionMatrix();
  sunlight.shadow.normalBias = .0018;
  sunlight.shadow.bias = -.00016;
  const maxAniso = Math.min(8, renderer.capabilities.getMaxAnisotropy?.() || 1);
  let table, rail;
  const lightStudio = createMapStudio(scene);
  const pile = new Group();
  scene.add(fill, sunlight, pile);

  const ray = new Raycaster();
  const point = new Vector2();
  const projection = new Vector3();
  const eye = new Vector3(.34, 1.40, 1.40);
  const at = new Vector3(0, .045, 0);
  const info = context.getExtension('WEBGL_debug_renderer_info');
  canvas.dataset.mapRenderer = context.getParameter(info?.UNMASKED_RENDERER_WEBGL ?? context.RENDERER);

  let objects = new Map();
  let ties;
  let clickable = new Map();
  let itemsKey = '';
  let current;
  let transition;
  let rendered = 0;
  let sizeKey = '';
  let dirty = true;
  let disposed = false;
  let flyFov=34;
  let aimCard;
  let drag;
  const lookOffset=new Vector2();
  const viewEye=new Vector3();
  const viewAt=new Vector3();

  function fit() {
    if (!canvas.clientWidth || !canvas.clientHeight) return;
    const width = canvas.clientWidth, height = canvas.clientHeight;
    const baseDpr = lightClock.fit();
    let low = false;
    try { low = localStorage.getItem('v12:desk-quality:1') === 'low'; } catch {}
    const dpr = low ? Math.min(width < 500 ? .8 : .85,baseDpr) : baseDpr;
    const key = `${width}:${height}:${dpr}`;
    if (sizeKey === key) return;
    sizeKey = key;
    renderer.setPixelRatio(dpr);
    renderer.setSize(width, height, false);
    camera.aspect = width / height;
    camera.fov = width < 500 ? 43 : 34;
    camera.updateProjectionMatrix();
    if (current) present(current, true);
    frames.invalidate();
  }

  function aim(intent, immediate = false) {
    const isSmall = canvas.clientWidth < 500;
    const fixed = intent.ties && tieCamera(camera.aspect,isSmall);
    const nextEye = new Vector3(...(fixed?.eye ?? (intent.directory
      ? [.28,isSmall ? 1.48 : 1.37,isSmall ? 1.44 : 1.28]
      : [.15,isSmall ? 1.46 : 1.16,isSmall ? 1.52 : 1.29])));
    const nextAt = new Vector3(...(fixed?.at ?? [0,.065,-.01]));
    const goal=intent.active || intent.inspect || intent.departure;
    aimCard=ties ? (intent.active ? ties.cards[2] : intent.inspect ? ties.cards[1] : null) : objects.get(goal);
    const related=intent.active ? ties?.cards[1] : null;
    const deck=ties?.cards ?? [...objects.values()];
    const angle=intent.active ? -.72 : -.68;
    if(aimCard) {
      const center=aimCard.group.position;
      // Look slightly below the hinges to keep the raised face and nearby yarn in frame.
      nextAt.set(center.x,center.y+.063,center.z-.015);
      const distance=isSmall ? Math.max(.93,.86/camera.aspect) : 1.01;
      nextEye.copy(nextAt).add(new Vector3(.15,.93,.34).multiplyScalar(distance));
    }
    transition = {
      fromEye: eye.clone(), fromAt: at.clone(), nextEye, nextAt, elapsed: 0, last: null,
      fromFov:flyFov, nextFov:isSmall ? (aimCard ? 38 : 43) : (aimCard ? 31 : 34),
      fromDrag:lookOffset.clone(), resetDrag:!!aimCard || !!intent.resetDrag,
      arc:aimCard?.group.position.x<0 ? -.11 : .11,
      cards:deck.map(card=>[card,card.pivot.rotation.x,card===aimCard ? angle : card===related ? -.46 : 0,
        card.paper.material[0].color.r,aimCard && card!==aimCard && card!==related ? .65 : 1]),
      duration: immediate || intent.reduced ? 0 : flightMs,
      onSettled: intent.onSettled,
    };
    frames.invalidate();
  }

  function draw(time) {
    if (disposed || !sizeKey) return false;
    const startDraw=performance.now();
    const move = transition;
    let mix = 0;
    if (move) {
      move.elapsed+=move.last===null ? 0 : time-move.last;
      move.last=time;
      const progress=move.duration ? Math.min(1,move.elapsed/move.duration) : 1;
      mix=progress===1 ? 1 : 1-2**(-10*progress);
      eye.lerpVectors(move.fromEye,move.nextEye,mix);
      const arc=Math.sin(Math.PI*mix);
      eye.x+=move.arc*arc;
      eye.y+=.17*arc;
      at.lerpVectors(move.fromAt,move.nextAt,mix);
      flyFov=MathUtils.lerp(move.fromFov,move.nextFov,mix);
      if(move.resetDrag) lookOffset.copy(move.fromDrag).multiplyScalar(1-mix);
      for(const [card,from,to,fromShade,toShade] of move.cards) {
        card.pivot.rotation.x=MathUtils.lerp(from,to,mix);
        card.paper.material[0].color.setScalar(MathUtils.lerp(fromShade,toShade,mix));
      }
    }
    if(camera.fov!==flyFov) {
      camera.fov=flyFov;
      camera.updateProjectionMatrix();
    }
    camera.position.copy(viewEye.copy(eye).add(new Vector3(lookOffset.x,lookOffset.y,0)));
    camera.lookAt(viewAt.copy(at).add(new Vector3(lookOffset.x*.48,0,lookOffset.y*.32)));
    const lightChanged = lightClock.apply();
    if (lightChanged) lightStudio(lightingStore.getSnapshot().gallery);
    const yarnChanged=!!ties?.animating;
    const yarnMoving=animateYarn(ties,time);
    renderer.shadowMap.needsUpdate = dirty || !!move || lightChanged || yarnChanged;
    try { renderer.render(scene, camera); }
    catch { lose('load-failed'); return false; }
    if (context.isContextLost()) return false;
    lightClock.recordFrame();
    dirty = false;
    const targets = {};
    for(const [id,world] of ties?.samples ?? []) {
      projection.copy(world).project(camera);
      targets[id]=[(projection.x+1)/2,(1-projection.y)/2];
    }
    for (const [id, { paper }] of objects) {
      paper.getWorldPosition(projection).project(camera);
      targets[id] = [(projection.x + 1) / 2, (1 - projection.y) / 2];
    }
    Object.assign(canvas.dataset, {
      mapBuild: 'v17-pinboard',
      mapFrames: ++rendered, mapTriangles: renderer.info.render.triangles,
      mapDrawCalls: renderer.info.render.calls, mapGpuGeometries: renderer.info.memory.geometries,
      mapGpuTextures: renderer.info.memory.textures, mapSubmitMs: (performance.now()-startDraw).toFixed(2),
      mapTargets: JSON.stringify(targets), mapCamera: camera.position.toArray().map(value => value.toFixed(4)).join(','),
      mapAngle: (aimCard?.pivot.rotation.x ?? 0).toFixed(4),
      mapFov: camera.fov.toFixed(3), mapLookAt:viewAt.toArray().map(x=>x.toFixed(4)).join(','),
      mapFlightTarget: current?.active || current?.inspect || current?.departure || '',
      mapCards: JSON.stringify((ties?.cards ?? [...objects.values()]).map(({pivot,paper})=>[
        +pivot.rotation.x.toFixed(4), +paper.material[0].color.r.toFixed(3),
      ])),
      mapFrameAt: time.toFixed(2), mapMoving: String(!!move && mix < 1),
      mapSelection: current?.tieFocus ?? '',
      mapYarnState: JSON.stringify(Array.from(ties?.yarns ?? [],([id,yarn])=>[
        id, yarn.tube.material.emissiveIntensity, yarn.tube.material.opacity, yarn.offset,
      ])),
    });
    if (move && mix === 1 && transition === move) {
      transition = null;
      move.onSettled?.();
    }
    return !!transition || yarnMoving;
  }

  const frames = createDemandFrames(draw, () => { if (transition) transition.last = null; },
    state => { canvas.dataset.mapVisibility = state; });
  const lightClock = connectSceneLighting({ kind: 'map', scene, sky: fill, windowLight: sunlight, canvas, invalidate: frames.invalidate });
  const resize = new ResizeObserver(fit);

  let pbrAssets = null;
  let pbrVersion = 0;
  async function loadMapPbr() {
    let low = false;
    try { low = localStorage.getItem('v12:desk-quality:1') === 'low'; } catch {}
    canvas.dataset.mapAniso = String(maxAniso);
    if (low) { canvas.dataset.mapPbr = 'low'; return; }
    const load = async (url, srgb=false) => {
      const res = await fetch(url, { signal });
      if (!res.ok) return null;
      const blob = await res.blob();
      if (disposed || signal.aborted) return null;
      const bitmap = await createImageBitmap(blob);
      if (disposed || signal.aborted) { bitmap.close?.(); return null; }
      const source = document.createElement('canvas');
      source.width = bitmap.width;
      source.height = bitmap.height;
      source.getContext('2d').drawImage(bitmap,0,0);
      bitmap.close?.();
      const tex = new CanvasTexture(source);
      tex.colorSpace = srgb ? SRGBColorSpace : NoColorSpace;
      tex.wrapS = tex.wrapT = RepeatWrapping;
      tex.anisotropy = maxAniso;
      return tex;
    };
    const [oakBase, oakNormal, oakOrm] = await Promise.all([
      load('./v13/oak-face-base.png', true).catch(() => null),
      load('./v13/oak-face-normal.png').catch(() => null),
      load('./v13/oak-face-orm.png').catch(() => null),
    ]);
    if (disposed || signal.aborted) {
      for (const texture of [oakBase, oakNormal, oakOrm]) texture?.dispose();
      return;
    }
    pbrAssets = { oakBase, oakNormal, oakOrm };
    if(table) dressMapWood(table,pbrAssets);
    pbrVersion++;
    canvas.dataset.mapPbr = 'v13-pbr';
    if (current) present(current, !transition);
  }
  loadMapPbr();

  function present(intent, immediate = false) {
    const unchanged = current?.directory === intent.directory && current?.alias === intent.alias;
    const compact=canvas.clientWidth<500;
    const key = intent.ties ? `${intent.ties.person.id}:${compact}:${renderer.getPixelRatio()}:${pbrVersion}` : JSON.stringify(intent.cards);
    const rebuilt=itemsKey!==key;
    if (rebuilt) {
      for (const object of pile.children) disposeModel(object);
      pile.clear();
      objects = new Map();
      clickable = new Map();
      itemsKey = key;
      ties = intent.ties ? createTieBoard(intent.ties,compact,renderer.getPixelRatio()<1,{ pbr: pbrAssets, maxAniso }) : null;
      if(ties && table) {
        scene.remove(table);
        disposeModel(table);
        table=rail=null;
      } else if(!ties && !table) {
        ({table,rail}=createMapTable(maxAniso));
        dressMapWood(table,pbrAssets);
        scene.add(table);
      }
      canvas.dataset.tieBoard = ties ? intent.ties.person.label : '';
      if (ties) pile.add(ties.group);
      else intent.cards.forEach((card, i) => {
        const position = intent.directory ? peoplePositions[i] : [(i - (intent.cards.length - 1) / 2) * .298, .024, 0];
        const object = createMapCard(card, position, intent.directory, maxAniso);
        pile.add(object.group);
        object.group.traverse(child => { if (child.isMesh) clickable.set(child, card.id); });
        objects.set(card.id, object);
      });
      const build = { rails:0,inlays:0,linen:null,cards:[],cinnabar:0,brass:0,needles:0 };
      for (const root of (ties ? [ties.group] : [table,pile])) root.traverse(object=>{
        if(object.name==='Walnut_Miter_45') build.rails++;
        if(object.name==='Brass_Inlay') build.inlays++;
        if(object.name==='Mounted_Herringbone_Linen'){
          const {map,normalMap,roughness}=object.material;
          build.linen={colorSize:map.image.width,normalSize:normalMap.image.width,roughness};
        }
        if(object.name==='Curved_Cotton_3.5mm'){
          const {position}=object.geometry.attributes;
          // Opposite vertices at the binding edge, before object rotation.
          const bottom=object.geometry.userData.bottomStart;
          build.cards.push({
            thicknessMm:+((position.getY(0)-position.getY(bottom))*1000).toFixed(2),
            stepMm:+((object.parent.parent.position.y-corkSurface)*1000).toFixed(2),
            tiltDeg:+MathUtils.radToDeg(object.parent.parent.rotation.y).toFixed(2),
            texture:object.material[0].map.image.width,
            aniso:object.material[0].map.anisotropy,
          });
        }
        if(object.name==='Lathed_Cinnabar') build.cinnabar++;
        if(object.name==='Lathed_Brass') build.brass++;
        if(object.name==='Pin_Needle') build.needles++;
      });
      build.yarns=Array.from(ties?.yarns ?? [],([id,{tube,loops}])=>{
        const {path,radius,tubularSegments,radialSegments}=tube.geometry.parameters;
        const a=path.getPoint(0), b=path.getPoint(1), mid=path.getPoint(.5);
        return {id,type:tube.geometry.type,radius,tubularSegments,radialSegments,
          span:Math.hypot(b.x-a.x,b.z-a.z),drop:mid.z-(a.z+b.z)/2,anchors:loops.map(k=>k.position.toArray()),
          knots:loops.length,shadow:tube.castShadow,color:tube.material.color.getHexString(),
          albedo:tube.material.map.image.width,bump:tube.material.bumpMap.image.width,roughness:tube.material.roughnessMap?.image.width};
      });
      canvas.dataset.mapConstruction=JSON.stringify(build);
      dirty = true;
    }
    if(rail) rail.visible = !intent.directory;
    const sameTarget=unchanged && current.active===intent.active && current.inspect===intent.inspect &&
      current.departure===intent.departure && current.reduced===intent.reduced;
    if(ties) {
      const edges=intent.active ? eventEdges : intent.inspect ? personEdges : null;
      const related=edges?.map(i=>intent.ties.edges[i].id).join(' ');
      focusYarn(ties,intent.tieFocus || '',intent.reduced,related);
    }
    if(!rebuilt && !immediate && sameTarget && !intent.resetDrag) {
      current=intent;
      frames.invalidate();
      return;
    }
    const firstBoardForAlias=!!intent.ties && !current?.ties && !current?.directory &&
      (!current || current.alias===intent.alias) && !intent.active && !intent.inspect;
    const nextAlias=!!current && !unchanged;
    if(nextAlias || intent.reduced) {
      lookOffset.set(0,0);
      drag=null;
    }
    const completingDeparture=nextAlias && current?.departure && !intent.active;
    current=intent;
    aim(intent,!rendered || immediate || firstBoardForAlias || completingDeparture || (sameTarget && !transition && !intent.resetDrag));
  }

  function startDrag(x,y) {
    if(aimCard || current?.reduced || disposed) return false;
    drag={x,y,offset:lookOffset.clone()};
    return true;
  }

  function dragTo(x,y) {
    if(!drag) return;
    lookOffset.set(
      MathUtils.clamp(drag.offset.x-(x-drag.x)*.0011,-.22,.22),
      MathUtils.clamp(drag.offset.y+(y-drag.y)*.00075,-.11,.11),
    );
    frames.invalidate();
  }

  function endDrag() { drag=null; }

  function pick(x, y) {
    if (disposed || !rendered) return null;
    const rect = canvas.getBoundingClientRect();
    function hit(dx,dy) {
      point.set((x+dx-rect.left)/rect.width*2-1,1-(y+dy-rect.top)/rect.height*2);
      ray.setFromCamera(point,camera);
      if(!ties) return clickable.get(ray.intersectObject(pile,true)[0]?.object) ?? null;
      return closestTie(ray,ties.surfaces,ties.hooks);
    }
    const direct=hit(0,0);
    if(direct || !ties) return direct;
    // A thin strand remains reachable on a low-DPR/touch viewport.
    const slop=rect.width<500 ? 5 : 3;
    for(const [dx,dy] of [[0,-slop],[0,slop],[-slop,0],[slop,0]]) {
      const nearby=hit(dx,dy);
      if(nearby) return nearby;
    }
    return null;
  }

  function dispose() {
    if (disposed) return;
    disposed = true;
    canvas.dataset.mapDisposed = "true";
    frames.dispose();
    lightClock.dispose();
    resize.disconnect();
    canvas.removeEventListener('webglcontextlost', lost);
    signal.removeEventListener('abort', dispose);
    sunlight.shadow.dispose();
    disposeModel(scene);
    if (pbrAssets) {
      for (const t of Object.values(pbrAssets)) { t?.dispose(); t?.image?.close?.(); }
      pbrAssets = null;
    }
    renderer.dispose();
    if (!context.isContextLost()) context.getExtension('WEBGL_lose_context')?.loseContext();
  }

  function lose(reason) { dispose(); onFailure(reason); }
  function lost(event) { event.preventDefault(); lose('webgl-lost'); }
  canvas.addEventListener('webglcontextlost', lost);
  signal.addEventListener('abort', dispose, { once: true });
  resize.observe(canvas);
  fit();
  return { present, pick, startDrag, dragTo, endDrag };
}
