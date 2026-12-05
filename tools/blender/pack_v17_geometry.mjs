// Repack the baked GLB without changing its node, material or accessor indices.
import { readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { strict as assert } from 'node:assert';
const require = createRequire(new URL('../../site/package.json', import.meta.url));
const { MeshoptEncoder, MeshoptDecoder } = require('meshoptimizer');
await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready]);

const [source, target, webpPath] = process.argv.slice(2);
const file = readFileSync(source);
const jsonSize = file.readUInt32LE(12);
const doc = JSON.parse(file.subarray(20, 20 + jsonSize));
const bin = file.subarray(28 + jsonSize);
const ext = 'EXT_meshopt_compression';
assert(!doc.extensionsUsed?.includes(ext), 'Use the original uncompressed bake');
assert.equal(doc.buffers.length, 1);
const parts = [], stored = new Map();
let packed = 0, fallback = 0;
const pad = n => (4 - n % 4) % 4;
function append(bytes) {
  const key = bytes.toString('base64');
  if (stored.has(key)) return stored.get(key);
  const offset = packed;
  const padding = pad(bytes.length);
  parts.push(bytes, Buffer.alloc(padding));
  packed += bytes.length + padding;
  stored.set(key, offset);
  return offset;
}
const accessors = new Map(doc.accessors.map(a => [a.bufferView, a]));
for (const [i, view] of doc.bufferViews.entries()) {
  const offset = view.byteOffset ?? 0;
  const raw = bin.subarray(offset, offset + view.byteLength);
  const acc = accessors.get(i);
  if (!acc) {
    const image = doc.images.find(im => im.bufferView === i);
    let content = raw;
    if (image?.mimeType === 'image/png' && webpPath) {
      content = readFileSync(webpPath);
      image.mimeType = 'image/webp';
      const index = doc.images.indexOf(image);
      for (const texture of doc.textures.filter(t => t.source === index)) {
        (texture.extensions ??= {}).EXT_texture_webp = {source:index};
        delete texture.source;
      }
      for (const list of ['extensionsUsed','extensionsRequired']) {
        if (!(doc[list] ??= []).includes('EXT_texture_webp')) doc[list].push('EXT_texture_webp');
      }
    }
    view.byteOffset = append(content);
    view.byteLength = content.length;
    continue;
  }
  const mode = view.target === 34963 ? 'INDICES' : 'ATTRIBUTES';
  const stride = raw.length / acc.count;
  assert(Number.isInteger(stride) && !acc.byteOffset);
  const encoded = Buffer.from(MeshoptEncoder.encodeGltfBuffer(raw, acc.count, stride, mode));
  const decoded = Buffer.alloc(raw.length);
  MeshoptDecoder.decodeGltfBuffer(decoded, acc.count, stride, encoded, mode);
  assert(raw.equals(decoded), 'Accessor round trip failed for view ' + i);
  const byteOffset = append(encoded);
  view.extensions = {...view.extensions, [ext]:{buffer:0, byteOffset, byteLength:encoded.length,
    byteStride:stride, count:acc.count, mode}};
  view.buffer = 1;
  view.byteOffset = fallback;
  fallback += raw.length + pad(raw.length);
}
doc.buffers = [{byteLength:packed}, {byteLength:fallback,extensions:{[ext]:{fallback:true}}}];
for (const list of ['extensionsUsed','extensionsRequired']) (doc[list] ??= []).push(ext);
const json = Buffer.from(JSON.stringify(doc));
const length = json.length + pad(json.length);
const header = Buffer.alloc(20), binHeader = Buffer.alloc(8);
header.write('glTF'); header.writeUInt32LE(2,4); header.writeUInt32LE(28 + length + packed,8);
header.writeUInt32LE(length,12); header.write('JSON',16);
binHeader.writeUInt32LE(packed); binHeader.write('BIN',4);
writeFileSync(target, Buffer.concat([header,json,Buffer.alloc(pad(json.length),32),binHeader,...parts]));
