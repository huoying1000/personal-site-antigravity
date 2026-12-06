import assert from 'node:assert/strict';
import test from 'node:test';
import { IllegalTransition, RealmHost } from './realm-host.mjs';
import { ResourceLedger, SharedLedger } from './resource-ledger.mjs';
import { Superseded, withTimeout } from './intents.mjs';
import { createSerialQueue } from './serial-queue.mjs';

const intent = (realm, iface = 'I-01') => ({ realm, iface, pose: realm + '.overview', focusKey: iface });
const tick = () => new Promise(resolve => setImmediate(resolve));
function deferred() {
  let resolve, reject;
  const promise = new Promise((yes, no) => { resolve = yes; reject = no; });
  return { promise, resolve, reject };
}
function rig(tier = 'light', overrides = {}) {
  const events = [];
  const log = action => (...args) => { events.push([action, ...args]); };
  const realms = {};
  for (const id of ['study', 'conservatory', 'archive']) {
    realms[id] = {
      mount(bytes, pose, signal, { ledger }) {
        log('mount')(id);
        ledger.track('geometry', { dispose: log('free-' + id) });
        return { id, goto: log('goto'), approach: log('approach'), stop: log('stop-' + id),
          dispose: log('dispose-' + id) };
      },
    };
  }
  const ports = {
    realmModules: realms, renderer: { renderLists: { dispose: log('renderLists') } },
    assetBytes: { read: log('bytes') }, compileAndDrawFirstFrame: log('draw'),
    captureStill: log('capture'), cover: { show: log('show'), fadeOut: log('fade'), clear: log('clear') },
    openInterface: log('interface'), openDomRoute: log('dom'), restoreFocus: log('focus'),
    openRead2D: log('reader'), openGlobalLayer: log('global'), closeGlobalLayer: log('closeGlobal'),
    ...overrides,
  };
  const host = new RealmHost(ports);
  for (const state of ['POSTER', 'SHELL', 'PROBE']) host.transition(state);
  host.selectTier(tier);
  return { host, ports, events, actions: () => events.map(([action]) => action) };
}

// Independent transcription of A1 §1.6, including the initial pseudo-state.
const expectedEdges = `
[*]>BOOT BOOT>POSTER POSTER>SHELL SHELL>PROBE PROBE>READ_ONLY PROBE>LOADING
LOADING>LIVE_IDLE LIVE_IDLE>LIVE_ACTIVE LIVE_ACTIVE>LIVE_IDLE LIVE_IDLE>HIDDEN
LIVE_ACTIVE>HIDDEN HIDDEN>LIVE_IDLE LIVE_IDLE>APPROACH LIVE_ACTIVE>APPROACH
APPROACH>FREEZE FREEZE>RELEASE RELEASE>FETCH FETCH>MOUNT MOUNT>REVEAL REVEAL>LIVE_IDLE
FETCH>FAILED MOUNT>FAILED LOADING>FAILED FAILED>READ_ONLY LIVE_IDLE>CONTEXT_LOST
LIVE_ACTIVE>CONTEXT_LOST CONTEXT_LOST>READ_ONLY READ_ONLY>LOADING`.trim().split(/\s+/).sort();

test('A1 normal graph is traversed by lifecycle, navigation, retry and failure scenarios', async t => {
  const hosts = [];
  const make = (...args) => {
    const result = rig(...args);
    hosts.push(result.host);
    return result;
  };
  const { host } = make('read');
  host.selectTier('light');
  await host.request(intent('study'));
  host.transition('LIVE_ACTIVE');
  host.transition('LIVE_IDLE');
  host.setHidden(true);
  host.setHidden(false);
  host.transition('LIVE_ACTIVE');
  host.setHidden(true);
  host.setHidden(false);
  await host.request(intent('archive'));
  host.transition('LIVE_ACTIVE');
  await host.request(intent('study'));
  await host.contextLost(intent('study'));
  for (const failure of ['initial', 'fetch', 'mount', 'context']) {
    const { host, ports } = make();
    if (failure !== 'initial') await host.request(intent('study'));
    if (failure === 'context') {
      host.transition('LIVE_ACTIVE');
      await host.contextLost(intent('study'));
    } else {
      const fail = () => { throw new Error(failure); };
      if (failure === 'mount') ports.realmModules.archive.mount = fail;
      else ports.assetBytes.read = fail;
      await host.request(intent('archive'));
    }
    assert.equal(host.state, 'READ_ONLY');
    assert.equal(host.active, null);
  }
  const walked = new Set(hosts.flatMap(h => h.diagnostics().events)
    .filter(e => e.reason === 'transition').map(e => e.from + '>' + e.to));
  assert.deepEqual([...walked].sort(), expectedEdges);
  t.diagnostic('A1_EDGES ' + JSON.stringify([...walked].sort()));
});

test('only the fifth synchronous request reaches bytes, mount, interface and focus', async () => {
  const { host, events } = rig();
  const requests = Array.from({ length: 5 }, (_, i) => ({ ...intent('study'), pose: 'pose' + i }));
  await Promise.all(requests.map(request => host.request(request)));
  assert.equal(host.diagnostics().generation, 5);
  assert.deepEqual(events.filter(([a]) => a === 'interface' || a === 'focus').map(e => e[1]),
    [requests[4], requests[4]]);
  assert.deepEqual(events.filter(([a]) => ['bytes', 'mount'].includes(a)).map(e => e[0]), ['bytes', 'mount']);
});

test('read-only routes and the live same-realm, global and foreign reader rows', async () => {
  const read = rig('read');
  for (const target of [intent('study'), intent('global'), intent('archive', 'I-02')]) {
    await read.host.request(target);
  }
  assert.deepEqual(read.actions(), ['dom', 'dom', 'dom']);
  const { host, events, actions } = rig();
  await host.request(intent('archive'));
  const resident = host.active;
  events.length = 0;
  await host.request(intent('archive', 'I-07'));
  await host.request(intent('study', 'I-02'));
  await host.request(intent('global', 'I-11'));
  assert.equal(host.state, 'HIDDEN');
  assert.equal(host.active, resident);
  host.closeGlobal();
  assert.equal(host.state, 'LIVE_IDLE');
  assert.deepEqual(actions(), ['goto', 'interface', 'focus', 'reader', 'global', 'closeGlobal']);
});

test('IllegalTransition is logged and propagates to its caller', async () => {
  const { host, ports } = rig();
  assert.throws(() => host.transition('REVEAL'), IllegalTransition);
  assert.equal(host.state, 'LOADING');
  assert.equal(host.diagnostics().events.at(-1).reason, 'IllegalTransition');
  ports.compileAndDrawFirstFrame = () => host.transition('FREEZE');
  await assert.rejects(host.request(intent('study')), IllegalTransition);
});

for (const name of ['AbortError', 'Superseded', 'TimeoutError']) {
  test(name + ' during mount drains partial allocations and handles the still', async () => {
    const { host, ports, events, actions } = rig();
    await host.request(intent('study'));
    events.length = 0;
    let partial;
    ports.realmModules.archive.mount = (_bytes, _pose, _signal, { ledger }) => {
      partial = ledger;
      ledger.track('material', { dispose() { events.push(['free-partial']); } });
      throw name === 'Superseded' ? new Superseded() : new DOMException('injected', name);
    };
    await host.request(intent('archive'));
    assert.deepEqual(partial.counts(), {});
    assert.ok(actions().includes('free-partial'));
    assert.ok(actions().indexOf('free-study') < actions().indexOf('bytes'));
    assert.equal(host.active, null);
    if (name === 'TimeoutError') {
      assert.equal(host.state, 'READ_ONLY');
      assert.equal(host.diagnostics().covered, false);
      assert.deepEqual(actions().slice(-2), ['clear', 'dom']);
    } else {
      assert.equal(host.diagnostics().covered, true);
      assert.ok(!actions().includes('dom'));
      await host.request(intent('conservatory'));
      assert.equal(host.active.id, 'conservatory');
      assert.equal(host.diagnostics().covered, false);
    }
  });
}

test('a stale mount returning after abort is disposed before another GPU job can draw', async () => {
  const { host, ports, events, actions } = rig();
  await host.request(intent('study'));
  events.length = 0;
  const entered = deferred(), release = deferred();
  const mount = ports.realmModules.archive.mount;
  ports.realmModules.archive.mount = async (...args) => {
    const candidate = mount(...args);
    entered.resolve();
    await release.promise;
    return candidate;
  };
  const old = host.request(intent('archive'));
  await entered.promise;
  const latest = host.request(intent('conservatory'));
  await tick();
  assert.ok(!actions().includes('draw'));
  release.resolve();
  await Promise.all([old, latest]);
  assert.equal(host.active.id, 'conservatory');
  assert.ok(actions().indexOf('free-archive') < actions().lastIndexOf('mount'));
  assert.deepEqual(events.filter(([a]) => a === 'focus').map(e => e[1].realm), ['conservatory']);
});

test('global arriving after RELEASE restores the previous realm and opens without requesting global bytes', async () => {
  const { host, ports, events } = rig();
  await host.request(intent('study'));
  const entered = deferred();
  ports.assetBytes.read = realm => {
    events.push(['bytes', realm]);
    if (realm === 'archive') {
      entered.resolve();
      return new Promise(() => {});
    }
  };
  const old = host.request(intent('archive'));
  await entered.promise;
  await Promise.all([old, host.request(intent('global', 'I-11'))]);
  assert.equal(host.state, 'HIDDEN');
  assert.equal(host.active.id, 'study');
  assert.deepEqual(events.filter(([a]) => a === 'bytes').map(e => e[1]), ['study', 'archive', 'study']);
});

function fakeClock() {
  const document = new EventTarget();
  document.hidden = false;
  let now = 0;
  const timers = new Map();
  return {
    document, now: () => now, setTimer(fn, ms) { timers.set(fn, now + ms); return fn; },
    clearTimer: key => timers.delete(key),
    advance(ms) {
      now += ms;
      for (const [fn, due] of timers) if (due <= now) { timers.delete(fn); fn(); }
    },
    hide(hidden) {
      document.hidden = hidden;
      document.dispatchEvent(new Event('visibilitychange'));
    },
    count: () => timers.size,
  };
}

test('desktop and mobile deadlines count only visible time and unlock abandoned byte reads', async () => {
  for (const mobile of [false, true]) {
    const clock = fakeClock();
    const { host, ports, actions } = rig('light', { mobile, clock });
    await host.request(intent('study'));
    const entered = deferred();
    let signal;
    ports.assetBytes.read = (_id, s) => { signal = s; entered.resolve(); return new Promise(() => {}); };
    const work = host.request(intent('archive'));
    await entered.promise;
    clock.advance(2000);
    clock.hide(true);
    clock.advance(30000);
    clock.hide(false);
    clock.advance((mobile ? 10000 : 8000) - 2001);
    assert.equal(signal.aborted, false);
    clock.advance(1);
    await work;
    assert.equal(signal.reason.name, 'TimeoutError');
    assert.equal(host.state, 'READ_ONLY');
    assert.equal(actions().at(-1), 'dom');
    assert.equal(clock.count(), 0);
  }
});

test('timeout cancels even an unresolved operation; serial queue releases a rejected job', async () => {
  const clock = fakeClock();
  clock.hide(true);
  const work = withTimeout(() => new Promise(() => {}), 5, new AbortController(), clock);
  await tick();
  assert.equal(clock.count(), 0);
  clock.hide(false);
  clock.advance(5);
  await assert.rejects(work, { name: 'TimeoutError' });
  const queue = createSerialQueue();
  const failure = queue.run(() => { throw new Error('failed'); });
  const next = queue.run(() => 2);
  await assert.rejects(failure, /failed/);
  assert.equal(await next, 2);
});

test('a slow GPU mount cannot hold DOM navigation hostage or overlap the next retry', async () => {
  const clock = fakeClock();
  const { host, ports, actions } = rig('light', { clock });
  await host.request(intent('study'));
  const entered = deferred(), finish = deferred();
  const mount = ports.realmModules.archive.mount;
  ports.realmModules.archive.mount = async (...args) => {
    const realm = mount(...args);
    entered.resolve();
    await finish.promise;
    return realm;
  };
  const first = host.request(intent('archive'));
  await entered.promise;
  clock.advance(8000);
  await first;
  assert.equal(host.state, 'READ_ONLY');
  await host.request(intent('global'));
  assert.equal(actions().filter(a => a === 'dom').length, 2);
  host.selectTier('light');
  const retry = host.request(intent('conservatory'));
  await tick();
  assert.equal(actions().filter(a => a === 'mount').length, 2);
  finish.resolve();
  await retry;
  assert.ok(actions().indexOf('free-archive') < actions().lastIndexOf('mount'));
  assert.equal(host.active.id, 'conservatory');
});

test('owned resources drain once, in reverse order, continuing past a failing destructor', () => {
  const ledger = new ResourceLedger();
  const calls = [];
  const item = name => ({ dispose: () => calls.push(name) });
  const texture = { ...item('texture'), image: { close: () => calls.push('image') } };
  ledger.track('texture', texture);
  ledger.track('texture', texture);
  ledger.track('geometry', item('geometry'));
  ledger.track('material', item('material'));
  ledger.track('imageBitmap', { close: () => calls.push('bitmap') });
  ledger.track('listener', { target: { removeEventListener: (...args) => calls.push(args) },
    type: 'pointerup', fn: 'fn', opts: true });
  ledger.track('renderTarget', item('target'));
  const still = ledger.track('still', { width: 1024, height: 576, remove: () => calls.push('still') });
  const url = URL.createObjectURL(new Blob(['test']));
  ledger.track('objectURL', url);
  ledger.track('material', { dispose() { throw new Error('bad disposer'); } });
  assert.throws(() => ledger.drain(), AggregateError);
  ledger.drain();
  assert.deepEqual(ledger.counts(), {});
  assert.deepEqual([still.width, still.height], [0, 0]);
  assert.deepEqual(calls, ['still', 'target', ['pointerup', 'fn', true], 'bitmap', 'material',
    'geometry', 'texture', 'image']);
  return assert.rejects(fetch(url));
});

test('shared resources survive reacquisition before reveal; partial factory allocations drain', () => {
  const shared = new SharedLedger();
  const owner = new ResourceLedger();
  let disposed = 0;
  const make = ledger => ledger.track('texture', { dispose() { disposed++; } });
  const value = shared.acquire('linen', make, owner);
  assert.equal(shared.acquire('linen', make, owner), value);
  assert.deepEqual(shared.counts(), { linen: 2 });
  owner.drain();
  assert.deepEqual(shared.counts(), { linen: 0 });
  assert.equal(shared.acquire('linen', make, owner), value);
  shared.flushDeferred();
  assert.equal(disposed, 0);
  owner.drain();
  shared.flushDeferred();
  shared.flushDeferred();
  assert.equal(disposed, 1);
  assert.deepEqual(shared.counts(), {});
  assert.throws(() => shared.acquire('broken', ledger => { make(ledger); throw new Error('broken'); }, owner));
  assert.equal(disposed, 2);
  assert.deepEqual(shared.counts(), {});
});

test('manual paper requested during a handoff waits for the new realm and restores that pose',async()=>{
  const tiers=[], scheduler={reasons:[],suspend(){},invalidate(){}};
  const {host,ports}=rig('light',{scheduler,applyTier:t=>{tiers.push(t);return true;}});
  await host.request(intent('study'));
  const barrier=deferred();
  ports.assetBytes.read=()=>barrier.promise;
  const entering=host.request({...intent('archive'),pose:'archive.overview'});
  await tick();
  await host.changeTier('read');
  assert.equal(host.state,'FETCH');assert.deepEqual(tiers,[]);
  barrier.resolve();await entering;
  assert.equal(host.state,'READ_ONLY');assert.equal(host.active,null);
  await host.changeTier('light');
  assert.equal(host.state,'LIVE_IDLE');assert.equal(host.active.id,'archive');
  assert.deepEqual(tiers,['read','light']);
});
