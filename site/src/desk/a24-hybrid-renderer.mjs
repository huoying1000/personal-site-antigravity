import { lowSceneQuality } from '../scene-quality.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import {bindPageCurl,pageDive} from './v17-page-turn.mjs';
import {bindPaperMotion,filament} from './v17-desk-motion.mjs';
import {createAtmosphere} from './v17-atmosphere.mjs';
import {currentPlate,v17LightAt,v17MediaPath} from './v17-clock.mjs';
import {deskPixels,grade,motionBuffer,paperLight,shadowSize} from './a24-b2-quality.mjs';
import {mediaMode,mediaPath,mediaScale} from './a24-media-b1.mjs';
import * as T from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { disposeModel } from '../scene/dispose-model.js';

const rad = T.MathUtils.degToRad;
const color = rgb => new T.Color().setRGB(...rgb);
const staticColor = new T.Color(0x3d3b36);
// Display-linear RGB gains measured against unprinted cotton in both film gates.
// Tungsten needs a separate shoulder for the lit centre and penumbra.
const paperGrades = {
  predawn: {diffuse:[.926,1.079,1.298]},
  morning: {diffuse:[1.214,1.228,1.248]},
  noon: {diffuse:[1.142,1.168,1.174]},
  afternoon: {diffuse:[1.186,1.217,1.248]},
  dusk: {diffuse:[.920,1.077,1.295]},
  night: {range:[.370,.582],diffuse:[.723,.590,.461],lit:[1.054,1.008,1.069]},
  late_night: {range:[.316,.471],diffuse:[.547,.315,.126],lit:[1.05,.779,.522]},
};

export async function prepare(canvas, fit, signal, {version,minute,onFailure,onLightReady}) {
  const start = performance.now();
  const isV17=version==='v17';
  const base=import.meta.env.BASE_URL+version+'/';
  const flags=new URLSearchParams(location.search);
  const variant=flags.get('a1')||'buffer';
  const plateScale=mediaScale('plate',mediaMode(),fit);
  const plateRoot=import.meta.env.BASE_URL;
  const plateSamples=[];
  const requested=[];
  async function get(path,url=base+path){
    requested.push(url);
    const response=await fetch(url,{signal});
    if(!response.ok)throw Error('场景读取失败 '+path);
    return response;
  }
  async function loadPlate(clock){
    const load=async scale=>{
      const url=isV17?v17MediaPath(plateRoot,'plate',clock,fit):mediaPath(plateRoot,'plate',clock,fit,scale);
      const blob=await (await get(clock+' plate',url)).blob();
      signal.throwIfAborted();
      const started=performance.now();
      try{
        const bitmap=await createImageBitmap(blob,{imageOrientation:'flipY'});
        if(signal.aborted){bitmap.close();signal.throwIfAborted();}
        plateSamples.push({clock,url,scale,decodeMs:performance.now()-started,
          pixelSize:[bitmap.width,bitmap.height],encodedBytes:blob.size});
        return bitmap;
      }catch(error){
        if(!signal.aborted)plateSamples.push({clock,url,scale,decodeMs:performance.now()-started,decodeFailed:true});
        throw error;
      }
    };
    if(isV17)return load(fit==='wide'?2:3);
    const scales=plateScale===3?[3,2,0]:plateScale?[plateScale,0]:[0];
    for(const scale of scales){
      try{return await load(scale);}
      catch(error){if(scale===0||signal.aborted)throw error;}
    }
  }
  const firstLight=isV17?currentPlate(v17LightAt(minute)):{first:'day',second:'night'};
  const bitmapJobs=new Map();
  let disposed=false;
  function getImage(clock){
    if(!bitmapJobs.has(clock))bitmapJobs.set(clock,loadPlate(clock));
    return bitmapJobs.get(clock);
  }
  function closeBitmaps(){
    for(const job of bitmapJobs.values())void job.then(bitmap=>bitmap.close(),()=>{});
  }
  const jobs=[
    get(isV17?'layers-v17.json':'layers.json').then(r=>r.json()),
    get(isV17?'desk-v17.glb':'desk.glb').then(r=>r.arrayBuffer()),
    getImage(firstLight.first), getImage(firstLight.second),
    isV17?get('lighting-v17.json').then(r=>r.json()):null,
  ];
  let setup, model, dayImage, nightImage, lighting;
  try{[setup,model,dayImage,nightImage,lighting]=await Promise.all(jobs);signal.throwIfAborted();}
  catch(error){closeBitmaps();throw error;}
  signal.throwIfAborted();
  const fetched = performance.now();
  const spec=setup?.views?.[fit];
  if(!spec?.camera||isV17&&!lighting?.profiles){
    closeBitmaps();
    throw Error('场景配置缺少机位或灯组');
  }
  const { canvas: size, camera: anchor, fov, aspect, anchors } = spec;
  const scene = new T.Scene();
  let renderer;
  try{
    const context=canvas.getContext('webgl2',{alpha:true,antialias:true});
    if(!context)throw Error('webgl-unavailable');
    renderer=new T.WebGLRenderer({canvas,context,alpha:false,antialias:true});
  }
  catch(error){closeBitmaps();error.noDeskGraphics=true;throw error;}
  let dayTexture, nightTexture, atmosphere, pageCurl;
  const extraTextures=[];
  const dispose=()=>{
    pageCurl?.dispose();
    atmosphere?.dispose();
    disposeModel(scene);
    disposed=true;
    closeBitmaps();
    if(nightTexture!==dayTexture)nightTexture?.dispose();
    for(const tex of extraTextures)tex?.dispose();
    canvas.dataset.deskReleased=JSON.stringify(renderer.info.memory);
    renderer.dispose();
    renderer.forceContextLoss();
  };
  try {
  renderer.setPixelRatio(1);
  let buffer=[0,0], lastCss=[0,0], lastDpr=0;
  function resize(phase,quality){
    const {width,height}=canvas.getBoundingClientRect();
    if(!width||!height)return;
    lastCss=[width,height];
    lastDpr=window.devicePixelRatio;
    const next=deskPixels(fit,width,height,lastDpr,phase,quality);
    if(next[0]===buffer[0]&&next[1]===buffer[1])return;
    buffer=next;
    renderer.setSize(...buffer,false);
  }
  renderer.outputColorSpace = T.SRGBColorSpace;
  renderer.toneMapping = T.AgXToneMapping;
  renderer.toneMappingExposure = 1;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.autoUpdate=false;
  renderer.shadowMap.type = T.PCFShadowMap;
  const view = new T.PerspectiveCamera(fov, isV17?size[0]/size[1]:aspect, .025, 12);
  view.position.fromArray(anchor.position);
  view.up.fromArray(anchor.up);
  view.lookAt(...anchor.target);
  view.updateMatrixWorld();
  const zero = view.position.clone();
  const orientation = view.quaternion.clone();
  const projection = new T.Matrix4().multiplyMatrices(view.projectionMatrix, view.matrixWorldInverse);
  const target=new T.Vector3(...anchor.target);
  const sight=new T.Vector3();
  const orbit=new T.Spherical();
  const restOrbit=new T.Spherical().setFromVector3(zero.clone().sub(target));
  const gltf = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(model, base);
  scene.add(gltf.scene);
  signal.throwIfAborted();
  const decoderFinished = performance.now();
  scene.updateMatrixWorld(true);
  const names = gltf.parser.json.nodes;
  const nodes = new Map();
  gltf.scene.traverse(object => {
    const index = gltf.parser.associations.get(object)?.nodes;
    if (index !== undefined) nodes.set(names[index].name, object);
  });
  const hinge = nodes.get('P110_Card_Hinge');
  const rest = hinge.quaternion.clone();
  const axis = new T.Vector3(1,0,0);
  const rotation = new T.Quaternion();
  const shift = new T.Vector3();
  const raycaster = new T.Raycaster();
  const hitPoint = new T.Vector2();
  const staticNodes = setup.staticDepthNodes.map(name => nodes.get(name));
  if(staticNodes.some(x => !x)) throw Error('静态代理与 B3 网格不一致');
  const meshOf = root => {
    const meshes = [];
    root.traverse(x => {if(x.isMesh)meshes.push(x)});
    return meshes;
  };
  const staticMeshes = [...new Set(staticNodes.flatMap(meshOf))];
  const bookMeshes = meshOf(nodes.get('Book_Pivot'));
  // Stage 1.1: Procedural fine cotton-paper grain, subtle left-page clue motif, layered paper-cut edges & linen weave
  function createPaperGrain(){
    const c=document.createElement('canvas');
    c.width=c.height=256;
    const ctx=c.getContext('2d');
    const img=ctx.createImageData(256,256);
    const d=img.data;
    let seed=1337;
    const rand=()=>{seed=(seed*16807)%2147483647;return (seed-1)/2147483646;};
    for(let i=0;i<d.length;i+=4){
      const px=(i>>2)&255, py=(i>>10)&255;
      const fibre=Math.sin(px*0.18+py*0.04)*4+Math.cos(py*0.22-px*0.05)*3;
      const grain=(rand()-0.5)*22+fibre;
      const v=Math.max(0,Math.min(255,128+grain));
      d[i]=d[i+1]=d[i+2]=v;
      d[i+3]=255;
    }
    ctx.putImageData(img,0,0);
    const tex=new T.CanvasTexture(c);
    tex.wrapS=tex.wrapT=T.RepeatWrapping;
    tex.repeat.set(5,5);
    tex.needsUpdate=true;
    extraTextures.push(tex);
    return tex;
  }
  function createLeftPageMotif(){
    const c=document.createElement('canvas');
    c.width=c.height=512;
    const ctx=c.getContext('2d');
    ctx.fillStyle='#ffffff';
    ctx.fillRect(0,0,512,512);
    // Faint ruled notebook guide lines (6-8% contrast, zero extra text)
    ctx.strokeStyle='rgba(120, 106, 86, 0.055)';
    ctx.lineWidth=1;
    for(let y=86;y<=430;y+=34){
      ctx.beginPath();ctx.moveTo(64,y);ctx.lineTo(448,y);ctx.stroke();
    }
    // Delicate radial pencil clue sketch echoing reference 01_已选午后纸木.png
    ctx.strokeStyle='rgba(96, 86, 72, 0.11)';
    ctx.lineWidth=1.15;
    const hub=[215,248];
    const pts=[[128,154],[332,144],[364,264],[310,364],[144,348]];
    for(const [x,y] of pts){
      ctx.beginPath();ctx.moveTo(hub[0],hub[1]);ctx.lineTo(x,y);ctx.stroke();
    }
    ctx.strokeStyle='rgba(96, 86, 72, 0.08)';
    ctx.setLineDash([4,5]);
    ctx.beginPath();ctx.moveTo(128,154);ctx.lineTo(332,144);ctx.lineTo(364,264);ctx.stroke();
    ctx.setLineDash([]);
    // Subtle circle nodes
    for(const [x,y] of [hub,pts[0],pts[1],pts[3]]){
      ctx.beginPath();ctx.arc(x,y,4.2,0,Math.PI*2);
      ctx.fillStyle='rgba(139, 90, 60, 0.11)';ctx.fill();
      ctx.strokeStyle='rgba(96, 86, 72, 0.13)';ctx.stroke();
    }
    // Faint corner margin tick & archival index rectangle
    ctx.strokeStyle='rgba(128, 108, 84, 0.09)';
    ctx.strokeRect(272,334,132,74);
    ctx.beginPath();ctx.moveTo(288,360);ctx.lineTo(382,360);ctx.moveTo(288,378);ctx.lineTo(356,378);ctx.stroke();
    const tex=new T.CanvasTexture(c);
    tex.colorSpace=T.SRGBColorSpace;
    tex.anisotropy=4;
    tex.needsUpdate=true;
    extraTextures.push(tex);
    return tex;
  }
  function createPaperCutTexture(){
    const c=document.createElement('canvas');
    c.width=c.height=256;
    const ctx=c.getContext('2d');
    let seed=4242;
    const rand=()=>{seed=(seed*16807)%2147483647;return (seed-1)/2147483646;};
    for(let y=0;y<256;y++){
      const sheet=Math.sin(y*1.45)*14+Math.sin(y*0.37)*6+(rand()-0.5)*10;
      const baseV=Math.max(155,Math.min(242,218+sheet));
      ctx.fillStyle=`rgb(${Math.round(baseV)},${Math.round(baseV*0.975)},${Math.round(baseV*0.93)})`;
      ctx.fillRect(0,y,256,1);
    }
    const tex=new T.CanvasTexture(c);
    tex.colorSpace=T.SRGBColorSpace;
    tex.wrapS=tex.wrapT=T.RepeatWrapping;
    tex.repeat.set(2,3);
    tex.needsUpdate=true;
    extraTextures.push(tex);
    return tex;
  }
  function createLinenWeaveBump(){
    const c=document.createElement('canvas');
    c.width=c.height=128;
    const ctx=c.getContext('2d');
    const img=ctx.createImageData(128,128);
    const d=img.data;
    for(let y=0;y<128;y++){
      for(let x=0;x<128;x++){
        const warp=Math.sin(x*1.57)*18;
        const weft=Math.cos(y*1.57)*18;
        const cross=((x>>1)+(y>>1))&1?10:-10;
        const v=Math.max(0,Math.min(255,128+warp+weft+cross));
        const i=(y*128+x)*4;
        d[i]=d[i+1]=d[i+2]=v;d[i+3]=255;
      }
    }
    ctx.putImageData(img,0,0);
    const tex=new T.CanvasTexture(c);
    tex.wrapS=tex.wrapT=T.RepeatWrapping;
    tex.repeat.set(14,14);
    tex.needsUpdate=true;
    extraTextures.push(tex);
    return tex;
  }
  const paperGrainTexture=isV17?null:createPaperGrain();
  const leftPageMotifTexture=isV17?null:createLeftPageMotif();
  const paperCutTexture=isV17?null:createPaperCutTexture();
  const linenBumpTexture=isV17?null:createLinenWeaveBump();

  function applyGutterAO(material, withLeftMotif=false){
    const prevKey=material.customProgramCacheKey?.()||'';
    material.customProgramCacheKey=()=>prevKey+(withLeftMotif?'|gutter-ao-left-v2':'|gutter-ao-v2');
    material.onBeforeCompile=program=>{
      if(withLeftMotif)program.uniforms.uLeftMotif={value:leftPageMotifTexture};
      program.vertexShader='varying vec3 vBookLocalPos;\n'+
        program.vertexShader.replace('#include <begin_vertex>',
          '#include <begin_vertex>\n vBookLocalPos = position;');
      const decl='varying vec3 vBookLocalPos;\n'+(withLeftMotif?'uniform sampler2D uLeftMotif;\n':'');
      const factorCode=`
        float gutterDist = abs(vBookLocalPos.x);
        float gutterAO = 1.0 - 0.36 * exp(-gutterDist * 30.0);
        float edgeShade = 1.0 - 0.04 * smoothstep(0.145, 0.182, gutterDist);
        vec3 pageMod = mix(vec3(0.76, 0.69, 0.59), vec3(1.0), gutterAO) * edgeShade;
        ${withLeftMotif ? `
        if (vBookLocalPos.x < -0.002) {
          vec2 lpUv = clamp(vec2((-vBookLocalPos.x - 0.003) / 0.178, (vBookLocalPos.z + 0.111) / 0.222), 0.0, 1.0);
          vec3 motif = texture2D(uLeftMotif, lpUv).rgb;
          pageMod *= mix(vec3(1.0), motif, 0.85);
        }` : ''}
        diffuseColor.rgb *= pageMod;
      `;
      program.fragmentShader=decl+program.fragmentShader
        .replace('#include <color_fragment>', '#include <color_fragment>\n'+factorCode)
        .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance *= pageMod;');
    };
  }

  // Clone top left sheet paper material so left-page narrative motif never leaks onto right page or P110 card.
  const leftTopNode=nodes.get('Left top sheet 3');
  const leftTopMaterials=new Set();
  if(leftTopNode){
    for(const mesh of meshOf(leftTopNode)){
      if(Array.isArray(mesh.material)){
        mesh.material=mesh.material.map(m=>{
          if(m.name.includes('| paper | Paper |')){const c=m.clone();leftTopMaterials.add(c);return c;}
          return m;
        });
      }else if(mesh.material?.name?.includes('| paper | Paper |')){
        const c=mesh.material.clone();leftTopMaterials.add(c);mesh.material=c;
      }
    }
  }

  if(isV17){
    const board=nodes.get('Illustrated card geometry');
    board.material=board.material.clone();
  }
  const pageMaterials=new Set(bookMeshes.flatMap(mesh=>[mesh.material].flat())
    .filter(material=>(isV17?/^(Ivory cotton|Cut-paper ridge)/.test(material.name):material.name.includes('| paper | Paper |'))));
  for(const material of pageMaterials){
    material.emissive.setRGB(1.0,.97,.92);
    material.bumpMap=paperGrainTexture;
    material.bumpScale=0.00052;
    if(typeof material.roughness==='number')material.roughness=Math.max(material.roughness,0.91);
    if(!isV17)applyGutterAO(material, leftTopMaterials.has(material));
    material.needsUpdate=true;
  }

  const paperColors=new Map([...pageMaterials].map(material=>[material,material.color.clone()]));

  // Display-linear plate matching, restricted to the ivory paper. The two
  // exposure patches are the gutter-side paper and the outer lip below the card.
  const paperGrade = {
    uPaperRange: {value:new T.Vector2(.37,.58)},
    uPaperShadow: {value:new T.Vector3(1,1,1)},
    uPaperLight: {value:new T.Vector3(1,1,1)}
  };
  if(isV17) for(const material of pageMaterials){
    const previous = material.onBeforeCompile;
    const key = material.customProgramCacheKey();
    material.customProgramCacheKey = () => key + '/paper-print-transfer';
    material.onBeforeCompile = function(shader, renderer) {
      previous.call(this,shader,renderer);
      Object.assign(shader.uniforms,paperGrade);
      shader.fragmentShader = 'uniform vec2 uPaperRange; uniform vec3 uPaperShadow,uPaperLight;\n'
        + shader.fragmentShader.replace('#include <colorspace_fragment>', `
          float paperY=dot(gl_FragColor.rgb,vec3(.2126,.7152,.0722));
          float lit=clamp((paperY-uPaperRange.x)/(uPaperRange.y-uPaperRange.x),0.,1.18);
          gl_FragColor.rgb *= mix(uPaperShadow,uPaperLight,lit);
          #include <colorspace_fragment>`);
    };
  }

  // Layered paper-cut edges & woven linen book cover/spine
  const cutMaterials=new Set(bookMeshes.flatMap(mesh=>[mesh.material].flat())
    .filter(material=>material.name.includes('| cut |')));
  for(const material of cutMaterials){
    material.bumpMap=paperCutTexture;
    material.bumpScale=0.0011;
    if(!material.map)material.map=paperCutTexture;
    if(typeof material.roughness==='number')material.roughness=Math.max(material.roughness,0.94);
    material.needsUpdate=true;
  }
  const linenMaterials=new Set(bookMeshes.flatMap(mesh=>[mesh.material].flat())
    .filter(material=>material.name.includes('| linen |')));
  for(const material of linenMaterials){
    material.bumpMap=linenBumpTexture;
    material.bumpScale=0.0012;
    if(typeof material.roughness==='number')material.roughness=Math.max(material.roughness,0.92);
    material.needsUpdate=true;
  }
  const pageCenter = nodes.get('Book_Pivot').localToWorld(new T.Vector3(.015,.03,0));
  const dive = pageDive(view,target,pageCenter,fov);
  if(isV17)pageCurl=bindPageCurl(nodes);
  const rays = meshOf(hinge);
  const posePaper=isV17?bindPaperMotion(nodes,hinge,setup.popup):null;
  const lampParts=isV17?meshOf(nodes.get('DeskLamp_V17')):[];
  const lampHotspots=isV17?[...lampParts,...meshOf(nodes.get('Brass paperweight'))]:[];
  const filamentWash={value:0};
  const placedCenter=name=>new T.Box3().setFromObject(nodes.get(name)).getCenter(new T.Vector3());
  const lampCenter=isV17?placedCenter('Paper lamp shade'):null;
  const brassCenter=isV17?placedCenter('Brass paperweight'):null;
  for (const mesh of [...staticMeshes,...bookMeshes]) {
    mesh.castShadow = true;
    mesh.receiveShadow = true;
  }
  for(const [name, node] of nodes){
    if(/^(Work surface|Back wall|Studio floor)$|top sheet [123]$/.test(name)){
      for(const mesh of meshOf(node))mesh.castShadow=false;
    }
  }

  // Keep the real static depth while reading the plate through the fixed camera.
  const raw = staticMeshes.map(mesh => {
    const g = mesh.geometry.index ? mesh.geometry.toNonIndexed() : mesh.geometry.clone();
    g.applyMatrix4(mesh.matrixWorld);
    for(const attribute of Object.keys(g.attributes))if(attribute!=='position')g.deleteAttribute(attribute);
    g.clearGroups();
    return g;
  });
  const body = mergeGeometries(raw);
  raw.forEach(g => g.dispose());
  const photo = new T.MeshBasicMaterial({toneMapped:false,side:T.DoubleSide});
  const proxy = new T.Mesh(body,photo);
  proxy.name='环境成片投影与静态遮挡';
  scene.add(proxy);
  const weight={value:0};
  function texture(bitmap){
    const tex=new T.Texture(bitmap);
    tex.colorSpace=T.SRGBColorSpace;
    tex.generateMipmaps=false;
    tex.minFilter=T.LinearFilter;
    tex.needsUpdate=true;
    return tex;
  }
  dayTexture=texture(dayImage);
  photo.map=dayTexture;
  nightTexture=dayImage===nightImage?photo.map:texture(nightImage);
  const liveTextures=new Map([[firstLight.first,photo.map],[firstLight.second,nightTexture]]);
  const plateA={value:photo.map},plateB={value:nightTexture};
  function clockTexture(clock,bitmap){
    if(!liveTextures.has(clock)){
      const tex=texture(bitmap);
      liveTextures.set(clock,tex);
      extraTextures.push(tex);
    }
    return liveTextures.get(clock);
  }
  const plateDecodeMs=plateSamples.reduce((total,row)=>total+row.decodeMs,0);
  signal.throwIfAborted();
  const duskWeight = {value: 0};
  const windowSpec = setup.lamps.find(l => l.key==='window');
  const nightSpec = setup.lamps.find(l => l.key==='lamp');
  const coolSpec = setup.lamps.find(l => l.key==='cool');
  const lampProj = new T.Vector3().fromArray(nightSpec.aim).project(view);
  const lampUvUniform = {value: new T.Vector2(
    T.MathUtils.clamp(lampProj.x * 0.5 + 0.5, 0.05, 0.95),
    T.MathUtils.clamp(lampProj.y * 0.5 + 0.5, 0.05, 0.95)
  )};

  // Stage 1.5: Calibrated subtle plate grading for Cycles+AgX rebaked plates (preserves 18:30 duskMix golden glow without double-grading)
  const plateBlend = isV17 ? `
    vec4 mixPlates(vec4 a,vec4 b,float t){
      return sRGBTransferEOTF(mix(sRGBTransferOETF(a),sRGBTransferOETF(b),t));
    }` : 'vec4 mixPlates(vec4 a,vec4 b,float t){return mix(a,b,t);}';
  const plateGradeGlsl = isV17 ? 'vec3 gradeDeskPlate(vec3 col, vec2 uv, float nightAmt, float duskAmt, vec2 lampCenter){return col;}' : `
    vec3 gradeDeskPlate(vec3 col, vec2 uv, float nightAmt, float duskAmt, vec2 lampCenter) {
      float luma = dot(col, vec3(0.299, 0.587, 0.114));
      float darkLift = (1.0 - smoothstep(0.02, 0.22, luma));
      vec3 dayBounce = vec3(0.04, 0.034, 0.026);
      vec3 nightBounce = vec3(0.014, 0.016, 0.022);
      col += mix(dayBounce, nightBounce, nightAmt) * darkLift * 0.45;
      float sunBeam = smoothstep(0.05, 0.85, 1.0 - abs((uv.x * 0.72 + (1.0 - uv.y) * 0.58) - 0.36));
      float dapple = 0.5 + 0.5 * sin(uv.x * 24.0 + uv.y * 14.0) * cos(uv.x * 13.0 - uv.y * 21.0);
      vec3 dayWarmth = vec3(0.012, 0.009, 0.004) * sunBeam * (0.65 + 0.35 * dapple) * (1.0 - nightAmt);
      vec3 duskGlow = vec3(0.058, 0.028, 0.004) * (0.45 + 0.55 * sunBeam) * duskAmt;
      float lampDist = length((uv - lampCenter) * vec2(1.0, 1.32));
      float lampPool = exp(-lampDist * lampDist * 2.45);
      vec3 nightWarmth = vec3(0.018, 0.011, 0.003) * lampPool * nightAmt;
      col += dayWarmth + duskGlow + nightWarmth;
      return clamp(col, 0.0, 1.0);
    }
  `;
  photo.onBeforeCompile = program => {
    program.uniforms.d1Projection = {value:projection};
    program.uniforms.d2Day=plateA;
    program.uniforms.d2Night=plateB;
    program.uniforms.d2Mix=weight;
    program.uniforms.uDuskAmt=duskWeight;
    program.uniforms.uLampUv=lampUvUniform;
    program.vertexShader = 'uniform mat4 d1Projection; varying vec4 d1Clip;\n' +
      program.vertexShader.replace('#include <project_vertex>',
        '#include <project_vertex>\n d1Clip = d1Projection * modelMatrix * vec4(transformed, 1.0);');
    program.fragmentShader = 'varying vec4 d1Clip; uniform sampler2D d2Day, d2Night; uniform float d2Mix; uniform float uDuskAmt; uniform vec2 uLampUv;\n' + plateGradeGlsl + plateBlend + '\n' +
      program.fragmentShader.replace('#include <map_fragment>',
        'vec2 uv = clamp(d1Clip.xy/d1Clip.w*0.5+0.5,0.0,1.0);\n vec4 plateCol = mixPlates(texture2D(d2Day, uv),texture2D(d2Night, uv),d2Mix);\n plateCol.rgb = gradeDeskPlate(plateCol.rgb, uv, d2Mix, uDuskAmt, uLampUv);\n diffuseColor *= plateCol;');
  };
  if (isV17) {
    const projectPhoto=photo.onBeforeCompile;
    photo.onBeforeCompile=program=>{
      projectPhoto(program);
      Object.assign(program.uniforms,{
        filamentWash, lampCenter:{value:lampCenter}, brassCenter:{value:brassCenter},
      });
      program.vertexShader='varying vec3 deskWorld;\n'+program.vertexShader.replace('#include <project_vertex>',
        '#include <project_vertex>\ndeskWorld=(modelMatrix*vec4(transformed,1.)).xyz;');
      program.fragmentShader=`varying vec3 deskWorld;
        uniform vec3 lampCenter, brassCenter;
        uniform float filamentWash;
      `+program.fragmentShader.replace('diffuseColor *= plateCol;',`
        vec3 shade=(deskWorld-lampCenter)*vec3(14.,28.,14.);
        vec3 metal=(deskWorld-brassCenter)*vec3(35.,65.,32.);
        float glow=exp(-3.4*dot(shade,shade));
        float glint=exp(-3.0*dot(metal,metal));
        plateCol.rgb+=filamentWash*(glow*vec3(.22,.091,.016)+glint*vec3(.12,.065,.019));
        diffuseColor *= plateCol;`);
    };
  }
  if(isV17 && !lighting.profiles.afternoon.westPortal && flags.get('atmosphere')!=='off'){
    atmosphere=createAtmosphere(scene,fit,lighting,[photo,...pageMaterials]);
  }
  // The backdrop fills sub-pixel holes at the static mesh silhouettes. The
  // depth projection above still determines how the desks and book occlude.
  // Sample the photograph in its original camera on actual static surfaces.
  // Only newly revealed background pixels use this overscanned fill.
  const overscan={value:1};
  const fillerShift={value:new T.Vector2()};
  const backdrop=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({
    depthWrite:false,depthTest:false,toneMapped:false,uniforms:{
      dayPlate:plateA,nightPlate:plateB,amount:weight,uDuskAmt:duskWeight,uLampUv:lampUvUniform,overscan,fillerShift
    },
    vertexShader:'varying vec2 screenUv; uniform float overscan; uniform vec2 fillerShift; void main(){screenUv=clamp((uv-0.5)/overscan+0.5+fillerShift,0.0,1.0); gl_Position=vec4(position.xy,0.0,1.0);}',
    fragmentShader:`varying vec2 screenUv;
      uniform sampler2D dayPlate, nightPlate;
      uniform float amount;
      uniform float uDuskAmt;
      uniform vec2 uLampUv;
      ${plateGradeGlsl}
      ${plateBlend}
      void main(){
        vec4 col=mixPlates(texture2D(dayPlate,screenUv),texture2D(nightPlate,screenUv),amount);
        col.rgb=gradeDeskPlate(col.rgb,screenUv,amount,uDuskAmt,uLampUv);
        gl_FragColor=col;
        #include <colorspace_fragment>
      }`
  }));
  backdrop.frustumCulled=false;
  backdrop.renderOrder=-10;
  scene.add(backdrop);
  staticNodes.forEach(node=>{node.visible=false;});

  const { y, minXZ, maxXZ, renderOffsetM } = setup.receivePlane;
  const receiver = new T.Mesh(new T.PlaneGeometry(maxXZ[0]-minXZ[0]-.002,maxXZ[1]-minXZ[1]-.002),
    new T.ShadowMaterial({color:0x3a2b1f,opacity:.46,toneMapped:false,depthWrite:false}));
  receiver.name='木桌实时接触投影接收面';
  receiver.rotation.x = -Math.PI/2;
  receiver.position.set((minXZ[0]+maxXZ[0])/2,y+renderOffsetM,(minXZ[1]+maxXZ[1])/2);
  receiver.receiveShadow = true;
  scene.add(receiver);

  // The gallery plate includes the finite sun's penumbra. A second hard shadow
  // from the distant sash would stripe the tabletop twice. Keep local contact
  // shadows from the live book, and the receiver-space soft leaf projection.
  if(isV17 && !lighting.profiles.afternoon.westPortal){
    const blockers=new T.BufferGeometry();
    blockers.setAttribute('position',new T.Float32BufferAttribute(lighting.casters.positions,3));
    const mat=new T.MeshBasicMaterial({colorWrite:false,depthWrite:false,side:T.DoubleSide});
    mat.shadowSide=T.DoubleSide;
    const window=new T.Mesh(blockers,mat);
    window.name='窗棂与枝叶的静态投影几何';
    window.castShadow=true;
    scene.add(window);
  }
  const keyDay = new T.DirectionalLight(color(windowSpec.color), 3.65);
  const keyNight = new T.SpotLight(color(nightSpec.color), 4.1, 1.65, rad(35), .72, 2);
  const cool = new T.DirectionalLight(color(coolSpec.color), .32);
  const hem = new T.HemisphereLight(0xfff4e6,0xb59b7c,1.24);
  for(const [light, spec] of [[keyDay,windowSpec],[keyNight,nightSpec],[cool,coolSpec]]){
    light.position.fromArray(spec.eye);
    light.target.position.fromArray(spec.aim);
    scene.add(light,light.target);
  }
  for(const light of [keyDay,keyNight]){
    light.castShadow=true;
    Object.assign(light.shadow.camera,{near:.055,far:1.85});
    light.shadow.bias=-.00012;
    light.shadow.normalBias=.00044;
    light.shadow.radius=fit==='narrow'?2.6:3.2;
  }
  Object.assign(keyDay.shadow.camera,{left:-.67,right:.67,top:.54,bottom:-.54});
  keyDay.shadow.camera.updateProjectionMatrix();
  scene.add(hem);

  const daySky=new T.Color(0xfff5e8), nightSky=new T.Color(0xffd2a0), duskSky=new T.Color(0xffd7b0);
  const dayGround=new T.Color(0xb89d7d), nightGround=new T.Color(0x8c6844), duskGround=new T.Color(0xc29368);
  const dayShadowCol=new T.Color(0x3a2b1f), nightShadowCol=new T.Color(0x1e1610);
  const dayPaperEmissive=new T.Color(1.0,.98,.94), nightPaperEmissive=new T.Color(1.0,.82,.60);
  scene.background=staticColor;
  const tungsten=filament();
  const settledLamp=new T.Color(), coolFilament=new T.Color(1,.13,.018);
  const sunHeading=new T.Vector3();
  let lampTarget=0, tungstenState={weight:0,warm:1,moving:false}, lampStarted=false;
  let displayedRibbon=0;
  function updateLamp(now,hovered,instant){
    if(!isV17)return false;
    const requested=lampTarget+(hovered?(lampTarget>.25?.16:.20):0);
    const previous=tungstenState;
    tungstenState=tungsten.sample(now,requested,instant||!lampStarted);
    lampStarted=true;
    keyNight.intensity=2.2*tungstenState.weight;
    keyNight.color.copy(coolFilament).lerp(settledLamp,tungstenState.warm);
    filamentWash.value=(tungstenState.weight-lampTarget)*.9 + (1-tungstenState.warm)*tungstenState.weight*.4;
    atmosphere?.light(sunHeading,keyDay.intensity,tungstenState.weight);
    return previous.weight!==tungstenState.weight || previous.warm!==tungstenState.warm;
  }
  let lastWeight=-1,lastDusk=-1,lastQuality,lastAngle;
  let shadowStrength=0;
  let lastStats={};
  let draws=0, paperFill=0, exposure=1, currentShadowPixels=0;
  function draw(degrees,push,nx=0,ny=0,seconds=0,ambient=false,ribbon=0,turn=0) {
    const before=performance.now();
    hinge.quaternion.copy(rest).multiply(rotation.setFromAxisAngle(axis,rad(degrees)));
    if(posePaper && (lastAngle!==degrees||displayedRibbon!==ribbon)){
      posePaper(degrees,ribbon);
      renderer.shadowMap.needsUpdate=true;
      displayedRibbon=ribbon;
    }
    shift.set(setup.push.rightM*push,0,-setup.push.forwardM*push).applyQuaternion(orientation);
    if(isV17){
      orbit.copy(restOrbit);
      orbit.theta+=rad(2.4)*nx;
      orbit.phi+=rad(1.5)*ny;
      view.position.setFromSpherical(orbit).add(target).add(shift);
      view.position.x+=.014*nx;
      view.lookAt(sight.copy(target).add(shift));
      dive(turn);
      const previousDegrees=pageCurl.state.degrees;
      pageCurl.update(turn,rotation);
      if(pageCurl.state.degrees!==previousDegrees) renderer.shadowMap.needsUpdate=true;
      const motion=Math.min(1,Math.hypot(nx,ny));
      overscan.value=1+.045*motion;
      fillerShift.value.set(nx*.014,ny*.010);
    }else view.position.copy(zero).add(shift);
    view.updateMatrixWorld();
    scene.updateMatrixWorld(true);
    if(lastAngle!==degrees)renderer.shadowMap.needsUpdate=true;
    atmosphere?.update(seconds,ambient,buffer[0]/Math.max(1,lastCss[0]));
    renderer.render(scene,view);
    lastAngle=degrees;
    const submitted=performance.now();
    const elapsed=submitted-before;
    tungsten.firstFrameDrawn(submitted);
    draws++;
    lastStats={calls:renderer.info.render.calls,triangles:renderer.info.render.triangles,submitMs:elapsed};
    return elapsed;
  }
  let requestedClock, appliedClock, clockFade;
  function applyV17Clock(clock){
    const first=lighting.profiles[clock.first],second=lighting.profiles[clock.second],t=clock.mix;
    const a=first.sun,b=second.sun;
    const mix=(x,y)=>T.MathUtils.lerp(x,y,t);
    const blend=(x,y)=>color(x).lerp(color(y),t);
    keyDay.position.fromArray(a.fromTarget).lerp(new T.Vector3(...b.fromTarget),t).normalize()
      .add(keyDay.target.position);
    keyDay.color.copy(blend(a.rgbLinear,b.rgbLinear));
    keyDay.intensity=mix(a.irradiance,b.irradiance)*1.02;
    const fixture=first.lamp;
    keyNight.position.fromArray(fixture.position);
    keyNight.target.position.fromArray(fixture.target);
    keyNight.angle=fixture.threeHalfAngleRad;
    keyNight.penumbra=fixture.edgeBlend;
    settledLamp.copy(blend(fixture.rgbLinear,second.lamp.rgbLinear));
    const lampWeight=mix(fixture.watts,second.lamp.watts)/17;
    lampTarget=lampWeight;
    sunHeading.copy(keyDay.position).sub(keyDay.target.position);
    cool.position.fromArray(first.sky.position);
    cool.target.position.fromArray(first.sky.target);
    cool.color.copy(blend(first.sky.rgbLinear,second.sky.rgbLinear));
    cool.intensity=mix(first.sky.watts,second.sky.watts)*.09;
    hem.color.copy(cool.color);
    hem.groundColor.set(0x9a7e62);
    const portalWatts=mix(first.westPortal.watts,second.westPortal.watts);
    hem.intensity=.30+cool.intensity*.38+portalWatts*.23-.13*lampWeight;
    const lampDominant=2.2*lampTarget>.65 && keyDay.intensity<1;
    keyDay.castShadow=!lampDominant;
    keyNight.castShadow=lampDominant;
    keyDay.shadow.intensity=1;
    keyNight.shadow.intensity=1;
    receiver.material.color.set(0x281b13);
    receiver.material.opacity=lampDominant?.37:.30;
    paperFill=T.MathUtils.lerp(.18,.035,lampWeight);
    for(const [material,baseColor] of paperColors){
      material.color.setRGB(baseColor.r,baseColor.g*(1-.20*lampWeight),baseColor.b*(1-.40*lampWeight));
      material.emissive.setRGB(1,.81,.57);
      material.emissiveIntensity=paperFill;
    }
    const grade=paperGrades[clock.first], nextGrade=paperGrades[clock.second];
    paperGrade.uPaperRange.value.fromArray(grade.range ?? [0,1])
      .lerp(new T.Vector2().fromArray(nextGrade.range ?? [0,1]),t);
    paperGrade.uPaperShadow.value.fromArray(blend(grade.diffuse,nextGrade.diffuse).toArray());
    paperGrade.uPaperLight.value.fromArray(blend(grade.lit ?? grade.diffuse,nextGrade.lit ?? nextGrade.diffuse).toArray());
    renderer.toneMappingExposure=1;
    shadowStrength=1;
    appliedClock=clock;
    renderer.shadowMap.needsUpdate=true;
  }
  function updateClock(now, snap=false){
    if(!clockFade)return false;
    const t=snap?1:T.MathUtils.clamp((now-clockFade.start)/480,0,1);
    const {next, from, to}=clockFade;
    const amount=t*t*(3-2*t);
    if(t===1){
      clockFade=null;
      showClock(next);
    }else{
      plateA.value=from;
      plateB.value=to;
      weight.value=amount;
      applyV17Clock({...next,first:clockFade.previous,second:next.first,mix:amount});
    }
    return true;
  }

  function showClock(clock){
    plateA.value=liveTextures.get(clock.first);
    plateB.value=liveTextures.get(clock.second);
    weight.value=clock.mix;
    applyV17Clock(clock);
  }

  function setClock(minute, manual=false){
    if(!isV17||requestedClock?.minute===minute)return;
    const clock=v17LightAt(minute);
    const next={minute,...(!requestedClock || lowSceneQuality()?currentPlate(clock):clock)};
    requestedClock=next;
    const previous=appliedClock && (appliedClock.mix>=.5?appliedClock.second:appliedClock.first);
    clockFade=null;
    function apply(){
      if(disposed||signal.aborted||requestedClock!==next)return;
      if(manual && previous && previous!==next.first && next.first===next.second){
        clockFade={start:performance.now(),next,previous,from:liveTextures.get(previous),to:liveTextures.get(next.first)};
      }else showClock(next);
      onLightReady();
    }
    if(liveTextures.has(next.first)&&liveTextures.has(next.second))apply();
    else void Promise.all([getImage(next.first),getImage(next.second)]).then(([a,b])=>{
      if(disposed||signal.aborted||requestedClock!==next)return;
      clockTexture(next.first,a);
      clockTexture(next.second,b);
      apply();
    }).catch(error=>{
      if(!disposed&&!signal.aborted&&requestedClock===next)onFailure(error);
    });
  }
  function configure(amount,quality,dusk=0) {
    if(lastWeight===amount&&lastDusk===dusk&&lastQuality===quality)return;
    if(!isV17){
      weight.value=amount;
      duskWeight.value=dusk;
      keyDay.intensity=3.65*(1-amount);
      keyNight.intensity=0.72*amount;
      cool.intensity=.12*amount;
      hem.intensity=T.MathUtils.lerp(1.24,0.42,amount)+0.06*dusk;
      hem.color.copy(daySky).lerp(nightSky,amount).lerp(duskSky,0.28*dusk);
      hem.groundColor.copy(dayGround).lerp(nightGround,amount).lerp(duskGround,0.22*dusk);
      ({gain:exposure,fill:paperFill}=paperLight(fit,amount));
      renderer.toneMappingExposure=exposure;
      for(const material of pageMaterials){
        material.emissive.copy(dayPaperEmissive).lerp(nightPaperEmissive,amount);
        material.emissiveIntensity=paperFill;
      }
      for(const material of cutMaterials){
        material.emissive.copy(dayPaperEmissive).lerp(nightPaperEmissive,amount);
        material.emissiveIntensity=T.MathUtils.lerp(0.06,0.34,amount);
      }
      const day=amount<.5;
      keyDay.castShadow=day;
      keyNight.castShadow=!day;
      shadowStrength=day?1-T.MathUtils.smoothstep(amount,.32,.5):T.MathUtils.smoothstep(amount,.5,.68);
      keyDay.shadow.intensity=keyNight.shadow.intensity=shadowStrength;
      receiver.material.color.copy(dayShadowCol).lerp(nightShadowCol,amount);
      receiver.material.opacity=T.MathUtils.lerp(.32,.06,amount);
    }
    if(lastQuality!==quality){
      currentShadowPixels=shadowSize(quality);
      if(isV17)shadowStrength=1;
      for(const light of [keyDay,keyNight]){
        light.shadow.map?.dispose();
        light.shadow.map=null;
        light.shadow.mapSize.set(currentShadowPixels,currentShadowPixels);
      }
    }
    lastWeight=amount;
    lastDusk=dusk;
    lastQuality=quality;
    renderer.shadowMap.needsUpdate=true;
  }
  const scratch = new T.Vector3();
  function project(world) {
    scratch.fromArray(world).project(view);
    return [(scratch.x+1)*size[0]/2,(1-scratch.y)*size[1]/2];
  }
  function pick(u,v,preview=false){
    hitPoint.set(u*2-1,1-v*2);
    raycaster.setFromCamera(hitPoint,view);
    const nearest=raycaster.intersectObjects(rays,false)[0];
    const occ=raycaster.intersectObject(proxy,false)[0];
    if(nearest&&(!occ||nearest.distance<occ.distance))return 'story';
    const board=raycaster.intersectObjects(meshOf(nodes.get(setup.boardNode)),false)[0];
    if(board&&(!occ||board.distance<=occ.distance+1e-5))return 'people';
    if(preview&&isV17){
      const fixture=raycaster.intersectObjects(lampHotspots,false)[0];
      if(fixture&&(!occ||fixture.distance<=occ.distance+1e-5))return 'lamp';
    }
    return null;
  }
  setClock(minute);
  const gl=renderer.getContext();
  const ext=gl.getExtension('WEBGL_debug_renderer_info');
  const gpu=gl.getParameter(ext?ext.UNMASKED_RENDERER_WEBGL:gl.RENDERER);
  const context=gl.getParameter(gl.VERSION);
  const disposeWithShadows=()=>{
    keyDay.shadow.dispose();
    keyNight.shadow.dispose();
    dispose();
  };
  return {draw,resize,configure,setClock,updateLamp,lampMoving:()=>tungstenState.moving,project,pick,setup,version,size,anchors,hasAtmosphere:!!atmosphere,updateClock,clockMoving:()=>clockFade!==null,dispose:disposeWithShadows,info:()=>({
    atmosphere:atmosphere?.info(),engine:'Three.js '+T.REVISION,context,
    gpu,memory:{...renderer.info.memory},
    fetchMs:fetched-start,parseMs:decoderFinished-fetched,draws,lastStats,
    turn:{fov:view.fov,...pageCurl?.state,eye:view.position.toArray(),aim:pageCenter.toArray()},version,clock:appliedClock,viewMatrix:view.matrixWorld.elements.slice(),overscan:overscan.value,
    paperMotion:isV17?{degrees:lastAngle,ribbon:displayedRibbon,lamp:tungstenState,layers:setup.popup.layers.map(({node})=>T.MathUtils.radToDeg(nodes.get(node).rotation.x))}:undefined,
    meshCounts:{book:bookMeshes.length,static:staticMeshes.length,merged:1},
    size, study:{variant,requested,textureMs:plateDecodeMs,plateSamples,mode:mediaMode(),
      grade,exposure,motionBuffer,css:lastCss,dpr:lastDpr,actualBuffer:[canvas.width,canvas.height],platePixels:[photo.map.image.width,photo.map.image.height],
      camera:{position:anchor.position,target:anchor.target,up:anchor.up,fov,aspect}},
    shadowStrength,shadowSource:keyNight.castShadow?'lamp':'window',
    paperFill:{surfaces:pageMaterials.size,level:paperFill},
    shadowPixels:currentShadowPixels,
    color:'AgX realtime, display sRGB plate interpolation'
  })};
  } catch(error){
    dispose();
    throw error;
  }
}
