import { createHash } from 'node:crypto';
import { readFileSync, readdirSync, unlinkSync } from 'node:fs';
import { join } from 'node:path';
import { gzipSync, gunzipSync } from 'node:zlib';
import { SPACES } from '../../src/space-routes.js';
import { deriveImage, imagePath, widths } from './images.mjs';
import { projectPerson } from '../public-people/whitelist.mjs';

const sha = data => createHash('sha256').update(data).digest('hex');
const readJson = file => JSON.parse(readFileSync(file, 'utf8'));
const normal = s => s.normalize('NFC').replace(/\s+/gu, ' ').trim();
const prefix = (s, n) => Array.from(s).slice(0, n).join('');
const byText = (a, b) => (a > b) - (a < b);
const kinds = { volume: 'vol', artifact: 'art', lighttable: 'lt', ephemera: 'eph' };
const locations = { vol: ['shelf', 'shelf-list'], art: ['vitrine', 'vitrine-list'],
  lt: ['lighttable', 'lighttable-program'], eph: ['ephemera', 'ephemera-list'] };

function encode(value) {
  if (Array.isArray(value)) return '[' + value.map(item => encode(item) ?? 'null').join(',') + ']';
  if (value && typeof value === 'object') {
    const properties = Object.keys(value).sort().filter(key => value[key] !== undefined);
    return '{' + properties.map(key => JSON.stringify(key) + ':' + encode(value[key])).join(',') + '}';
  }
  return JSON.stringify(value);
}

export const jsonBytes = data => Buffer.from(encode(data) + '\n');

function optional(file) {
  try { return readFileSync(file); }
  catch (error) { if (error.code !== 'ENOENT') throw error; return null; }
}

function getFiles(dir, prefix = '') {
  try {
    return readdirSync(dir, { withFileTypes: true }).flatMap(entry => {
      const name = prefix + entry.name;
      if (entry.isDirectory()) return getFiles(join(dir, entry.name), name + '/');
      return [name];
    });
  } catch (error) {
    if (error.code !== 'ENOENT') throw error;
    return [];
  }
}

function packageText({ key, data }) {
  if (key === 'volume') return data.pages.map(page => page.body);
  if (key === 'artifact') return [data.role, data.note];
  return [data.programNote, data.text];
}

function makeSearch(repo, entries, err, corpusFile) {
  const content = readJson(join(repo, 'site/src/content.json'));
  const pieces = readJson(join(repo, 'site/src/content-pieces.json'));
  const publicContent = readJson(join(repo, 'site/src/public-content.json'));
  const peopleDir = join(repo, 'site/public/people');
  const people = readdirSync(peopleDir).filter(name => /^人物\d+\.json$/u.test(name)).sort().map(name => readJson(join(peopleDir, name)));
  const lines = gunzipSync(readFileSync(corpusFile), { maxOutputLength: 16_000_000 }).toString('utf8').split('\n');
  const header = lines.shift();
  lines.pop();
  const headerMatch = /^# V17 ZIP SHA-256 ab528078fe0e01af131e08635d151fbffbe4d64dd48e2dd8c1546f15493edc4e lines=(\d+)$/.exec(header);
  if (Number(headerMatch?.[1]) !== lines.length) throw err(7, 6, corpusFile, '', '冻结语料头或行数不符', '重建并核对 V17 公开语料');
  const exact = new Set(lines);
  const docs = [];
  let testedSegments = 0;
  function add(kind, key, title, parts, route, focusKey, check = true) {
    const id = check ? kind + ':' + key : key;
    const segments = parts.filter(value => typeof value === 'string').map(normal).filter(Boolean);
    if (check) {
      for (const segment of segments) {
        const candidate = prefix(segment, 160);
        testedSegments++;
        if (!exact.has(candidate) && !lines.some(line => line.includes(candidate))) {
          throw err(7, 6, id, '', '公开语料未命中「' + prefix(candidate, 20) + '」', '核对 V17 公开语料及检索映射');
        }
      }
    }
    docs.push({ id, kind, title, text: prefix(segments.join(' · '), 160), route, focusKey });
  }
  const publicIds = new Set(publicContent.cards.map(card => card.id));
  const storyIds = new Set(content.stories.map(story => story.id));
  for (const s of content.stories) {
    if (publicIds.has(s.id)) add('story', s.id, s.title, [s.body, s.label], '#story=' + s.id, 'reader-article');
  }
  for (const p of pieces) add('piece', p.piece_id, p.title, [p.one_line, p.body], '#/content/' + p.piece_id, 'magazine-index');
  add('public', 'intro', publicContent.display_name, [publicContent.intro], '#cover', 'study-objects');
  for (const card of publicContent.cards) {
    if (storyIds.has(card.id)) continue;
    const story = Object.keys(content.contextMap).sort().find(id => content.contextMap[id].includes(card.id));
    add('public', card.id, card.title, [card.body], story ? '#story=' + story : '#cover', story ? 'reader-article' : 'study-objects');
  }
  // Person rows carry exactly the six public person fields (whitelist.mjs) inside `person`; id/kind/route/focusKey are the container.
  // No title/text copy of a person field, no top, no span, no counts.
  for (const p of people) {
    docs.push({ id: 'person:' + p.alias, kind: 'person', route: '#/people/' + p.alias, focusKey: 'dossier', person: projectPerson(p) });
  }
  for (const entry of entries) {
    const kind = kinds[entry.key];
    if (!kind) continue;
    const [route, focus] = locations[kind];
    const { id, title } = entry.data;
    add(kind, id, title, packageText(entry), '#/' + route + (kind === 'eph' ? '' : '/' + id), focus, false);
  }
  const order = ['story', 'piece', 'public', 'person'];
  const rank = kind => order.includes(kind) ? order.indexOf(kind) : order.length;
  docs.sort((a, b) => rank(a.kind) - rank(b.kind) || byText(a.id, b.id));
  if (docs.length > 1500) throw err(7, 5, 'search-index.v1.json', '', '检索超过 1,500 条', '减少内容包条目');
  const index = { schema: 'v18/search-index@1', docs };
  const truncated = new Set();
  let zipped = gzipSync(jsonBytes(index)).length;
  for (const group of [d => !order.includes(d.kind), d => d.kind === 'person',
    d => ['piece', 'public'].includes(d.kind), d => d.kind === 'story']) {
    if (zipped <= 250_000) break;
    for (const limit of [120, 80, 40]) {
      for (const doc of docs.filter(group).filter(item => typeof item.text === 'string')) {
        const text = prefix(doc.text, limit);
        if (text !== doc.text) truncated.add(doc.id);
        doc.text = text;
      }
      zipped = gzipSync(jsonBytes(index)).length;
      if (zipped <= 250_000) break;
    }
  }
  if (zipped > 250_000) throw err(7, 5, 'search-index.v1.json', '', '索引 gzip 超出 250 kB', '减少内容条目');
  return { index, stats: { searchDocs: docs.length, searchGzipBytes: zipped, privacySegments: testedSegments,
    searchTruncated: truncated.size } };
}

function summary(entry, details) {
  const { key } = entry;
  const { id, title, date, order, refs = {} } = details;
  const base = { id, title, date, order, refs };
  if (key === 'volume') return { ...base, order: details.shelf.order ?? order,
    bay: details.shelf.bay, thicknessMm: Math.max(8, Math.min(46, Math.round(8 + details.pages.length * 0.35))),
    spine: details.spine, pages: details.pages.length };
  if (key === 'artifact') {
    const { kind, status, role, note, links, materials } = details;
    return { ...base, kind, status, role, note, links, materials };
  }
  if (key === 'lighttable') return { ...base, programNote: details.programNote, count: details.items.length,
    hasVideo: entry.media.some(media => media.isVideo) };
  const { kind, medium, text, credit } = details;
  return { ...base, kind, medium, text, credit };
}

const collections = { volume: 'volumes', artifact: 'artifacts', lighttable: 'lighttable', ephemera: 'ephemera' };

export async function planOutputs({ repo, dir, entries, check, guard, validate, err, corpusFile }) {
  const files = new Map();
  const desired = new Set();
  const writeJson = (name, value) => { desired.add(name); files.set(name, jsonBytes(value)); };
  const previous = optional(join(dir, 'derive.v1.json'));
  let cache = {};
  try { if (previous) cache = JSON.parse(previous.toString('utf8')); }
  catch { if (check) throw err(10, 7, 'derive.v1.json', '', '图片缓存不可读', '运行 npm run pack:sync'); }
  const active = Object.create(null);
  const manifest = { schema: 'v18/pack-manifest@1', protectedSha: guard.total,
    volumes: [], artifacts: [], lighttable: [], ephemera: [], postcards: { count: 0 },
    now: { updated: '', stale: true } };
  const dated = [];
  const seenImages = new Map();
  let maxImage1600Bytes = 0;
  for (const entry of entries) {
    const { key, data } = entry;
    if (key === 'now') {
      manifest.now = { updated: data.updated, stale: !data.items.length };
      writeJson('data/now.v1.json', data);
    } else if (key === 'postcards') {
      manifest.postcards.count = data.items.length;
      writeJson('data/postcards.v1.json', data);
    }
    if (!collections[key]) continue;
    const patches = new Map();
    const replace = new Map();
    let cover;
    for (const media of entry.media.filter(item => !item.isVideo)) {
      const src = imagePath(data.id, media.value.file);
      const known = seenImages.get(src);
      if (known && known !== media.source) throw err(5, 5, entry.path, media.at, '派生图片文件名冲突', '为两张图使用不同的基本文件名');
      seenImages.set(src, media.source);
      const bytes = readFileSync(media.source);
      const hash = sha(bytes);
      const names = widths.map(w => src + '-' + w + '.webp');
      const old = active[hash] ?? cache[hash];
      const blobs = names.map(name => files.get(name) ?? optional(join(dir, name)));
      const hit = old?.out && blobs.every((blob, i) => blob && sha(blob) === old.out[widths[i]]);
      let picked = old;
      let largest = blobs[2]?.length ?? 0;
      if (!hit) {
        if (check) throw err(10, 7, media.source, '', '缺少散列相符的派生图或缓存', '运行 npm run pack:sync');
        try {
          const { outputs, ...info } = replace.get(hash) ?? await deriveImage(bytes);
          replace.set(hash, { outputs, ...info });
          picked = { ...info, out: Object.fromEntries(widths.map((w, i) => [w, sha(outputs[i])])) };
          names.forEach((name, i) => files.set(name, outputs[i]));
          largest = outputs[2].length;
        } catch (error) {
          throw err(5, 5, media.source, '', error.message, '检查尺寸、格式或重新裁图');
        }
      }
      names.forEach(name => desired.add(name));
      active[hash] = picked;
      maxImage1600Bytes = Math.max(maxImage1600Bytes, largest);
      const { w, h, dominant, lqip } = picked;
      const derived = { src, w, h, dominant, lqip };
      patches.set(media.value, derived);
      cover ??= derived;
    }
    const details = JSON.parse(JSON.stringify(data, (key, value) =>
      patches.has(value) ? { ...value, derived: patches.get(value) } : value));
    const item = summary(entry, details);
    if (cover) item.cover = cover;
    manifest[collections[key]].push(item);
    if (item.date) dated.push(item.date);
    if (key === 'volume') for (const page of data.pages) if (page.date) dated.push(page.date);
    writeJson('data/' + data.id + '.v1.json', details);
  }
  for (const collection of Object.values(collections)) {
    manifest[collection].sort((a, b) => (a.order ?? 999) - (b.order ?? 999) || byText(a.id, b.id));
  }
  const pieces = readJson(join(repo, 'site/src/content-pieces.json'));
  for (const piece of pieces) if (/^\d{4}-\d{2}(?:-\d{2})?$/.test(piece.date)) dated.push(piece.date);
  const authorizedStories = new Set(readJson(join(repo, 'site/src/public-content.json')).cards.map(card => card.id));
  manifest.floors = {
    'I-03': manifest.volumes.length >= 4 && SPACES.every(space =>
      manifest.volumes.some(v => v.bay === space.id) || space.stories.filter(id => authorizedStories.has(id)).length >= 2),
    'I-07': manifest.artifacts.length >= 4,
    'I-08': manifest.lighttable.filter(entry => entry.count >= 6).length >= 2,
    'I-09a': manifest.ephemera.length >= 8,
    'I-09b': dated.length >= 6 && new Set(dated.map(date => date.slice(0, 7))).size >= 3,
    'I-10': manifest.postcards.count >= 3,
    'I-01-now': !manifest.now.stale,
  };
  if (!validate(manifest)) throw err(7, 2, 'manifest.v1.json', '', JSON.stringify(validate.errors), '核对 manifest Schema 和内容包');
  writeJson('derive.v1.json', active);
  writeJson('manifest.v1.json', manifest);

  const { index, stats } = makeSearch(repo, entries, err, corpusFile);
  writeJson('search-index.v1.json', index);
  const answers = entries.find(entry => entry.key === 'answers')?.data;
  let answersGzipBytes = 0;
  if (answers) {
    answersGzipBytes = gzipSync(jsonBytes(answers)).length;
    if (answersGzipBytes > 40_000) throw err(7, 5, 'answers.v1.json', '', '答案库 gzip 超出 40 kB', '缩短或减少答案');
    writeJson('answers.v1.json', answers);
  }
  const generated = getFiles(dir).filter(name =>
    /^(?:manifest\.v1\.json|derive\.v1\.json|search-index\.v1\.json|answers\.v1\.json|data\/[^/]+\.v1\.json|img\/[^/]+\/[^/]+-(?:480|960|1600)\.webp)$/.test(name));
  const removed = generated.filter(name => !desired.has(name));
  const changes = [];
  let added = 0;
  for (const [name, value] of files) {
    const existing = optional(join(dir, name));
    if (existing?.equals(value)) continue;
    if (!existing) added++;
    changes.push([name, value]);
  }
  if (check && (removed.length || changes.length)) {
    throw err(10, 7, removed[0] ?? changes[0][0], '', '内容包改了但还没同步', '运行 npm run pack:sync');
  }
  const totalBytes = [...desired].reduce((sum, name) =>
    sum + (files.get(name) ?? optional(join(dir, name))).length, 0);
  return { changes, removed, stats: { ...stats, answersGzipBytes, maxImage1600Bytes, totalBytes,
    added, updated: changes.length - added, deleted: removed.length } };
}

export function applyOutputs(dir, plan, writeAtomic) {
  for (const [name, data] of plan.changes) writeAtomic(join(dir, name), data);
  for (const name of plan.removed) unlinkSync(join(dir, name));
}
