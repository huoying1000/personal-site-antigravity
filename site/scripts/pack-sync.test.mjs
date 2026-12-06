import assert from 'node:assert/strict';
import { mkdtempSync, mkdirSync, readFileSync, writeFileSync, copyFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';
import { test } from 'node:test';
import { validators } from './pack-sync.mjs';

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
  const repo = mkdtempSync(join(tmpdir(), 'v18-packs-'));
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
  for (const path of ['tools/protected-160.blobs', 'tools/protected-160.sha256']) {
    put(path, readFileSync(join(root, path)));
  }
  mkdirSync(join(repo, 'tools/pack-schemas'), { recursive: true });
  for (const name of validators().keys()) {
    copyFileSync(join(root, 'tools/pack-schemas', name + '.schema.json'),
                 join(repo, 'tools/pack-schemas', name + '.schema.json'));
  }
  put('site/public/third-party-notices.txt', '既有 V17\r\n');
  const content = (name, data) => put('site/content-packs/' + name, data);
  content('postbox.config.json', config);
  const run = (code = 0, ...args) => {
    const r = spawnSync(process.execPath, [launcher, '--repo-root', repo, ...args], { encoding: 'utf8' });
    assert.equal(r.status, code, r.stderr || r.stdout);
    return r;
  };
  return { repo, put, content, run };
}

test('ten approved schemas compile; default static configuration validates', () => {
  assert.equal(validators().size, 10);
  fixture().run(0, '--check');
});

test('minimal files for each of the eight content categories', () => {
  const f = fixture();
  f.content('volumes/vol-test/volume.json', volume());
  f.content('artifacts/art-test/artifact.json', {
    ...item('artifact', 'art-test'), kind: 'frame', status: 'prototype', role: '作者角色', images: [image()],
  });
  f.content('artifacts/art-test/cover.jpg', 'dummy for validation-only stage');
  f.content('lighttable/lt-test/set.json', {
    ...item('lighttable', 'lt-test'), programNote: '节目题注', items: [{ medium: 'painting', image: image() }],
  });
  f.content('lighttable/lt-test/cover.jpg', 'dummy for validation-only stage');
  f.content('ephemera/eph-test.json', { ...item('ephemera', 'eph-test'), kind: 'note', medium: 'book', date, text: '文字' });
  f.content('postcards/approved.json', postcard);
  f.content('now.json', '\uFEFF' + JSON.stringify({ schema: 'v18/now@1', updated: date, items: [{ label: '在读', text: '一页纸' }] }));
  f.content('answers.json', answer());
  f.content('_drafts/broken.json', '{');
  f.content('captions.en.json', { realm: 'The Reading Room' });
  f.content('empty-states.json', { realm: '再等一枚展签' });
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

test('lighttable rejects owner-original and permitted notices are idempotent', () => {
  const f = fixture();
  const set = kind => ({ ...item('lighttable', 'lt-test'), programNote: '节目题注',
    items: [{ medium: 'painting', image: image(kind) }] });
  f.content('lighttable/lt-test/set.json', set('author-original'));
  f.content('lighttable/lt-test/cover.jpg', 'dummy');
  assert.match(f.run(4).stderr, /看片台图片/);
  f.content('lighttable/lt-test/set.json', set('CC-BY-4.0'));
  const notices = join(f.repo, 'site/public/third-party-notices.txt');
  const before = readFileSync(notices);
  f.run(0, '--check');
  assert.deepEqual(readFileSync(notices), before);
  f.run();
  const written = readFileSync(notices);
  assert.ok(written.subarray(0, before.length).equals(before));
  assert.match(written.toString('utf8'), /\[CC-BY-4.0\] lt-test\/cover.jpg/);
  f.run();
  assert.deepEqual(readFileSync(notices), written);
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
