import * as T from 'three';

// Desk and wall objects of the Blender study that answer to a click. Pure helpers (rect maths, the spec table) are exported for
// unit tests; the DOM overlay is created by the realm. `route` is the id handed to the page's visit(): a room id, or content/<piece_id>.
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
export const sameRect = (a, b) => !!a && !!b && ['left', 'top', 'width', 'height'].every(k => Math.abs(a[k] - b[k]) < .5);

export const HOTSPOTS = [
  {id: 'magazine', nodes: ['BookCover', 'PageL', 'PageR'], label: '桌上的杂志，打开杂志', route: 'magazine'},
  {id: 'calendar', nodes: ['Calendar'], label: '窗边的日历，进入此刻', route: 'now'},
  {id: 'magnifier', nodes: ['magnifying_glass_01'], label: '放大镜，读《喜欢实验，也害怕达不到薪资预期》', route: 'content/C2-THOUGHT-01'},
  {id: 'teacup', nodes: ['Teacup', 'Saucer'], label: '茶杯，读《开学前的早餐采购》', route: 'content/C2-NOW-05'},
  {id: 'stub', nodes: ['Stub'], label: '车票票根，读《8 月 23 日：坐高铁去香港》', route: 'content/C2-TRAVEL-01'},
  {id: 'postmark', nodes: ['Postmark'], label: '邮戳卡，读《贵阳：七月的生日短途》', route: 'content/C2-TRAVEL-06'},
];
