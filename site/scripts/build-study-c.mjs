// V18 20.1a · 境一书房「穿过书架」(direction C) modelling source.
// Builds public/v18/study-c/study-c.glb from code so the scene is reproducible without Blender.
// Procedural colour maps are embedded (EXT_texture_webp); curated CC0 maps and the two Rijksmuseum
// prints are referenced by relative URI so their bytes are not duplicated in dist.
// Usage: node scripts/build-study-c.mjs [--maps <dir>] [--raw <file.glb>]
//   --maps  also writes each colour map as a .webp
//   --raw   writes the uncompressed GLB there instead of public/ (input of scripts/export-study-c.mjs, which meshopt-packs it)
import {writeFile, mkdir} from 'node:fs/promises';
import * as T from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import sharp from 'sharp';

const out = new URL('../public/v18/study-c/', import.meta.url);
const mapsArg = process.argv.indexOf('--maps');
const mapsDir = mapsArg > 0 ? process.argv[mapsArg + 1] : null;
const rawArg = process.argv.indexOf('--raw');
const rawFile = rawArg > 0 ? process.argv[rawArg + 1] : null;

// ---------- deterministic noise ----------
function rnd(s) { return () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; }; }
function hash(x, y, s) { let h = (x * 374761393 + y * 668265263 + s * 982451653) | 0; h = (h ^ (h >>> 13)) * 1274126177 | 0; return ((h ^ (h >>> 16)) >>> 0) / 4294967295; }
function vnoise(x, y, s, px, py) { // periodic value noise (period px, py)
  const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi;
  const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
  const w = (a, p) => ((a % p) + p) % p;
  const a = hash(w(xi, px), w(yi, py), s), b = hash(w(xi + 1, px), w(yi, py), s);
  const c = hash(w(xi, px), w(yi + 1, py), s), d = hash(w(xi + 1, px), w(yi + 1, py), s);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}
function fbm(x, y, s, px, py, oct = 4) { let t = 0, amp = .5, f = 1; for (let i = 0; i < oct; i++) { t += amp * vnoise(x * f, y * f, s + i, px * f, py * f); amp *= .5; f *= 2; } return t; }
const hex = h => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
const lin = c => { c /= 255; return c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4; };
const linHex = (h, k = 1) => [...hex(h).map(v => lin(v) * k), 1];

function image(w, h) {
  const px = new Uint8ClampedArray(w * h * 3);
  return {w, h, px,
    set(x, y, [r, g, b]) { const i = (y * w + x) * 3; px[i] = r; px[i + 1] = g; px[i + 2] = b; },
    get(x, y) { const i = (y * w + x) * 3; return [px[i], px[i + 1], px[i + 2]]; },
    rect(x0, y0, rw, rh, col, a = 1) {
      for (let y = Math.max(0, y0 | 0); y < Math.min(h, (y0 + rh) | 0); y++)
        for (let x = Math.max(0, x0 | 0); x < Math.min(w, (x0 + rw) | 0); x++) {
          const c = this.get(x, y); this.set(x, y, c.map((v, k) => v + (col[k] - v) * a));
        }
    },
  };
}
async function webp(img, quality = 82) {
  return sharp(Buffer.from(img.px.buffer), {raw: {width: img.w, height: img.h, channels: 3}}).webp({quality, effort: 6}).toBuffer();
}

// ---------- colour maps ----------
function walnutMap() { // straight-grain walnut along u
  const img = image(1024, 256);
  for (let y = 0; y < img.h; y++) for (let x = 0; x < img.w; x++) {
    const warp = fbm(x / 256, y / 64, 3, 4, 4) * 9;
    const g = Math.sin((y / 256) * 52 + warp) * .5 + .5;
    const fine = fbm(x / 8, y / 2, 11, 128, 128, 2);
    const pore = hash(x >> 1, y, 5) < .035 ? -.18 : 0;
    const t = .62 + .14 * g ** 2 + .22 * (fine - .5) + pore * .7;
    img.set(x, y, [92 * t + 18, 56 * t + 9, 34 * t + 5]);
  }
  return img;
}
function floorMap() { // light walnut planks along u; 6 boards per tile
  const img = image(1024, 1024), boards = 6, bh = img.h / boards;
  for (let y = 0; y < img.h; y++) {
    const b = Math.floor(y / bh), yy = y - b * bh, seed = b * 17 + 3;
    const tone = .82 + hash(b, 0, 9) * .3, offset = hash(b, 1, 9) * img.w;
    const joint = Math.floor((hash(b, 2, 9) * .6 + .2) * img.w);
    for (let x = 0; x < img.w; x++) {
      const xx = (x + offset) % img.w;
      const warp = fbm(xx / 200, yy / 40, seed, 6, 6) * 6;
      const g = Math.sin(yy / bh * 18 + warp) * .5 + .5;
      const fine = fbm(xx / 6, yy / 1.6, seed + 4, 1024 / 6, 1024, 2);
      let t = tone * (.78 + .22 * g ** 2 + .18 * (fine - .5));
      if (yy < 2 || Math.abs(x - joint) < 1.5) t *= .45;
      img.set(x, y, [150 * t, 104 * t, 70 * t]);
    }
  }
  return img;
}
function plasterMap() { // warm lime plaster, tileable
  const img = image(512, 512);
  for (let y = 0; y < img.h; y++) for (let x = 0; x < img.w; x++) {
    const n = fbm(x / 64, y / 64, 21, 8, 8, 5), s = hash(x, y, 4);
    const t = .92 + (n - .5) * .16 + (s - .5) * .05;
    img.set(x, y, [236 * t, 222 * t, 199 * t]);
  }
  return img;
}
function postcardMap(w = 192, h = 132) { // 20.2 postcard: a harbour at dusk, airmail border, one stamp; no text
  const img = image(w, h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const t = y / h, sea = t > .58, n = fbm(x / 24, y / 10, 41, 8, 8, 3);
    const sky = [244 - 70 * t, 196 - 70 * t, 150 - 20 * t], water = [74 + 40 * (n - .5), 108 + 30 * (n - .5), 128 + 30 * (n - .5)];
    img.set(x, y, (sea ? water : sky).map(v => Math.max(0, Math.min(255, v * (.96 + .04 * hash(x, y, 8))))));
  }
  img.rect(w * .58, h * .30, w * .1, h * .1, [255, 236, 190], .95);       // low sun
  img.rect(w * .12, h * .50, w * .30, h * .13, [60, 52, 60], .9);          // jetty
  img.rect(w * .20, h * .36, 3, h * .17, [60, 52, 60], .9); img.rect(w * .20, h * .36, w * .08, 3, [60, 52, 60], .9); // mast
  for (let i = 0; i < 9; i++) img.rect(w * (.55 + .02 * i), h * (.62 + .035 * (i % 3)), w * .08, 2, [255, 226, 180], .4);
  for (let x = 0; x < w; x += 12) { img.rect(x, 0, 6, 5, hex('#b3342c')); img.rect(x + 6, 0, 6, 5, hex('#2e4d7a')); img.rect(x, h - 5, 6, 5, hex('#b3342c')); img.rect(x + 6, h - 5, 6, 5, hex('#2e4d7a')); }
  for (let y = 0; y < h; y += 12) { img.rect(0, y, 5, 6, hex('#b3342c')); img.rect(0, y + 6, 5, 6, hex('#2e4d7a')); img.rect(w - 5, y, 5, 6, hex('#b3342c')); img.rect(w - 5, y + 6, 5, 6, hex('#2e4d7a')); }
  img.rect(w * .78, h * .10, w * .14, h * .2, [240, 232, 214]); img.rect(w * .78 + 3, h * .10 + 3, w * .14 - 6, h * .2 - 6, hex('#b3342c'), .8);
  return img;
}
function vinylMap(size = 124) { // 20.2 record: cap UV is the unit circle; grooves, run-out, red label, spindle hole
  const img = image(size, size), c = (size - 1) / 2;
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
    const r = Math.hypot(x - c, y - c) / c; let v = 18 + 7 * Math.sin(r * 130) * (r > .36 ? 1 : 0) + 6 * hash(x, y, 2);
    let col = [v, v, v + 1];
    if (r > .33 && r < .36) col = [38, 38, 40];
    if (r <= .33) col = [170 + 10 * hash(x, y, 4), 52, 44];
    if (r <= .32 && r > .26) col = [214, 188, 128];
    if (r < .04) col = [20, 18, 16];
    img.set(x, y, col);
  }
  return img;
}
// One 256 x 256 atlas carries every 20.2 still-life surface so the whole set is one material (fewer primitives, smaller glTF JSON):
// postcard picture, record, and 16 px flat swatches (a constant UV per vertex samples the swatch centre).
const STILL = {postcard: [0, 0, 192, 132], vinyl: [0, 132, 124, 124], swatch: ['#b8893c', '#5a4034', '#3d5a73', '#f3ead8', '#b8412f', '#e8dcc4', '#2f2a26', '#8a7a64']};
function stillMap() {
  const img = image(256, 256);
  img.rect(0, 0, 256, 256, [200, 192, 180]);
  for (const [name, mk] of [['postcard', postcardMap], ['vinyl', vinylMap]]) {
    const [x0, y0, w, h] = STILL[name], src = mk(w, h);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) img.set(x0 + x, y0 + y, src.get(x, y));
  }
  STILL.swatch.forEach((c, i) => img.rect(192 + (i % 4) * 16, 136 + (i >> 2) * 16, 16, 16, hex(c)));
  return img;
}
// uv helpers: image rect (top-left origin) -> glTF-builder uv (v up; the writer flips v)
function uvRect(g, [x0, y0, w, h]) {
  const uv = g.attributes.uv;
  for (let i = 0; i < uv.count; i++) uv.setXY(i, (x0 + uv.getX(i) * w) / 256, 1 - (y0 + (1 - uv.getY(i)) * h) / 256);
  return g;
}
function uvSwatch(g, index) {
  const uv = g.attributes.uv, u = (192 + (index % 4) * 16 + 8) / 256, v = 1 - (136 + (index >> 2) * 16 + 8) / 256;
  for (let i = 0; i < uv.count; i++) uv.setXY(i, u, v);
  return g;
}
const spineCols = ['#7a1d20', '#8f2a26', '#3a2a20', '#5a3a28', '#2e3a30', '#cdbd9a', '#6b1a1d', '#4a3426', '#a8322c', '#1f2b3a', '#b89a62', '#24312a', '#5b1416', '#2b2520', '#3b4a3a'];
function spineAtlas() { // 16 × 64 px columns; top 3/4 spine, bottom 1/4 cover swatch; column 15 = page edges
  const img = image(1024, 512), r = rnd(29), cw = 64, sh = 384;
  for (let c = 0; c < 16; c++) {
    const x0 = c * cw;
    if (c === 15) { // page block: cream with fine leaf lines
      for (let y = 0; y < img.h; y++) for (let x = x0; x < x0 + cw; x++) {
        const t = .9 + .1 * Math.sin(y * 1.9 + hash(0, y, 3) * 2) * (hash(x, y, 1) * .4 + .6);
        img.set(x, y, [228 * t, 214 * t, 186 * t]);
      }
      continue;
    }
    const base = hex(spineCols[c]), seed = r();
    for (let y = 0; y < img.h; y++) for (let x = x0; x < x0 + cw; x++) {
      const u = (x - x0) / cw, cloth = .9 + .1 * hash(x, y >> 1, c);
      const round = y < sh ? .55 + .45 * Math.sin(u * Math.PI) ** .6 : .8;
      img.set(x, y, base.map(v => v * cloth * round));
    }
    const gold = hex('#d6b062');
    const bands = seed < .5 ? 2 : seed < .8 ? 4 : 0;
    for (let i = 0; i < bands; i++) { const y = sh * (.06 + (i % 2) * .04) + (i > 1 ? sh * .78 : 0); img.rect(x0 + 5, y, cw - 10, 3, gold, .85); }
    if (seed > .3) {
      img.rect(x0 + 7, sh * .2, cw - 14, sh * .11, [30, 18, 12], .55);
      img.rect(x0 + 15, sh * .23, cw - 30, 3, gold, .8); img.rect(x0 + 18, sh * .27, cw - 36, 2, gold, .8);
    }
  }
  return img;
}
function coverMap() { // magazine cover: no text, linen-tone ground + carmine band + ochre plate + seal
  const img = image(512, 683), {w, h} = img;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const t = .97 + .03 * hash(x, y, 6); img.set(x, y, [233 * t, 224 * t, 207 * t]); }
  img.rect(0, h * .10, w, h * .26, hex('#9b2a2a'));
  img.rect(w * .1, h * .47, w * .62, h * .36, hex('#c9b48a'));
  img.rect(w * .1 + 6, h * .47 + 6, w * .62 - 12, h * .36 - 12, hex('#b49866'), .35);
  img.rect(w * .78, h * .86, w * .1, w * .1, hex('#9b2a2a'), .9);
  for (let i = 0; i < 4; i++) img.rect(w * .1, h * .4 + i * 7, w * (.3 + .08 * (i % 3)), 2, [30, 24, 20], .5);
  return img;
}
function outsideMap() { // soft garden beyond the window, overexposed
  const img = image(256, 256), r = rnd(11);
  for (let y = 0; y < 256; y++) for (let x = 0; x < 256; x++) {
    const t = y / 255, n = fbm(x / 32, y / 32, 7, 8, 8);
    const sky = [246, 231, 196], leaf = [159, 178, 126];
    const k = Math.min(1, Math.max(0, t * 1.2 - .2 + (n - .5) * .6));
    img.set(x, y, sky.map((v, i) => v + (leaf[i] - v) * k));
  }
  return img;
}

// ---------- scene ----------
const mats = {};
function mat(name, def) { mats[name] = {name, ...def}; return name; }
const TEX = {}; // name -> {embed buffer | uri}
const tex = (name, src) => (TEX[name] = src, name);

mat('Walnut', {color: '#ffffff', map: 'walnut', roughness: .5});
mat('WalnutDark', {color: '#8a7060', map: 'walnut', roughness: .65});
mat('ShelfWood', {color: '#9a7a62', map: 'walnut', roughness: .7});
mat('Floor', {color: '#ffffff', map: 'floor', roughness: .55});
mat('Plaster', {color: '#f3e7d3', map: 'plaster', roughness: .95});
mat('Paper', {color: '#f3ead8', map: 'cotton', normal: 'cottonN', roughness: .9});
mat('PaperLaid', {color: '#ffffff', map: 'laid', normal: 'laidN', roughness: .9});
mat('Kraft', {color: '#ffffff', map: 'kraft', roughness: .85});
mat('Linen', {color: '#d8cbb2', map: 'linen', normal: 'linenN', roughness: .95});
mat('Brass', {color: '#b8893c', metal: 1, roughness: .32});
mat('Cover', {color: '#ffffff', map: 'cover', roughness: .62, clamp: true});
mat('Mount', {color: '#efe6d4', roughness: .95});
mat('PrintA', {color: '#ffffff', map: 'printA', roughness: .85, clamp: true});
mat('PrintB', {color: '#ffffff', map: 'printB', roughness: .85, clamp: true});
mat('Shade', {color: '#efdcb4', roughness: .85, double: true, emissive: '#ffb060', emissiveStrength: .55});
mat('Bulb', {color: '#fff2d8', roughness: 1, emissive: '#ffd9a0', emissiveStrength: 3});
mat('Outside', {color: '#ffffff', map: 'outside', unlit: true});
mat('Spines', {color: '#ffffff', map: 'spines', roughness: .7});
mat('FgSpines', {color: '#c9b8a8', map: 'spines', roughness: .75});
mat('Ceramic', {color: '#ece4d4', roughness: .35});
mat('Carmine', {color: '#7d1f22', roughness: .75});
mat('Still', {color: '#ffffff', map: 'still', roughness: .62, double: true, clamp: true});
mat('Graphite', {color: '#2f4a3a', roughness: .5});

tex('walnut', {img: walnutMap});
tex('floor', {img: floorMap});
tex('plaster', {img: plasterMap});
tex('spines', {img: spineAtlas});
tex('cover', {img: coverMap});
tex('outside', {img: outsideMap});
tex('still', {img: stillMap});
tex('cotton', {uri: '../curated/textures/paper-cotton-color-512.webp'});
tex('cottonN', {uri: '../curated/textures/paper-cotton-normal-512.webp', linear: true});
tex('laid', {uri: '../curated/textures/paper-laid-color-512.webp'});
tex('laidN', {uri: '../curated/textures/paper-laid-normal-512.webp', linear: true});
tex('kraft', {uri: '../curated/textures/kraft-color-512.webp'});
tex('linen', {uri: '../curated/textures/linen-color-512.webp'});
tex('linenN', {uri: '../curated/textures/linen-normal-512.webp', linear: true});
tex('printA', {uri: '../curated/prints/print-rijks-rpp1953185-1200.webp'});
tex('printB', {uri: '../curated/prints/print-rijks-rpp19133589-1200.webp'});

// groups: name -> [{geometry(world), material}]
const groups = new Map();
function add(group, geometry, material, matrix) {
  geometry = geometry.index ? geometry : geometry; geometry.applyMatrix4(matrix);
  if (!groups.has(group)) groups.set(group, []);
  groups.get(group).push({geometry, material});
}
const M4 = (x, y, z, rx = 0, ry = 0, rz = 0, s = [1, 1, 1]) => new T.Matrix4().compose(new T.Vector3(x, y, z), new T.Quaternion().setFromEuler(new T.Euler(rx, ry, rz, 'YXZ')), new T.Vector3(...s));
function scaleUV(g, su, sv = su) { const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * su, uv.getY(i) * sv); return g; }
// world-scaled box UVs: one texture repeat per `meter` metres on every face
function boxW(w, h, d, meter) {
  const g = new T.BoxGeometry(w, h, d), uv = g.attributes.uv;
  const dims = [[d, h], [d, h], [w, d], [w, d], [w, h], [w, h]];
  for (let f = 0; f < 6; f++) for (let i = f * 4; i < f * 4 + 4; i++) uv.setXY(i, uv.getX(i) * dims[f][0] / meter, uv.getY(i) * dims[f][1] / meter);
  return g;
}
function box(group, w, h, d, material, x, y, z, ry = 0, meter = 1, rz = 0, rx = 0) { add(group, boxW(w, h, d, meter), material, M4(x, y, z, rx, ry, rz)); }

// Room: back wall z=-2.5, left wall x=-1.75 with window, right wall x=1.75.
const backZ = -2.5, leftX = -1.75, rightX = 1.75;
box('Room_Floor', 3.6, .02, 5.6, 'Floor', 0, -.01, .25, 0, 1.15);
box('Room_Walls', 3.6, 3.2, .1, 'Plaster', 0, 1.6, backZ - .05, 0, 1.2);
box('Room_Walls', .1, 3.2, 5.6, 'Plaster', rightX + .05, 1.6, .25, 0, 1.2);
box('Room_Walls', 3.6, .1, 5.6, 'Plaster', 0, 3.2, .25, 0, 1.2);
const wz0 = -2.2, wz1 = -.9, wy0 = .95, wy1 = 2.55;
box('Room_Walls', .12, 3.2, wz0 - backZ, 'Plaster', leftX, 1.6, (backZ + wz0) / 2, 0, 1.2);
box('Room_Walls', .12, 3.2, 3.05 - wz1, 'Plaster', leftX, 1.6, (wz1 + 3.05) / 2, 0, 1.2);
box('Room_Walls', .12, wy0, wz1 - wz0, 'Plaster', leftX, wy0 / 2, (wz0 + wz1) / 2, 0, 1.2);
box('Room_Walls', .12, 3.2 - wy1, wz1 - wz0, 'Plaster', leftX, (wy1 + 3.2) / 2, (wz0 + wz1) / 2, 0, 1.2);
// window frame, mullions (they cast the grid of light on the wall), sill
const wc = (wz0 + wz1) / 2, ww = wz1 - wz0, wh = wy1 - wy0;
box('Room_Window', .07, .055, ww, 'WalnutDark', leftX, wy0, wc); box('Room_Window', .07, .055, ww, 'WalnutDark', leftX, wy1, wc);
box('Room_Window', .07, wh, .055, 'WalnutDark', leftX, (wy0 + wy1) / 2, wz0); box('Room_Window', .07, wh, .055, 'WalnutDark', leftX, (wy0 + wy1) / 2, wz1);
box('Room_Window', .05, wh, .035, 'WalnutDark', leftX, (wy0 + wy1) / 2, wc);
for (const f of [.33, .66]) box('Room_Window', .05, .035, ww, 'WalnutDark', leftX, wy0 + wh * f, wc);
box('Room_Window', .26, .035, ww + .12, 'Walnut', leftX + .08, wy0 - .02, wc, 0, .6);
add('Room_Outside', new T.PlaneGeometry(3, 3), 'Outside', M4(leftX - .9, 1.7, wc, 0, Math.PI / 2, 0));
box('Room_Walls', 3.6, .09, .02, 'WalnutDark', 0, .045, backZ + .01, 0, .6); // skirting
box('Room_Walls', .02, .09, 5.6, 'WalnutDark', rightX - .01, .045, .25, 0, .6);
// linen rug under the desk lifts the floor value and adds a soft material between wood and wall
box('Room_Rug', 2.3, .008, 1.5, 'Linen', .05, .004, -1.72, 0, .5);

// Desk: larger and deeper than the concept (desk read small and flat); apron, drawer, tapered legs.
const dz = -1.9, dy = .76, DW = 1.9, DD = .86;
box('Desk', DW, .05, DD, 'Walnut', 0, dy, dz, 0, 1);
box('Desk', DW - .12, .11, .025, 'Walnut', 0, dy - .08, dz + DD / 2 - .05, 0, 1);
box('Desk', .025, .11, DD - .12, 'Walnut', -(DW / 2 - .06), dy - .08, dz, 0, 1);
box('Desk', .025, .11, DD - .12, 'Walnut', DW / 2 - .06, dy - .08, dz, 0, 1);
box('Desk', .5, .085, .012, 'WalnutDark', -.32, dy - .08, dz + DD / 2 - .035, 0, .5); // drawer fronts
box('Desk', .5, .085, .012, 'WalnutDark', .32, dy - .08, dz + DD / 2 - .035, 0, .5);
for (const x of [-.32, .32]) add('Desk_Brass', new T.CylinderGeometry(.006, .006, .02, 12), 'Brass', M4(x, dy - .08, dz + DD / 2 - .02, Math.PI / 2, 0, 0));
for (const [x, z] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) {
  const g = new T.CylinderGeometry(.026, .018, dy - .025, 4, 1); g.rotateY(Math.PI / 4);
  add('Desk', scaleUV(g, .4, 1), 'Walnut', M4(x * (DW / 2 - .07), (dy - .025) / 2, dz + z * (DD / 2 - .07)));
}

// Prints on the back wall: real Rijksmuseum impressions, unaltered (D-4).
function frame(material, aspect, wPrint, x, y) {
  const hPrint = wPrint / aspect, m = .075, fw = .024, W2 = wPrint + 2 * m + 2 * fw, H2 = hPrint + 2 * m + 2 * fw, z = backZ + .02;
  for (const [w, h, px, py] of [[W2, fw, 0, (H2 - fw) / 2], [W2, fw, 0, -(H2 - fw) / 2], [fw, H2, (W2 - fw) / 2, 0], [fw, H2, -(W2 - fw) / 2, 0]])
    box('Prints_Frames', w, h, .036, 'WalnutDark', x + px, y + py, z + .018, 0, .3);
  box('Prints_Frames', W2 - 2 * fw, H2 - 2 * fw, .01, 'Mount', x, y, z + .008);
  add('Prints_' + material, new T.PlaneGeometry(wPrint, hPrint), material, M4(x, y, z + .0135));
}
frame('PrintA', 1200 / 975, .56, -.46, 1.66);
frame('PrintB', 848 / 1200, .33, .34, 1.6);

// Desk objects
const top = dy + .025;
{ // magazine (hero), angled to camera
  const g = new T.BoxGeometry(.27, .008, .35); // group 2 = +y face
  const topFace = new T.PlaneGeometry(.27, .35); topFace.rotateX(-Math.PI / 2); topFace.translate(0, .0041, 0);
  const m = M4(.03, top + .004, dz + .2, 0, -.26, 0);
  add('Desk_Magazine', g, 'Paper', m.clone()); add('Desk_Magazine', topFace, 'Cover', m.clone());
  const under = new T.PlaneGeometry(.255, .335); under.rotateX(-Math.PI / 2);
  add('Desk_Magazine', under, 'Paper', M4(-.02, top + .0006, dz + .22, 0, -.12, 0)); // second issue beneath
}
function notebook(x, z, ry) {
  for (const s of [-1, 1]) {
    add('Desk_Notebook', boxW(.17, .012, .23, .3), 'PaperLaid', M4(x + Math.cos(ry) * s * .086, top + .009, z - Math.sin(ry) * s * .086, 0, ry, s * -.05));
    add('Desk_Notebook', boxW(.175, .004, .235, .3), 'Linen', M4(x + Math.cos(ry) * s * .087, top + .002, z - Math.sin(ry) * s * .087, 0, ry, s * -.05));
  }
}
notebook(-.36, dz - .02, .2);
{ // pencil
  const g = new T.CylinderGeometry(.0036, .0036, .18, 6); g.rotateZ(Math.PI / 2);
  add('Desk_Small', g, 'Graphite', M4(-.2, top + .004, dz + .08, 0, .55, 0));
}
// closed book stack, right
const stackCols = ['Carmine', 'Spines', 'Paper'];
for (let i = 0; i < 3; i++) box('Desk_Books', .2 - i * .012, .032, .27 - i * .016, i === 1 ? 'WalnutDark' : stackCols[i], .66, top + .016 + i * .033, dz - .2, .08 * i - .05, .3);
// tickets (kraft) and bookplates (paper)
for (let i = 0; i < 3; i++) box('Desk_Small', .11, .002, .048, 'Kraft', .36 + i * .038, top + .001 + i * .0022, dz + .24 - i * .02, .3 - i * .25, .2);
for (let i = 0; i < 2; i++) box('Desk_Small', .075, .002, .1, 'Paper', -.24 + i * .065, top + .001 + i * .002, dz + .27, -.4 + i * .5, .2);
{ // cup
  const g = new T.CylinderGeometry(.038, .033, .095, 32, 1, false); add('Desk_Small', g, 'Ceramic', M4(.86, top + .0475, dz + .06));
  const b = new T.CylinderGeometry(.0385, .0385, .018, 32, 1, true); add('Desk_Small', b, 'Carmine', M4(.86, top + .07, dz + .06));
}
// 20.2 still life (all procedural, no new sources): magnifier, record on a rack, postcard on a block, paper crane.
// Every part is the single 'Still' atlas material; swatch indices: 0 brass, 1 walnut, 2 sleeve, 3 paper, 4 crane red.
const stillAdd = (group, g, m, how) => add(group, Array.isArray(how) ? uvRect(g, how) : uvSwatch(g, how), 'Still', m);
const stillBox = (group, w, h, d, x, y, z, ry, rx, sw) => stillAdd(group, new T.BoxGeometry(w, h, d), M4(x, y, z, rx, ry, 0), sw);
{ // magnifier: brass ring (no glass pane: the open ring shows the desk through it) + walnut handle lying on the desk
  const cx = -.12, cz = -2.04, tilt = .26, yaw = .55, R = .043;
  const ring = new T.TorusGeometry(R, .0045, 5, 26); ring.rotateX(-Math.PI / 2 + tilt);
  stillAdd('Desk_Magnifier', ring, M4(cx, top + R * Math.sin(tilt) + .006, cz, 0, yaw, 0), 0);
  const handle = new T.CylinderGeometry(.0065, .0085, .115, 8); handle.rotateZ(Math.PI / 2); handle.translate(R + .062, 0, 0);
  stillAdd('Desk_Magnifier', handle, M4(cx, top + .0085, cz, 0, yaw, 0), 1);
  const collar = new T.CylinderGeometry(.0072, .0072, .012, 8); collar.rotateZ(Math.PI / 2); collar.translate(R + .009, 0, 0);
  stillAdd('Desk_Magnifier', collar, M4(cx, top + .0085, cz, 0, yaw, 0), 0);
}
{ // record: a small disc in front of its sleeve, both leaning on a walnut rack
  const x = -.2, z = -2.2, lean = .22, S = .15;
  stillBox('Desk_Vinyl', .21, .012, .07, x, top + .006, z, 0, 0, 1);
  stillBox('Desk_Vinyl', .21, .15, .008, x, top + .012 + .075 * Math.cos(lean), z - .043 - .075 * Math.sin(lean) * .6, 0, -lean, 1);
  stillBox('Desk_Vinyl', .21, .012, .008, x, top + .018, z + .028, 0, 0, 1);
  const L = M4(x - .015, top + .012 + .081 * Math.cos(lean), z - .017 - .081 * Math.sin(lean) * .6, -lean, 0, 0);
  stillAdd('Desk_Vinyl', new T.BoxGeometry(S, S, .003), L.clone(), 2);
  stillAdd('Desk_Vinyl', new T.BoxGeometry(.085, .034, .0035), L.clone().multiply(M4(0, .03, 0)), 3);
  const disc = new T.CylinderGeometry(.074, .074, .0016, 36); disc.rotateX(Math.PI / 2);
  stillAdd('Desk_Vinyl', disc, L.clone().multiply(M4(.062, -.004, .0042)), STILL.vinyl);
}
{ // postcard standing in a small walnut block
  const x = .2, z = -2.14, lean = .17;
  stillBox('Desk_Postcard', .062, .012, .026, x, top + .006, z, .12, 0, 1);
  const P = M4(x, top + .012 + .05 * Math.cos(lean), z - .004 - .05 * Math.sin(lean), -lean, .12, 0);
  stillAdd('Desk_Postcard', new T.BoxGeometry(.148, .1, .002), P.clone(), 3);
  stillAdd('Desk_Postcard', new T.PlaneGeometry(.144, .096), P.clone().multiply(M4(0, 0, .00115)), STILL.postcard);
  stillBox('Desk_Postcard', .062, .007, .007, x, top + .0155, z + .012, .12, 0, 1);
}
{ // paper crane: 8 body faces, two raised wings, neck and head, tail (folded paper, two-sided)
  const v = (a, b, c) => [a, b, c], tris = [];
  const F = [.03, .012, 0], B = [-.03, .012, 0], U = [0, .028, 0], D = [0, .003, 0], Lf = [0, .012, .017], Rt = [0, .012, -.017];
  for (const S of [Lf, Rt]) { tris.push(v(F, U, S), v(F, S, D), v(B, S, U), v(B, D, S)); }
  for (const s of [-1, 1]) tris.push(v([-.012, .026, 0], [.014, .026, 0], [-.004, .054, s * .056]));
  tris.push(v([.022, .013, -.004], [.022, .013, .004], [.05, .043, 0]), v([.05, .043, 0], [.05, .039, 0], [.064, .041, 0]));
  tris.push(v([-.026, .013, -.004], [-.026, .013, .004], [-.058, .036, 0]));
  const pos = [], uvs = [];
  for (const t of tris) for (const p of t) { pos.push(...p); uvs.push(0, 0); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uvs, 2));
  g.computeVertexNormals();
  stillAdd('Desk_Crane', g, M4(.3, top, dz + .15, 0, -.55, 0, [1.2, 1.2, 1.2]), 4);
}

// Lamp: brass base and stem, pleated linen shade, warm bulb
const lampX = .48, lampZ = dz - .14;
add('Lamp_Brass', new T.CylinderGeometry(.085, .095, .022, 48), 'Brass', M4(lampX, top + .011, lampZ));
add('Lamp_Brass', new T.CylinderGeometry(.009, .009, .48, 16), 'Brass', M4(lampX, top + .25, lampZ));
{
  const g = new T.CylinderGeometry(.085, .19, .19, 120, 1, true), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), a = Math.atan2(z, x), k = 1 + .03 * Math.abs(Math.sin(a * 30)); p.setX(i, x * k); p.setZ(i, z * k); }
  g.computeVertexNormals(); add('Lamp_Shade', g, 'Shade', M4(lampX, top + .5, lampZ));
  add('Lamp_Bulb', new T.SphereGeometry(.03, 16, 12), 'Bulb', M4(lampX, top + .45, lampZ));
}

// Foreground bookcase: we look through the gap where books were taken out. Rendered on its own layer
// and defocused at runtime. Gap is wide enough for a portrait opening (phone read too narrow).
const shelfZ = -.82, SW = 2.6, SD = .27;
const gapL = -.2, gapR = .24;
for (const ly of [.4, .86, 1.48, 1.98]) box('FG_Shelf', SW, .03, SD, 'ShelfWood', 0, ly, shelfZ, 0, .8);
for (const ux of [-SW / 2, SW / 2]) box('FG_Shelf', .03, 2.5, SD, 'ShelfWood', ux, 1.25, shelfZ, 0, .8);
// open-backed: a room-divider bookcase, so the gap shows the room
{
  const r = rnd(31);
  // Books flanking the gap are separate nodes so a pose can slide them (portrait narrows the slot in metres
  // but widens it on screen). Everything else is one batched node.
  function book(x, ly, bw, bh, lean, col, dz0) {
    const group = ly !== .86 ? 'FG_Books' : x < gapL && x > gapL - .3 ? 'FG_GapL' : x >= gapR && x < gapR + .3 ? 'FG_GapR' : 'FG_Books';
    const g = new T.BoxGeometry(bw, bh, .17 + r() * .04), uv = g.attributes.uv;
    const c0 = col / 16, c1 = (col + 1) / 16, pg = [15 / 16, 1];
    for (let f = 0; f < 6; f++) for (let i = f * 4; i < f * 4 + 4; i++) {
      const u = uv.getX(i), v = uv.getY(i);
      if (f === 4) uv.setXY(i, c0 + u * (c1 - c0), .25 + v * .75); // spine faces +z (camera)
      else if (f < 2) uv.setXY(i, c0 + u * (c1 - c0), v * .25);   // cloth covers
      else uv.setXY(i, pg[0] + u * (pg[1] - pg[0]), v);            // page block
    }
    const m = M4(x + bw / 2 - (lean ? Math.sin(lean) * bh / 2 : 0), ly + .015 + bh / 2, shelfZ + .02 - dz0, 0, 0, lean);
    add(group, g, 'FgSpines', m);
  }
  for (const ly of [.4, .86, 1.48]) {
    let x = -SW / 2 + .03;
    while (x < SW / 2 - .05) {
      const bw = .02 + r() * .034, bh = (ly === .86 ? .27 : .25) + r() * .17;
      if (ly === .86 && x + bw > gapL && x < gapR) { x = gapR; continue; }
      const col = (r() * 15) | 0, edge = ly === .86 && Math.abs(x - gapR) < 1e-6;
      const lean = edge ? -.2 : (r() < .06 ? (r() - .5) * .14 : 0);
      book(x, ly, bw, bh, lean, col, r() * .035);
      x += bw + .002;
    }
  }
}

// ---------- write GLB ----------
const json = {asset: {version: '2.0', generator: 'v18 build-study-c.mjs'}, scene: 0, scenes: [{name: 'StudyC', nodes: []}],
  nodes: [], meshes: [], materials: [], textures: [], images: [], samplers: [
    {magFilter: 9729, minFilter: 9987, wrapS: 10497, wrapT: 10497},
    {magFilter: 9729, minFilter: 9987, wrapS: 33071, wrapT: 33071}],
  accessors: [], bufferViews: [], buffers: [],
  extensionsUsed: ['EXT_texture_webp', 'KHR_materials_unlit', 'KHR_materials_emissive_strength'],
  extensionsRequired: ['EXT_texture_webp']};
const chunks = []; let offset = 0;
function pushBytes(buf, target) {
  const pad = (4 - (offset % 4)) % 4; if (pad) { chunks.push(Buffer.alloc(pad)); offset += pad; }
  const view = {buffer: 0, byteOffset: offset, byteLength: buf.byteLength}; if (target) view.target = target;
  chunks.push(Buffer.from(buf.buffer, buf.byteOffset, buf.byteLength)); offset += buf.byteLength;
  json.bufferViews.push(view); return json.bufferViews.length - 1;
}
function accessor(array, type, componentType, target, minmax) {
  const view = pushBytes(array, target), n = {SCALAR: 1, VEC2: 2, VEC3: 3}[type];
  const a = {bufferView: view, componentType, count: array.length / n, type};
  if (minmax) { a.min = [Infinity, Infinity, Infinity]; a.max = [-Infinity, -Infinity, -Infinity];
    for (let i = 0; i < array.length; i += 3) for (let k = 0; k < 3; k++) { a.min[k] = Math.min(a.min[k], array[i + k]); a.max[k] = Math.max(a.max[k], array[i + k]); } }
  json.accessors.push(a); return json.accessors.length - 1;
}
const texIndex = new Map(), mapFiles = [];
async function textureFor(name, clamp) {
  const key = name + (clamp ? ':c' : '');
  if (texIndex.has(key)) return texIndex.get(key);
  const src = TEX[name]; let image;
  if (src.uri) image = {uri: src.uri, mimeType: 'image/webp', name};
  else {
    const buf = await webp(src.img(), name === 'spines' || name === 'cover' ? 86 : 80);
    mapFiles.push([name, buf]);
    image = {bufferView: pushBytes(new Uint8Array(buf)), mimeType: 'image/webp', name};
  }
  json.images.push(image);
  json.textures.push({sampler: clamp ? 1 : 0, extensions: {EXT_texture_webp: {source: json.images.length - 1}}});
  const index = json.textures.length - 1; texIndex.set(key, index); return index;
}
const matIndex = new Map();
async function materialFor(name) {
  if (matIndex.has(name)) return matIndex.get(name);
  const m = mats[name], def = {name, pbrMetallicRoughness: {baseColorFactor: linHex(m.color), metallicFactor: m.metal ?? 0, roughnessFactor: m.roughness ?? 1}};
  if (m.map) def.pbrMetallicRoughness.baseColorTexture = {index: await textureFor(m.map, m.clamp)};
  if (m.normal) def.normalTexture = {index: await textureFor(m.normal), scale: 1};
  if (m.emissive) { def.emissiveFactor = linHex(m.emissive).slice(0, 3); def.extensions = {KHR_materials_emissive_strength: {emissiveStrength: m.emissiveStrength}}; }
  if (m.alpha != null) { def.pbrMetallicRoughness.baseColorFactor[3] = m.alpha; def.alphaMode = 'BLEND'; }
  if (m.double) def.doubleSided = true;
  if (m.unlit) def.extensions = {...def.extensions, KHR_materials_unlit: {}};
  json.materials.push(def); matIndex.set(name, json.materials.length - 1); return json.materials.length - 1;
}
let triangles = 0;
for (const [name, parts] of groups) {
  const byMat = new Map();
  for (const p of parts) { const g = p.geometry.index ? p.geometry : p.geometry; for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'uv'].includes(k)) g.deleteAttribute(k); g.clearGroups();
    if (!g.index) g.setIndex([...Array(g.attributes.position.count).keys()]);
    (byMat.get(p.material) ?? byMat.set(p.material, []).get(p.material)).push(g); }
  const primitives = [];
  for (const [material, list] of byMat) {
    const g = mergeGeometries(list, false);
    const uv = g.attributes.uv.array.slice(); for (let i = 1; i < uv.length; i += 2) uv[i] = 1 - uv[i];
    const count = g.attributes.position.count, idx = g.index.array;
    const indices = count < 65536 ? new Uint16Array(idx) : new Uint32Array(idx);
    triangles += indices.length / 3;
    primitives.push({attributes: {
      POSITION: accessor(new Float32Array(g.attributes.position.array), 'VEC3', 5126, 34962, true),
      NORMAL: accessor(new Float32Array(g.attributes.normal.array), 'VEC3', 5126, 34962),
      TEXCOORD_0: accessor(new Float32Array(uv), 'VEC2', 5126, 34962)},
      indices: accessor(indices, 'SCALAR', count < 65536 ? 5123 : 5125, 34963), material: await materialFor(material)});
  }
  json.meshes.push({name, primitives});
  json.nodes.push({name, mesh: json.meshes.length - 1});
  json.scenes[0].nodes.push(json.nodes.length - 1);
}
const bin = Buffer.concat(chunks); const binPad = Buffer.alloc((4 - bin.length % 4) % 4);
json.buffers.push({byteLength: bin.length + binPad.length});
let js = Buffer.from(JSON.stringify(json)); js = Buffer.concat([js, Buffer.alloc((4 - js.length % 4) % 4, 0x20)]);
const header = Buffer.alloc(12); header.writeUInt32LE(0x46546C67, 0); header.writeUInt32LE(2, 4);
const total = 12 + 8 + js.length + 8 + bin.length + binPad.length; header.writeUInt32LE(total, 8);
const ch = (len, type) => { const b = Buffer.alloc(8); b.writeUInt32LE(len, 0); b.writeUInt32LE(type, 4); return b; };
await mkdir(out, {recursive: true});
const glb = Buffer.concat([header, ch(js.length, 0x4E4F534A), js, ch(bin.length + binPad.length, 0x004E4942), bin, binPad]);
if (rawFile) await writeFile(rawFile, glb); else await writeFile(new URL('study-c.glb', out), glb);
if (mapsDir) { await mkdir(mapsDir, {recursive: true}); for (const [n, b] of mapFiles) await writeFile(`${mapsDir}/${n}.webp`, b); }
console.log(JSON.stringify({glbBytes: glb.length, triangles, meshes: json.meshes.length, materials: json.materials.length,
  embeddedMaps: Object.fromEntries(mapFiles.map(([n, b]) => [n, b.length])), externalMaps: json.images.filter(i => i.uri).map(i => i.uri)}, null, 1));
