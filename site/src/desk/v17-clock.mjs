import { daylight } from '../lighting/lighting-presets.js';

export function deskV17Enabled(){
  return new URLSearchParams(location.search).get('desk') !== 'v14';
}

export function v17MediaPath(base, kind, clock, fit){
  return base+'v17/plates/'+kind+'-'+clock+'-'+fit+'.webp';
}

// Offline plates represent a single exposure. Pick its nearest anchor on the 24-hour circle.
export function v17LightAt(minute){
  const local = ((minute % 1440) + 1440) % 1440;
  let closest = daylight[0], least = Infinity;
  for (const stop of daylight) {
    const delta = Math.abs(local - stop.minute);
    const distance = Math.min(delta, 1440 - delta);
    if (distance < least) { closest = stop; least = distance; }
  }
  return {first: closest.id, second: closest.id, mix: 0};
}
