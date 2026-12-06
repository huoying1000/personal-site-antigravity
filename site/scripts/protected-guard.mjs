import { createHash } from 'node:crypto';
import { lstatSync, readFileSync, readdirSync, realpathSync } from 'node:fs';

const people = 'site/public/people/';
const content = new Set([
  'site/src/content.json',
  'site/src/content-pieces.json',
  'site/src/public-content.json',
  'site/src/scene/a31-public-ties.json',
]);
const defaultRoot = new URL('../../', import.meta.url);
const hash = (algorithm, bytes) => createHash(algorithm).update(bytes).digest('hex');
const allowed = path => content.has(path) ||
  /^site\/public\/people\/(index|人物\d{3})\.json$/u.test(path);

export function checkProtected(repoRoot = defaultRoot) {
  const file = path => repoRoot instanceof URL
    ? new URL(path, repoRoot)
    : `${repoRoot}/${path}`;
  const mismatches = [];
  const record = (path, expected, actual) => mismatches.push({ path, expected, actual });
  const read = path => readFileSync(file(path), 'utf8');
  let total = null;
  let count = 0;
  try {
    const loadRows = (path, pattern) => {
      const rows = new Map();
      for (const line of read(path).split('\n')) {
        if (!line || line.startsWith('#')) continue;
        const match = pattern.exec(line);
        if (!match || !allowed(match[2]) || rows.has(match[2])) {
          record(path, '唯一、有效的受保护路径与散列', line);
          continue;
        }
        rows.set(match[2], match[1]);
      }
      return rows;
    };
    const blobs = loadRows('tools/protected-160.blobs', /^([a-f0-9]{40}) (.+)$/u);
    const digests = loadRows('tools/protected-160.sha256', /^([a-f0-9]{64})  (.+)$/u);
    const ledger = read('tools/protected-160.sha256');
    const declared = /^# total ([a-f0-9]{64})$/mu.exec(ledger)?.[1];
    total = hash('sha256', [...digests].map(([path, sha]) => `${sha}  ${path}\n`).join(''));
    if (total !== declared) record('tools/protected-160.sha256', declared ?? '总散列', total);
    for (const path of new Set([...content, ...blobs.keys(), ...digests.keys()])) {
      if (!blobs.has(path) || !digests.has(path)) {
        record(path, '两份清单同时包含该文件', '清单缺项');
        continue;
      }
      let bytes;
      try {
        if (!lstatSync(file(path)).isFile()) throw new Error('不是普通文件');
        bytes = readFileSync(file(path));
      } catch (error) {
        record(path, blobs.get(path), error.code ?? error.message);
        continue;
      }
      const gitBlob = createHash('sha1').update(`blob ${bytes.length}\0`).update(bytes).digest('hex');
      const digest = hash('sha256', bytes);
      if (gitBlob !== blobs.get(path)) record(path, blobs.get(path), gitBlob);
      else if (digest !== digests.get(path)) record(path, digests.get(path), digest);
      else count++;
    }
    for (const name of readdirSync(file(people))) {
      if (!blobs.has(people + name)) record(people + name, '目录中无额外文件', '存在');
    }
    if (blobs.size !== 160) record('tools/protected-160.blobs', 160, blobs.size);
  } catch (error) {
    record(error.path ?? 'protected-guard', '可读取本地基线', error.code ?? error.message);
  }
  return { ok: count === 160 && !mismatches.length, count, total, mismatches };
}

if (process.argv[1] && realpathSync(process.argv[1]) === realpathSync(new URL(import.meta.url))) {
  const result = checkProtected();
  if (process.argv.includes('--json')) {
    console.log(JSON.stringify({
      protected160: `${result.count}/160`, total: result.total, mismatches: result.mismatches,
    }));
  } else if (result.ok) {
    console.log(`[protected-guard] 160/160 OK ${result.total.slice(0, 12)}`);
  } else {
    for (const { path, expected, actual } of result.mismatches) {
      console.error(`[protected-guard] ${path} 期望 ${expected}，实际 ${actual}`);
    }
  }
  if (!result.ok) process.exitCode = 3;
}
