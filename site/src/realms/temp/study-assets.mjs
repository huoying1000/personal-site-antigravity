const base = import.meta.env.BASE_URL;
export const studyModel = base + 'v18/study/desk.glb';
export const studyViews = base + 'v18/study/views.json';
export const studyFit = canvas => canvas.clientWidth < canvas.clientHeight ? 'narrow' : 'wide';

export function studyImages(period, fit) {
  return [base + 'v17/plates/plate-' + period + '-' + fit + '.webp',
    base + 'v18/study/book-' + period + '-' + fit + '.webp'];
}

// Desktop study = the Blender-made main view (default). `?study=c` keeps the 20.1a modelled study-c and `?study=v17` the
// photographed V17 desk, both for comparison until the old files are archived.
const studyParam = () => new URLSearchParams(location.search).get('study');
export const studyBlender = () => !['c', 'v17'].includes(studyParam());
export const studyC = () => studyParam() === 'c';
export const blenderBase = base + 'v18/study-blender/';
export const blenderModel = blenderBase + 'study-desktop.glb';
export const blenderScene = blenderBase + 'scene.json';
export const blenderLightmap = period => blenderBase + 'lm-' + period + '.webp';
// The Blender study is desktop only: phones, narrow windows and touch tablets read the magazine instead (no download of the room).
export const studyPhone = () => matchMedia('(max-width: 760px), (pointer: coarse) and (max-width: 1100px)').matches;
export const studyCModel = base + 'v18/study-c/study-c.glb';
export const studyCScene = base + 'v18/study-c/scene.json';
export const studyCLightmap = base + 'v18/study-c/lightmap-one.webp';
export const studyCBase = base + 'v18/study-c/';
