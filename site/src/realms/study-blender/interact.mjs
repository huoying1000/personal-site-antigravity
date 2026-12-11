import {LAMP, lampLevel, introEase, introEligible} from '../study-c/interact.mjs';

// V18 20.2/20.3 for the Blender study: the lamp switch and the first-visit push-in. The study-c helpers (lamp curve, ease,
// eligibility) are reused as they are; this file holds what is specific to a baked room.
export {LAMP, lampLevel, introEase, introEligible};

// ---------- first-visit push-in ----------
// The camera starts `back` metres behind and `rise` metres above the Blender pose, looks along the same axis and glides to the pose
// (the desk). 3.6 s, inside the 3.5-5 s of the plan. Stored once per browser; revisits and reduced motion never see it.
export const INTRO = {ms: 3600, back: 1.15, rise: .16, key: 'v18:intro:blender:1', skipWaitMs: 2500};
export function introOffset(t) { const k = 1 - introEase(t); return {back: INTRO.back * k, rise: INTRO.rise * k}; }

// ---------- lamp on a baked room ----------
// The light map already holds the lamp pool of the lamp-lit periods (lamp > 0). Switching such a lamp off cuts that pool (cut), a lamp
// that is dark in its period (morning, noon) gets a warm pool added instead (add). Both are weighted by a falloff round the shade.
export const LAMP_DAY_REF = 1.0;      // strength used when a period's lamp is dark and the visitor lights it
export const POOL = {cut: .82, add: 1.35, radius: 1.7, core: .55};
export function lampDefaultOn(period) { return period.lamp > 0; }
export function lampRef(period) { return lampDefaultOn(period) ? period.lamp : LAMP_DAY_REF; }
// level: 0 = off .. 1 = lit (can overshoot slightly while switching on). Returns the shader weights.
export function poolWeights(period, level) {
  const lit = Math.min(1, Math.max(0, level));
  return lampDefaultOn(period) ? {cut: POOL.cut * (1 - lit), add: 0} : {cut: 0, add: POOL.add * Math.max(0, level)};
}
// CPU twin of the shader falloff, for tests.
export function poolFalloff(dist) {
  const x = Math.max(0, 1 - dist / POOL.radius);
  return x * x / (1 + (dist / POOL.core) ** 2);
}
