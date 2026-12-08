// Debug-only helpers that stay in the host chunk; the HUD itself (debug-hud.mjs) is still loaded lazily.

// Draws per second over a 1 s window. A gap of more than 1 s without a draw reads as 0 (G3 static frames),
// and the next draw starts a fresh window instead of averaging over the idle time.
export function createDrawRate(now = () => performance.now()) {
  let count = 0, start = now(), last = -Infinity, rate = 0;
  return {
    tick() {
      const t = now();
      if (t - last > 1000) { count = 0; start = t; rate = 0; }
      else if (t - start >= 1000) { rate = count * 1000 / (t - start); count = 0; start = t; }
      count++; last = t;
    },
    perSecond() { return now() - last > 1000 ? 0 : Math.round(rate); },
  };
}

// Lazy HUD tied to the host lifetime: aborted before the import settles -> never mounted; aborted after ->
// the dispose returned by mountHud() runs (interval cleared, element removed). A failed import stays silent.
export function attachHud(load, read, signal) {
  if (signal.aborted) return Promise.resolve(null);
  return load().then(({ mountHud }) => {
    if (signal.aborted) return null;
    const dispose = mountHud(read);
    signal.addEventListener('abort', dispose, { once: true });
    return dispose;
  }).catch(() => null);
}
