// V18 20.1a · reproducible export of public/v18/study-c/study-c.glb
//   node scripts/export-study-c.mjs [--maps <dir>]
// 1. scripts/build-study-c.mjs --raw  → uncompressed GLB (deterministic, ~1 s)
// 2. ../tools/blender/pack_v17_geometry.mjs (existing meshopt packer, meshoptimizer 0.22.0 from package.json)
//    → public/v18/study-c/study-c.glb with EXT_meshopt_compression; node, mesh and material indices untouched
// 3. verifies with the runtime path: three GLTFLoader + MeshoptDecoder (same pairing as src/realms/temp/realm-model.mjs)
//    — node names FG_*, Lamp_*, Room_Outside kept, every accessor equals the uncompressed source — and prints sizes.
import {execFileSync} from 'node:child_process';
import {readFileSync, statSync, mkdtempSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {fileURLToPath} from 'node:url';
import {gzipSync} from 'node:zlib';
import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';

const here = p => fileURLToPath(new URL(p, import.meta.url));
const pass = process.argv.slice(2);
const raw = mkdtempSync(tmpdir() + '/study-c-export-').replaceAll('\\', '/') + '/study-c.raw.glb', packed = here('../public/v18/study-c/study-c.glb');
execFileSync('node', [here('build-study-c.mjs'), '--raw', raw, ...pass], {stdio: 'inherit'});
execFileSync('node', [here('../../tools/blender/pack_v17_geometry.mjs'), raw, packed], {stdio: 'inherit'});

const parse = async file => {
  const buf = readFileSync(file);
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  // webp textures cannot decode in node; the geometry and node tree are what the packer touches.
  loader.register(() => ({name: 'EXT_texture_webp', loadTexture: async () => new T.Texture()}));
  loader.setPath('x/');
  const manager = loader.manager; manager.setURLModifier(() => 'data:image/webp;base64,');
  return loader.parseAsync(buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength), '');
};
const geometry = gltf => { const out = []; gltf.scene.traverse(n => { if (n.isMesh) out.push([n.name, n.geometry]); });
  return out; };
const names = gltf => { const out = []; gltf.scene.traverse(n => out.push(n.name)); return out; };
globalThis.createImageBitmap ??= async () => ({width: 1, height: 1, close() {}});
const [a, b] = [await parse(raw), await parse(packed)];
const ga = geometry(a), gb = geometry(b);
let mismatches = 0;
if (names(a).join() !== names(b).join()) { console.error('node tree differs'); mismatches++; }
for (let i = 0; i < ga.length; i++) for (const k of ['position', 'normal', 'uv']) {
  const x = ga[i][1].attributes[k].array, y = gb[i][1].attributes[k].array;
  if (x.length !== y.length || x.some((v, j) => v !== y[j])) mismatches++;
  }
for (let i = 0; i < ga.length; i++) { const x = ga[i][1].index.array, y = gb[i][1].index.array;
  if (x.length !== y.length || x.some((v, j) => v !== y[j])) mismatches++; }
const required = ['FG_Shelf', 'FG_Books', 'FG_GapL', 'FG_GapR', 'Lamp_Shade', 'Lamp_Bulb', 'Room_Outside'];
const have = new Set(names(b)), missing = required.filter(n => ![...have].some(h => h.startsWith(n)));
const size = f => statSync(f).size;
console.log(JSON.stringify({rawBytes: size(raw), packedBytes: size(packed), saved: size(raw) - size(packed),
  packedGzipBytes: gzipSync(readFileSync(packed), {level: 9}).length, meshes: gb.length, mismatches, missingNodes: missing,
  meshoptDecoder: 'three/addons/libs/meshopt_decoder.module.js', encoder: 'meshoptimizer@' + JSON.parse(readFileSync(here('../node_modules/meshoptimizer/package.json'))).version}, null, 1));
if (mismatches || missing.length) process.exit(1);
