// 纸本层只用三种字：V18 Display（得意黑）标题、V18 Serif（思源宋体）正文、V18 Mono（IBM Plex Mono）数字。
const base = import.meta.env?.BASE_URL ?? './';
export const READ_FACES = ['F6-400', 'F1-400', 'F5-400'];
export function ensureReadFonts(faces = READ_FACES, doc = globalThis.document) {
  if (!doc) return;
  for (const face of faces) {
    const href = base + 'fonts/' + face + '.css';
    if ([...doc.querySelectorAll('link[rel="stylesheet"]')].some(link => link.getAttribute('href') === href)) continue;
    const link = doc.createElement('link');
    link.rel = 'stylesheet'; link.href = href; link.dataset.v18Read = face;
    doc.head.append(link);
  }
}
