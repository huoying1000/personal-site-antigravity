/** @typedef {{realm:'study'|'conservatory'|'archive'|'global', iface:string,
 * pose?:string, route?:string, via?:string, focusKey?:string}} Intent */
export class Superseded extends Error {
  constructor() {
    super('A newer realm intent owns the handoff.');
    this.name = 'Superseded';
  }
}

/** Apply the six rows of A1 §1.6 in order. Only a live realm can take shortcuts. */
export function routeIntent(state, tier, activeId, intent) {
  if (state === 'READ_ONLY' || tier === 'read') return 'dom';
  if (state === 'LIVE_IDLE' || state === 'LIVE_ACTIVE') {
    if (intent.realm === activeId) return 'local';
    if (intent.realm === 'global') return 'global';
    if (intent.iface === 'I-02' && activeId !== 'study') return 'reader';
    return 'handoff';
  }
  return 'resume';
}

/** For work with no GPU side effects, bytes may arrive after an intent is lost. */
export function untilAborted(work, signal) {
  signal.throwIfAborted();
  let cancel;
  const aborted = new Promise((_, reject) => {
    cancel = () => reject(signal.reason);
    signal.addEventListener('abort', cancel, { once: true });
  });
  return Promise.race([Promise.resolve().then(() => {
    signal.throwIfAborted();
    return work(signal);
  }), aborted]).finally(() => signal.removeEventListener('abort', cancel));
}

/** Count visible milliseconds. Abort with the actual TimeoutError before rejecting. */
export async function withTimeout(work, ms, controller, {
  document: visibility = globalThis.document,
  now = () => performance.now(), setTimer = setTimeout, clearTimer = clearTimeout,
} = {}) {
  let remaining = ms;
  let started = null;
  let timer;
  function onVisibility() {
    if (started !== null) {
      remaining -= now() - started;
      clearTimer(timer);
      started = null;
    }
    if (!visibility?.hidden) {
      started = now();
      timer = setTimer(() => controller.abort(new DOMException('Realm handoff timed out', 'TimeoutError')),
        Math.max(0, remaining));
    }
  }
  visibility?.addEventListener('visibilitychange', onVisibility);
  try {
    onVisibility();
    return await untilAborted(work, controller.signal);
  } finally {
    clearTimer(timer);
    visibility?.removeEventListener('visibilitychange', onVisibility);
  }
}
