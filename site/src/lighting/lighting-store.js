import { formatLightingMinute, isLightingMode, lightAtMinute, resolveLightingMinute, untilNextMinute } from './light-at-time.js';

export const LIGHTING_KEY = 'v11:lighting-mode:1';

export function createLightingStore({
  now = () => Date.now(), page = globalThis.window, visibility = globalThis.document,
  timers = globalThis, getStorage = () => page?.localStorage,
} = {}) {
  const listeners = new Set();
  let timer;
  let snapshot;
  let mode = 'auto';
  try {
    const stored = getStorage()?.getItem(LIGHTING_KEY);
    if (isLightingMode(stored)) mode = stored;
  } catch { /* A blocked storage API must not block the picker. */ }

  function syncThemeColor(minute) {
    try {
      const meta = visibility?.querySelector?.('meta[name="theme-color"]');
      if (!meta) return;
      const color = (minute >= 1170 || minute < 330) ? '#25201b'
        : (minute >= 1020 || minute < 450) ? '#e6dfd1'
        : '#f1ede4';
      if (meta.getAttribute('content') !== color) meta.setAttribute('content', color);
    } catch {}
  }

  function sample(date) {
    const minute = resolveLightingMinute(mode, date);
    if (snapshot?.mode === mode && snapshot.minute === minute) return;
    snapshot = { mode, minute, time: formatLightingMinute(minute), light: lightAtMinute(minute) };
    syncThemeColor(minute);
    for (const listener of listeners) listener();
  }

  function stopTimer() {
    if (timer !== undefined) timers.clearTimeout(timer);
    timer = undefined;
  }

  function refresh({ afterResume = false } = {}) {
    stopTimer();
    const hidden = !!visibility?.hidden;
    if (hidden && !afterResume) return;
    const date = new Date(now());
    sample(date);
    if (!hidden && mode === 'auto' && listeners.size) timer = timers.setTimeout(refresh, untilNextMinute(date));
  }

  const resume = () => refresh({ afterResume: true });
  const lifecycle = [
    [page, 'focus', refresh], [page, 'pageshow', refresh],
    [visibility, 'visibilitychange', refresh], [visibility, 'resume', resume],
  ];

  function subscribe(listener) {
    listeners.add(listener);
    if (listeners.size === 1) {
      for (const [target, event, callback] of lifecycle) target?.addEventListener(event, callback);
      refresh();
    }
    return () => {
      listeners.delete(listener);
      if (!listeners.size) {
        stopTimer();
        for (const [target, event, callback] of lifecycle) target?.removeEventListener(event, callback);
      }
    };
  }

  function setMode(next) {
    if (!isLightingMode(next) || next === mode) return;
    mode = next;
    try { getStorage()?.setItem(LIGHTING_KEY, mode); }
    catch { /* The current tab still uses its in-memory preference. */ }
    sample(new Date(now()));
    refresh();
  }

  sample(new Date(now()));
  return { getSnapshot: () => snapshot, subscribe, setMode };
}

export const lightingStore = createLightingStore();
