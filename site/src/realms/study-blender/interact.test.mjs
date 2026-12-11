import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {INTRO, introOffset, lampDefaultOn, lampRef, poolWeights, poolFalloff, POOL, introEligible, lampLevel} from './interact.mjs';

const scene = JSON.parse(readFileSync(new URL('../../../public/v18/study-blender/scene.json', import.meta.url), 'utf8'));

test('intro: 3.5-5 s, starts pulled back, ends exactly on the Blender pose', () => {
  assert.ok(INTRO.ms >= 3500 && INTRO.ms <= 5000);
  assert.deepEqual(introOffset(0), {back: INTRO.back, rise: INTRO.rise});
  assert.deepEqual(introOffset(1), {back: 0, rise: 0});
  for (let i = 1; i <= 20; i++) assert.ok(introOffset(i / 20).back <= introOffset((i - 1) / 20).back);
});

test('intro eligibility: first visit only; revisit, reduced motion, restricted tiers and in-site returns skip; automation needs ?intro=1', () => {
  assert.equal(introEligible({}), true);
  assert.equal(introEligible({seen: true}), false);
  assert.equal(introEligible({reduced: true}), false);
  assert.equal(introEligible({restricted: true}), false);
  assert.equal(introEligible({inSite: true}), false);
  assert.equal(introEligible({webdriver: true}), false);
  assert.equal(introEligible({webdriver: true, search: '?intro=1'}), true);
  assert.equal(introEligible({seen: true, search: '?intro=0'}), false);
  assert.match(INTRO.key, /blender/);
});

test('lamp pool: dark-lamp periods add light when switched on, lit periods cut it when switched off, both visibly (>= 30 %)', () => {
  for (const [name, p] of Object.entries(scene.periods)) {
    const on = poolWeights(p, 1), off = poolWeights(p, 0);
    if (lampDefaultOn(p)) { assert.equal(on.cut, 0, name); assert.ok(off.cut >= .3, name); assert.equal(off.add, 0, name); }
    else { assert.equal(off.add, 0, name); assert.ok(on.add >= .3, name); assert.equal(on.cut, 0, name); }
    assert.ok(lampRef(p) > 0, name);
  }
  assert.deepEqual(['morning', 'noon'].map(n => lampDefaultOn(scene.periods[n])), [false, false]);
});

test('pool falloff: strongest at the shade, zero beyond the radius, monotone', () => {
  assert.ok(poolFalloff(0) > poolFalloff(.5) && poolFalloff(.5) > poolFalloff(1));
  assert.equal(poolFalloff(POOL.radius), 0);
  assert.equal(poolFalloff(POOL.radius + 1), 0);
});

test('lamp curve still reaches 1 and 0', () => {
  assert.ok(Math.abs(lampLevel(true, 1) - 1) < 1e-9); assert.ok(Math.abs(lampLevel(false, 1)) < 1e-9);
});
