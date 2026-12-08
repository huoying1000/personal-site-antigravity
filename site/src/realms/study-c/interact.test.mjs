import test from 'node:test';
import assert from 'node:assert/strict';
import * as T from 'three';
import {lampLevel, introEase, introBack, introEligible, INTRO, projectRect, sameRect, MIN_TARGET} from './interact.mjs';

test('lamp: on rises to 1 with a soft overshoot, off falls to 0', () => {
  assert.equal(lampLevel(true, 0), 0);
  assert.ok(Math.abs(lampLevel(true, 1) - 1) < 1e-9);
  assert.ok(Math.max(...Array.from({length: 21}, (_, i) => lampLevel(true, i / 20))) > 1.02);
  assert.equal(lampLevel(false, 0), 1);
  assert.ok(Math.abs(lampLevel(false, 1)) < 1e-9);
  for (let i = 1; i <= 20; i++) assert.ok(lampLevel(false, i / 20) <= lampLevel(false, (i - 1) / 20));
});

test('intro: eases from the pulled-back start to exactly the default pose in <= 2 s', () => {
  assert.ok(INTRO.ms <= 2000);
  assert.equal(introBack(0), INTRO.back);
  assert.equal(introBack(1), 0);
  assert.equal(introEase(2), 1);
  for (let i = 1; i <= 20; i++) assert.ok(introBack(i / 20) <= introBack((i - 1) / 20));
});

test('intro eligibility: first visit only, never reduced/restricted/automated/in-site; ?intro overrides the visit rules', () => {
  assert.equal(introEligible({}), true);
  for (const bad of [{reduced: true}, {restricted: true}, {seen: true}, {webdriver: true}, {inSite: true}, {spent: true}])
    assert.equal(introEligible(bad), false);
  assert.equal(introEligible({search: '?intro=1', seen: true, webdriver: true}), true);
  assert.equal(introEligible({search: '?intro=1', reduced: true}), false);
  assert.equal(introEligible({search: '?intro=0'}), false);
});

test('hotspot rect: projected, grown to a 44 px touch target, comparable', () => {
  const cam = new T.PerspectiveCamera(37, 1.6, .05, 30); cam.position.set(0, 1, 0); cam.lookAt(0, 1, -2); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  const small = projectRect(new T.Box3(new T.Vector3(-.01, .99, -2.01), new T.Vector3(.01, 1.01, -1.99)), cam, 1440, 900);
  assert.ok(small.width >= MIN_TARGET && small.height >= MIN_TARGET);
  assert.ok(Math.abs(small.left + small.width / 2 - 720) < 1);
  const big = projectRect(new T.Box3(new T.Vector3(-.5, .5, -2.01), new T.Vector3(.5, 1.5, -1.99)), cam, 1440, 900);
  assert.ok(big.width > 300);
  assert.equal(sameRect(big, {...big, left: big.left + .2}), true);
  assert.equal(sameRect(big, small), false);
});
