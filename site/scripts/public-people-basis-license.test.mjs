import assert from 'node:assert/strict';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import test from 'node:test';
import { addedOccurrences, scanInventory } from './public-people/hit-inventory.mjs';
import { BASIS_LICENSE_FILE, BASIS_LICENSE_LETTER_OFFSETS, BASIS_LICENSE_OFFSET, verifyBasisLicense } from './public-people/exempt.mjs';
import { buildLexicon, decodeText, englishText, scanDist } from './public-people/scan.mjs';
import { testEnvironment } from './test-environment.mjs';

const notice = readFileSync(new URL('../public/third-party-notices.txt', import.meta.url));
const license = verifyBasisLicense(notice);
const end = BASIS_LICENSE_OFFSET + license.length;
const normalized = englishText(decodeText(license.toString('utf8'), '.txt'));
const knownWindows = [...BASIS_LICENSE_LETTER_OFFSETS].map(pos => normalized.slice(pos, pos + 12));
const lexicon = buildLexicon(knownWindows.map(intro => ({ intro })));

function fixture(t, initial = notice) {
  const dir = mkdtempSync(join(testEnvironment().TMP, 'basis-license-'));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  function put(file, bytes) {
    const path = join(dir, file);
    mkdirSync(dirname(path), { recursive: true });
    writeFileSync(path, bytes);
  }
  put('v18/study-blender/basis/basis_transcoder.wasm', 'fixture');
  if (initial) put(BASIS_LICENSE_FILE, initial);
  return { dir, put };
}

test('official Basis license exempts the six pinned occurrences while retaining inventory checks', t => {
  const { dir, put } = fixture(t);
  const clean = scanInventory(lexicon, dir);
  assert.equal(clean.scan.licenseLetterHits, 6);
  assert.equal(clean.scan.totalHits, 0);
  put(BASIS_LICENSE_FILE, Buffer.concat([notice, Buffer.from('\n' + knownWindows[0] + '\n')]));
  const outside = scanInventory(lexicon, dir);
  assert.equal(outside.scan.licenseLetterHits, 6);
  assert.equal(outside.scan.letterHits, 1);
  assert.equal(addedOccurrences(clean.inventory, outside.inventory), 1);
});

test('a new letter window inside the license still reaches the scanner', t => {
  const { dir } = fixture(t);
  const other = [...normalized.matchAll(/[a-z]{12,}/g)]
    .find(run => !BASIS_LICENSE_LETTER_OFFSETS.has(run.index) && !knownWindows.includes(run[0].slice(0, 12)));
  const expanded = buildLexicon([...knownWindows, other[0].slice(0, 12)].map(intro => ({ intro })));
  const report = scanDist(expanded, dir);
  assert.equal(report.licenseLetterHits, 6);
  assert.ok(report.letterHits >= 1);
});

test('a one-byte case edit fails even though it keeps the matching windows', t => {
  const mutated = Buffer.from(notice);
  const upper = mutated.indexOf('Apache License', BASIS_LICENSE_OFFSET);
  mutated[upper] = 'a'.charCodeAt(0);
  const { dir } = fixture(t, mutated);
  assert.throws(() => scanDist(lexicon, dir), /expected one unmodified Basis v1\.50\.0 LICENSE/);
});

test('same-file duplicates, reordering and deletion fail even for an empty lexicon', t => {
  const before = notice.subarray(0, BASIS_LICENSE_OFFSET);
  const after = notice.subarray(end);
  const cases = [
    Buffer.concat([notice, license]),
    Buffer.concat([Buffer.from('\n'), before, license, after]),
    Buffer.concat([before, after]),
  ];
  for (const mutant of cases) {
    const { dir } = fixture(t, mutant);
    assert.throws(() => scanDist(buildLexicon([]), dir), /expected one unmodified Basis v1\.50\.0 LICENSE/);
  }
});

test('moving the notice to another path or duplicating raw license bytes in another artifact fails', t => {
  const moved = fixture(t, null);
  moved.put('notices/third-party-notices.txt', notice);
  assert.throws(() => scanDist(lexicon, moved.dir), /expected one unmodified Basis v1\.50\.0 LICENSE/);

  const duplicated = fixture(t);
  duplicated.put('notices/copy.bin', license);
  assert.throws(() => scanDist(lexicon, duplicated.dir), /duplicate Basis v1\.50\.0 LICENSE outside approved notice/);
});
