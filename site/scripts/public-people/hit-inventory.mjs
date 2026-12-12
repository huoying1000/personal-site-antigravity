import { createHash, createHmac } from 'node:crypto';
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { scanDist } from './scan.mjs';

// Only the two chunks in the accepted artifact have hash-independent identities.
// A similarly named public asset that isn't the manifest's chunk keeps its exact path.
function logicalChunks(dist) {
  const path = join(dist, '.vite', 'manifest.json');
  const chunks = new Map();
  if (!existsSync(path)) return chunks;
  const manifest = Object.entries(JSON.parse(readFileSync(path, 'utf8')));
  for (const name of ['content-site', 'ContentLayer']) {
    const rows = manifest.filter(([, row]) => row.name === name);
    if (rows.length !== 1) continue;
    const [[key, { file }]] = rows;
    if (!new RegExp('^assets/' + name + '-[A-Za-z0-9_-]{8}\\.js$').test(file)) continue;
    if (key !== (name === 'ContentLayer' ? 'src/ContentLayer.jsx' : '_' + file.slice('assets/'.length))) continue;
    chunks.set(file, 'chunk:' + name);
  }
  return chunks;
}

// Build-side only. A short Han window could be guessed from a plain hash. Key the
// identifiers with the protected, normalized corpus. No key or words are persisted.
// Changing that corpus invalidates existing identities until independently reviewed.
export function scanInventory(lexicon, dist) {
  const key = createHash('sha256').update('public-people/inventory/v1\0')
    .update(JSON.stringify([...lexicon.grams].sort())).digest();
  const chunks = logicalChunks(dist);
  const inventory = Object.create(null);
  const scan = scanDist(lexicon, dist, (path, rule, fragment) => {
    const artifact = chunks.get(path) ?? 'file:' + path;
    const id = createHmac('sha256', key).update(rule).update('\0').update(fragment).digest('hex');
    const counts = inventory[artifact] ??= Object.create(null);
    counts[id] = (counts[id] ?? 0) + 1;
  });
  return { scan, inventory };
}

export function addedOccurrences(accepted, current) {
  let added = 0;
  for (const [artifact, identities] of Object.entries(current)) {
    for (const [id, count] of Object.entries(identities)) {
      added += Math.max(0, count - (accepted[artifact]?.[id] ?? 0));
    }
  }
  return added;
}
