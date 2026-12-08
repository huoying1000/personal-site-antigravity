import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {poseKey} from './study-c.realm.mjs';

const scene = JSON.parse(readFileSync(new URL('../../../public/v18/study-c/scene.json', import.meta.url), 'utf8'));

test('pose key: landscape wide, portrait 390 class narrow, portrait below 375 css px narrow360', () => {
  assert.equal(poseKey(1440, 900), 'wide');
  assert.equal(poseKey(844, 390), 'wide');
  assert.equal(poseKey(390, 652), 'narrow');
  assert.equal(poseKey(430, 780), 'narrow');
  assert.equal(poseKey(375, 650), 'narrow');
  assert.equal(poseKey(360, 587), 'narrow360');
  assert.equal(poseKey(320, 520), 'narrow360');
});

test('every pose key has eye, at, fov and a two-value gapShift; wide keeps the bookcase gap open', () => {
  for (const key of ['wide', 'narrow', 'narrow360']) {
    const p = scene.poses[key];
    assert.equal(p.eye.length, 3, key); assert.equal(p.at.length, 3, key);
    assert.ok(p.fov > 20 && p.fov < 80, key); assert.equal(p.gapShift.length, 2, key);
  }
  assert.deepEqual(scene.poses.wide.gapShift, [0, 0]);
});

test('portrait poses aim far enough right that magazine (x 0.03) and lamp (x 0.48) both fit the gap', () => {
  for (const key of ['narrow', 'narrow360']) {
    const p = scene.poses[key], half = Math.tan(p.fov * Math.PI / 360) * .6;
    // visible x-range at the desk plane (z -1.9), camera to desk distance along -z
    const dist = p.eye[2] + 1.9, cx = p.eye[0] + (p.at[0] - p.eye[0]) * dist / Math.abs(p.at[2] - p.eye[2]);
    assert.ok(cx - half * dist < 0.0, key + ' left bound shows the magazine');
    assert.ok(cx + half * dist > 0.65, key + ' right bound shows the lamp shade');
  }
});
