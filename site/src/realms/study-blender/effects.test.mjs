import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {parseEffects, clockAngles, steamPhase, calendarText, FX} from './effects.mjs';

const text = JSON.parse(readFileSync(new URL('../../../public/v18/study-blender/scene.json', import.meta.url), 'utf8')).text;

test('effects default to live steam and a live clock; reduced motion / restricted tiers keep them visible but still', () => {
  const f = parseEffects('');
  assert.deepEqual([f.steam, f.clock, f.steamLive, f.clockLive], ['live', 'live', true, true]);
  for (const state of [{reduced: true}, {restricted: true}]) {
    const g = parseEffects('', state);
    assert.deepEqual([g.steam, g.clock, g.steamLive, g.clockLive], ['live', 'live', false, false]);
  }
  const p = parseEffects('?steam=still&clock=freeze');
  assert.deepEqual([p.steam, p.clock, p.steamLive, p.clockLive], ['still', 'freeze', false, false]);
  assert.equal(parseEffects('?steam=off&clock=off').steam, 'off');
  assert.equal(parseEffects('?steam=x').steam, 'live');
});

test('clock hands: 10:10:30 puts the second hand at 30/60 and the hour hand just past 10', () => {
  const a = clockAngles(new Date(2026, 11, 7, 10, 10, 30));
  assert.ok(Math.abs(a.second - Math.PI) < 1e-9);
  assert.ok(Math.abs(a.hour - ((10 + 10.5 / 60) / 12) * 2 * Math.PI) < 1e-9);
  assert.equal(clockAngles(new Date(2026, 11, 7, 15, 40, 30), false).second, 0);
});

test('steam phase wraps in [0,1) and the frozen time gives every wisp a fixed phase', () => {
  for (let i = 0; i < FX.steam.count; i++) {
    const p = steamPhase(i / FX.steam.count, FX.steam.stillTime);
    assert.ok(p >= 0 && p < 1); assert.equal(p, steamPhase(i / FX.steam.count, FX.steam.stillTime));
  }
  assert.notEqual(steamPhase(.25, 0), steamPhase(.25, 2));
});

test('calendar text: month, day and weekday come from scene.json and the date', () => {
  const c = calendarText(new Date(2026, 11, 7), text);
  assert.equal(c.day, '7'); assert.equal(c.year, '2026'); assert.ok(c.month.length >= 2 && c.week.length >= 3 && c.footer.length >= 1);
  assert.notEqual(calendarText(new Date(2026, 11, 8), text).week, c.week);
  assert.equal(calendarText(new Date(2026, 0, 1), text).day, '1');
});

test('props sit on the back wall (z -1.1) in front of it and inside the frame band: calendar left of the picture, clock right of it', () => {
  assert.ok(FX.calendar.center[2] > -1.1 && FX.calendar.center[2] < -1.08);
  assert.ok(FX.clock.center[2] > -1.1 && FX.clock.center[2] < -1.08);
  assert.ok(FX.calendar.center[0] < -.27 && FX.clock.center[0] > .37);
});
