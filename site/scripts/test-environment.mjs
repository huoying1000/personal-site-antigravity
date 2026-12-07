import { mkdirSync, realpathSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const keys = ['TMP', 'TEMP', 'TMPDIR'];
const root = fileURLToPath(new URL('../../../website-cache/tmp/', import.meta.url));

export function validateTempRoots(readings) {
  for (const key of [...keys, 'actual']) {
    if (!/^D:[\\/]/i.test(readings[key] ?? '')) throw new Error(`Invalid test temp root for ${key}: ${readings[key]}`);
  }
}

export function testEnvironment(parent = process.env) {
  validateTempRoots({ TMP: root, TEMP: root, TMPDIR: root, actual: root });
  mkdirSync(root, { recursive: true });
  const actual = realpathSync.native(root);
  validateTempRoots({ TMP: root, TEMP: root, TMPDIR: root, actual });
  const env = Object.fromEntries(Object.entries(parent).filter(([key]) => !keys.includes(key.toUpperCase())));
  return { ...env, TMP: actual, TEMP: actual, TMPDIR: actual };
}
