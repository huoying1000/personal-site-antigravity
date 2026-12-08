import assert from 'node:assert/strict';
import test from 'node:test';
import { RealmHost } from './realm-host.mjs';

// 19.4b: every DOM route the host opens carries why the page fell back, so the page picks the right fault copy.
const intent = (realm, iface = 'I-01') => ({ realm, iface, pose: realm + '.overview', focusKey: iface });
function rig(tier = 'light', overrides = {}) {
  const routes = [];
  const realms = {};
  for (const id of ['study', 'conservatory', 'archive']) {
    realms[id] = { mount() { return { id, goto() {}, approach() {}, stop() {}, dispose() {} }; } };
  }
  const scheduler = { reasons: [], suspend() {}, invalidate() {} };
  const ports = {
    realmModules: realms, renderer: { renderLists: { dispose() {} } }, assetBytes: { read() {} }, compileAndDrawFirstFrame() {},
    captureStill() {}, cover: { show() {}, fadeOut() {}, clear() {} }, scheduler, applyTier: () => true,
    openInterface() {}, openDomRoute: (route) => { routes.push(route); }, restoreFocus() {}, openRead2D() {}, openGlobalLayer() {}, closeGlobalLayer() {},
    ...overrides,
  };
  const host = new RealmHost(ports);
  for (const state of ['POSTER', 'SHELL', 'PROBE']) host.transition(state);
  host.selectTier(tier);
  return { host, ports, routes };
}

test('a room that cannot be delivered reaches the DOM route as assets404, and the reason clears when 3D comes back', async () => {
  const { host, ports, routes } = rig();
  await host.request(intent('study'));
  ports.assetBytes.read = () => { throw new Error('404'); };
  await host.request(intent('archive'));
  assert.equal(host.state, 'READ_ONLY');
  assert.equal(routes.at(-1).reason, 'assets404');
  assert.equal(routes.at(-1).realm, 'archive');
  ports.assetBytes.read = () => {};
  await host.changeTier('light');
  assert.equal(host.faultReason, null);
  assert.equal(host.state, 'LIVE_IDLE');
});

test('context loss reaches the DOM route as contextlost, and later room routes in READ_ONLY keep saying so', async () => {
  const { host, routes } = rig();
  await host.request(intent('study'));
  await host.contextLost(intent('study'));
  assert.equal(host.state, 'READ_ONLY');
  assert.equal(routes.at(-1).reason, 'contextlost');
  await host.request(intent('conservatory'));
  assert.equal(routes.at(-1).reason, 'contextlost');
  assert.equal(routes.at(-1).realm, 'conservatory');
});

test('a page-level failure (catalog 404) takes the same exit without storing a tier preference', async () => {
  const stored = [];
  globalThis.localStorage = { setItem: (...args) => stored.push(args), getItem: () => null };
  try {
    const { host, routes } = rig();
    await host.request(intent('study'));
    await host.fault('manifest404');
    assert.equal(host.state, 'READ_ONLY');
    assert.equal(host.tier, 'read');
    assert.equal(routes.at(-1).reason, 'manifest404');
    assert.deepEqual(stored, [], 'no localStorage write: the fault must not become a lasting read preference');
    await host.fault('manifest404'); // already read-only: only re-routes
    assert.equal(routes.length, 2);
    await host.changeTier('light');
    assert.equal(host.faultReason, null);
    assert.equal(host.state, 'LIVE_IDLE');
  } finally { delete globalThis.localStorage; }
});

test('a reader who chooses the read grade, and rooms without any fault, carry no reason', async () => {
  const { host, routes } = rig();
  await host.request(intent('study'));
  await host.changeTier('read');
  assert.equal(host.state, 'READ_ONLY');
  assert.equal(routes.length, 1);
  assert.equal('reason' in routes[0], false);
  assert.equal(host.faultReason, null);
  const plain = rig('read');
  await plain.host.request(intent('study'));
  assert.deepEqual(plain.routes, [intent('study')]);
});
