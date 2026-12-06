import { createSerialQueue } from './serial-queue.mjs';
import { ResourceLedger, SharedLedger } from './resource-ledger.mjs';
import { routeIntent, Superseded, untilAborted, withTimeout } from './intents.mjs';

const edges = {
  BOOT: ['POSTER'], POSTER: ['SHELL'], SHELL: ['PROBE'], PROBE: ['READ_ONLY', 'LOADING'],
  LOADING: ['LIVE_IDLE', 'FAILED'], LIVE_IDLE: ['LIVE_ACTIVE', 'HIDDEN', 'APPROACH', 'CONTEXT_LOST'],
  LIVE_ACTIVE: ['LIVE_IDLE', 'HIDDEN', 'APPROACH', 'CONTEXT_LOST'], HIDDEN: ['LIVE_IDLE'],
  APPROACH: ['FREEZE'], FREEZE: ['RELEASE'], RELEASE: ['FETCH'], FETCH: ['MOUNT', 'FAILED'],
  MOUNT: ['REVEAL', 'FAILED'], REVEAL: ['LIVE_IDLE'], FAILED: ['READ_ONLY'],
  CONTEXT_LOST: ['READ_ONLY'], READ_ONLY: ['LOADING'],
};

export class IllegalTransition extends Error {
  constructor(from, to) {
    super('Illegal realm transition: ' + from + ' → ' + to);
    this.name = 'IllegalTransition';
  }
}

function release(slot) {
  if (!slot) return;
  try {
    slot.realm?.stop();
  } finally {
    try { slot.realm?.dispose(); } finally { slot.ledger.drain(); }
  }
}

let siteHost;
/** Bootstrap supplies ports once. Route adapters reuse the same host. */
export function getRealmHost(ports) {
  if (!siteHost && !ports) throw new Error('Initialize the realm host before requesting a route');
  return siteHost ??= new RealmHost(ports);
}

/** One site-owned instance. The renderer, rendering operations and DOM router are injected. */
export class RealmHost {
  #state = 'BOOT';
  #slot = null;
  #lastIntent = null;
  #covered = false;
  #controller;
  #generation = 0;
  #queue = createSerialQueue();
  #log = [];
  #ports;
  #global = false;
  #background = false;

  constructor(ports) {
    this.#ports = ports;
    this.#log.push({ from: '[*]', to: 'BOOT', reason: 'transition', generation: 0 });
    this.canvas = ports.canvas;
    this.renderer = ports.renderer;
    this.scheduler = ports.scheduler;
    this.period = ports.period;
    this.palette = ports.palette;
    this.sharedLedger = new SharedLedger();
    this.tier = null;
    this.timeoutMs = (ports.mobile ?? globalThis.matchMedia?.('(pointer: coarse)').matches) ? 10000 : 8000;
    if (new URLSearchParams(globalThis.location?.search).get('debug') === '1' && globalThis.window) {
      window.__v18Debug ??= {};
      window.__v18Debug.realmHost = () => this.diagnostics();
    }
  }
  get state() { return this.#state; }
  get active() { return this.#slot?.realm ?? null; }
  diagnostics() {
    return { state: this.state, generation: this.#generation, realm: this.active?.id ?? null,
      covered: this.#covered, ledger: this.#slot?.ledger.counts() ?? {}, shared: this.sharedLedger.counts(),
      events: this.#log.map(event => ({ ...event })) };
  }
  #record(to, reason) {
    this.#log.push({ from: this.state, to, reason, generation: this.#generation });
    if (this.#log.length > 128) this.#log.shift();
  }
  transition(to) {
    if (!edges[this.state].includes(to)) {
      this.#record(to, 'IllegalTransition');
      throw new IllegalTransition(this.state, to);
    }
    this.#record(to, 'transition');
    this.#state = to;
  }
  // Exceptional exits roll back to the last resource ownership boundary. They
  // are recorded separately and are never legal lifecycle transitions for callers.
  #recover(to, reason) {
    if (this.state !== to) {
      this.#record(to, reason);
      this.#state = to;
    }
  }
  selectTier(tier) {
    this.transition(tier === 'read' ? 'READ_ONLY' : 'LOADING');
    this.tier = tier;
  }
  setHidden(hidden) {
    this.#background = hidden;
    if (hidden && this.state.startsWith('LIVE_')) this.transition('HIDDEN');
    if (!hidden && !this.#global && this.state === 'HIDDEN') this.transition('LIVE_IDLE');
  }
  closeGlobal() {
    if (!this.#global) return;
    this.#ports.closeGlobalLayer();
    this.#global = false;
    if (!this.#background && this.state === 'HIDDEN') this.transition('LIVE_IDLE');
  }
  #releaseActive() {
    const old = this.#slot;
    this.#slot = null;
    release(old);
  }
  contextLost(intent) {
    this.transition('CONTEXT_LOST');
    this.#controller?.abort();
    this.#releaseActive();
    return this.#readOnly(intent);
  }
  #readOnly(intent) {
    if (this.#global) this.closeGlobal();
    this.#ports.cover.clear();
    this.#covered = false;
    this.sharedLedger.flushDeferred();
    this.transition('READ_ONLY');
    return this.#ports.openDomRoute(intent);
  }
  async request(intent) {
    const gen = ++this.#generation;
    this.#controller?.abort(new Superseded());
    const controller = this.#controller = new AbortController();
    const signal = controller.signal;
    const check = () => {
      if (gen !== this.#generation) throw new Superseded();
      signal.throwIfAborted();
    };
    try {
      await withTimeout(() => {
        if (this.state === 'READ_ONLY' || this.tier === 'read') return this.#ports.openDomRoute(intent, signal);
        return this.#queue.run(async () => {
          check();
          try {
            await this.#dispatch(intent, { signal, check });
            check();
          } catch (error) {
            if (error instanceof IllegalTransition || error instanceof AggregateError) throw error;
            if (signal.reason instanceof Superseded || error instanceof Superseded || error.name === 'AbortError') {
              if (this.state !== 'HIDDEN' && this.state !== 'READ_ONLY' && this.state !== 'FAILED') {
                this.#recover(this.active ? 'LIVE_IDLE' : 'LOADING', 'interrupted');
              }
            }
            throw error;
          }
        });
      }, this.timeoutMs, controller, this.#ports.clock);
      check();
    } catch (error) {
      if (error instanceof IllegalTransition || error instanceof AggregateError) throw error;
      if (gen !== this.#generation || error instanceof Superseded || error.name === 'AbortError') return;
      if (this.state === 'READ_ONLY') throw error;
      if (edges[this.state].includes('FAILED')) this.transition('FAILED');
      else this.#recover('FAILED', error.name);
      this.#releaseActive();
      await this.#readOnly(intent);
    } finally {
      if (this.#controller === controller) this.#controller = null;
    }
  }
  async #dispatch(intent, job) {
    job.check();
    if (this.#global) this.closeGlobal();
    // Hidden pages can receive history changes. Stop rendering again at delivery.
    if (this.state === 'HIDDEN') this.transition('LIVE_IDLE');
    let route = routeIntent(this.state, this.tier, this.active?.id, intent);
    if (route === 'dom') {
      await this.#ports.openDomRoute(intent, job.signal);
      job.check();
      return;
    }
    if (route === 'resume') {
      if (this.state !== 'LOADING') {
        this.#record('LOADING', 'IllegalTransition');
        throw new IllegalTransition(this.state, 'LOADING');
      }
      // A global or foreign reader intent may supersede a fetch after RELEASE.
      // Rebuild the previous physical realm behind the retained still first.
      const restore = this.#lastIntent && (intent.realm === 'global' ||
        (intent.iface === 'I-02' && this.#lastIntent.realm !== 'study'));
      if (!restore && intent.realm === 'global') {
        await this.#ports.openDomRoute(intent, job.signal);
        job.check();
        return;
      }
      await this.#handoff(restore ? this.#lastIntent : intent, job, true);
      job.check();
      route = routeIntent(this.state, this.tier, this.active.id, intent);
      // The mount already placed the camera at the requested pose.
      if (!restore) route = 'mounted';
    }
    switch (route) {
      case 'local':
        await this.active.goto(intent.pose, job.signal);
        job.check();
        this.#lastIntent = intent;
        break;
      case 'global':
        this.transition('HIDDEN');
        this.#global = true;
        await this.#ports.openGlobalLayer(intent, job.signal);
        job.check();
        break;
      case 'reader':
        await this.#ports.openRead2D(intent, job.signal);
        job.check();
        break;
      case 'handoff':
        await this.#handoff(intent, job, false);
        job.check();
        break;
    }
    if (['mounted', 'local', 'handoff'].includes(route)) {
      await this.#ports.openInterface(intent, job.signal);
      job.check();
    }
    if (this.#covered) {
      await this.#reveal(job);
      job.check();
    }
    if (this.#background && this.state.startsWith('LIVE_')) this.transition('HIDDEN');
    if (route !== 'global' && route !== 'reader') {
      await this.#ports.restoreFocus(intent, job.signal);
      job.check();
    }
  }
  async #reveal(job) {
    await this.#ports.cover.fadeOut(this.#ports.reducedMotion?.() ? 0 : 160, job.signal);
    job.check();
    this.#covered = false;
    this.sharedLedger.flushDeferred();
  }
  async #handoff(intent, job, loading) {
    const ports = this.#ports;
    if (!loading) {
      this.transition('APPROACH');
      await this.active.approach?.(intent.via, job.signal);
      job.check();
      this.transition('FREEZE');
      if (!this.#covered) {
        await ports.cover.show(ports.captureStill(this.active, { maxEdge: 1024 }), job.signal);
        job.check();
        this.#covered = true;
      }
      this.transition('RELEASE');
      this.#releaseActive();
      this.renderer.renderLists.dispose();
      this.transition('FETCH');
    }
    const bytes = await untilAborted(signal => ports.assetBytes.read(intent.realm, signal), job.signal);
    job.check();
    if (!loading) this.transition('MOUNT');
    let slot = { realm: null, ledger: new ResourceLedger() };
    try {
      slot.realm = await ports.realmModules[intent.realm].mount(bytes, intent.pose, job.signal,
        { ledger: slot.ledger, shared: this.sharedLedger, host: this });
      job.check();
      await ports.compileAndDrawFirstFrame(slot.realm, job.signal);
      job.check();
      this.#slot = slot;
      slot = null;
      this.#lastIntent = intent;
      if (!loading) this.transition('REVEAL');
      await this.#reveal(job);
      job.check();
      this.transition('LIVE_IDLE');
    } finally {
      release(slot);
      if (this.state === 'READ_ONLY') this.sharedLedger.flushDeferred();
    }
  }
}
