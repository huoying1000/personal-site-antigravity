const base = import.meta.env.BASE_URL;
export const studyModel = base + 'v18/study/desk.glb';
export const studyViews = base + 'v18/study/views.json';
export const studyFit = canvas => canvas.clientWidth < canvas.clientHeight ? 'narrow' : 'wide';

export function studyImages(period, fit) {
  return [base + 'v17/plates/plate-' + period + '-' + fit + '.webp',
    base + 'v18/study/book-' + period + '-' + fit + '.webp'];
}
