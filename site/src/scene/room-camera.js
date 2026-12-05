import { MathUtils } from 'three';

export const overview = { eye: [1.13, 1.065, 1.74], at: [0, .191, -.035], duration: 520 };
const offset = overview.eye.map((value, i) => value - overview.at[i]);
const radius = Math.hypot(...offset);
const initial = [Math.atan2(offset[0], offset[2]), Math.asin(offset[1] / radius), 1];
const rad = Math.PI / 180;

export function createRoomOrbit() {
  let current, goal, last;
  function reset() {
    current = [...initial];
    goal = [...initial];
    last = null;
  }
  reset();
  return {
    reset,
    drag(dx, dy) {
      goal[0] = MathUtils.clamp(goal[0] - dx * .006, -55 * rad, 55 * rad);
      goal[1] = MathUtils.clamp(goal[1] + dy * .005, 22 * rad, 66 * rad);
    },
    zoom(factor) { goal[2] = MathUtils.clamp(goal[2] * factor, .62, 1.25); },
    step(time, immediate, pose) {
      const dt = last === null ? 16 : Math.min(64, time - last);
      const blend = immediate ? 1 : -Math.expm1(-dt / 68);
      current = current.map((value, i) => MathUtils.lerp(value, goal[i], blend));
      const moving = current.some((value, i) => Math.abs(value - goal[i]) >= .0001);
      if (!moving) current = [...goal];
      last = moving ? time : null;
      const [a, e, scale] = current;
      const r = radius * scale;
      const delta = [Math.sin(a)*Math.cos(e), Math.sin(e), Math.cos(a)*Math.cos(e)];
      pose.eye = overview.at.map((value,i) => value + r * delta[i]);
      return moving;
    },
  };
}

// Solve x(t) for CSS cubic-bezier(.22,1,.36,1), then evaluate y(t).
export function craneEase(progress) {
  if (progress <= 0 || progress >= 1) return MathUtils.clamp(progress, 0, 1);
  let lo = 0, hi = 1;
  for (let n = 0; n < 13; n++) {
    const t = (lo + hi) / 2, u = 1-t;
    if (3*u*u*t*.22 + 3*u*t*t*.36 + t*t*t < progress) lo = t;
    else hi = t;
  }
  return 1 - (1 - (lo+hi)/2)**3;
}
