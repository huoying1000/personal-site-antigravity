import React, { useEffect, useRef, useState } from 'react';
import { createRoot, hydrateRoot } from 'react-dom/client';
import { flushSync } from 'react-dom';
import realmLabels from './theme/realm-labels.json';
import realmCaptions from '../content-packs/captions.en.json';
import { realmIds, realmScreen, resolveV18Route } from './realms/v18-routes.mjs';
import adjacentRoom from './scene/assets/room-c2.glb?url';
import {blenderModel, blenderScene, blenderLightmap, studyBlender, studyC, studyCModel, studyCScene, studyFit, studyImages, studyModel, studyPhone, studyViews} from './realms/temp/study-assets.mjs';

const v18 = new URLSearchParams(location.search).get('v18') === '1';
const currentScreen = () => realmScreen(location.hash, location.search);
const base = import.meta.env.BASE_URL;

// The read layer (magazine, fault pages) is its own chunk: the first screen never pays for it.
let readChunk;
function loadRead() {
  readChunk ??= Promise.all([
    import('./read/MagazineView.jsx'),
    import('./read/FaultPage.jsx'),
    import('./read/RoomPlaceholder.jsx'),
    import('./read/NowCalendarView.jsx'),
  ]).then(([magazine, fault, placeholder, nowCalendar]) => ({
    Magazine: magazine.default,
    Fault: fault.default,
    InAppHint: fault.InAppHint,
    Placeholder: placeholder.default,
    NowCalendar: nowCalendar.default,
  })).catch(() => { readChunk = undefined; return null; });
  return readChunk;
}
const css = name => getComputedStyle(document.documentElement).getPropertyValue(name).trim();
const posterFor = (period, size) => `v18/poster/study-${period || 'afternoon'}-${size}.webp`;
// §2.9 in-app browsers: the reader is told once per session that the full room opens in a browser.
const inAppBrowser = /MicroMessenger|QQ\/|Weibo|DingTalk|AlipayClient|FBAN|FBAV|Instagram|Line\//i.test(navigator.userAgent);
const hintKey = 'v18:inapp-hint-dismissed';
const catalogUrl = import.meta.env.BASE_URL + 'packs/manifest.v1.json';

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
    void (studyBlender() ? import('./realms/study-blender/study-blender.realm.mjs') : studyC() ? import('./realms/study-c/study-c.realm.mjs') : import('./realms/temp/v17-desk.realm.mjs')).catch(() => {});
  }
  const { mountBrowserHost } = await hostModule;
  return mountBrowserHost({ ...ports, markGPU });
}

function preloadStudy(canvas) {
  const connection = navigator.connection;
  const grade = new URLSearchParams(location.search).get('grade');
  if (currentScreen() !== 'study' || grade === 'read' || connection?.saveData ||
      connection?.effectiveType !== '4g' || inAppBrowser || (studyBlender() && studyPhone())) return;
  try { if (!grade && localStorage.getItem('v18:tier:1') === 'read') return; } catch { /* Storage is optional. */ }
  // No WebGL, no 17 MB room: a throwaway context answers before anything is preloaded.
  try { const probe = document.createElement('canvas'); if (!(probe.getContext('webgl2') || probe.getContext('webgl'))) return; } catch { return; }
  const period = document.documentElement.dataset.period;
  const urls = studyBlender() ? [blenderModel, blenderScene, blenderLightmap(new URLSearchParams(location.search).get('lp') ?? period)] :
    studyC() ? [studyCModel, studyCScene] : [studyModel, studyViews, ...studyImages(period, studyFit(canvas))];
  for (const url of urls) {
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

// Rooms that have no built scene yet. Their paper-layer entry is a placeholder page, never the magazine.
const unbuiltRooms = ['conservatory', 'archive'];
const entryLabels = {study: '书房', conservatory: '花房', archive: '人物档案馆', magazine: '杂志'};
const studyNavEntries = [['study', '书房'], ['conservatory', '花房'], ['archive', '人物档案馆']];
const readerRooms = {study: '书房', conservatory: '花房', archive: '人物档案馆', magazine: '杂志', now: '此刻'};

// V18 first-screen sprint: the lamp-over-the-star-chart cover. Pure DOM; the static copy in index.html must match.
const coverFragments = [
  ['此刻', '开学一个月，数学课从坐满到空一半'],
  ['旅行与城市', '8 月 23 日：坐高铁去香港'],
  ['思想', '喜欢实验，也害怕达不到薪资预期'],
  ['动手', '用 Codex 管一个电影社项目'],
  ['兴趣', '买 iPad 之前，先把它放进整个学习流程'],
  ['旅行与城市', '贵阳：七月的生日短途'],
];
const coverDoors = [['study', '进书房'], ['conservatory', '花房'], ['archive', '人物档案馆']];
const coverPrint = 'v18/curated/prints/print-rijks-rppao29112-';
const coverActive = () => document.documentElement.hasAttribute('data-v18-cover');

function Cover({ onEnter, coverRef }) {
  const entry = (id, label, extra) => <form key={id} action={'#/' + id} onSubmit={event => onEnter(id, event)} {...extra}>
    <input type="hidden" name="v18" value="1" /><button type="submit" data-cover-entry={id}>{label}</button></form>;
  return <section ref={coverRef} className="realm-cover" aria-labelledby="cover-title">
    <div className="cover-room" aria-hidden="true">
      <span className="cover-pool"></span><span className="cover-ring"></span><span className="cover-ring"></span>
      <figure className="cover-print"><img src={coverPrint + '600.webp'} srcSet={coverPrint + '600.webp 600w, ' + coverPrint + '1200.webp 1200w'}
        sizes="(max-width: 760px) 56vw, 30vw" width="1200" height="1009" alt="" decoding="async" loading="lazy" /></figure>
      <span className="cover-shade"></span>
      <ul className="cover-frags">{coverFragments.map(([section, title], index) =>
        <li key={index} className={'f' + (index + 1)}><b>{section}</b>{title}</li>)}</ul>
    </div>
    <div className="cover-copy">
      <span className="cover-sig">姚承瀚 · 手记</span>
      <h1 id="cover-title"><span>随意</span><span>走走</span></h1>
      <span className="cover-colophon" lang="en">{realmCaptions.colophon}</span>
      <p className="cover-lede">顺着六条线索、几段写下的片段和一个没想完的问题，随意走走。</p>
      <nav className="cover-doors" aria-label="选择空间">{coverDoors.map(([id, label]) => entry(id, label))}</nav>
    </div>
    {entry('magazine', '快速阅读', { className: 'cover-quick' })}
    <p className="cover-hint" aria-hidden="true">移动光标，光跟着走</p>
    <p className="cover-credit">星图 · <span lang="en">Johannes van Loon, 1660/1708 · Rijksmuseum</span></p>
  </section>;
}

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
  const [views, setViews] = useState(null);
  const [faultKind, setFaultKind] = useState(null);
  const [placeholder, setPlaceholder] = useState(null);
  const [cap, setCap] = useState(null);
  const [covered, setCovered] = useState(coverActive);
  const [mounted, setMounted] = useState(false); // the corner link is not in the static markup: add it after hydration
  useEffect(() => setMounted(true), []);
  const coverEl = useRef(null), coverStart = useRef(null);
  const [hintOff, setHintOff] = useState(() => { try { return sessionStorage.getItem(hintKey) === '1'; } catch { return false; } });
  const fault = useRef({ retry: null });
  const stage = useRef(null), canvas = useRef(null), ready = useRef(null), layerTitle = useRef(null);
  const direction = useRef(null), positions = useRef(new Map()), visitRef = useRef(null);
  const chooseTier = async grade => (await ready.current)?.changeTier(grade);
  const modalReader = reader && tier !== 'read';
  const showPlaceholder = Boolean(placeholder && views?.Placeholder && !faultKind && placeholder === selected);
  const showNow = Boolean(selected === 'now' && views?.NowCalendar && !faultKind && !showPlaceholder);

  useEffect(() => {
    const parent = stage.current.parentElement;
    let stopPrefetch;
    let disposed = false;
    let firstPaperTab = false;
    async function showReader(intent, signal) {
      const loaded = await loadRead();
      if (disposed || signal?.aborted) return;
      parent.dataset.interface = 'READ_2D';
      // A room that is not built yet reaches this layer from a live 3D realm too: show its placeholder page.
      const room = !intent?.reason && unbuiltRooms.includes(intent?.screen) ? intent.screen : null;
      flushSync(() => {
        if (loaded) setViews(loaded);
        if (intent?.screen === 'now' || intent?.screen === 'magazine') setSelected(intent.screen);
        setPlaceholder(room);
        if (intent?.screen === 'now' || intent?.screen === 'magazine') setFaultKind(null);
        setReader(true);
      });
      firstPaperTab = Boolean(intent?.initial && currentScreen() !== 'magazine' && currentScreen() !== 'now');
      // The magazine restores a cold article return itself. Room navigation may reuse the mounted view.
      if (!intent?.initial) {
        const previous = intent?.restore?.focusKey;
        const links = parent.querySelectorAll('.v18-magazine [data-read-route]');
        const entry = Array.from(links).find(link => link.dataset.readRoute === previous);
        (entry || layerTitle.current)?.focus({ preventScroll: !entry });
      }
    }
    // intent.reason (set by the host): nowebgl | contextlost | assets404 | manifest404. A room route shows that
    // reason's fault page; "read" navigates to #/magazine, so Back returns to the fault page.
    function fallback(intent, signal) {
      window.v18Poster?.restore();
      setCanShowQuality(true);
      const study = intent?.screen === 'study';
      const requested3d = study && intent.initial && new URLSearchParams(location.search).get('grade') === 'lite';
      const reason = intent?.reason ?? (requested3d ? 'nowebgl' : null);
      // §2.9 + 20.3: inside an in-app browser the 3D room is not available (or was limited): open the magazine at once
      // instead of waiting on a loading page. history.replaceState keeps Back from trapping on a route that just forwarded.
      if (study && intent.initial && inAppBrowser) {
        const target = '#/magazine';
        history.replaceState(history.state, '', location.pathname + location.search + target);
        parent.dataset.wechat = 'magazine';
        return fallback({ ...intent, screen: 'magazine', realm: 'global', route: target, reason: null }, signal);
      }
      if (study && !reason) {
        firstPaperTab = false;
        parent.dataset.interface = 'READ_2D';
        flushSync(() => {
          setCurrent('study'); setTitle('study'); setTitleHidden(false);
          setSelected('study'); setTier('read'); setFaultKind(null); setPlaceholder(null); setReader(false);
        });
        if (!intent.initial) {
          const key = intent.restore?.focusKey ?? 'study';
          const buttons = parent.querySelectorAll('.realm-menu button[data-focus-key]');
          Array.from(buttons).find(button => button.dataset.focusKey === key)?.focus({ preventScroll: true });
        }
        return;
      }
      const isNow = intent?.screen === 'now';
      const magazine = !isNow && (intent?.screen === 'magazine' || intent?.realm === 'global');
      const room = !magazine && !isNow && !reason && unbuiltRooms.includes(intent?.screen) ? intent.screen : null;
      flushSync(() => {
        setSelected(isNow ? 'now' : magazine ? 'magazine' : intent?.screen ?? intent?.realm ?? 'study');
        setTier('read');
        setFaultKind(magazine || isNow ? null : reason);
        setPlaceholder(room);
      });
      return showReader(intent, signal);
    }
    // §2.7: the catalog (pack:sync manifest) is requested once the host is up; a 404 lands on its own fault page.
    async function checkCatalog(host) {
      try {
        const response = await fetch(catalogUrl);
        if (!response.ok) throw new Error('catalog ' + response.status);
        if ((await response.json())?.schema !== 'v18/pack-manifest@1') throw new Error('catalog schema');
        return true;
      } catch {
        if (!disposed) await host.fault('manifest404');
        return false;
      }
    }
    fault.current.retry = async () => { // "再试一次" on the catalog page
      const response = await fetch(catalogUrl, { cache: 'no-cache' }).catch(() => null);
      if (!response?.ok) return false;
      await (await ready.current)?.changeTier('lite');
      return true;
    };
    const startHost = () => mountHost({
      onTier: setTier, stage: stage.current, canvas: canvas.current,
      openDomRoute: fallback, openGlobalLayer: showReader, closeGlobalLayer: () => setReader(false),
      onIntent(intent) { setSelected(intent.screen === 'now' ? 'now' : intent.realm === 'global' ? 'magazine' : intent.realm); },
      onApproach() { setTitleHidden(true); },
      onMount(id) { setTitle(id); setTitleHidden(false); },
      openInterface(intent, signal) {
        const frame = stage.current.querySelector('canvas');
        if (!signal.aborted && frame.isConnected) window.v18Poster?.reveal(frame);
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
    }).catch(() => { if (!disposed) void fallback({ initial: true, reason: 'assets404' }); return null; });
    // Cover: nothing of the 3D study (host, three, GLB, Poster) is requested until the visitor walks in.
    const hostReady = coverActive()
      ? new Promise(resolve => { coverStart.current = () => { coverStart.current = null; resolve(startHost()); }; })
      : startHost();
    ready.current = hostReady;
    hostReady.then(host => {
      if (host && !disposed) { stopPrefetch = watchPrefetch(host, direction); void checkCatalog(host); }
    });
    async function sync(initial = false) {
      const resolved = resolveV18Route(location.hash, location.search);
      if (!resolved?.screen) { location.reload(); return; }
      const host = await hostReady;
      if (!host || disposed) return;
      parent.dataset.interface = 'OPENING';
      const restore = history.state?.v18Position;
      await host.request({ ...resolved, via: resolved.screen, initial, restore });
      // Back can land while the first load of the room is still finishing (e.g. a cover entry that left during it):
      // that request then resolves without its own focus step, so return focus to the entry the reader left from.
      if (initial || !restore?.focusKey) return;
      await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
      const active = document.activeElement;
      if (!disposed && location.hash === resolved.route && !parent.querySelector('.realm-reader') &&
          (!active || active === document.body || !active.isConnected)) {
        const buttons = parent.querySelectorAll('.realm-menu button[data-focus-key]');
        Array.from(buttons).find(button => button.dataset.focusKey === restore.focusKey)?.focus({ preventScroll: true });
      }
    }
    const onPop = () => {
      // A hash change while the cover is up (typed URL, history): leave the cover for that route.
      if (coverStart.current) { if (currentScreen() !== 'study') leaveCover(); return; }
      void sync().catch(() => void fallback());
    };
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
    const onHot = event => visitRef.current(event.detail.id, synthetic(), event.detail.key);
    window.addEventListener('popstate', onPop);
    window.addEventListener('keydown', onKey);
    window.addEventListener('v18:visit', onHot);
    void sync(true).catch(() => void fallback({ initial: true }));
    return () => {
      disposed = true;
      stopPrefetch?.();
      void hostReady.then(host => host?.dispose?.());
      window.removeEventListener('popstate', onPop);
      window.removeEventListener('keydown', onKey);
      window.removeEventListener('v18:visit', onHot);
    };
  }, []);

  useEffect(() => {
    if (!canShowQuality || Quality) return;
    let disposed = false;
    // The device ceiling comes from the same function the host's tier probe uses, so the picker and the host agree.
    const load = () => Promise.all([import('./lighting/LightingControl.jsx'), import('./realms/host/tier-probe.mjs')]).then(([module, probe]) => {
      if (disposed) return;
      setCap(probe.deviceCap(navigator.userAgent, navigator.maxTouchPoints));
      setQuality(() => module.RealmQuality);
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

  function leaveCover() {
    if (!coverStart.current) return;
    document.documentElement.removeAttribute('data-v18-cover');
    window.v18Poster ??= window.attachRealmPoster?.();
    flushSync(() => setCovered(false));
    coverStart.current();
  }
  function enterFromCover(id, event) {
    event.preventDefault();
    const el = coverEl.current;
    if (!el || el.dataset.leaving !== undefined) return;
    const go = () => {
      const programmatic = !event.nativeEvent?.isTrusted;
      leaveCover();
      const target = stage.current.parentElement.querySelector(`.realm-menu button[data-focus-key="${id}"]`);
      if (id === 'study') target?.focus({ preventScroll: true });
      else visit(id, { ...synthetic(), nativeEvent: { isTrusted: !programmatic } });
    };
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) { go(); return; }
    el.dataset.leaving = '';
    setTimeout(go, 560);
  }

  useEffect(() => {
    // The warm light follows the pointer (or a finger dragging on the cover); one rAF loop only while it is still moving.
    const el = coverEl.current;
    if (!covered || !el || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const frags = Array.from(el.querySelectorAll('.cover-frags li'));
    let x = null, y = null, tx, ty, raf = 0;
    const print = el.querySelector('.cover-print');
    const home = () => { const r = print.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; };
    const set = (name, value) => el.style.setProperty(name, value);
    function step() {
      raf = 0;
      x += (tx - x) * .14; y += (ty - y) * .14;
      set('--lx', x.toFixed(1) + 'px'); set('--ly', y.toFixed(1) + 'px');
      // The sheet tips toward the light and its shadow falls away from it.
      const p = print.getBoundingClientRect(), clamp = v => Math.max(-1, Math.min(1, v));
      const dx = clamp((x - p.x - p.width / 2) / p.width), dy = clamp((y - p.y - p.height / 2) / p.height);
      set('--ry', (dx * 7).toFixed(2) + 'deg'); set('--rx', (5 - dy * 6).toFixed(2) + 'deg');
      set('--sx', (-dx * 30).toFixed(1) + 'px'); set('--sy', (30 - dy * 26).toFixed(1) + 'px');
      const reach = Math.max(innerWidth, innerHeight) * .34;
      for (const li of frags) {
        const b = li.getBoundingClientRect();
        const d = Math.hypot(b.x + b.width / 2 - x, b.y + b.height / 2 - y);
        li.style.setProperty('--lit', Math.max(0, Math.min(1, 1.3 - d / reach)).toFixed(2));
      }
      if (Math.abs(tx - x) + Math.abs(ty - y) > .5) raf = requestAnimationFrame(step);
    }
    function aim(px, py) {
      if (x === null) [x, y] = home();
      tx = px; ty = py;
      if (!raf) raf = requestAnimationFrame(step);
    }
    const move = event => { if (event.pointerType === 'mouse' || event.buttons) aim(event.clientX, event.clientY); };
    const down = event => { if (event.pointerType !== 'mouse' && !event.target.closest('button')) aim(event.clientX, event.clientY); };
    const leave = () => { if (x !== null) aim(...home()); };
    el.addEventListener('pointermove', move);
    el.addEventListener('pointerdown', down);
    el.addEventListener('pointerleave', leave);
    return () => { cancelAnimationFrame(raf); el.removeEventListener('pointermove', move); el.removeEventListener('pointerdown', down); el.removeEventListener('pointerleave', leave); };
  }, [covered]);

  function visit(id, event, key = id) {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    const parent = stage.current.parentElement;
    if (event.nativeEvent.isTrusted) delete parent.dataset.programmatic;
    else parent.dataset.programmatic = 'true';
    const fromId = currentScreen();
    const from = {
      route: location.hash, realm: current, iface: realmIds[current],
      focusKey: key, scrollY, pose: current + '.overview',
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

  visitRef.current = visit;

  function faultAction(id) {
    if (id === 'read') { visit('magazine', synthetic()); return; }
    if (id === 'retry' && faultKind === 'manifest404') { void fault.current.retry(); return; }
    void chooseTier('lite'); // retry3d, or retry for a room that did not arrive: try the room again
  }
  const synthetic = () => ({ metaKey: false, ctrlKey: false, shiftKey: false, altKey: false, preventDefault() {}, nativeEvent: { isTrusted: true } });
  function reloadStudy(grade) {
    // A direct magazine link has no room to resume. Keep the magazine history entry.
    const url = new URL(location.href);
    url.hash = intentFor('study').route;
    if (grade) url.searchParams.set('grade', grade);
    if (location.href !== url.href) history.pushState(null, '', url);
    location.reload();
  }
  function closeReader() {
    if (history.state?.v18Origin) { history.back(); return; }
    reloadStudy();
  }
  async function retryReader3d() {
    const host = await ready.current;
    if (!host?.active) { reloadStudy('lite'); return; }
    await host.changeTier('lite');
  }
  function dismissHint() {
    setHintOff(true);
    try { sessionStorage.setItem(hintKey, '1'); } catch { /* Storage is optional. */ }
  }

  return <main className="realm-page" data-interface="CLOSED" data-realm={current}>
    <Cover onEnter={enterFromCover} coverRef={coverEl} />
    <section inert={modalReader || undefined} ref={stage} className="realm-stage" aria-label={realmLabels[current]}><canvas ref={canvas} aria-hidden="true" /><img className="realm-poster" data-v18-poster="" alt="" aria-hidden="true" fetchPriority="high" suppressHydrationWarning /></section>
    <header inert={modalReader || (reader && Boolean(views)) || undefined} className="realm-menu">
      <div className="realm-titles" data-leaving={titleHidden || undefined}>
        <h1>{titleFor(title)}</h1><span className="realm-colophon" lang="en">{title === 'study' ? realmCaptions.colophon : realmCaptions['realm.' + title]}</span>{title === 'study' && <p className="realm-subtitle">顺着六条线索、几段写下的片段和一个没想完的问题，随意走走。</p>}
      </div>
      <nav aria-label="选择空间" data-focus-key="study-objects">{studyNavEntries.map(([id, name]) =>
        <form key={id} action={'#/' + id} onSubmit={event => visit(id, event)}>
          <input type="hidden" name="v18" value="1" />
          <button type="submit" data-focus-key={id} aria-current={id === selected ? 'page' : undefined}
            onFocus={() => { direction.current = id; }} onPointerEnter={() => { direction.current = id; }}
            onPointerLeave={event => { if (document.activeElement !== event.currentTarget) direction.current = null; }}
            onBlur={() => { direction.current = null; }}>{name}</button>
        </form>)}</nav>
      {mounted && <form className="realm-quick" action="#/magazine" onSubmit={event => visit('magazine', event, 'quick-read')}>
                <input type="hidden" name="v18" value="1" />
                <button type="submit" data-focus-key="quick-read">快速阅读</button>
              </form>}
    </header>
    {Quality && tier && !reader && <aside className="realm-options"><Quality value={tier} cap={cap} onChange={chooseTier} /></aside>}
    {reader && <section className="realm-reader" data-read={tier === 'read' || undefined} data-fault={faultKind || undefined}
      aria-labelledby={showPlaceholder ? 'v18-room-title' : faultKind ? 'v18-fault-title' : showNow ? 'v18-now-title' : views ? 'v18-mag-title' : 'realm-reader-title'}>
      {views ? <>
        {tier === 'read' && inAppBrowser && !hintOff && <views.InAppHint onDismiss={dismissHint} />}
        {showPlaceholder
          ? <views.Placeholder name={realmLabels[placeholder]} titleRef={layerTitle}
              onStudy={() => visit('study', synthetic())} onMagazine={() => visit('magazine', synthetic())} />
          : faultKind
          ? <views.Fault kind={faultKind} titleRef={layerTitle} onAction={faultAction} />
          : showNow
          ? <views.NowCalendar titleRef={layerTitle} accent={css('--realm-accent')}
              rooms={readerRooms} activeRoom={selected} onVisit={visit} onBack={closeReader}
              onRetry3d={tier === 'read' ? retryReader3d : undefined} />
          : <views.Magazine titleRef={layerTitle} accent={css('--realm-accent')} peopleHref={null}
              poster={{ wide: posterFor(document.documentElement.dataset.period, '1440w'), narrow: posterFor(document.documentElement.dataset.period, '1440w') }}
              rooms={readerRooms} activeRoom={selected} onVisit={visit} onBack={closeReader}
              onRetry3d={tier === 'read' ? retryReader3d : undefined} />}
      </> : <>
        {/* The read chunk did not arrive: keep the plain text layer so the page still reads, operates and returns. */}
        <h2 ref={layerTitle} id="realm-reader-title" tabIndex="-1">文字版</h2>
        <p><a href="./stories.html">阅读手记</a></p>
        {tier === 'read' && <>{Quality && <Quality value={tier} cap={cap} onChange={chooseTier} />}<button type="button" onClick={retryReader3d}>仍要看 3D</button></>}
        {tier !== 'read' && <a href="#/study" onClick={event => { event.preventDefault(); closeReader(); }}>返回房间</a>}
      </>}
    </section>}
  </main>;
}

if (v18) history.scrollRestoration = 'manual';
if (v18 && currentScreen()) hydrateRoot(document.getElementById('realm-root'), <RealmApp />);
// Entered a legacy-owned route (e.g. a piece from the fault page) inside the v18 flag? Back to a room route reloads
// into the room layer; otherwise that document never mounts it and the reader would come back to a bare legacy page.
else {
  if (v18) addEventListener('popstate', () => { if (currentScreen()) location.reload(); });
  import('./App.jsx').then(({ default: App }) => createRoot(document.getElementById('root')).render(<App />));
}
