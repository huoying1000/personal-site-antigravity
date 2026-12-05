export const qualityKey = 'v12:desk-quality:1';

export function lowSceneQuality() {
  if (navigator.connection?.saveData) return true;
  try { return localStorage.getItem(qualityKey) === 'low'; }
  catch { return false; }
}
