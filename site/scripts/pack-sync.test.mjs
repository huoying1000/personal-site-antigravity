import assert from 'node:assert/strict';
import { mkdtempSync, mkdirSync, readFileSync, writeFileSync, copyFileSync } from 'node:fs';
import { testEnvironment } from './test-environment.mjs';
import { dirname, join } from 'node:path';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';
import { test } from 'node:test';
import { gzipSync, gunzipSync } from 'node:zlib';
import sharp from 'sharp';
import { validators } from './pack-sync.mjs';
import { publishedAssetNotices } from './pack-sync/notices.mjs';

const flat = width => sharp({ create: { width, height: 800, channels: 3, background: '#a88f6b' } });
const root = fileURLToPath(new URL('../../', import.meta.url));
const launcher = join(root, 'site/scripts/pack-sync.mjs');
const date = '2026-12-06';
const item = (kind, id) => ({ schema: `v18/${kind}@1`, id, title: '批准测试项', visibility: 'public', approved: true });
const image = (kind = 'CC0-1.0') => ({
  file: 'cover.jpg', alt: '自造测试图片', license: { kind, source: '测试来源',
    ...(kind === 'CC-BY-4.0' ? { attribution: '测试署名', url: 'https://example.com/credit' } : {}) },
});
const volume = (edits = {}) => ({
  ...item('volume', 'vol-test'), spine: { color: '#aabbcc', material: 'linen' },
  shelf: { bay: 'make' }, pages: [{ title: '页一' }], ...edits,
});
const answer = (cites = { stories: ['P110'] }, approved = true) => ({
  schema: 'v18/answers@1', updated: date, items: [
    { id: 'ans-test', questions: ['在哪里'], answer: '请看公开页面', cites, aiAssisted: false, approved },
  ],
});
const postcard = { schema: 'v18/postcards@1', updated: date, items: [{ id: 'pc-20261206-abcd',
  paper: 'ivory', stamp: 'st-window', seal: 'none', body: '一张临时测试明信片', signature: '测试', date }] };
const config = { schema: 'v18/postbox-config@1', mode: 'static', endpoint: '', mailto: '' };

function fixture() {
  const env = testEnvironment();
  const repo = mkdtempSync(join(env.TMP, 'v18-packs-'));
  function put(rel, data) {
    const path = join(repo, rel);
    mkdirSync(dirname(path), { recursive: true });
    writeFileSync(path, typeof data === 'string' || Buffer.isBuffer(data) ? data : JSON.stringify(data));
    return path;
  }
  const ledger = readFileSync(join(root, 'tools/protected-160.blobs'), 'utf8');
  for (const line of ledger.split('\n').filter(s => s && !s.startsWith('#'))) {
    const path = line.slice(line.indexOf(' ') + 1);
    put(path, readFileSync(join(root, path)));
  }
  for (const path of ['tools/protected-160.blobs', 'tools/protected-160.sha256', 'tools/v17-public-corpus.txt.gz']) {
    put(path, readFileSync(join(root, path)));
  }
  mkdirSync(join(repo, 'tools/pack-schemas'), { recursive: true });
  for (const name of validators().keys()) {
    copyFileSync(join(root, 'tools/pack-schemas', name + '.schema.json'),
                 join(repo, 'tools/pack-schemas', name + '.schema.json'));
  }
  put('tools/fonts/fonts.lock.json', { faces: [] });
  put('tools/fonts/font-scopes.json', {});
  put('site/public/third-party-notices.txt', '既有 V17\r\n');
  const content = (name, data) => put('site/content-packs/' + name, data);
  content('postbox.config.json', config);
  const run = (code = 0, ...args) => {
    const r = spawnSync(process.execPath, [launcher, '--repo-root', repo, ...args], { env, encoding: 'utf8' });
    assert.equal(r.status, code, r.stderr || r.stdout);
    return r;
  };
  return { repo, put, content, run };
}

test('ten approved schemas compile; default static configuration validates', () => {
  assert.equal(validators().size, 10);
  const f = fixture();
  f.run();
  f.run(0, '--check');
});

test('minimal files for each of the eight content categories', async () => {
  const f = fixture();
  f.content('volumes/vol-test/volume.json', volume());
  f.content('artifacts/art-test/artifact.json', {
    ...item('artifact', 'art-test'), kind: 'frame', status: 'prototype', role: '作者角色', images: [image()],
  });
  f.content('artifacts/art-test/cover.jpg', await flat(1200).jpeg().toBuffer());
  f.content('lighttable/lt-test/set.json', {
    ...item('lighttable', 'lt-test'), programNote: '节目题注', items: [{ medium: 'painting', image: image() }],
  });
  f.content('lighttable/lt-test/cover.jpg', await flat(1200).jpeg().toBuffer());
  f.content('ephemera/eph-test.json', { ...item('ephemera', 'eph-test'), kind: 'note', medium: 'book', date, text: '文字' });
  f.content('postcards/approved.json', postcard);
  f.content('now.json', '\uFEFF' + JSON.stringify({ schema: 'v18/now@1', updated: date, items: [{ label: '在读', text: '一页纸' }] }));
  f.content('answers.json', answer());
  f.content('_drafts/broken.json', '{');
  f.content('captions.en.json', { realm: 'The Reading Room' });
  f.content('empty-states.json', { realm: '再等一枚展签' });
  f.run();
  f.run(0, '--check');
});

test('missing spine, bad root name, and bad captions name the offending path', () => {
  const f = fixture();
  const data = volume();
  delete data.spine;
  f.content('volumes/vol-test/volume.json', data);
  f.content('now.josn', {});
  f.content('captions.en.json', { realm: 'One two three four five six seven' });
  const r = f.run(2, '--check');
  for (const part of ['volume.json:/spine', 'now.josn', 'captions.en.json:/realm']) assert.ok(r.stderr.includes(part));
});

test('directory and id mismatch, duplicates and image filename case fail', () => {
  const f = fixture();
  f.content('volumes/vol-test/volume.json', volume({ pages: [{ title: '一页', image: image() }] }));
  f.content('volumes/vol-test/Cover.jpg', 'dummy');
  f.content('volumes/vol-wrong/volume.json', volume());
  const r = f.run(2);
  assert.match(r.stderr, /重复的内容包 id/);
  assert.match(r.stderr, /名称与 id 不一致/);
  assert.match(r.stderr, /大小写不一致/);
});

test('unapproved answer fails before reference validation', () => {
  const f = fixture();
  f.content('answers.json', answer({ stories: ['P999'] }, false));
  assert.match(f.run(2).stderr, /answers.json:\/items\/0\/approved/);
});

test('changing the protected copy halts step one', () => {
  const f = fixture();
  f.put('site/src/content.json', '{}');
  assert.match(f.run(3).stderr, /步1.*site\/src\/content.json/);
});

test('lighttable rejects owner-original and permitted notices are idempotent', async () => {
  const f = fixture();
  const set = kind => ({ ...item('lighttable', 'lt-test'), programNote: '节目题注',
    items: [{ medium: 'painting', image: image(kind) }] });
  f.content('lighttable/lt-test/set.json', set('author-original'));
  f.content('lighttable/lt-test/cover.jpg', await flat(1200).jpeg().toBuffer());
  assert.match(f.run(4).stderr, /看片台图片/);
  f.content('lighttable/lt-test/set.json', set('CC-BY-4.0'));
  const notices = join(f.repo, 'site/public/third-party-notices.txt');
  const before = readFileSync(notices);
  f.run(7, '--check');
  assert.deepEqual(readFileSync(notices), before);
  f.run();
  const written = readFileSync(notices);
  assert.ok(written.subarray(0, before.length).equals(before));
  assert.match(written.toString('utf8'), /\[CC-BY-4.0\] lt-test\/cover.jpg/);
  f.run();
  assert.deepEqual(readFileSync(notices), written);
});

test('shipped study and Basis notices survive sync alongside existing licenses', () => {
  const publicDir = join(root, 'site/public');
  const published = publishedAssetNotices(root);
  const total = readFileSync(join(publicDir, 'third-party-notices.txt'), 'utf8');
  assert.equal(published.filter(line => line.includes('[CC0-1.0] Poly Haven · ')).length, 9);
  assert.match(total, /Johannes van Loon.*RP-P-AO-29-1-12.*publicdomain\/mark\/1\.0.*study-desktop\.glb/);
  assert.match(total, /\[Apache-2.0\] Basis Universal v1\.50\.0 — Binomial LLC.*basis_transcoder\.js.*basis_transcoder\.wasm/);
  assert.match(total, /Basis Universal v1\.50\.0 \/ Apache License 2\.0[\s\S]+END OF TERMS AND CONDITIONS/);
  assert.match(total, /F6-400 Smiley Sans .*2\.0\.1.*F6-400\/\*\.woff2/);
  const basis = join(publicDir, 'v18/study-blender/basis');
  for (const [name, sha] of [
    ['basis_transcoder.js', '8478b5b6d6b74e7d3082b89f6417321d8d1dc0307f2b30d4484bb11b441696a1'],
    ['basis_transcoder.wasm', '6cf17dc889352c42e9acf8897107978d127005fe3386c36a0e3845e27967630a'],
  ]) assert.equal(createHash('sha256').update(readFileSync(join(basis, name))).digest('hex'), sha);

  const f = fixture();
  const previous = total.slice(0, total.indexOf('<<< V18 BEGIN'));
  const notices = f.put('site/public/third-party-notices.txt', previous);
  f.put('site/public/v18/study-blender/study-desktop.glb', 'fixture');
  const credits = 'site/public/v18/study-blender/CREDITS.md';
  f.put(credits, readFileSync(join(root, credits)));
  f.run();
  const written = readFileSync(notices, 'utf8');
  assert.ok(written.startsWith(previous));
  assert.match(written, /\[CC0-1.0\] Poly Haven · wooden_table_02/);
  assert.match(written, /\[Apache-2.0\] Basis Universal v1\.50\.0/);
  f.run();
  f.run(0, '--check');
  assert.equal(readFileSync(notices, 'utf8'), written);
});

test('story, person, pack and answer citations must resolve', () => {
  const f = fixture();
  f.content('volumes/vol-test/volume.json', volume({ refs: {
    stories: ['P999'], people: ['人物999'], packs: ['vol-missing'],
  } }));
  f.content('answers.json', answer({ stories: ['P999'] }));
  const r = f.run(6);
  for (const path of ['/refs/stories/0','/refs/people/0','/refs/packs/0','/items/0/cites/stories/0']) {
    assert.ok(r.stderr.includes(path));
  }
});

function imagePack(f) {
  f.content('volumes/vol-test/volume.json', volume({ pages: [{ title: '一页', image: image() }] }));
}

test('WebP widths, EXIF stripping, proof of cache, dominant color and LQIP', async () => {
  const f = fixture();
  imagePack(f);
  const source = await sharp({ create: { width: 2400, height: 1600, channels: 3, background: '#a88f6b' } })
    .jpeg().withExif({ IFD3: { GPSLatitudeRef: 'N', GPSLatitude: '1/1 2/1 3/1' } }).toBuffer();
  assert.ok((await sharp(source).metadata()).exif);
  f.content('volumes/vol-test/cover.jpg', source);
  const receipt = JSON.parse(f.run().stdout);
  assert.equal(receipt.privacySegments, 88); // 553 before person rows left the corpus check (span, then label/top): person rows no longer carry free text
  assert.ok(receipt.maxImage1600Bytes > 0);
  for (const width of [480, 960, 1600]) {
    const meta = await sharp(readFileSync(join(f.repo, 'site/public/packs/img/vol-test/cover-' + width + '.webp'))).metadata();
    assert.equal(meta.width, width);
    assert.equal(meta.exif, undefined);
    assert.equal(meta.xmp, undefined);
  }
  const manifest = JSON.parse(readFileSync(join(f.repo, 'site/public/packs/manifest.v1.json'), 'utf8'));
  assert.equal(manifest.protectedSha, receipt.protectedSha);
  const { dominant, lqip } = manifest.volumes[0].cover;
  assert.match(dominant, /^#[0-9a-f]{6}$/);
  assert.match(lqip, /^data:image\/webp;base64,/);
  assert.ok(lqip.length <= 600);
  const meta = await sharp(Buffer.from(lqip.split(',')[1], 'base64')).metadata();
  assert.deepEqual([meta.width, meta.height], [16, 16]);
  assert.equal(JSON.parse(f.run().stdout).updated, 0);
  f.run(0, '--check');
  f.content('volumes/vol-test/volume.json', volume({ title: '另一份卷名' }));
  f.run(7, '--check');
  const cleaned = JSON.parse(f.run().stdout);
  assert.equal(cleaned.deleted, 3);
  imagePack(f);
  f.run(7, '--check');
});

test('source width 1200 stays 1200; 800 fails step 5', async () => {
  const f = fixture();
  imagePack(f);
  f.content('volumes/vol-test/cover.jpg', await flat(1200).png().toBuffer());
  f.run();
  const data = JSON.parse(readFileSync(join(f.repo, 'site/public/packs/data/vol-test.v1.json'), 'utf8'));
  assert.equal(data.pages[0].image.derived.w, 1200);
  assert.equal(data.pages[0].image.derived.dominant, '#a88f6b');
  f.content('volumes/vol-test/cover.jpg', await flat(800).png().toBuffer());
  assert.match(f.run(5).stderr, /图片太小/);
});

test('incompressible WebP supplies the final size and rejects quality 70', async () => {
  const f = fixture();
  imagePack(f);
  const raw = { width: 1600, height: 1600, channels: 3 };
  const noise = Buffer.alloc(raw.width * raw.height * raw.channels);
  let seeded = 19;
  for (let n = 0; n < noise.length; n++) {
    seeded = (Math.imul(1664525, seeded) + 1013904223) >>> 0;
    noise[n] = seeded >>> 24;
  }
  f.content('volumes/vol-test/cover.jpg', await sharp(noise, { raw }).png().toBuffer());
  assert.match(f.run(5).stderr, /质量 70 .* B/);
});

test('public-only documents and absent proof return exit 6', () => {
  const f = fixture();
  f.content('postcards/approved.json', postcard);
  f.run();
  const docs = JSON.parse(readFileSync(join(f.repo, 'site/public/packs/search-index.v1.json'), 'utf8')).docs;
  const allowed = new Set(JSON.parse(readFileSync(join(f.repo, 'site/src/public-content.json'), 'utf8')).cards.map(card => card.id));
  assert.ok(docs.filter(d => d.kind === 'story').every(doc => allowed.has(doc.id.split(':')[1])));
  assert.ok(docs.every(d => !d.id.startsWith('pc-') && !(d.text ?? '').includes(postcard.items[0].body)));
  const corpus = gunzipSync(readFileSync(join(root, 'tools/v17-public-corpus.txt.gz'))).toString('utf8').trimEnd().split('\n');
  const first = docs.find(d => d.kind === 'story').id.split(':')[1];
  const source = JSON.parse(readFileSync(join(f.repo, 'site/src/content.json'), 'utf8')).stories.find(s => s.id === first);
  const candidate = [...source.body.normalize('NFC').trim().replace(/\s+/gu, ' ')].slice(0, 60).join('');
  const header = corpus.shift();
  const short = corpus.filter(line => !line.includes(candidate));
  assert.ok(short.length < corpus.length);
  const altered = f.put('test-corpus.gz', gzipSync(header.replace(/lines=\d+$/, 'lines=' + short.length) +
    '\n' + short.join('\n') + '\n'));
  assert.match(f.run(6, '--corpus', altered).stderr, /公开语料未命中/);
});

test('videos and captions copy byte for byte; missing captions exit 2; each video and sum capped', async () => {
  const f = fixture();
  const root = 'lighttable/lt-test/';
  const program = { ...item('lighttable', 'lt-test'), programNote: '节目题注', items: [] };
  const video = (name, captions) => ({ medium: 'painting', image: image(),
    video: { file: name, captions, durationSec: 8, poster: image(), license: { kind: 'CC0-1.0', source: '测试' } } });
  program.items.push(video('take.mp4', 'take.vtt'));
  const jpeg = await flat(1200).jpeg().toBuffer();
  f.content(root + 'cover.jpg', jpeg);
  const bytes = Buffer.from('copy-only fixture');
  const captions = Buffer.from('WEBVTT\n\n00:00:00.000 --> 00:00:01.000\n展签\n');
  f.content(root + 'take.mp4', bytes);
  f.content(root + 'set.json', program);
  assert.match(f.run(2).stderr, /\/captions/);
  f.content(root + 'take.vtt', captions);
  f.run();
  const out = join(f.repo, 'site/public/packs/media/lt-test');
  assert.deepEqual(readFileSync(join(out, 'take.mp4')), bytes);
  assert.deepEqual(readFileSync(join(out, 'take.vtt')), captions);
  f.run(0, '--check');

  f.content(root + 'take.mp4', Buffer.alloc(7_000_000));
  assert.match(f.run(5).stderr, /视频单件或合计超过 6 MB/);
  f.content(root + 'take.mp4', Buffer.alloc(3_100_000));
  f.content(root + 'take2.mp4', Buffer.alloc(3_100_000));
  f.content(root + 'take2.vtt', captions);
  program.items.push(video('take2.mp4', 'take2.vtt'));
  f.content(root + 'set.json', program);
  assert.match(f.run(5).stderr, /视频单件或合计超过 6 MB/);
});

test('procedural-original resolves a real edition ID and rejects an unknown ID', () => {
  const f = fixture();
  const seeds = readFileSync(join(root, 'tools/aigc/seeds.json'));
  const plate = JSON.parse(seeds).find(row => row.params.selected);
  const output = plate.outputs.find(row => row.path.endsWith('-960.webp'));
  f.put('tools/aigc/seeds.json', seeds);
  f.content('volumes/vol-test/plate.webp', readFileSync(join(root, output.path)));
  const make = source => volume({ pages: [{ title: '页一', image: {
    file: 'plate.webp', alt: '原创版画', license: { kind: 'procedural-original', source },
  } }] });
  f.content('volumes/vol-test/volume.json', make(plate.id));
  f.run();
  f.run(0, '--check');
  f.content('volumes/vol-test/volume.json', make('aigc-print-unregistered-9999'));
  assert.match(f.run(4).stderr, /制作编号未在程序化素材清单登记/);
});
