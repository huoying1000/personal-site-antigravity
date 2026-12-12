// These functions are serialized into the existing first-paint script by Vite.
export function introPermitted(w = window) {
  const q = new URLSearchParams(w.location.search), n = w.navigator;
  return q.get('v18') === '1' && q.get('aiintro') === '1' && q.get('ask') !== '1' &&
    q.get('grade') !== 'read' && /^(?:#\/?(?:study)?)?$/.test(w.location.hash) &&
    !w.document.hidden && n.onLine !== false && !/Mobile|Android|MicroMessenger/i.test(n.userAgent) &&
    !n.connection?.saveData && !/^(?:slow-2g|2g|3g)$/.test(n.connection?.effectiveType ?? '') &&
    w.matchMedia('(min-width: 960px) and (hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference)').matches;
}

export function claimIntro(w = window) {
  if (!introPermitted(w) || w.history.state?.v18Origin || w.history.state?.v18Position) return false;
  try {
    if (w.performance.getEntriesByType('navigation')[0]?.type === 'reload' &&
        w.sessionStorage.getItem('v18:intro:magazine') === '1') return false;
    const key = 'v18:intro:v2';
    if (w.localStorage.getItem(key)) return false;
    w.localStorage.setItem(key, '1');
    return true;
  } catch { return false; }
}

export function bootIntro() {
  if (!introPermitted()) {
    if (location.hash === '#/magazine' && new URLSearchParams(location.search).get('aiintro') === '1') {
      try { sessionStorage.setItem('v18:intro:magazine', '1'); } catch {}
    }
    return;
  }
  const root = document.documentElement;
  const first = root.hasAttribute('data-v18-intro');
  delete root.dataset.v18Intro;
  const end = performance.now() + 1500;
  let curtain;
  if (first) {
    curtain = document.createElement('div');
    curtain.style.cssText = 'position:fixed;inset:0;background:#181310;z-index:2147483647';
    curtain.setAttribute('aria-hidden', 'true');
    document.body.append(curtain);
  }
  const clear = () => curtain?.remove();
  const t = setTimeout(clear, 1500);
  import(new URL('./v18/intro/player.js', document.baseURI).href).then(({ connectIntro }) => {
    clearTimeout(t);
    connectIntro(introPermitted, curtain?.isConnected ? end : 0);
  }).catch(() => {}).finally(clear);
}

// Experimental video-only builds suppress the automatic camera entrance.
export function cameraIntroSearch(search = '', localIntro =
  typeof __V18_LOCAL_INTRO__ !== 'undefined' && __V18_LOCAL_INTRO__) {
  if (!localIntro) return search;
  const q = new URLSearchParams(search);
  if (q.get('aiintro') !== '1' || q.get('intro') === '1') return search;
  q.set('intro', '0');
  return q.toString();
}
