import { flushSync } from 'react-dom';

let active = null;

export function routeTransition(update, animate = true) {
  if (!animate) {
    update();
    return;
  }
  if (typeof document === 'undefined' || typeof document.startViewTransition !== 'function') {
    update();
    return;
  }
  if (document.documentElement?.dataset?.motion === 'reduced') {
    update();
    return;
  }
  if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    update();
    return;
  }
  if (active) {
    update();
    return;
  }
  try {
    active = document.startViewTransition(() => { flushSync(update); });
    const clear = () => { active = null; };
    active.finished.then(clear, clear);
    active.ready.catch(() => {});
  } catch {
    active = null;
    update();
  }
}
