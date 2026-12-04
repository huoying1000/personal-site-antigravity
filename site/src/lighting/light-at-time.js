import { daylight } from './lighting-presets.js';

const MINUTES_PER_DAY = 24 * 60;
const fixedMinutes = Object.fromEntries(daylight.map(({ id, minute }) => [id, minute]));
fixedMinutes.day = fixedMinutes.afternoon;
const wrapDay = minute => ((minute % MINUTES_PER_DAY) + MINUTES_PER_DAY) % MINUTES_PER_DAY;
const lerp = (a, b, weight) => a + (b - a) * weight;
const mix = (a, b, weight) => a.map((value, i) => lerp(value, b[i], weight));

function linearRGB(hex) {
  return [1, 3, 5].map(offset => {
    const channel = parseInt(hex.slice(offset, offset + 2), 16) / 255;
    return channel <= .04045 ? channel / 12.92 : ((channel + .055) / 1.055) ** 2.4;
  });
}

const anchors = daylight.map(preset => ({
  ...preset, backdrop: linearRGB(preset.backdrop),
  window: { ...preset.window, color: linearRGB(preset.window.color) },
  ambient: { ...preset.ambient, sky: linearRGB(preset.ambient.sky), ground: linearRGB(preset.ambient.ground) },
  lamp: { ...preset.lamp, color: linearRGB(preset.lamp.color) },
}));

export const isLightingMode = mode => mode === 'auto' || Object.hasOwn(fixedMinutes, mode);
export const localMinute = date => date.getHours() * 60 + date.getMinutes();
export const untilNextMinute = date => 60000 - date.getSeconds() * 1000 - date.getMilliseconds();

export function lightAtMinute(minute) {
  if (!Number.isFinite(minute)) throw new TypeError('Expected a finite minute of day');
  const point = wrapDay(minute);
  let start = anchors.findLastIndex(preset => preset.minute <= point);
  if (start === -1) start = anchors.length - 1;
  const from = anchors[start], to = anchors[(start + 1) % anchors.length];
  const cursor = point < from.minute ? point + MINUTES_PER_DAY : point;
  const end = to.minute <= from.minute ? to.minute + MINUTES_PER_DAY : to.minute;
  const weight = (cursor - from.minute) / (end - from.minute);
  return {
    from: from.id, to: to.id, weight,
    backdrop: mix(from.backdrop, to.backdrop, weight),
    window: {
      position: mix(from.window.position, to.window.position, weight),
      color: mix(from.window.color, to.window.color, weight),
      intensity: lerp(from.window.intensity, to.window.intensity, weight),
    },
    ambient: {
      sky: mix(from.ambient.sky, to.ambient.sky, weight),
      ground: mix(from.ambient.ground, to.ambient.ground, weight),
      intensity: lerp(from.ambient.intensity, to.ambient.intensity, weight),
    },
    lamp: {
      color: mix(from.lamp.color, to.lamp.color, weight),
      intensity: lerp(from.lamp.intensity, to.lamp.intensity, weight),
    },
  };
}

export function resolveLightingMinute(mode, date) {
  return Object.hasOwn(fixedMinutes, mode) ? fixedMinutes[mode] : localMinute(date);
}

export function formatLightingMinute(minute) {
  return [Math.floor(minute / 60), minute % 60].map(value => String(value).padStart(2, '0')).join(':');
}
