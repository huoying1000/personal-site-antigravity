import * as T from 'three';

// V18 20.2 · what the study answers to: the lamp switch, the magazine on the desk, and the first-visit push-in.
// Pure helpers (levels, eligibility, rect maths) are exported for unit tests; the DOM overlay is created by the realm.

// ---------- lamp ----------
// 1 = the period's lamp, 0 = off. Switching on adds a soft warm overshoot, switching off just dims.
export const LAMP = {onMs: 320, offMs: 220, off: .0, overshoot: .22, glowOff: .1};
export function lampLevel(on, t) { // t: 0..1 since the switch
  const x = Math.min(1, Math.max(0, t));
  if (on) return (1 - (1 - x) ** 3) + LAMP.overshoot * Math.sin(Math.PI * x) * (1 - x);
  return 1 - (1 - (1 - x) ** 3);
}

// ---------- first-visit push-in ----------
export const INTRO = {ms: 1600, back: .55, key: 'v18:intro:1'};
export function introEase(t) { const x = Math.min(1, Math.max(0, t)); return x < .5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2; }
export function introBack(t) { return INTRO.back * (1 - introEase(t)); }
// Eligibility. Automation drives a fresh profile every run, so an automated browser only gets it with ?intro=1.
export function introEligible({search = '', reduced = false, restricted = false, seen = false, webdriver = false, inSite = false, spent = false} = {}) {
  const q = new URLSearchParams(search).get('intro');
  if (q === '0' || reduced || restricted || spent) return false;
  if (q === '1') return true;
  return !seen && !webdriver && !inSite;
}

// ---------- hotspots ----------
export const MIN_TARGET = 44;
// Project the 8 corners of a world box and return the css-pixel rect, grown to at least 44 x 44.
export function projectRect(box, camera, width, height, min = MIN_TARGET) {
  const v = new T.Vector3();
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  for (const x of [box.min.x, box.max.x]) for (const y of [box.min.y, box.max.y]) for (const z of [box.min.z, box.max.z]) {
    v.set(x, y, z).project(camera);
    x0 = Math.min(x0, (v.x + 1) / 2 * width); x1 = Math.max(x1, (v.x + 1) / 2 * width);
    y0 = Math.min(y0, (1 - v.y) / 2 * height); y1 = Math.max(y1, (1 - v.y) / 2 * height);
  }
  const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, w = Math.max(min, x1 - x0), h = Math.max(min, y1 - y0);
  return {left: cx - w / 2, top: cy - h / 2, width: w, height: h};
}
export const sameRect = (a, b) => !!a && !!b && ['left', 'top', 'width', 'height'].every(k => Math.abs(a[k] - b[k]) < .5);

export const HOTSPOTS = [
  {id: 'lamp', nodes: ['Lamp_Brass', 'Lamp_Shade', 'Lamp_Bulb'], label: '台灯，开关', toggle: true},
  {id: 'magazine', nodes: ['Desk_Magazine'], label: '桌上的杂志，打开杂志'},
];
