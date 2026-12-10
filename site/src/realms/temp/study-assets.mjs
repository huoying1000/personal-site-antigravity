const base = import.meta.env.BASE_URL;
export const studyModel = base + 'v18/study/desk.glb';
export const studyViews = base + 'v18/study/views.json';
export const studyFit = canvas => canvas.clientWidth < canvas.clientHeight ? 'narrow' : 'wide';

export function studyImages(period, fit) {
  return [base + 'v17/plates/plate-' + period + '-' + fit + '.webp',
    base + 'v18/study/book-' + period + '-' + fit + '.webp'];
}

// 20.1a: the modelled study (direction C). `?study=v17` keeps the photographed V17 desk for comparison.
export const studyC = () => new URLSearchParams(location.search).get('study') !== 'v17';
// Trial: `?study=blender` loads the Blender-made main view (local branch only).
export const studyBlender = () => new URLSearchParams(location.search).get('study') === 'blender';
export const studyCModel = base + 'v18/study-c/study-c.glb';
export const studyCScene = base + 'v18/study-c/scene.json';
export const studyCLightmap = base + 'v18/study-c/lightmap-one.webp';
export const studyCBase = base + 'v18/study-c/';
