import { daylight } from '../lighting/lighting-presets.js';

export function posterAtMinute(minute) {
  let nearest=daylight[0];
  let best=Infinity;
  for(const anchor of daylight){
    const delta=Math.abs(anchor.minute-minute);
    const distance=Math.min(delta,1440-delta);
    if(distance<best){best=distance;nearest=anchor;}
  }
  return nearest.id;
}
