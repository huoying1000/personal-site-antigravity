import * as T from 'three';

// V18 study (Blender) · 茶汽 + 挂钟 + 日历. Copied from the 20.1b effects, now with the cup, clock and calendar placed in the Blender room. Two small, quiet effects on the same renderer: no new 3D model, no new asset.
//  - Tea steam: 12 soft additive points rising from the Ceramic cup in Desk_Small (rim centre below), one shader, no texture.
//  - Wall clock: one plane carrying a 256 px canvas face; hands follow the machine's local time at 1 fps.
// Both follow the realm heartbeat (same guard as the window drift: visible tab, study is the active realm) and stand still under
// prefers-reduced-motion or a restricted tier (lite / read / save-data). URL switches (acceptance only): ?steam=live|still|off,
// ?clock=live|freeze|off. `still` / `freeze` are the reproducible states used for the Poster frames.
export const FX = {
  cup: [.44, .858, -.62],
  steam: {count: 12, life: 9, size: .075, opacity: .7, stillTime: 3.7},
  clock: {center: [.80, 1.64, -1.088], radius: .09, px: 256},
  calendar: {center: [-.80, 1.40, -1.094], width: .17, height: .24, px: [256, 352]},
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

// Wall props (clock, calendar) sit flush on the back wall. The room has no lights: everything is lit by the baked light map, so a prop
// borrows the light-map texels of the wall right behind it (uv1 of the wall hit at each corner). `wall` is the WallBack mesh,
// `lightMap` the period's texture (channel 1) and `intensity` the room's lightMapIntensity.
export function wallUv1(wall, corners) {
  wall.updateMatrixWorld(true);
  const ray = new T.Raycaster(), out = [];
  for (const c of corners) {
    ray.set(new T.Vector3(c.x, c.y, c.z + .4), new T.Vector3(0, 0, -1));
    const hit = ray.intersectObject(wall, false)[0];
    if (!hit?.uv1) return null;
    out.push(hit.uv1.x, hit.uv1.y);
  }
  return out;
}

function propPlane(ledger, wall, lightMap, intensity, width, height, center, canvasSize) {
  const canvas = document.createElement('canvas'); canvas.width = canvasSize[0]; canvas.height = canvasSize[1];
  const map = ledger.track('texture', new T.CanvasTexture(canvas)); map.colorSpace = T.SRGBColorSpace; map.anisotropy = 4;
  const geometry = ledger.track('geometry', new T.PlaneGeometry(width, height));
  const [cx, cy, cz] = center, hw = width / 2, hh = height / 2;
  const uv1 = wallUv1(wall, [{x: cx - hw, y: cy + hh, z: cz}, {x: cx + hw, y: cy + hh, z: cz}, {x: cx - hw, y: cy - hh, z: cz}, {x: cx + hw, y: cy - hh, z: cz}]);
  if (uv1) geometry.setAttribute('uv1', new T.Float32BufferAttribute(uv1, 2));
  const material = ledger.track('material', new T.MeshStandardMaterial({map, roughness: 1, metalness: 0, envMapIntensity: 0, transparent: true, alphaTest: .02}));
  if (uv1) { material.lightMap = lightMap; material.lightMapIntensity = intensity; } else material.color.setScalar(.35); // wall not found: a quiet dark card
  const mesh = new T.Mesh(geometry, material); mesh.position.set(cx, cy, cz);
  return {mesh, canvas, map, material, ctx: canvas.getContext('2d')};
}

export function createClock(ledger, wall, lightMap, intensity) {
  const {center, radius, px} = FX.clock;
  const p = propPlane(ledger, wall, lightMap, intensity, radius * 2, radius * 2, center, [px, px]);
  p.mesh.name = 'Wall_Clock';
  let lastSecond = -1;
  // Returns true when the face changed (redraw needed). Frozen: hands at the minute, no second hand, never changes again.
  function update(date, live) {
    const stamp = live ? Math.floor(date.getTime() / 1000) : Math.floor(date.getTime() / 60000) - 1e9;
    if (stamp === lastSecond) return false;
    lastSecond = stamp; paintClock(p.ctx, px, date, live); p.map.needsUpdate = true; return true;
  }
  return {mesh: p.mesh, update};
}

const WEEK = ['日', '一', '二', '三', '四', '五', '六'];
const MONTH = ['一', '二', '三', '四', '五', '六', '七', '八', '九', '十', '十一', '十二'];
export const calendarText = date => ({year: String(date.getFullYear()), month: MONTH[date.getMonth()] + '月', day: String(date.getDate()), week: '星期' + WEEK[date.getDay()]});

// A tear-off wall calendar: ink-red header, the day in large print, the weekday below, "此刻" as its footer. Soft drop shadow in the margin.
export function paintCalendar(ctx, w, h, date) {
  const {year, month, day, week} = calendarText(date), m = 14, cw = w - 2 * m, ch = h - 2 * m - 6;
  const serif = '"Songti SC","Noto Serif SC","Source Han Serif SC","STSong","SimSun",serif';
  ctx.clearRect(0, 0, w, h);
  const g = ctx.createLinearGradient(0, m + 4, 0, h); g.addColorStop(0, 'rgba(0,0,0,.34)'); g.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = g; ctx.fillRect(m - 2, m + 5, cw + 6, ch + 6);
  ctx.fillStyle = '#efe5cf'; ctx.fillRect(m, m, cw, ch);
  ctx.fillStyle = '#8f2f27'; ctx.fillRect(m, m, cw, ch * .25);
  ctx.fillStyle = '#f4ead4'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.font = `700 ${Math.round(cw * .15)}px ${serif}`; ctx.fillText(month, w / 2, m + ch * .11);
  ctx.font = `400 ${Math.round(cw * .075)}px ${serif}`; ctx.fillText(year, w / 2, m + ch * .21);
  ctx.fillStyle = '#2b241d'; ctx.font = `700 ${Math.round(cw * (day.length > 1 ? .52 : .62))}px ${serif}`; ctx.fillText(day, w / 2, m + ch * .56);
  ctx.font = `600 ${Math.round(cw * .11)}px ${serif}`; ctx.fillText(week, w / 2, m + ch * .83);
  ctx.strokeStyle = 'rgba(43,36,29,.4)'; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.moveTo(m + cw * .2, m + ch * .9); ctx.lineTo(m + cw * .8, m + ch * .9); ctx.stroke();
  ctx.fillStyle = '#6d4a2a'; ctx.font = `400 ${Math.round(cw * .075)}px ${serif}`; ctx.fillText('此刻', w / 2, m + ch * .955);
  ctx.fillStyle = 'rgba(0,0,0,.45)'; ctx.beginPath(); ctx.arc(w / 2, m + 7, 3.5, 0, 7); ctx.fill(); // hanging hole
}

export function createCalendar(ledger, wall, lightMap, intensity, date = new Date()) {
  const {center, width, height, px} = FX.calendar;
  const p = propPlane(ledger, wall, lightMap, intensity, width * (px[0] / (px[0] - 28)), height * (px[1] / (px[1] - 34)), center, px);
  p.mesh.name = 'Calendar';
  paintCalendar(p.ctx, px[0], px[1], date); p.map.needsUpdate = true;
  return {mesh: p.mesh};
}
