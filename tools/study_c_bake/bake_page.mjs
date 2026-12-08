// 20.1b lightmap bake (runs in the page of tools/v18_study_c_bake.py, real GPU). Same atlas function as the runtime.
// R = sun visibility behind the objects for one direction, B = distance-limited ambient occlusion over 32 directions.
import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {buildAtlas} from '/src/realms/study-c/lightmap.mjs';

const b64 = u8 => { let s = ''; for (let i = 0; i < u8.length; i += 32768) s += String.fromCharCode(...u8.subarray(i, i + 32768)); return btoa(s); };

window.bake = async cfg => {
  const {size, glb, fg, sunDirs, aoCount, aoMax, depthRes, center, extent} = cfg;
  const canvas = document.createElement('canvas'), r = new T.WebGLRenderer({canvas, antialias: false});
  r.setSize(8, 8); r.autoClear = false;
  console.warn('float_blend', !!r.getContext().getExtension('EXT_float_blend'), 'cbf', !!r.getContext().getExtension('EXT_color_buffer_float'));
  const gltf = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(glb);
  const root = gltf.scene, scene = new T.Scene(); scene.add(root); root.updateMatrixWorld(true);
  const atlas = buildAtlas(root, {size, fg});
  const lit = atlas.meshes, name = m => m.name;
  const shell = /^(Room_|Lamp_Shade|Lamp_Bulb|FG_)/;
  const sunOcc = new Set(lit.filter(m => !shell.test(name(m))));
  const aoOcc = new Set(lit.filter(m => !/^(Room_Outside|Lamp_Shade|Lamp_Bulb|FG_)/.test(name(m))));
  const allMeshes = []; root.traverse(n => { if (n.isMesh) allMeshes.push(n); });
  const show = set => { for (const m of allMeshes) m.visible = set.has(m); };
  const depthRT = new T.WebGLRenderTarget(depthRes, depthRes, {depthTexture: new T.DepthTexture(depthRes, depthRes)});
  const depthMat = new T.MeshBasicMaterial({side: T.DoubleSide, colorWrite: false});
  const c0 = new T.Vector3(...center), far = extent * 3;
  function lightCam(dir) {
    const cam = new T.OrthographicCamera(-extent, extent, extent, -extent, .1, far);
    cam.position.copy(c0).addScaledVector(dir, extent * 1.5); cam.up.set(Math.abs(dir.y) > .95 ? 1 : 0, Math.abs(dir.y) > .95 ? 0 : 1, 0);
    cam.lookAt(c0); cam.updateMatrixWorld(true); cam.updateProjectionMatrix(); return cam;
  }
  function renderDepth(cam, set) {
    show(set); scene.overrideMaterial = depthMat;
    r.setRenderTarget(depthRT); r.setClearColor(0, 1); r.clear(); r.render(scene, cam); scene.overrideMaterial = null; r.setRenderTarget(null);
  }
  const mat = new T.ShaderMaterial({
    uniforms: {uDepth: {value: depthRT.depthTexture}, uVP: {value: new T.Matrix4()}, uDir: {value: new T.Vector3()}, uMode: {value: 0}, uMax: {value: aoMax}, uRange: {value: far - .1}, uTexel: {value: 1 / depthRes}},
    side: T.DoubleSide, depthTest: false, depthWrite: false, blending: T.CustomBlending, blendEquation: T.AddEquation, blendSrc: T.OneFactor, blendDst: T.OneFactor,
    vertexShader: `attribute vec2 uv1; varying vec3 vW; varying vec3 vN;
      void main(){ vW=(modelMatrix*vec4(position,1.)).xyz; vN=normalize(mat3(modelMatrix)*normal); gl_Position=vec4(uv1*2.-1.,0.,1.); }`,
    fragmentShader: `uniform sampler2D uDepth; uniform mat4 uVP; uniform vec3 uDir; uniform int uMode; uniform float uMax,uRange,uTexel; varying vec3 vW; varying vec3 vN;
      void main(){
        vec3 n=normalize(vN); float w=max(dot(n,uDir),0.);
        vec4 c=uVP*vec4(vW+n*.03,1.); vec3 q=c.xyz/c.w*.5+.5;
        float vis=0.;
        for(int i=-1;i<=1;i++) for(int j=-1;j<=1;j++){
          float d=texture2D(uDepth,q.xy+vec2(float(i),float(j))*uTexel*1.5).x; float diff=(q.z-d)*uRange;
          if(q.x<0.||q.x>1.||q.y<0.||q.y>1.) vis+=1.;
          else if(uMode==0) vis+= diff>.01?0.:1.;
          else vis+= diff>.03 ? smoothstep(0.,uMax,diff) : 1.;
        }
        vis/=9.;
        if(uMode==0) gl_FragColor=vec4(vis,0.,0.,1.);
        else gl_FragColor=vec4(0.,0.,vis*w,w);
      }`});
  const bakeMeshes = new Set(lit);
  function bakePass(rt, clear) {
    for (const m of allMeshes) m.visible = bakeMeshes.has(m);
    scene.overrideMaterial = mat; r.setRenderTarget(rt);
    if (clear) { r.setClearColor(0, 0); r.clear(); }
    r.render(scene, new T.PerspectiveCamera()); scene.overrideMaterial = null; r.setRenderTarget(null);
  }
  const mk = () => new T.WebGLRenderTarget(size, size, {type: T.FloatType, depthBuffer: false});
  const read = rt => { const a = new Float32Array(size * size * 4); r.readRenderTargetPixels(rt, 0, 0, size, size, a); return a; };
  const out = {atlas: {size, density: atlas.density, charts: atlas.charts, constUV: atlas.constUV}, sun: {}, constBlock: 8};
  for (const [id, d] of Object.entries(sunDirs)) {
    const dir = new T.Vector3(...d).normalize(), cam = lightCam(dir);
    renderDepth(cam, sunOcc); mat.uniforms.uVP.value.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
    mat.uniforms.uDir.value.copy(dir); mat.uniforms.uMode.value = 0;
    const rt = mk(); bakePass(rt, true); const px = read(rt); rt.dispose();
    const R = new Uint8Array(size * size), A = new Uint8Array(size * size);
    for (let i = 0; i < size * size; i++) { R[i] = Math.round(Math.min(1, px[i * 4]) * 255); A[i] = px[i * 4 + 3] > 0 ? 255 : 0; }
    out.sun[id] = {R: b64(R), A: b64(A)};
  }
  // ambient occlusion over a Fibonacci sphere
  const rt = mk(); mat.uniforms.uMode.value = 1; let first = true;
  for (let i = 0; i < aoCount; i++) {
    const y = 1 - 2 * (i + .5) / aoCount, rr = Math.sqrt(1 - y * y), th = i * 2.399963;
    const dir = new T.Vector3(Math.cos(th) * rr, y, Math.sin(th) * rr), cam = lightCam(dir);
    renderDepth(cam, aoOcc); mat.uniforms.uVP.value.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
    mat.uniforms.uDir.value.copy(dir); bakePass(rt, first); first = false;
  }
  const px = read(rt), B = new Uint8Array(size * size), W = new Uint8Array(size * size);
  for (let i = 0; i < size * size; i++) { const w = px[i * 4 + 3]; W[i] = w > 0 ? 255 : 0; B[i] = w > 0 ? Math.round(Math.min(1, px[i * 4 + 2] / w) * 255) : 0; }
  { let sb=0,sa=0,n=0,nz=0; for(let i=0;i<size*size;i++){ if(px[i*4+3]>0){sb+=px[i*4+2];sa+=px[i*4+3];n++; if(px[i*4+2]>0)nz++;} } console.warn('aostat',n,nz,sb/n,sa/n); }
  out.ao = {B: b64(B), A: b64(W)};
  return out;
};
// Export the runtime atlas (world-space positions, normals, UV2) so another baker (Blender) works on identical geometry and charts.
window.exportAtlas = async cfg => {
  const {size, glb, fg} = cfg;
  const gltf = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(glb);
  const root = gltf.scene; root.updateMatrixWorld(true);
  const atlas = buildAtlas(root, {size, fg});
  const shell = /^(Room_|Lamp_Shade|Lamp_Bulb|FG_)/, aoShell = /^(Room_Outside|Lamp_Shade|Lamp_Bulb|FG_)/;
  const f32 = a => b64(new Uint8Array(new Float32Array(a).buffer));
  const meshes = atlas.meshes.map(m => {
    const g = m.geometry, pos = g.attributes.position, nrm = g.attributes.normal, uv1 = g.attributes.uv1, v = new T.Vector3(), n = new T.Vector3(), nm = new T.Matrix3().getNormalMatrix(m.matrixWorld);
    const P = new Float32Array(pos.count * 3), N = new Float32Array(pos.count * 3);
    for (let i = 0; i < pos.count; i++) { v.fromBufferAttribute(pos, i).applyMatrix4(m.matrixWorld); P.set([v.x, v.y, v.z], i * 3); n.fromBufferAttribute(nrm, i).applyMatrix3(nm).normalize(); N.set([n.x, n.y, n.z], i * 3); }
    return {name: m.name, count: pos.count, pos: f32(P), nrm: f32(N), uv1: f32(uv1.array), sunOcc: !shell.test(m.name), aoOcc: !aoShell.test(m.name)};
  });
  return {size, atlas: {density: atlas.density, charts: atlas.charts, constUV: atlas.constUV}, meshes};
};
window.bakeReady = true;
