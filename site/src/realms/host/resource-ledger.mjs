const dispose = ref => ref.dispose();
const destructors = new Map(Object.entries({
  geometry: dispose, material: dispose, renderTarget: dispose, instanced: dispose,
  texture(ref) {
    try { ref.dispose(); } finally { ref.image?.close?.(); }
  },
  imageBitmap: ref => ref.close(),
  objectURL: ref => URL.revokeObjectURL(ref),
  listener: ref => ref.target.removeEventListener(ref.type, ref.fn, ref.opts),
  still(ref) {
    ref.width = ref.height = 0;
    ref.remove();
  },
  'raf-reason': ref => ref.scheduler.release(ref.reason),
  abort: ref => ref.abort(),
  mixer(ref) {
    ref.stopAllAction();
    ref.uncacheRoot(ref.getRoot());
  },
  pass: ref => ref.dispose?.(),
  'audio-node': ref => ref.disconnect(),
  dom: ref => ref.remove(),
  shared: ref => ref.ledger.release(ref.key),
}));

/** A factory owns its allocations before it awaits or publishes the next one. */
export class ResourceLedger {
  #items = new Map();
  track(kind, ref) {
    if (!destructors.has(kind) || ref == null) throw new TypeError('Invalid ledger entry: ' + kind);
    if (this.#items.has(ref) && this.#items.get(ref) !== kind) throw new Error('Resource already owned');
    this.#items.set(ref, kind);
    return ref;
  }
  counts() {
    const counts = {};
    for (const kind of this.#items.values()) counts[kind] = (counts[kind] ?? 0) + 1;
    return counts;
  }
  drain() {
    const errors = [];
    for (const [ref, kind] of [...this.#items].reverse()) {
      if (!this.#items.delete(ref)) continue;
      try { destructors.get(kind)(ref); } catch (error) { errors.push(error); }
    }
    if (errors.length) throw new AggregateError(errors, 'Resource disposal failed');
  }
}

/** A zero-reference entry can be reacquired until the next completed reveal. */
export class SharedLedger {
  #entries = new Map();
  acquire(key, factory, owner) {
    let entry = this.#entries.get(key);
    if (!entry) {
      const ledger = new ResourceLedger();
      try {
        entry = { value: factory(ledger), ledger, refs: 0 };
      } catch (error) {
        ledger.drain();
        throw error;
      }
      this.#entries.set(key, entry);
    }
    owner.track('shared', { ledger: this, key });
    entry.refs++;
    return entry.value;
  }
  release(key) {
    const entry = this.#entries.get(key);
    if (!entry?.refs) throw new Error('Unbalanced shared release: ' + key);
    entry.refs--;
  }
  flushDeferred() {
    const errors = [];
    for (const [key, entry] of this.#entries) {
      if (entry.refs) continue;
      this.#entries.delete(key);
      try { entry.ledger.drain(); } catch (error) { errors.push(error); }
    }
    if (errors.length) throw new AggregateError(errors, 'Shared disposal failed');
  }
  counts() { return Object.fromEntries([...this.#entries].map(([key, entry]) => [key, entry.refs])); }
}
