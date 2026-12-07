import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { test } from 'node:test';
import { testEnvironment, validateTempRoots } from './test-environment.mjs';

const probe = `
  const fs = require('node:fs');
  const path = require('node:path');
  const actual = fs.realpathSync.native(require('node:os').tmpdir());
  const {TMP, TEMP, TMPDIR} = process.env;
  if (![actual, TMP, TEMP, TMPDIR].every(p => /^D:[\\\\/]/i.test(p))) throw Error('Unexpected temp root');
  const dir = fs.mkdtempSync(path.join(actual, 'v18-env-probe-'));
  const file = path.join(dir, 'probe');
  fs.writeFileSync(file, 'ok');
  const writable = fs.readFileSync(file, 'utf8') === 'ok';
  fs.unlinkSync(file);
  fs.rmdirSync(dir);
  console.log(JSON.stringify({ TMP, TEMP, TMPDIR, actual, writable }));
`;

test('test children use a writable D drive temp root with missing or stale parent values', () => {
  for (const [sample, parent] of Object.entries({
    missing: { SystemRoot: process.env.SystemRoot },
    stale: { ...process.env, tmp: 'C:/simulated', Temp: 'E:/simulated', TMPDIR: '' },
  })) {
    const env = testEnvironment(parent);
    const result = JSON.parse(execFileSync(process.execPath, ['-e', probe], { env, encoding: 'utf8' }));
    validateTempRoots(result);
    for (const key of ['TMP', 'TEMP', 'TMPDIR']) assert.equal(result[key], result.actual);
    assert.equal(result.writable, true);
    console.log(JSON.stringify({ sample, ...result }));
  }
});

test('each empty or non-D root is rejected before filesystem access', () => {
  const good = Object.fromEntries(['TMP', 'TEMP', 'TMPDIR', 'actual'].map(key => [key, 'D:/simulated']));
  for (const key of Object.keys(good)) {
    for (const value of ['', 'C:/simulated', 'E:/simulated', 'D:relative']) {
      assert.throws(() => validateTempRoots({ ...good, [key]: value }), new RegExp('for ' + key + ':'));
      console.log(JSON.stringify({ key, value, verdict: 'FAIL', expected: true }));
    }
  }
});
