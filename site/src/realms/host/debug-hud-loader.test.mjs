import test from 'node:test';
import assert from 'node:assert/strict';
import { attachHud, createDrawRate } from './debug-hud-loader.mjs';
import { mountHud } from './debug-hud.mjs';

function fakeDoc() {
  const nodes = new Set();
  return { nodes, body: { append(el) { nodes.add(el); } },
    createElement: () => { const el = { style: {}, dataset: {}, setAttribute() {}, remove() { nodes.delete(el); }, set textContent(v) {} }; return el; } };
}
function fakeTimers() {
  const live = new Set(); let id = 0;
  const real = { setInterval: globalThis.setInterval, clearInterval: globalThis.clearInterval };
  globalThis.setInterval = () => { live.add(++id); return id; };
  globalThis.clearInterval = timer => live.delete(timer);
  return { live, restore() { Object.assign(globalThis, real); } };
}
const deferred = () => { let resolve; const promise = new Promise(r => { resolve = r; }); return { promise, resolve }; };

test('rAF/s falls to 0 after more than 1 s without a draw, and restarts on the next draw', () => {
  let t = 0; const rate = createDrawRate(() => t);
  for (let i = 0; i <= 60; i++) { t = i * 1000 / 60; rate.tick(); }
  assert.ok(Math.abs(rate.perSecond() - 60) <= 1, String(rate.perSecond()));
  t += 1000; assert.ok(rate.perSecond() > 0, 'exactly 1 s idle still reads the last window');
  t += 1; assert.equal(rate.perSecond(), 0);
  t += 5000; assert.equal(rate.perSecond(), 0);
  rate.tick(); assert.equal(rate.perSecond(), 0, 'a single draw after idle starts a new window, not a stale rate');
  assert.equal(createDrawRate(() => 0).perSecond(), 0, 'no draw yet reads 0');
});

test('HUD mounted and then the host disposed: interval cleared and element removed', async () => {
  const timers = fakeTimers();
  try {
    const doc = fakeDoc(); const life = new AbortController();
    const dispose = await attachHud(async () => ({ mountHud: read => mountHud(read, doc) }), () => ({}), life.signal);
    assert.equal(typeof dispose, 'function'); assert.equal(doc.nodes.size, 1); assert.equal(timers.live.size, 1);
    life.abort();
    assert.equal(doc.nodes.size, 0); assert.equal(timers.live.size, 0);
    dispose(); // idempotent
  } finally { timers.restore(); }
});

test('host disposed while the HUD chunk is still loading: never mounted, no timer, no element', async () => {
  const timers = fakeTimers();
  try {
    const doc = fakeDoc(); const life = new AbortController(); const chunk = deferred(); let mounted = 0;
    const pending = attachHud(() => chunk.promise, () => ({}), life.signal);
    life.abort();
    chunk.resolve({ mountHud: read => { mounted++; return mountHud(read, doc); } });
    assert.equal(await pending, null);
    assert.equal(mounted, 0); assert.equal(doc.nodes.size, 0); assert.equal(timers.live.size, 0);
  } finally { timers.restore(); }
});

test('host disposed during initialisation (before the HUD is requested): the chunk is not even loaded', async () => {
  const life = new AbortController(); life.abort(); let loads = 0;
  assert.equal(await attachHud(async () => { loads++; return { mountHud() {} }; }, () => ({}), life.signal), null);
  assert.equal(loads, 0);
});

test('a failed HUD import stays silent', async () => {
  assert.equal(await attachHud(() => Promise.reject(new Error('404')), () => ({}), new AbortController().signal), null);
});
