import * as T from 'three';

// V18 20.1b · baked light map for the study, plus the seven-period light table.
// One lightmap carries what real lights cannot do cheaply: R = sun visibility behind the objects (baked for the
// reference sun direction), B = ambient occlusion (distance-limited, contact darkening). Everything that changes with the
// clock stays a live parameter: sun/hemisphere/lamp colours, the window pattern of the sun and its drift.
// The UV2 atlas is derived from the loaded geometry by the same function in the bake page and in the browser
// (deterministic), so the GLB bytes do not change.

const AXIS_UV = [[2, 1], [0, 2], [0, 1]]; // dominant axis x → (z,y), y → (x,z), z → (x,y)
export const WINDOW = {x: -1.75, y0: .95, y1: 2.55, z0: -2.2, z1: -.9, frame: .0275, bar: .0175, hBars: [.33, .66], vBar: .5};

const key3 = (x, y, z) => Math.round(x * 2000) + ',' + Math.round(y * 2000) + ',' + Math.round(z * 2000);

// Which meshes carry a baked map (all lit meshes except the blurred foreground, which gets a constant texel).
export function isLitMesh(mesh) {
  const mat = [].concat(mesh.material)[0];
  return !!mat && !mat.isMeshBasicMaterial && !/^(Room_Outside|Lamp_Bulb)/.test(mesh.name);
}

export function buildAtlas(root, {size = 2048, fg = [], pad = 2} = {}) {
  root.updateMatrixWorld(true);
  const meshes = [];
  root.traverse(node => {
    if (!node.isMesh || !isLitMesh(node)) return;
    const group = node.parent?.name && node.parent !== root ? node.parent.name : node.name;
    node.userData.lmConst = fg.some(n => node.name.startsWith(n) || group.startsWith(n));
    meshes.push(node);
  });
  const charts = [];
  for (const mesh of meshes) {
    let g = mesh.geometry;
    if (mesh.userData.lmConst) { mesh.userData.lmGeom = g; continue; }
    if (g.index) { const flat = g.toNonIndexed(); g.dispose(); g = mesh.geometry = flat; }
    const pos = g.attributes.position, tri = pos.count / 3, m = mesh.matrixWorld;
    const world = new Float32Array(pos.count * 3), v = new T.Vector3();
    for (let i = 0; i < pos.count; i++) { v.fromBufferAttribute(pos, i).applyMatrix4(m); world.set([v.x, v.y, v.z], i * 3); }
    const groups = new Map(), a = new T.Vector3(), b = new T.Vector3(), c = new T.Vector3();
    for (let t = 0; t < tri; t++) {
      a.fromArray(world, t * 9); b.fromArray(world, t * 9 + 3); c.fromArray(world, t * 9 + 6);
      const n = b.clone().sub(a).cross(c.clone().sub(a));
      const ax = Math.abs(n.x) > Math.abs(n.y) && Math.abs(n.x) > Math.abs(n.z) ? 0 : Math.abs(n.y) > Math.abs(n.z) ? 1 : 2;
      const k = ax * 2 + (n.getComponent(ax) >= 0 ? 1 : 0);
      if (!groups.has(k)) groups.set(k, []);
      groups.get(k).push(t);
    }
    for (const [k, list] of [...groups].sort((p, q) => p[0] - q[0])) {
      const parent = new Map(), find = x => { while (parent.get(x) !== x) { parent.set(x, parent.get(parent.get(x))); x = parent.get(x); } return x; };
      for (const t of list) for (let j = 0; j < 3; j++) { const o = (t * 3 + j) * 3, id = key3(world[o], world[o + 1], world[o + 2]); if (!parent.has(id)) parent.set(id, id); }
      const union = (p, q) => { p = find(p); q = find(q); if (p !== q) parent.set(p, q); };
      const ids = t => [0, 1, 2].map(j => { const o = (t * 3 + j) * 3; return key3(world[o], world[o + 1], world[o + 2]); });
      for (const t of list) { const [p, q, r] = ids(t); union(p, q); union(q, r); }
      const comps = new Map();
      for (const t of list) { const root0 = find(ids(t)[0]); if (!comps.has(root0)) comps.set(root0, []); comps.get(root0).push(t); }
      const [ua, va] = AXIS_UV[k >> 1];
      for (const tris of comps.values()) {
        let u0 = 1e9, u1 = -1e9, v0 = 1e9, v1 = -1e9;
        for (const t of tris) for (let j = 0; j < 3; j++) {
          const o = (t * 3 + j) * 3, u = world[o + ua], w = world[o + va];
          u0 = Math.min(u0, u); u1 = Math.max(u1, u); v0 = Math.min(v0, w); v1 = Math.max(v1, w);
        }
        charts.push({mesh, tris, world, ua, va, u0, v0, du: u1 - u0, dv: v1 - v0});
      }
    }
  }
  const constW = 8;
  const pack = density => {
    const rects = charts.map(ch => ({ch, w: Math.max(2, Math.ceil(ch.du * density)) + 1 + pad * 2, h: Math.max(2, Math.ceil(ch.dv * density)) + 1 + pad * 2}));
    rects.sort((p, q) => q.h - p.h || q.w - p.w);
    let x = constW + pad, y = 0, row = constW + pad * 2;
    for (const r of rects) {
      if (x + r.w > size) { x = 0; y += row; row = 0; }
      if (y + r.h > size) return null;
      r.x = x; r.y = y; x += r.w; row = Math.max(row, r.h);
    }
    return rects;
  };
  let lo = 8, hi = 400, best = pack(lo), bestD = lo;
  if (!best) throw Error('lightmap atlas does not fit even at 8 texel/m');
  for (let i = 0; i < 14; i++) { const mid = (lo + hi) / 2, r = pack(mid); if (r) { lo = mid; best = r; bestD = mid; } else hi = mid; }
  const density = Math.floor(bestD * 100) / 100, rects = pack(density);
  const constUV = [(pad + constW / 2) / size, (pad + constW / 2) / size];
  for (const r of rects) {
    const ch = r.ch, geo = ch.mesh.geometry;
    if (!geo.getAttribute('uv1')) geo.setAttribute('uv1', new T.BufferAttribute(new Float32Array(geo.attributes.position.count * 2), 2));
    const uv = geo.getAttribute('uv1');
    for (const t of ch.tris) for (let j = 0; j < 3; j++) {
      const o = (t * 3 + j) * 3;
      uv.setXY(t * 3 + j, (r.x + pad + (ch.world[o + ch.ua] - ch.u0) * density + .5) / size, (r.y + pad + (ch.world[o + ch.va] - ch.v0) * density + .5) / size);
    }
  }
  for (const mesh of meshes) if (mesh.userData.lmConst) {
    const g = mesh.geometry, uv = new Float32Array(g.attributes.position.count * 2);
    for (let i = 0; i < uv.length; i += 2) { uv[i] = constUV[0]; uv[i + 1] = constUV[1]; }
    g.setAttribute('uv1', new T.BufferAttribute(uv, 2));
  }
  return {size, density, charts: charts.length, constUV, meshes: meshes.filter(m => !m.userData.lmConst), constMeshes: meshes.filter(m => m.userData.lmConst)};
}

// ---------- period table ----------
export function lightsFromPeriod(base, p) {
  const L = structuredClone(base);
  L.sun.color = p.sun.color; L.sun.intensity = p.sun.intensity; L.sun.position = p.sun.position;
  L.hemisphere = {sky: p.hemi.sky, ground: p.hemi.ground, intensity: p.hemi.intensity};
  for (const k of ['fill', 'shelf', 'floorBounce']) { if (p.fill.color) L[k].color = p.fill.color; L[k].intensity = base[k].intensity * p.fill.k; }
  L.lamp.intensity = p.lamp;
  return L;
}

// ---------- shader patch ----------
export function createLightmapUniforms() {
  return {uSunDir: {value: new T.Vector3(-.91, .36, .18)}, uWinShift: {value: new T.Vector2()}, uWinSoft: {value: .006}};
}
const GLSL_WINDOW = /* glsl */`
uniform vec3 uSunDir; uniform vec2 uWinShift; uniform float uWinSoft; varying vec3 vLmW;
// The sun reaches a point only through the window opening: project along the sun direction onto the wall plane,
// keep what falls inside the opening and outside the frame and the three mullions (the drifting window pattern).
float lmWindow(vec3 p) {
  if (uSunDir.x > -.02) return 0.;
  float t = (${WINDOW.x.toFixed(4)} - p.x) / uSunDir.x;
  if (t < 0.) return 0.;
  vec2 q = (p + uSunDir * t).zy + uWinShift; // q = (z, y) on the wall plane
  float s = uWinSoft, fr = ${WINDOW.frame}, hb = ${WINDOW.bar}, y0 = ${WINDOW.y0}, y1 = ${WINDOW.y1}, z0 = ${WINDOW.z0}, z1 = ${WINDOW.z1};
  float inside = smoothstep(y0 + fr, y0 + fr + s, q.y) * (1. - smoothstep(y1 - fr - s, y1 - fr, q.y))
               * smoothstep(z0 + fr, z0 + fr + s, q.x) * (1. - smoothstep(z1 - fr - s, z1 - fr, q.x));
  float zc = .5 * (z0 + z1), h = y1 - y0;
  float vb = smoothstep(hb, hb + s, abs(q.x - zc));
  float h1 = smoothstep(hb, hb + s, abs(q.y - (y0 + h * ${WINDOW.hBars[0]})));
  float h2 = smoothstep(hb, hb + s, abs(q.y - (y0 + h * ${WINDOW.hBars[1]})));
  return inside * vb * h1 * h2;
}`;

export function patchMaterial(material, uniforms) {
  material.onBeforeCompile = shader => {
    Object.assign(shader.uniforms, uniforms);
    shader.vertexShader = 'varying vec3 vLmW;\n' + shader.vertexShader
      .replace('#include <project_vertex>', '#include <project_vertex>\n vLmW = (modelMatrix * vec4(transformed, 1.)).xyz;');
    const begin = T.ShaderChunk.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );',
      'getDirectionalLightInfo( directionalLight, directLight );\n directLight.color *= texture2D( lightMap, vLightMapUv ).r * lmWindow( vLmW );');
    const maps = T.ShaderChunk.lights_fragment_maps.replace('vec3 lightMapIrradiance = lightMapTexel.rgb * lightMapIntensity;',
      'vec3 lightMapIrradiance = vec3(0.); irradiance *= mix(1., lightMapTexel.b, lightMapIntensity);');
    shader.fragmentShader = GLSL_WINDOW + '\n' + shader.fragmentShader
      .replace('#include <lights_fragment_begin>', begin).replace('#include <lights_fragment_maps>', maps);
  };
  material.customProgramCacheKey = () => 'study-c-lightmap';
  material.needsUpdate = true;
}

export function attachLightmap(atlas, texture, uniforms, aoStrength = 1) {
  texture.channel = 1; texture.flipY = true; texture.colorSpace = T.NoColorSpace;
  texture.generateMipmaps = false; texture.minFilter = T.LinearFilter; texture.magFilter = T.LinearFilter;
  const done = new Set();
  for (const mesh of [...atlas.meshes, ...atlas.constMeshes]) for (const mat of [].concat(mesh.material)) {
    if (done.has(mat)) continue; done.add(mat);
    mat.lightMap = texture; mat.lightMapIntensity = aoStrength; patchMaterial(mat, uniforms);
    mesh.receiveShadow = false;
  }
}

export function sunDirection(position, target) {
  return new T.Vector3(...position).sub(new T.Vector3(...target)).normalize();
}

// Slow, tiny drift of the window pattern, metres on the wall plane (a few millimetres: the sun creeping, leaves, thin cloud).
export function windowDrift(seconds, out = new T.Vector2()) {
  return out.set(.0045 * Math.sin(seconds / 11) + .002 * Math.sin(seconds / 4.3 + 1), .006 * Math.sin(seconds / 17 + 2) + .0025 * Math.sin(seconds / 6.1));
}
