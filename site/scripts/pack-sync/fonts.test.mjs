import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { test } from 'node:test';
import { create as readFont } from 'fontkit';
import siteConfig from '../../vite.config.js';
import { jsonBytes } from './outputs.mjs';
import { fontDemand, fontFeatures, limits, originalFontDir, planFonts } from './fonts.mjs';

const root = fileURLToPath(new URL('../../../', import.meta.url));
const json = path => JSON.parse(readFileSync(path, 'utf8'));
const digest = bytes => createHash('sha256').update(bytes).digest('hex');
const lock = json(join(root, 'tools/fonts/fonts.lock.json'));
const available = lock.faces.every(face => existsSync(join(originalFontDir(root), face.filename)));
const skip = !available && '锁定源字体未下载，Gate 18 此项未测';
const fonts = join(root, 'site/public/fonts');
const entries = [
  { key: 'postbox-config', data: json(join(root, 'site/content-packs/postbox.config.json')) },
  { key: 'empty', data: json(join(root, 'site/content-packs/empty-states.json')) },
  { key: 'captions', data: json(join(root, 'site/content-packs/captions.en.json')) },
];
const err = (step, code, path) => Object.assign(new Error(String(path)), { step, code });

test('all official faces, disjoint ranges, 3500 WenKai glyphs and OpenType features', { skip }, () => {
  const index = json(join(fonts, 'index.v1.json'));
  const demands = fontDemand(root, entries, index.mode);
  assert.equal(index.stats.fontFamilies, 6);
  assert.deepEqual(Object.keys(index.faces).filter(face => index.faces[face].firstScreen), ['F1-400', 'F4-400i', 'F6-400']);
  const bootstrap = siteConfig.plugins.find(plugin => plugin.name === 'gallery-first-paint');
  const html = bootstrap.transformIndexHtml.handler('<!-- gallery-clock -->');
  const preloadPaths = JSON.parse(html.match(/const bootFonts=(\[[^;]+\]);/)[1]);
  assert.deepEqual(preloadPaths, [index.faces['F6-400'].firstScreen.path, index.faces['F4-400i'].firstScreen.path]);
  assert.ok(index.stats.firstScreenFontBytes > 0 && index.stats.firstScreenFontBytes <= limits.first);
  assert.ok(index.stats.fontsBytes < limits.all);
  let actualSize = readFileSync(join(fonts, 'index.v1.json')).length;
  for (const input of lock.faces) {
    const { face } = input;
    const original = readFileSync(join(originalFontDir(root), input.filename));
    assert.equal(digest(original), input.sha256);
    const font = readFont(original);
    const availableCodes = new Set(font.characterSet);
    const info = index.faces[face];
    const coverage = new Set();
    const features = new Set();
    const ranges = [];
    actualSize += readFileSync(join(fonts, info.css)).length;
    for (const slice of info.slices) {
      const bytes = readFileSync(join(fonts, slice.path));
      assert.ok(bytes.length <= limits.slice);
      assert.equal(bytes.length, slice.bytes);
      assert.equal(digest(bytes), slice.sha256);
      actualSize += bytes.length;
      const subset = readFont(bytes);
      for (const code of subset.characterSet) coverage.add(code);
      for (const feature of fontFeatures(subset)) features.add(feature);
      for (const range of slice.ranges) {
        const [low, high = low] = range.slice(2).split('-').map(n => Number.parseInt(n, 16));
        ranges.push([low, high]);
      }
      if (face === 'F5-400') {
        assert.equal(subset.familyName, 'V18 Mono');
        for (const code of subset.characterSet) assert.match(String.fromCodePoint(code), /^[A-Za-z0-9]$/);
      }
      if (face === 'F6-400') assert.equal(subset.familyName, 'V18 Display');
      assert.deepEqual(Object.keys(subset.variationAxes), []);
    }
    const requested = demands.get(face).requested;
    if (face === "F6-400") assert.ok(demands.get(face).title.filter(code => !availableCodes.has(code)).length / demands.get(face).title.length <= .005);
    for (const code of requested.filter(code => availableCodes.has(code))) {
      assert.ok(coverage.has(code), face + ' missing U+' + code.toString(16));
    }
    for (const feature of fontFeatures(font)) assert.ok(features.has(feature), face + ' missing ' + feature);
    ranges.sort((a, b) => a[0] - b[0]);
    assert.ok(ranges.every((range, i) => !i || ranges[i - 1][1] < range[0]), face + ' unicode-range overlap');
    assert.equal(info.charsetSha256, demands.get(face).charsetSha256);
    if (face === 'F3-400') {
      for (const code of demands.get(face).level1) {
        assert.ok(coverage.has(code), 'WenKai level-1 U+' + code.toString(16));
      }
    }
  }
  assert.match(readFileSync(join(fonts, index.faces['F4-400'].css), 'utf8'),
    /\.v18-caption-small-caps.*text-transform: uppercase; letter-spacing:/);
  assert.equal(actualSize, index.stats.fontsBytes);
});

test('a warmed second write is byte-idempotent and new text makes check exit 7', { skip }, async () => {
  const started = performance.now();
  const planned = await planFonts({ repo: root, entries, check: false, err });
  assert.deepEqual(planned.changes, []);
  assert.deepEqual(planned.removed, []);
  assert.ok(performance.now() - started <= 30_000);
  const index = json(join(fonts, 'index.v1.json'));
  assert.deepEqual(jsonBytes(index), readFileSync(join(fonts, 'index.v1.json')));
  await planFonts({ repo: root, entries, check: true, err });
  const extra = { key: 'empty', data: { example: 'Extra字集𰻞' } };
  await assert.rejects(planFonts({ repo: root, entries: [...entries, extra], check: true, err }), { code: 7 });
});
