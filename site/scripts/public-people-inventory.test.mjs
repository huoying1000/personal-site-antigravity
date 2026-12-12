import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { addedOccurrences, scanInventory } from './public-people/hit-inventory.mjs';
import { buildLexicon } from './public-people/scan.mjs';

const first = '甲乙丙丁戊己';
const second = '庚辛壬癸子丑';
const span = '2078-2079';
const lexicon = buildLexicon([{ intro: first, span, events: [{ title: second }] }]);

function scan(t, files) {
  const dir = mkdtempSync(join(tmpdir(), 'hit-inventory-'));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  for (const [file, text] of Object.entries(files)) {
    const path = join(dir, file);
    mkdirSync(dirname(path), { recursive: true });
    writeFileSync(path, text);
  }
  return scanInventory(lexicon, dir);
}

test('replacement, relocation and duplicate cannot spend a removed occurrence', t => {
  const accepted = scan(t, { 'a.txt': first, 'b.txt': second });
  const cases = [
    [{ 'a.txt': second, 'b.txt': first }, 2, 2],
    [{ 'a.txt': second, 'b.txt': second }, 2, 1],
    [{ 'c.txt': first, 'b.txt': second }, 2, 1],
    [{ 'a.txt': first + ' 000000 ' + first }, 2, 1],
    [{ 'a.txt': first }, 1, 0],
    [{ 'a.txt': '000000' + first, 'b.txt': second }, 2, 0],
    [{}, 0, 0],
  ];
  for (const [files, total, additions] of cases) {
    const current = scan(t, files);
    assert.equal(current.scan.totalHits, total);
    assert.equal(addedOccurrences(accepted.inventory, current.inventory), additions);
  }
  assert.equal(JSON.stringify(accepted).includes(first), false);
});

test('span repetitions are new occurrences even when the historical total is unchanged', t => {
  const original = scan(t, { 's.txt': span });
  const doubled = scan(t, { 's.txt': span + ' ' + span });
  assert.equal(original.scan.totalHits, 1);
  assert.equal(doubled.scan.totalHits, 1);
  assert.equal(addedOccurrences(original.inventory, doubled.inventory), 1);
});

test('only the actual manifest chunks retain identity across a build hash rename', t => {
  const chunk = (hash, extraFiles = {}) => {
    const content = 'content-site-' + hash + '.js';
    const layer = 'ContentLayer-' + hash + '.js';
    return {
      ['assets/' + content]: first,
      ['assets/' + layer]: second,
      '.vite/manifest.json': JSON.stringify({
        ['_' + content]: { name: 'content-site', file: 'assets/' + content },
        'src/ContentLayer.jsx': { name: 'ContentLayer', file: 'assets/' + layer },
      }),
      ...extraFiles,
    };
  };
  const original = scan(t, chunk('1234abcd')).inventory;
  const renamed = scan(t, chunk('4321_56-')).inventory;
  assert.equal(addedOccurrences(original, renamed), 0);
  const spoof = scan(t, chunk('4321_56-', {
    'assets/ContentLayer-4321_56-.js': '',
    'assets/ContentLayer-87654321.js': second,
  }));
  assert.equal(spoof.scan.totalHits, 2);
  assert.equal(addedOccurrences(original, spoof.inventory), 1);
});
