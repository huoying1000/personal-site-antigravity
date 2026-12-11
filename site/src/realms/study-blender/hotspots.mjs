import * as T from 'three';

// Desk and wall objects of the Blender study that answer to a click. Pure helpers (rect maths, the spec table) are exported for
// unit tests; the DOM overlay is created by the realm. Their aria-labels live in scene.json (text.labels, keyed by id). `route` is the id handed to the page's visit(): a room id, or content/<piece_id>.
// ---------- hotspots ----------
export const MIN_TARGET = 44;
// Project the 8 corners of a world box and return the css-pixel rect, grown to at least 44 x 44.
export function projectRect(box, camera, width, height, min = MIN_TARGET) {
  const v = new T.Vector3();
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  for (const x of [box.min.x, box.max.x]) for (const y of [box.min.y, box.max.y]) for (const z of [box.min.z, box.max.z]) {
    v.set(x, y, z).project(camera);
    x0 = Math.min(x0, (v.x + 1) / 2 * width); x1 = Math.max(x1, (v.x + 1) / 2 * width);
    y0 = Math.min(y0, (1 - v.y) / 2 * height); y1 = Math.max(y1, (1 - v.y) / 2 * height);
  }
  const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, w = Math.max(min, x1 - x0), h = Math.max(min, y1 - y0);
  return {left: cx - w / 2, top: cy - h / 2, width: w, height: h};
}
// Tight version: world-space vertices of the named nodes (sampled), projected one by one. A thin diagonal object (the magnifier)
// would otherwise get a box twice its size from its 3D bounding box and cover its neighbours.
export function worldPoints(nodes, scene, maxPerMesh = 400) {
  const out = [], v = new T.Vector3();
  scene.updateMatrixWorld(true);
  for (const name of nodes) scene.getObjectByName(name)?.traverse(o => {
    const pos = o.isMesh && o.geometry?.attributes?.position;
    if (!pos) return;
    const step = Math.max(1, Math.floor(pos.count / maxPerMesh));
    for (let i = 0; i < pos.count; i += step) { v.fromBufferAttribute(pos, i).applyMatrix4(o.matrixWorld); out.push(v.x, v.y, v.z); }
  });
  return out;
}
export function projectPoints(points, camera, width, height, min = MIN_TARGET) {
  const v = new T.Vector3();
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  for (let i = 0; i < points.length; i += 3) {
    v.set(points[i], points[i + 1], points[i + 2]).project(camera);
    if (v.z > 1) continue;
    x0 = Math.min(x0, (v.x + 1) / 2 * width); x1 = Math.max(x1, (v.x + 1) / 2 * width);
    y0 = Math.min(y0, (1 - v.y) / 2 * height); y1 = Math.max(y1, (1 - v.y) / 2 * height);
  }
  if (!isFinite(x0)) return {left: 0, top: 0, width: min, height: min};
  const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, w = Math.max(min, x1 - x0), h = Math.max(min, y1 - y0);
  return {left: cx - w / 2, top: cy - h / 2, width: w, height: h};
}
export const sameRect = (a, b) => !!a && !!b && ['left', 'top', 'width', 'height'].every(k => Math.abs(a[k] - b[k]) < .5);

export const HOTSPOTS = [
  {id: 'lamp', nodes: ['LampBase', 'LampStem', 'LampShade', 'LampBulb'], toggle: true}, // switch, no route
  {id: 'magazine', nodes: ['BookCover', 'PageL', 'PageR'], route: 'magazine'},
  {id: 'calendar', nodes: ['Calendar'], route: 'now'},
  {id: 'magnifier', nodes: ['magnifying_glass_01'], route: 'content/C2-THOUGHT-01'},
  {id: 'teacup', nodes: ['Teacup', 'Saucer'], route: 'content/C2-NOW-05'},
  {id: 'stub', nodes: ['Stub'], route: 'content/C2-TRAVEL-01'},
  {id: 'postmark', nodes: ['Postmark'], route: 'content/C2-TRAVEL-06'},
];
