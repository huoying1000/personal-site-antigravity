import {deskPixels,grade,motionBuffer,paperLight,shadowSize} from './a24-b2-quality.mjs';
import {mediaMode,mediaPath,mediaScale} from './a24-media-b1.mjs';
import * as T from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { disposeModel } from '../scene/dispose-model.js';

const rad = T.MathUtils.degToRad;
const color = rgb => new T.Color().setRGB(...rgb);
const staticColor = new T.Color(0x3d3b36);

export async function prepare(canvas, fit, signal) {
  const start = performance.now();
  const base=import.meta.env.BASE_URL+'v14/';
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
      const url=mediaPath(plateRoot,'plate',clock,fit,scale);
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
    const scales=plateScale===3?[3,2,0]:plateScale?[plateScale,0]:[0];
    for(const scale of scales){
      try{return await load(scale);}
      catch(error){if(scale===0||signal.aborted)throw error;}
    }
  }
  const jobs=[
    get('layers.json').then(r=>r.json()),get('desk.glb').then(r=>r.arrayBuffer()),
    loadPlate('day'),loadPlate('night'),
  ];
  let setup, model, dayImage, nightImage;
  try{[setup,model,dayImage,nightImage]=await Promise.all(jobs);signal.throwIfAborted();}
  catch(error){
    // All jobs settle before disposing decoded images that did not reach the renderer.
    void Promise.allSettled(jobs.slice(2)).then(plates=>{
      for(const result of plates)if(result.status==='fulfilled')result.value.close();
    });
    throw error;
  }
  signal.throwIfAborted();
  const fetched = performance.now();
  const { canvas: size, camera: anchor, fov, aspect, anchors } = setup.views[fit];
  const scene = new T.Scene();
  let renderer;
  try{renderer=new T.WebGLRenderer({canvas,alpha:false,antialias:true});}
  catch(error){dayImage.close();nightImage.close();throw error;}
  let nightTexture, paperGrainTexture;
  const dispose=()=>{
    disposeModel(scene);
    dayImage.close();
    nightImage.close();
    nightTexture?.dispose();
    paperGrainTexture?.dispose();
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
  renderer.shadowMap.type = T.PCFSoftShadowMap;
  const view = new T.PerspectiveCamera(fov, aspect, .025, 12);
  view.position.fromArray(anchor.position);
  view.up.fromArray(anchor.up);
  view.lookAt(...anchor.target);
  view.updateMatrixWorld();
  const zero = view.position.clone();
  const orientation = view.quaternion.clone();
  const projection = new T.Matrix4().multiplyMatrices(view.projectionMatrix, view.matrixWorldInverse);
  const gltf = await new GLTFLoader().parseAsync(model, base);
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
  // Procedural fine cotton-paper grain (zero network overhead, seamless tile)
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
    return tex;
  }
  paperGrainTexture=createPaperGrain();
  // Warm archival paper bounce + fine cotton tooth so paper reads tactile under window & lamp light.
  const pageMaterials=new Set(bookMeshes.flatMap(mesh=>[mesh.material].flat())
    .filter(material=>material.name.includes('| paper | Paper |')));
  for(const material of pageMaterials){
    material.emissive.setRGB(1.0,.96,.89);
    material.bumpMap=paperGrainTexture;
    material.bumpScale=0.00048;
    if(typeof material.roughness==='number')material.roughness=Math.max(material.roughness,0.9);
    material.needsUpdate=true;
  }
  const rays = meshOf(hinge);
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
  photo.map=texture(dayImage);
  nightTexture=texture(nightImage);
  const plateDecodeMs=plateSamples.reduce((total,row)=>total+row.decodeMs,0);
  signal.throwIfAborted();
  // Atmospheric paper-wood plate grading: gently lifts crushed upper-left wall shadows,
  // adds soft afternoon window warmth in daytime and focused golden desk-lamp warmth at night.
  const plateGradeGlsl = `
    vec3 gradeDeskPlate(vec3 col, vec2 uv, float nightAmt) {
      float luma = dot(col, vec3(0.299, 0.587, 0.114));
      float darkLift = (1.0 - smoothstep(0.02, 0.24, luma));
      vec3 dayBounce = vec3(0.11, 0.095, 0.075);
      vec3 nightBounce = vec3(0.028, 0.033, 0.042);
      col += mix(dayBounce, nightBounce, nightAmt) * darkLift * 0.72;
      float sunBeam = smoothstep(0.05, 0.85, 1.0 - abs((uv.x * 0.72 + (1.0 - uv.y) * 0.58) - 0.36));
      float dapple = 0.5 + 0.5 * sin(uv.x * 24.0 + uv.y * 14.0) * cos(uv.x * 13.0 - uv.y * 21.0);
      vec3 dayWarmth = vec3(0.045, 0.034, 0.016) * sunBeam * (0.65 + 0.35 * dapple) * (1.0 - nightAmt);
      float lampDist = length((uv - vec2(0.56, 0.42)) * vec2(1.0, 1.35));
      float lampPool = exp(-lampDist * lampDist * 2.6);
      vec3 nightWarmth = vec3(0.055, 0.032, 0.008) * lampPool * nightAmt;
      col += dayWarmth + nightWarmth;
      return clamp(col, 0.0, 1.0);
    }
  `;
  photo.onBeforeCompile = program => {
    program.uniforms.d1Projection = {value:projection};
    program.uniforms.d2Night={value:nightTexture};
    program.uniforms.d2Mix=weight;
    program.vertexShader = 'uniform mat4 d1Projection; varying vec4 d1Clip;\n' +
      program.vertexShader.replace('#include <project_vertex>',
        '#include <project_vertex>\n d1Clip = d1Projection * modelMatrix * vec4(transformed, 1.0);');
    program.fragmentShader = 'varying vec4 d1Clip; uniform sampler2D d2Night; uniform float d2Mix;\n' + plateGradeGlsl + '\n' +
      program.fragmentShader.replace('#include <map_fragment>',
        'vec2 uv = clamp(d1Clip.xy/d1Clip.w*0.5+0.5,0.0,1.0);\n vec4 plateCol = mix(texture2D(map, uv),texture2D(d2Night, uv),d2Mix);\n plateCol.rgb = gradeDeskPlate(plateCol.rgb, uv, d2Mix);\n diffuseColor *= plateCol;');
  };
  // The backdrop fills sub-pixel holes at the static mesh silhouettes. The
  // depth projection above still determines how the desks and book occlude.
  const backdrop=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({
    depthWrite:false,depthTest:false,toneMapped:false,uniforms:{
      dayPlate:{value:photo.map},nightPlate:{value:nightTexture},amount:weight
    },
    vertexShader:'varying vec2 screenUv; void main(){screenUv=uv; gl_Position=vec4(position.xy,0.0,1.0);}',
    fragmentShader:`varying vec2 screenUv;
      uniform sampler2D dayPlate, nightPlate;
      uniform float amount;
      ${plateGradeGlsl}
      void main(){
        vec4 col=mix(texture2D(dayPlate,screenUv),texture2D(nightPlate,screenUv),amount);
        col.rgb=gradeDeskPlate(col.rgb,screenUv,amount);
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
    new T.ShadowMaterial({color:0x2b1e14,opacity:.42,toneMapped:false,depthWrite:false}));
  receiver.name='木桌实时接触投影接收面';
  receiver.rotation.x = -Math.PI/2;
  receiver.position.set((minXZ[0]+maxXZ[0])/2,y+renderOffsetM,(minXZ[1]+maxXZ[1])/2);
  receiver.receiveShadow = true;
  scene.add(receiver);

  const windowSpec = setup.lamps.find(l => l.key==='window');
  const nightSpec = setup.lamps.find(l => l.key==='lamp');
  const coolSpec = setup.lamps.find(l => l.key==='cool');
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

  const daySky=new T.Color(0xfff5e8), nightSky=new T.Color(0xffecd4);
  const dayGround=new T.Color(0xb89d7d), nightGround=new T.Color(0xba946e);
  scene.background=staticColor;
  let lastWeight=-1,lastQuality,lastAngle;
  let shadowStrength=0;
  let lastStats={};
  let draws=0, paperFill=0, exposure=1, currentShadowPixels=0;
  function draw(degrees,push) {
    const before=performance.now();
    hinge.quaternion.copy(rest).multiply(rotation.setFromAxisAngle(axis,rad(degrees)));
    shift.set(setup.push.rightM*push,0,-setup.push.forwardM*push).applyQuaternion(orientation);
    view.position.copy(zero).add(shift);
    view.updateMatrixWorld();
    scene.updateMatrixWorld(true);
    if(lastAngle!==degrees)renderer.shadowMap.needsUpdate=true;
    renderer.render(scene,view);
    lastAngle=degrees;
    const elapsed=performance.now()-before;
    draws++;
    lastStats={calls:renderer.info.render.calls,triangles:renderer.info.render.triangles,submitMs:elapsed};
    return elapsed;
  }
  function configure(amount,quality) {
    if(lastWeight===amount&&lastQuality===quality)return;
    weight.value=amount;
    keyDay.intensity=3.65*(1-amount);
    keyNight.intensity=4.1*amount;
    cool.intensity=.32*amount;
    hem.intensity=T.MathUtils.lerp(1.24,1.12,amount);
    hem.color.copy(daySky).lerp(nightSky,amount);
    hem.groundColor.copy(dayGround).lerp(nightGround,amount);
    ({gain:exposure,fill:paperFill}=paperLight(fit,amount));
    renderer.toneMappingExposure=exposure;
    for(const material of pageMaterials)material.emissiveIntensity=paperFill;
    const day=amount<.5;
    keyDay.castShadow=day;
    keyNight.castShadow=!day;
    shadowStrength=day?1-T.MathUtils.smoothstep(amount,.32,.5):T.MathUtils.smoothstep(amount,.5,.68);
    keyDay.shadow.intensity=keyNight.shadow.intensity=shadowStrength;
    receiver.material.opacity=T.MathUtils.lerp(.50,.66,amount);
    if(lastQuality!==quality){
      currentShadowPixels=shadowSize(quality);
      for(const light of [keyDay,keyNight]){
        light.shadow.map?.dispose();
        light.shadow.map=null;
        light.shadow.mapSize.set(currentShadowPixels,currentShadowPixels);
      }
    }
    lastWeight=amount;
    lastQuality=quality;
    renderer.shadowMap.needsUpdate=true;
  }
  const scratch = new T.Vector3();
  function project(world) {
    scratch.fromArray(world).project(view);
    return [(scratch.x+1)*size[0]/2,(1-scratch.y)*size[1]/2];
  }
  function pick(u,v){
    hitPoint.set(u*2-1,1-v*2);
    raycaster.setFromCamera(hitPoint,view);
    const nearest=raycaster.intersectObjects(rays,false)[0];
    const occ=raycaster.intersectObject(proxy,false)[0];
    if(nearest&&(!occ||nearest.distance<occ.distance))return 'story';
    const board=raycaster.intersectObjects(meshOf(nodes.get(setup.boardNode)),false)[0];
    if(board&&(!occ||board.distance<=occ.distance+1e-5))return 'people';
    return null;
  }
  const gl=renderer.getContext();
  const ext=gl.getExtension('WEBGL_debug_renderer_info');
  const disposeWithShadows=()=>{
    keyDay.shadow.dispose();
    keyNight.shadow.dispose();
    dispose();
  };
  return {draw,resize,configure,project,pick,setup,size,anchors,dispose:disposeWithShadows,info:()=>({
    engine:'Three.js '+T.REVISION,context:gl.getParameter(gl.VERSION),
    gpu:gl.getParameter(ext?ext.UNMASKED_RENDERER_WEBGL:gl.RENDERER),
    fetchMs:fetched-start,parseMs:decoderFinished-fetched,draws,lastStats,
    meshCounts:{book:bookMeshes.length,static:staticMeshes.length,merged:1},
    size, study:{variant,requested,textureMs:plateDecodeMs,plateSamples,mode:mediaMode(),
      grade,exposure,motionBuffer,css:lastCss,dpr:lastDpr,actualBuffer:[canvas.width,canvas.height],platePixels:[photo.map.image.width,photo.map.image.height],
      camera:{position:anchor.position,target:anchor.target,up:anchor.up,fov,aspect}},
    shadowStrength,shadowSource:lastWeight<.5?'window':'lamp',
    paperFill:{surfaces:pageMaterials.size,level:paperFill},
    shadowPixels:currentShadowPixels,
    color:'AgX realtime, linear interpolation of sRGB plates'
  })};
  } catch(error){
    dispose();
    throw error;
  }
}
