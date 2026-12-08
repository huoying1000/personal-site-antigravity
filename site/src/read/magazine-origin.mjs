// A piece opened from the magazine keeps the magazine's paper skin, and its "返回内容索引" returns to the magazine.
// The magazine marks the click; the content page (a separate legacy document after the reload) reads the mark.
// The mark lives in sessionStorage for the tab and is cleared as soon as the magazine is on screen again.
export const ORIGIN_KEY = 'v18:content-origin:1';
const area = () => { try { return globalThis.sessionStorage ?? null; } catch { return null; } };

export function markMagazineOrigin(storage = area()) {
  try { storage?.setItem(ORIGIN_KEY, 'magazine'); } catch { /* Storage is optional. */ }
}
export function clearMagazineOrigin(storage = area()) {
  try { storage?.removeItem(ORIGIN_KEY); } catch { /* Storage is optional. */ }
}
export function fromMagazine({ search = globalThis.location?.search ?? '', hash = globalThis.location?.hash ?? '', storage = area() } = {}) {
  if (new URLSearchParams(search).get('v18') !== '1' || !/^#\/?content(?:\/|$)/.test(hash)) return false;
  try { return storage?.getItem(ORIGIN_KEY) === 'magazine'; } catch { return false; }
}
// history.back() only when the entry just before this one is the magazine: the first piece opened by a plain link
// carries no state. Later pieces (next/prev) were pushed by the content layer with state, so those jump by address.
export function backToMagazine({ history = globalThis.history, location = globalThis.location } = {}) {
  if (history.state?.content !== true) { history.back(); return 'back'; }
  location.assign(location.pathname + location.search + '#/magazine');
  return 'assign';
}
