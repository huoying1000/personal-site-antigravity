// Shared by the inline first-paint script and the runtime clock.
export const periods = [
  [90, 'late_night', '#181313'],
  [315, 'predawn', '#282f38'],
  [450, 'morning', '#e8e2d7'],
  [720, 'noon', '#e8e2d7'],
  [930, 'afternoon', '#e4dacf'],
  [1095, 'dusk', '#382b24'],
  [1290, 'night', '#201711'],
];

export function galleryTime(minute) {
  const local = ((minute % 1440) + 1440) % 1440;
  const firstIndex = periods.findLastIndex(([anchor]) => anchor <= local);
  const index = firstIndex < 0 ? periods.length-1 : firstIndex;
  const first = periods[index];
  const next = periods[(index+1)%periods.length];
  const until = (next[0]-local+1440)%1440;
  const t = Math.max(0,1-until/20);
  const mix = t*t*(3-2*t);
  return {first:first[1], second:mix ? next[1] : first[1], mix,
    preload:until<=20 ? next[1] : null};
}

export function galleryBackground(first,second,mix) {
  const base = id => periods.find(([,key])=>key===id)[2];
  const starts = base(first), ends = base(second);
  const rgb = [1,3,5].map(i=>Math.round(parseInt(starts.slice(i,i+2),16)*(1-mix)+parseInt(ends.slice(i,i+2),16)*mix));
  return '#'+rgb.map(value=>value.toString(16).padStart(2,'0')).join('');
}

export function initGalleryClock() {
  const date = new Date();
  let minute = date.getHours()*60+date.getMinutes();
  try {
    const stored = localStorage.getItem('v11:lighting-mode:1');
    const match = periods.find(([,id])=>id===(stored==='day'?'afternoon':stored));
    if(match) minute=match[0];
  } catch {}
  const {first,second,mix}=galleryTime(minute);
  const root = document.documentElement;
  const color=galleryBackground(first,second,mix);
  root.dataset.period=mix>=.5?second:first;
  root.style.setProperty('--gallery-boot-bg',color);
  document.querySelector('meta[name="theme-color"]').content=color;
}
