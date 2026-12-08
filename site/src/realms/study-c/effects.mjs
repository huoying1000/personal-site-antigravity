import * as T from 'three';

// V18 20.1b · 茶汽 + 挂钟. Two small, quiet effects on the same renderer: no new 3D model, no new asset.
//  - Tea steam: 12 soft additive points rising from the Ceramic cup in Desk_Small (rim centre below), one shader, no texture.
//  - Wall clock: one plane carrying a 256 px canvas face; hands follow the machine's local time at 1 fps.
// Both follow the realm heartbeat (same guard as the window drift: visible tab, study is the active realm) and stand still under
// prefers-reduced-motion or a restricted tier (lite / read / save-data). URL switches (acceptance only): ?steam=live|still|off,
// ?clock=live|freeze|off. `still` / `freeze` are the reproducible states used for the Poster frames.
export const FX = {
  cup: [.86, .882, -1.84],
  steam: {count: 12, life: 9, size: .075, opacity: .7, stillTime: 3.7},
  clock: {center: [.02, 1.1, -2.465], radius: .085, px: 256, sunDim: .3},
};

export function parseEffects(search = '', {reduced = false, restricted = false} = {}) {
  const q = new URLSearchParams(search);
  const steam = ['live', 'still', 'off'].includes(q.get('steam')) ? q.get('steam') : 'live';
  const clock = ['live', 'freeze', 'off'].includes(q.get('clock')) ? q.get('clock') : 'live';
  const still = reduced || restricted;
  return {steam, clock, steamLive: steam === 'live' && !still, clockLive: clock === 'live' && !still};
}

// Hand angles in radians, clockwise from 12 o'clock.
export function clockAngles(date, seconds = true) {
  const s = seconds ? date.getSeconds() : 0, m = date.getMinutes() + s / 60, h = date.getHours() % 12 + m / 60;
  return {hour: h / 12 * Math.PI * 2, minute: m / 60 * Math.PI * 2, second: s / 60 * Math.PI * 2};
}

// Life fraction 0..1 of particle `seed` (0..1) at `seconds`; the shader computes the same value.
export function steamPhase(seed, seconds, life = FX.steam.life) { const t = seed + seconds / life; return t - Math.floor(t); }

export function paintClock(ctx, size, date, live) {
  const c = size / 2, {hour, minute, second} = clockAngles(date, live);
  ctx.clearRect(0, 0, size, size);
  ctx.fillStyle = '#8c6a3c'; ctx.beginPath(); ctx.arc(c, c, c - 1, 0, 7); ctx.fill();            // brass rim
  ctx.fillStyle = '#e8dcc2'; ctx.beginPath(); ctx.arc(c, c, c * .86, 0, 7); ctx.fill();          // paper face
  ctx.strokeStyle = '#3a3027'; ctx.lineCap = 'round';
  for (let i = 0; i < 12; i++) {
    const a = i / 12 * Math.PI * 2, r0 = c * (i % 3 ? .70 : .64), r1 = c * .78;
    ctx.lineWidth = i % 3 ? size * .012 : size * .022;
    ctx.beginPath(); ctx.moveTo(c + Math.sin(a) * r0, c - Math.cos(a) * r0); ctx.lineTo(c + Math.sin(a) * r1, c - Math.cos(a) * r1); ctx.stroke();
  }
  const hand = (a, len, w, color) => {
    ctx.strokeStyle = color; ctx.lineWidth = w;
    ctx.beginPath(); ctx.moveTo(c - Math.sin(a) * len * .12, c + Math.cos(a) * len * .12); ctx.lineTo(c + Math.sin(a) * len, c - Math.cos(a) * len); ctx.stroke();
  };
  hand(hour, c * .46, size * .035, '#2b241d'); hand(minute, c * .68, size * .024, '#2b241d');
  if (live) hand(second, c * .72, size * .008, '#a3322b');
  ctx.fillStyle = '#2b241d'; ctx.beginPath(); ctx.arc(c, c, size * .022, 0, 7); ctx.fill();
}

const steamVertex = `attribute float aSeed; uniform float uTime, uLife, uSize, uPx; varying float vA;
void main(){
  float t = fract(aSeed + uTime / uLife);
  vec3 p = position + vec3(sin(aSeed * 40. + t * 5.) * .012 * t, t * .2, cos(aSeed * 31. + t * 4.) * .01 * t);
  vec4 mv = modelViewMatrix * vec4(p, 1.);
  vA = smoothstep(0., .14, t) * (1. - smoothstep(.4, 1., t));
  gl_PointSize = uSize * (.55 + t * 1.5) * uPx / -mv.z;
  gl_Position = projectionMatrix * mv;
}`;
const steamFragment = `uniform float uOpacity; varying float vA;
void main(){
  float d = length(gl_PointCoord - .5) * 2.;
  float a = smoothstep(1., 0., d); a *= a * vA * uOpacity;
  gl_FragColor = vec4(vec3(1., .96, .9) * a, a);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

export function createSteam(ledger) {
  const {count, life, size, opacity} = FX.steam;
  const geometry = ledger.track('geometry', new T.BufferGeometry());
  const seeds = new Float32Array(count), pos = new Float32Array(count * 3);
  for (let i = 0; i < count; i++) { seeds[i] = i / count; pos.set(FX.cup, i * 3); }
  geometry.setAttribute('position', new T.Float32BufferAttribute(pos, 3));
  geometry.setAttribute('aSeed', new T.Float32BufferAttribute(seeds, 1));
  const uniforms = {uTime: {value: FX.steam.stillTime}, uLife: {value: life}, uSize: {value: size}, uPx: {value: 800}, uOpacity: {value: opacity}};
  const material = ledger.track('material', new T.ShaderMaterial({uniforms, vertexShader: steamVertex, fragmentShader: steamFragment,
    transparent: true, depthWrite: false, blending: T.AdditiveBlending}));
  const points = new T.Points(geometry, material); points.frustumCulled = false;
  return {points, uniforms};
}

export function createClock(ledger, sunDim = FX.clock.sunDim) {
  const {center, radius, px} = FX.clock;
  const canvas = document.createElement('canvas'); canvas.width = canvas.height = px;
  const ctx = canvas.getContext('2d');
  const map = ledger.track('texture', new T.CanvasTexture(canvas)); map.colorSpace = T.SRGBColorSpace; map.anisotropy = 4;
  const material = ledger.track('material', new T.MeshStandardMaterial({map, roughness: .75, metalness: 0, transparent: true, alphaTest: .5}));
  // The wall's window pattern is a shader term on the baked materials; this plane is outside the atlas, so its sun share is a constant.
  material.onBeforeCompile = shader => {
    shader.fragmentShader = shader.fragmentShader.replace('#include <lights_fragment_begin>',
      T.ShaderChunk.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );',
        `getDirectionalLightInfo( directionalLight, directLight ); directLight.color *= ${sunDim.toFixed(3)};`));
  };
  material.customProgramCacheKey = () => 'study-c-clock';
  const mesh = new T.Mesh(ledger.track('geometry', new T.PlaneGeometry(radius * 2, radius * 2)), material);
  mesh.position.set(...center); mesh.name = 'Wall_Clock';
  let lastSecond = -1;
  // Returns true when the face changed (redraw needed). Frozen: hands at the minute, no second hand, never changes again.
  function update(date, live) {
    const stamp = live ? Math.floor(date.getTime() / 1000) : Math.floor(date.getTime() / 60000) - 1e9;
    if (stamp === lastSecond) return false;
    lastSecond = stamp; paintClock(ctx, px, date, live); map.needsUpdate = true; return true;
  }
  return {mesh, update};
}
