import { galleryTime, galleryBackground } from './gallery-periods.js';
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

  function syncThemeColor(clock) {
    const color = galleryBackground(clock.first, clock.second, clock.mix);
    const root = visibility?.documentElement;
    if (root) {
      root.dataset.period = clock.mix >= .5 ? clock.second : clock.first;
      root.style.setProperty('--gallery-boot-bg',color);
    }
    const meta = visibility?.querySelector?.('meta[name="theme-color"]');
    if (meta?.content !== color && meta) meta.content = color;
  }

  function sample(date) {
    const minute = resolveLightingMinute(mode, date);
    if (snapshot?.mode === mode && snapshot.minute === minute) return;
    const gallery = galleryTime(minute);
    snapshot = { mode, minute, gallery, time: formatLightingMinute(minute), light: lightAtMinute(minute) };
    syncThemeColor(gallery);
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
