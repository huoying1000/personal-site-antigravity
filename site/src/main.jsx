import React, { useEffect, useRef, useState } from 'react';
import { createRoot, hydrateRoot } from 'react-dom/client';
import { flushSync } from 'react-dom';
import realmLabels from './theme/realm-labels.json';
import realmCaptions from '../content-packs/captions.en.json';
import { realmIds, realmScreen, resolveV18Route } from './realms/v18-routes.mjs';
import adjacentRoom from './scene/assets/room-c2.glb?url';
import {studyFit, studyImages, studyModel, studyViews} from './realms/temp/study-assets.mjs';

const v18 = new URLSearchParams(location.search).get('v18') === '1';
const currentScreen = () => realmScreen(location.hash, location.search);
const base = import.meta.env.BASE_URL;

function markGPU(pending) {
  try {
    if (pending) sessionStorage.setItem('v18:gpu-init-pending', '1');
    else sessionStorage.removeItem('v18:gpu-init-pending');
  } catch { /* Storage is optional. */ }
}

async function mountHost(ports) {
  // The first 300 ms are reserved for the static entries, fonts and Poster.
  await new Promise(resolve => setTimeout(resolve, Math.max(0, 300 - performance.now())));
  const hostModule = import('./realms/host/realm-host.mjs');
  if (preloadStudy(ports.canvas)) {
    void import('./realms/host/browser-graphics.mjs').catch(() => {});
    void import('./realms/temp/v17-desk.realm.mjs').catch(() => {});
  }
  const { mountBrowserHost } = await hostModule;
  return mountBrowserHost({ ...ports, markGPU });
}

function preloadStudy(canvas) {
  const connection = navigator.connection;
  const grade = new URLSearchParams(location.search).get('grade');
  if (currentScreen() !== 'study' || grade === 'read' || connection?.saveData ||
      connection?.effectiveType !== '4g') return;
  try { if (!grade && localStorage.getItem('v18:tier:1') === 'read') return; } catch { /* Storage is optional. */ }
  const period = document.documentElement.dataset.period;
  for (const url of [studyModel, studyViews, ...studyImages(period, studyFit(canvas))]) {
    const link = document.createElement('link');
    link.rel = 'preload'; link.as = 'fetch'; link.crossOrigin = 'anonymous';
    link.href = url;
    document.head.append(link);
  }
  return true;
}

function watchPrefetch(host, direction) {
  const connection = navigator.connection;
  if (!connection) return () => {};
  let timer;
  function check() {
    const entering = ['conservatory', 'archive'].includes(direction.current);
    if (entering && connection.effectiveType === '4g' && !connection.saveData && !document.hidden && host.state === 'LIVE_IDLE') {
      const { events, realm } = host.diagnostics();
      const idle = performance.now() - events.at(-1).at;
      if (realm === 'study' && idle >= 3000) {
        const link = document.createElement('link');
        link.rel = 'prefetch';
        link.as = 'fetch';
        link.href = adjacentRoom;
        link.dataset.v18Prefetch = direction.current;
        document.head.append(link);
        return;
      }
    }
    timer = setTimeout(check, 300);
  }
  timer = setTimeout(check, 3000);
  return () => clearTimeout(timer);
}

const entryLabels = {study: '书房', conservatory: '花房', archive: '人物档案馆', magazine: '杂志'};

function titleFor(id) {
  return id === 'study' ? '随意走走' : realmLabels[id];
}

function intentFor(id, extras = {}) {
  const route = '#/' + id;
  const intent = resolveV18Route(route);
  return { ...intent, via: id, focusKey: id, ...extras };
}

function RealmApp() {
  const [current, setCurrent] = useState('study');
  const [reader, setReader] = useState(false);
  const [selected, setSelected] = useState('study');
  const [tier, setTier] = useState(null);
  const [Quality, setQuality] = useState(null);
  const [title, setTitle] = useState('study');
  const [titleHidden, setTitleHidden] = useState(false);
  const [canShowQuality, setCanShowQuality] = useState(false);
  const stage = useRef(null), canvas = useRef(null), ready = useRef(null), layerTitle = useRef(null);
  const direction = useRef(null), positions = useRef(new Map());
  const chooseTier = async grade => (await ready.current)?.changeTier(grade);
  const modalReader = reader && tier !== 'read';

  useEffect(() => {
    const parent = stage.current.parentElement;
    const poster = window.v18Poster;
    let stopPrefetch;
    let disposed = false;
    let firstPaperTab = false;
    function showReader(intent) {
      parent.dataset.interface = 'READ_2D';
      flushSync(() => setReader(true));
      firstPaperTab = Boolean(intent?.initial && currentScreen() !== 'magazine');
      if (!firstPaperTab) layerTitle.current?.focus({ preventScroll: currentScreen() !== 'magazine' });
    }
    function fallback(intent) {
      poster?.restore();
      setCanShowQuality(true);
      flushSync(() => { setSelected('magazine'); setTier('read'); });
      showReader(intent);
    }
    const hostReady = mountHost({
      onTier: setTier, stage: stage.current, canvas: canvas.current,
      openDomRoute: fallback, openGlobalLayer: showReader, closeGlobalLayer: () => setReader(false),
      onIntent(intent) { setSelected(intent.realm === 'global' ? 'magazine' : intent.realm); },
      onApproach() { setTitleHidden(true); },
      onMount(id) { setTitle(id); setTitleHidden(false); },
      openInterface(intent, signal) {
        const frame = stage.current.querySelector('canvas');
        if (!signal.aborted && frame.isConnected) poster?.reveal(frame);
        setCanShowQuality(true);
        parent.dataset.interface = 'OPEN_3D';
        setCurrent(intent.realm);
        setReader(false);
      },
      restoreFocus(intent, signal) {
        if (intent.initial) return;
        return new Promise(resolve => requestAnimationFrame(() => {
          if (!signal.aborted) {
            const pos = intent.restore;
            if (pos) window.scrollTo({ top: pos.scrollY, behavior: 'instant' });
            const buttons = parent.querySelectorAll('button[data-focus-key]');
            Array.from(buttons).find(button => button.dataset.focusKey === (pos?.focusKey ?? intent.focusKey))?.focus({ preventScroll: true });
            if (pos && scrollY !== pos.scrollY) window.scrollTo({ top: pos.scrollY, behavior: 'instant' });
          }
          resolve();
        }));
      },
    }).catch(() => { if (!disposed) fallback({ initial: true }); return null; });
    ready.current = hostReady;
    hostReady.then(host => {
      if (host && !disposed) stopPrefetch = watchPrefetch(host, direction);
    });
    async function sync(initial = false) {
      const resolved = resolveV18Route(location.hash, location.search);
      if (!resolved?.screen) { location.reload(); return; }
      const host = await hostReady;
      if (!host || disposed) return;
      parent.dataset.interface = 'OPENING';
      await host.request({ ...resolved, via: resolved.screen, initial, restore: history.state?.v18Position });
    }
    const onPop = () => void sync().catch(() => fallback());
    const onKey = event => {
      delete parent.dataset.programmatic;
      if (firstPaperTab && event.key === 'Tab') {
        firstPaperTab = false;
        if (!event.shiftKey && document.activeElement === document.body && layerTitle.current) {
          event.preventDefault();
          layerTitle.current.focus({ preventScroll: true });
        }
      }
      if (event.key === 'Escape' && history.state?.v18Origin) {
        event.preventDefault(); parent.dataset.interface = 'CLOSING'; history.back();
      }
    };
    window.addEventListener('popstate', onPop);
    window.addEventListener('keydown', onKey);
    void sync(true).catch(() => fallback({ initial: true }));
    return () => {
      disposed = true;
      stopPrefetch?.();
      void hostReady.then(host => host?.dispose?.());
      window.removeEventListener('popstate', onPop);
      window.removeEventListener('keydown', onKey);
    };
  }, []);

  useEffect(() => {
    if (!canShowQuality || Quality) return;
    let disposed = false;
    const load = () => import('./lighting/LightingControl.jsx').then(module => {
      if (!disposed) setQuality(() => module.RealmQuality);
    }).catch(() => {});
    const idle = window.requestIdleCallback ? requestIdleCallback(load,{timeout:1000}) : setTimeout(load,0);
    return () => { disposed = true; (window.cancelIdleCallback ?? clearTimeout)(idle); };
  }, [canShowQuality, Quality]);

  useEffect(() => {
    // Study and its paper fallback have scoped subsets in the critical CSS.
    if (!canShowQuality || title === 'study') return;
    const fonts = ['F1-400', 'F6-400', 'F4-400i'];
    function load() {
      for (const font of fonts) {
        if (document.querySelector(`[data-realm-title-font="${font}"]`)) continue;
        const sheet = document.createElement('link');
        sheet.rel = 'stylesheet'; sheet.href = base + 'fonts/' + font + '.css';
        sheet.dataset.realmTitleFont = font;
        document.head.append(sheet);
      }
    }
    const idle = window.requestIdleCallback ? requestIdleCallback(load, {timeout:1000}) : setTimeout(load,0);
    return () => (window.cancelIdleCallback ?? clearTimeout)(idle);
  }, [canShowQuality, title]);

  function visit(id, event) {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    const parent = stage.current.parentElement;
    if (event.nativeEvent.isTrusted) delete parent.dataset.programmatic;
    else parent.dataset.programmatic = 'true';
    const fromId = currentScreen();
    const from = {
      route: location.hash, realm: current, iface: realmIds[current],
      focusKey: id, scrollY, pose: current + '.overview',
    };
    positions.current.set(fromId, from);
    history.replaceState({ ...history.state, v18Position: from }, '');
    const intent = intentFor(id);
    if (id !== fromId) history.pushState({
      v18Origin: { v: 18, from, to: { route: intent.route, iface: intent.iface, focusKey: id }, at: performance.now() },
      v18Position: positions.current.get(id),
    }, '', intent.route);
    parent.dataset.interface = 'OPENING';
    void ready.current.then(host => {
      if (host) return host.request(intent);
      if (id === 'magazine') layerTitle.current?.focus();
    });
  }

  return <main className="realm-page" data-interface="CLOSED" data-realm={current}>
    <section inert={modalReader || undefined} ref={stage} className="realm-stage" aria-label={realmLabels[current]}><canvas ref={canvas} aria-hidden="true" /><img className="realm-poster" data-v18-poster="" alt="" aria-hidden="true" fetchPriority="high" suppressHydrationWarning /></section>
    <header inert={modalReader || undefined} className="realm-menu">
      <div className="realm-titles" data-leaving={titleHidden || undefined}>
        <h1>{titleFor(title)}</h1><span className="realm-colophon" lang="en">{title === 'study' ? realmCaptions.colophon : realmCaptions['realm.' + title]}</span>{title === 'study' && <p className="realm-subtitle">从六条线索、一些写下的片段和一个没想完的问题，随意走走。</p>}
      </div>
      <nav aria-label="选择空间" data-focus-key="study-objects">{Object.entries(entryLabels).map(([id, name]) =>
        <form key={id} action={'#/' + id} onSubmit={event => visit(id, event)}>
          <input type="hidden" name="v18" value="1" />
          <button type="submit" data-focus-key={id} aria-current={id === selected ? 'page' : undefined}
            onFocus={() => { direction.current = id; }} onPointerEnter={() => { direction.current = id; }}
            onPointerLeave={event => { if (document.activeElement !== event.currentTarget) direction.current = null; }}
            onBlur={() => { direction.current = null; }}>{name}</button>
        </form>)}</nav>
    </header>
    {Quality && tier && !reader && <aside className="realm-options"><Quality value={tier} onChange={chooseTier} /></aside>}
    {reader && <section className="realm-reader" data-read={tier === 'read' || undefined} aria-labelledby="realm-reader-title">
      <h2 ref={layerTitle} id="realm-reader-title" tabIndex="-1">文字版</h2>
      <p><a href="./stories.html">阅读手记</a></p>
      {tier === 'read' && <><p>在浏览器中打开可看到完整的立体空间</p>
        {Quality && <Quality value={tier} onChange={chooseTier} />}
        <button type="button" onClick={() => chooseTier('lite')}>仍要看 3D</button></>}
      {tier !== 'read' && <a href="#/study" onClick={event => {
        event.preventDefault();
        if (history.state?.v18Origin) history.back();
        else visit('study', event);
      }}>返回房间</a>}
    </section>}
  </main>;
}

if (v18) history.scrollRestoration = 'manual';
if (v18 && currentScreen()) hydrateRoot(document.getElementById('realm-root'), <RealmApp />);
else import('./App.jsx').then(({ default: App }) => createRoot(document.getElementById('root')).render(<App />));
