import palettes from './palettes.v1.json' with { type: 'json' };
import { galleryTime, periods } from '../lighting/gallery-periods.js';

export const roles = ['dominant', 'support', 'accent', 'paper', 'ink'];
const dark = new Set(['dusk', 'night', 'late_night', 'predawn']);
const lerp = (a, b, t) => a + (b - a) * t;
const linear = c => c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4;
const gamma = c => c <= .0031308 ? c * 12.92 : 1.055 * c ** (1 / 2.4) - .055;
function lch(hex) {
  const [r,g,b] = hex.slice(1).match(/../g).map(v => linear(parseInt(v, 16) / 255));
  const l = Math.cbrt(.4122214708*r + .5363325363*g + .0514459929*b);
  const m = Math.cbrt(.2119034982*r + .6806995451*g + .1073969566*b);
  const s = Math.cbrt(.0883024619*r + .2817188376*g + .6299787005*b);
  const a = 1.9779984951*l - 2.428592205*m + .4505937099*s;
  const z = .0259040371*l + .7827717662*m - .808675766*s;
  return [.2104542553*l + .793617785*m - .0040720468*s, Math.hypot(a,z), Math.atan2(z,a)];
}

export function mixColor(from, to, t) {
  if (t <= 0 || from === to) return from;
  if (t >= 1) return to;
  const x = lch(from), y = lch(to);
  const light = lerp(x[0], y[0], t), chroma = lerp(x[1], y[1], t);
  const delta = y[2] - x[2];
  const hue = x[2] + t * Math.atan2(Math.sin(delta), Math.cos(delta));
  const a = chroma * Math.cos(hue), b = chroma * Math.sin(hue);
  const l = (light + .3963377774*a + .2158037573*b) ** 3;
  const m = (light - .1055613458*a - .0638541728*b) ** 3;
  const s = (light - .0894841775*a - 1.291485548*b) ** 3;
  return '#' + [4.0767416621*l - 3.3077115913*m + .2309699292*s,
    -1.2684380046*l + 2.6097574011*m - .3413193965*s,
    -.0041960863*l - .7034186147*m + 1.707614701*s]
    .map(v => Math.round(255*Math.max(0, Math.min(1, gamma(v)))).toString(16).padStart(2,'0')).join('');
}
export function periodColors(id, night) {
  const palette = palettes[id];
  if (!night) return Object.fromEntries(roles.map(role => [role, palette[role]]));
  const values = palette.night;
  return {...values, support: mixColor(values.dominant, values.paper, .5)};
}
function mixRoles(from, to, t) {
  return Object.fromEntries(roles.map(role => [role, mixColor(from[role], to[role], t)]));
}
export function clockNow() {
  let mode;
  try { mode = localStorage.getItem('v11:lighting-mode:1'); } catch {}
  const now = new Date();
  return galleryTime(periods.find(([,id]) => id === (mode === 'day' ? 'afternoon' : mode))?.[0]
    ?? (now.getHours() * 60 + now.getMinutes() + now.getSeconds()/60));
}
export function paletteId(realm, period) {
  return realm === 'archive' ? 'daiqing' : realm === 'study' && dark.has(period) ? 'qunqing' : 'xiangse';
}
export function realmColors(realm, clock) {
  function at(period) {
    return periodColors(paletteId(realm, period), dark.has(period));
  }
  return mixRoles(at(clock.first), at(clock.second), clock.mix);
}
export function createPalette(root) {
  let current, from, target, progress;
  function paint(t) {
    progress = t;
    current = mixRoles(from, target, t);
    for (const role of roles) root.style.setProperty('--realm-' + role, current[role]);
  }
  return {
    begin(realm, instant) {
      target = realmColors(realm, clockNow());
      root.style.setProperty('--realm-target-ink', target.ink);
      from = current ?? target;
      paint(instant || !current ? 1 : 0);
    },
    advance(t) { if (progress < 1) paint(Math.max(progress, t)); },
    get current() { return current; },
    get target() { return target; },
    get progress() { return progress; },
  };
}
