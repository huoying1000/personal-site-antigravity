import test from 'node:test';
import assert from 'node:assert/strict';
import {parseEffects, clockAngles, steamPhase, FX} from './effects.mjs';

test('effects default to live steam and a live clock', () => {
  const f = parseEffects('');
  assert.deepEqual([f.steam, f.clock, f.steamLive, f.clockLive], ['live', 'live', true, true]);
});

test('reduced motion and restricted tiers freeze both effects but keep them visible', () => {
  for (const state of [{reduced: true}, {restricted: true}]) {
    const f = parseEffects('', state);
    assert.deepEqual([f.steam, f.clock, f.steamLive, f.clockLive], ['live', 'live', false, false]);
  }
});

test('poster switches freeze the effects without hiding them; off hides; junk falls back to live', () => {
  const f = parseEffects('?steam=still&clock=freeze');
  assert.deepEqual([f.steam, f.clock, f.steamLive, f.clockLive], ['still', 'freeze', false, false]);
  assert.equal(parseEffects('?steam=off&clock=off').steam, 'off');
  assert.equal(parseEffects('?steam=x').steam, 'live');
});

test('clock hands: 10:10:30 puts the hour hand just past 10, minute at 10.5/60, second at 30/60', () => {
  const a = clockAngles(new Date(2026, 11, 7, 10, 10, 30));
  assert.ok(Math.abs(a.second - Math.PI) < 1e-9);
  assert.ok(Math.abs(a.minute - (10.5 / 60) * 2 * Math.PI) < 1e-9);
  assert.ok(Math.abs(a.hour - ((10 + 10.5 / 60) / 12) * 2 * Math.PI) < 1e-9);
  assert.equal(clockAngles(new Date(2026, 11, 7, 0, 0, 0)).hour, 0);
  assert.equal(clockAngles(new Date(2026, 11, 7, 15, 40, 30), false).second, 0);
});

test('steam phase wraps in [0,1) and the frozen time gives every wisp a fixed phase', () => {
  for (let i = 0; i < FX.steam.count; i++) {
    const p = steamPhase(i / FX.steam.count, FX.steam.stillTime);
    assert.ok(p >= 0 && p < 1);
    assert.equal(p, steamPhase(i / FX.steam.count, FX.steam.stillTime));
  }
  assert.notEqual(steamPhase(.25, 0), steamPhase(.25, 2));
});
