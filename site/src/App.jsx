import { lowSceneQuality } from './scene-quality.js';
import React, { useCallback, useEffect, useLayoutEffect, useRef, useState } from 'react';
import { createPortal, flushSync } from 'react-dom';
import {
  AnimatePresence, LayoutGroup, MotionConfig, animate, motion,
  useIsPresent, useMotionTemplate, useMotionValue, useSpring,
} from 'motion/react';
import {deskV17Enabled} from './desk/v17-clock.mjs';
import DeskHome from './desk/DeskHome.jsx';
import { firstStory, firstEvent, storyOpening } from './first-visit.js';
import { useSystemReducedMotion } from './desk/a23-intent.mjs';
import content from './content.json';
import realmCaptions from '../content-packs/captions.en.json';
import realmLabels from './theme/realm-labels.json';
import { readSpaceHash, spaceHash } from './space-routes.js';
import './spaces.css';
import './content.css';
import './scatter.css';
import Atlas from './Atlas.jsx';
import GlobalSearch from './GlobalSearch.jsx';
import BookScenePreview from './scene/BookScenePreview.jsx';
import { BOOK_STORY_ID, useBookStory } from './scene/useBookStory.js';
import { eventKey, hasMapParent, isAlias, leaveMapEntry, readMapEntry, storyLink, subscribeMap, writeMapEntry } from './scene/map-data.js';
import { RoomHours, RealmQuality } from './lighting/LightingControl.jsx';
import SoundControl from './audio/SoundControl.jsx';
import ReaderDesk, { ReaderHours, PrintInspect } from './reader/ReaderDesk.jsx';
import useLastVisit from './useLastVisit.js';
import { routeTransition } from './route-transition.js';

const STORIES = content.stories;
const BY_ID = new Map(STORIES.map(s => [s.id, s]));
function deferredPanel(importView) {
  let request;
  let view;
  return {
    get current() { return view; },
    load() {
      if (!request) {
        request = importView().then(module => { view = module.default; return view; })
          .catch(err => { request = undefined; throw err; });
      }
      return request;
    },
  };
}

const spacesPanel = deferredPanel(() => import('./SpacesLayer.jsx'));
const contentPanel = deferredPanel(() => import('./ContentLayer.jsx'));

if (typeof window !== 'undefined') {
  const warmPanels = () => {
    const run = () => {
      if (document.hidden || lowSceneQuality()) return;
      spacesPanel.load().catch(() => {});
      contentPanel.load().catch(() => {});
    };
    if (typeof window.requestIdleCallback === 'function') {
      window.requestIdleCallback(run, { timeout: 3000 });
    } else {
      window.setTimeout(run, 150);
    }
  };
  window.setTimeout(warmPanels, 1800);
}

function RoutePanel({ panel, label, onClose, children }) {
  const [View, setView] = useState(() => panel.current);
  const [failed, setFailed] = useState(false);
  const back = useRef(null);
  const closePending = useRef(onClose);
  closePending.current = onClose;

  useLayoutEffect(() => {
    if (View) return;
    back.current?.focus({ preventScroll: true });
    const escape = event => {
      if (event.key !== 'Escape' || event.repeat || event.defaultPrevented) return;
      event.preventDefault();
      closePending.current();
    };
    document.addEventListener('keydown', escape);
    return () => document.removeEventListener('keydown', escape);
  }, [View]);

  useEffect(() => {
    if (View) return;
    let current = true;
    panel.load().then(view => {
      if (current) setView(() => view);
    }).catch(() => {
      if (current) setFailed(true);
    });
    return () => { current = false; };
  }, [panel, View]);

  if (View) return children(View);
  return <section className="route-pending" role="dialog" aria-label={label}>
    <p role="status">{failed ? '页面暂未加载。刷新可重试。' : '正在打开' + label + '…'}</p>
    <button ref={back} type="button" onClick={onClose}>返回</button>
    {failed && <button type="button" onClick={() => location.reload()}>刷新重试</button>}
    <a href="./stories.html">文字版</a>
  </section>;
}

const ROOT_URL = () => location.pathname + location.search;
const readRoute = () => {
  const id = new URLSearchParams(location.hash.slice(1)).get('story');
  return BY_ID.has(id) ? id : null;
};
const SPRING = { type: 'spring', stiffness: 285, damping: 30, mass: 0.85 };
function Photo({ story, className = '', priority = false }) {
  const [failed, setFailed] = useState(false);
  const hasImage = !!(story.image || '');
  if (!hasImage) {
    return <div className={`photo-text-card tone-${story.tone || 'paper'} ${className}`.trim()} role="img" aria-label={`文字卡：${story.label}，暂无授权照片`}>
      <span className="photo-text-kicker">文字卡</span>
      <strong>{story.label}</strong>
      <small>{story.tags[0]} · 暂无授权照片</small>
    </div>;
  }
  if (failed) return <div className={`photo-fallback ${className}`} role="img" aria-label="配图未加载，故事仍可阅读"><span>{story.label}</span><small>配图暂时没打开</small></div>;
  return <img className={className} src={story.image} alt={story.photoAlt || ''} loading={priority ? 'eager' : 'lazy'} draggable="false" onError={() => setFailed(true)} />;
}

function useTactile(quiet) {
  const x = useMotionValue(0), y = useMotionValue(0);
  const suppressedUntil = useRef(0);
  return {
    x, y,
    dragProps: quiet ? {} : {
      drag: true, dragConstraints: { left: -28, right: 28, top: -24, bottom: 24 },
      dragElastic: 0.12, dragMomentum: true,
      dragTransition: { power: 0.18, timeConstant: 180, bounceStiffness: 220, bounceDamping: 22 },
      onDragStart: () => { suppressedUntil.current = Infinity; },
      onDragEnd: () => { suppressedUntil.current = performance.now() + 260; },
    },
    mayOpen: () => performance.now() > suppressedUntil.current,
  };
}

function usePaperTilt(quiet) {
  const frame = useRef(0);
  const stop = useCallback(node => {
    cancelAnimationFrame(frame.current);
    frame.current = 0;
    if (node) delete node.dataset.paperLift;
  }, []);
  useEffect(() => () => stop(), [stop]);
  return {
    onPointerMove(event) {
      if (quiet || event.pointerType !== 'mouse' || event.buttons ||
          !matchMedia('(min-width: 761px) and (hover: hover) and (pointer: fine)').matches) return;
      const node = event.currentTarget;
      const { clientX, clientY } = event;
      cancelAnimationFrame(frame.current);
      frame.current = requestAnimationFrame(() => {
        const rect = node.getBoundingClientRect();
        const x = Math.max(-1, Math.min(1, (clientX - rect.left) / rect.width * 2 - 1));
        const y = Math.max(-1, Math.min(1, (clientY - rect.top) / rect.height * 2 - 1));
        node.style.setProperty('--tilt-x', `${-y * 6.5}deg`);
        node.style.setProperty('--tilt-y', `${x * 6.5}deg`);
        node.style.setProperty('--glare-x', `${50 + 38 * x}%`);
        node.style.setProperty('--glare-y', `${50 + 38 * y}%`);
        node.style.setProperty('--shadow-x', `${-8 * x}px`);
        node.style.setProperty('--shadow-y', `${10 - 5 * y}px`);
        node.dataset.paperLift = '';
      });
    },
    stop,
  };
}

function Fragment({ story, index, quiet, onOpen, onHover, hidden, pageMovesAsGroup }) {
  const tactile = useTactile(quiet);
  const rotation = [-7, 6, -3, 4][index];
  const tilt = usePaperTilt(quiet);
  return <div className={`fragment-slot fragment-slot--${index}`}>
    <motion.button
      className={`fragment fragment--${story.tone}`} data-story-id={story.id} data-paper-still={quiet || undefined}
      aria-label={`${story.label} ${story.tags[0]} · 打开故事：${story.title}`} onClick={event => tactile.mayOpen() && onOpen(story.id, event.currentTarget)}
      onKeyDown={event => { if (!event.repeat && (event.key === 'Enter' || event.key === ' ')) { event.preventDefault(); onOpen(story.id, event.currentTarget); } }}
      onPointerEnter={() => onHover(story.id)} onPointerMove={tilt.onPointerMove}
      onPointerLeave={event => { tilt.stop(event.currentTarget); onHover(null); }}
      onPointerCancel={event => tilt.stop(event.currentTarget)}
      onPointerDown={event => tilt.stop(event.currentTarget)}
      onFocus={() => onHover(story.id)} onBlur={() => onHover(null)}
      style={{ x: tactile.x, y: tactile.y, visibility: hidden ? 'hidden' : 'visible', touchAction: 'pan-y' }}
      initial={pageMovesAsGroup ? false : { opacity: 0, y: quiet ? 0 : 16, rotate: quiet ? 0 : rotation - 3 }}
      animate={{ opacity: 1, y: 0, rotate: quiet ? 0 : rotation }}
      exit={pageMovesAsGroup ? undefined : { opacity: 0, y: quiet ? 0 : -10 }}
      whileHover={quiet ? {} : { rotate: rotation / 3, scale: 1.035 }}
      whileFocus={quiet ? {} : { rotate: rotation / 3, scale: 1.035 }}
      whileTap={quiet ? {} : { scale: 0.985 }}
      whileDrag={quiet ? {} : { scale: 1.045, rotate: rotation / 6, cursor: 'grabbing' }}
      transition={{ ...SPRING, opacity: { duration: quiet ? 0 : 0.22 } }}
      {...tactile.dragProps}
    >
      <div className="fragment-lift">
      <motion.div className="fragment-frame" layoutId={quiet ? undefined : `frame-${story.id}`} transition={quiet ? { duration: 0 } : SPRING}>
        <motion.div className="fragment-photo" layoutId={quiet ? undefined : `photo-${story.id}`}>
          <Photo story={story} priority />
          <span className="open-mark" aria-hidden="true">打开</span>
        </motion.div>
        <div className="fragment-caption"><span>{story.label}</span><small>{story.tags[0]}</small></div>
      </motion.div>
      </div>
    </motion.button>
  </div>;
}

function Sticker({ quiet, onOpen, onHover, hidden }) {
  const story = BY_ID.get('P102');
  const rawPeel = useMotionValue(15);
  const peel = useSpring(rawPeel, { stiffness: 460, damping: 30 });
  const clipped = useMotionTemplate`polygon(0% 0%,100% 0%,100% calc(100% - ${peel}px),calc(100% - ${peel}px) 100%,0% 100%)`;
  const tactile = useTactile(quiet);
  const raise = () => { rawPeel.set(quiet ? 15 : 47); onHover(story.id); };
  const settle = () => { rawPeel.set(15); onHover(null); };
  return <motion.button
    className="sticker" data-testid="peel-sticker" data-story-id={story.id} data-layout-key="sticker-P102"
    layoutId={quiet ? undefined : 'sticker-P102'}
    aria-label={`还没想完 有思路，然后呢？揭开看看：${story.title}`} aria-describedby="sticker-help"
    style={{ x: tactile.x, y: tactile.y, visibility: hidden ? 'hidden' : 'visible', touchAction: 'pan-y' }}
    initial={{ rotate: 8 }} animate={{ rotate: quiet ? 0 : 8 }}
    whileHover={quiet ? {} : { rotate: 2 }} whileTap={quiet ? {} : { scale: 0.97 }}
    transition={quiet ? { duration: 0 } : SPRING}
    onPointerEnter={raise} onPointerLeave={settle} onFocus={raise} onBlur={settle}
    onClick={event => tactile.mayOpen() && onOpen(story.id, event.currentTarget)}
    onKeyDown={event => { if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); onOpen(story.id, event.currentTarget); } }}
    {...tactile.dragProps}
  >
    <motion.span className="sticker-face" style={{ clipPath: quiet ? 'polygon(0% 0%,100% 0%,100% calc(100% - 15px),calc(100% - 15px) 100%,0% 100%)' : clipped }}>
      <span className="sticker-small">还没想完</span><span className="sticker-question">有思路，<br />然后呢？</span><span className="sticker-hint">揭开看看</span>
    </motion.span>
    <motion.span className="sticker-curl" style={{ width: quiet ? 15 : peel, height: quiet ? 15 : peel }} aria-hidden="true" />
    <span className="sticker-fold" aria-hidden="true" />
    <span id="sticker-help" className="sr-only">可轻拖贴纸，也可以直接点击或按回车打开故事。</span>
  </motion.button>;
}

function Reader({ deskTurn = false, story, originId, originLayoutId, quiet, trail, onPrevious, onRelated, onClose, onExit, onAssociation, associationFocus, associationScroll, embedded = false }) {
  const panel = useRef(null);
  const copy = useRef(null);
  const closeButton = useRef(null);
  const readerHeading = useRef(null);
  const present = useIsPresent();
  const [sweep, setSweep] = useState(null);
  const [inspected, setInspected] = useState(null);
  const [printReady, setPrintReady] = useState(null);
  const printTrigger = useRef(null);
  const printSource = useRef(null);
  function putBackPrint() {
    setInspected(null);
    printTrigger.current?.focus({preventScroll:true});
  }
  const [deskFade] = useState(() => deskTurn &&
    !document.documentElement.style.getPropertyValue('--desk-read-mix'));
  const changeLeaf = id => {
    if (!embedded && !quiet && document.documentElement.dataset.deskGraphics !== 'unavailable') setSweep(id);
    onRelated(id);
  };
  useEffect(() => {
    if (!present || quiet) setSweep(null);
  }, [present, quiet]);
  const association = useRef(null);
  const dragY = useMotionValue(0);
  const progressFrame = useRef(0);
  const [progress, setProgress] = useState({ value: 0, visible: false });
  useLayoutEffect(() => {
    if (!present) return;
    const restore = associationFocus && Number.isFinite(associationScroll);
    copy.current?.scrollTo(0, restore ? associationScroll : 0);
    const target = associationFocus ? association.current : readerHeading.current ?? closeButton.current;
    target?.focus({ preventScroll: restore || !associationFocus });
  }, [story.id, associationFocus, associationScroll, present]);
  useEffect(() => {
    const el = copy.current;
    if (!el) return;
    const apply = () => {
      const max = Math.max(0, el.scrollHeight - el.clientHeight);
      const visible = max > 4;
      const value = visible ? Math.min(1, Math.max(0, el.scrollTop / max)) : 0;
      setProgress(prev => Math.abs(prev.value - value) < 0.002 && prev.visible === visible ? prev : { value, visible });
    };
    const queue = () => {
      if (progressFrame.current) return;
      progressFrame.current = requestAnimationFrame(() => { progressFrame.current = 0; apply(); });
    };
    apply();
    el.addEventListener('scroll', queue, { passive: true });
    const observer = new ResizeObserver(queue);
    observer.observe(el);
    return () => {
      el.removeEventListener('scroll', queue);
      if (progressFrame.current) cancelAnimationFrame(progressFrame.current);
      observer.disconnect();
    };
  }, [story.id]);
  const handleKeys = event => {
    if (event.key === 'Escape') { event.preventDefault(); onClose(); return; }
    if (event.key !== 'Tab') return;
    const focusable = [...panel.current.querySelectorAll('button,a[href],summary,[tabindex="0"]')].filter(e => !e.disabled && e.tabIndex >= 0 && e.getClientRects().length);
    const first = focusable[0], last = focusable.at(-1);
    if (event.shiftKey && (document.activeElement === first || !panel.current.contains(document.activeElement))) { event.preventDefault(); last?.focus(); }
    else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first?.focus(); }
  };
  const storyCopy = (
      <div className="reader-copy" ref={copy}>
        <div className="reader-top"><span className="story-state">{story.tags[0]}</span>{!embedded && <SoundControl />}<button ref={closeButton} onClick={onClose} className="close-reader" aria-label="收起故事，回到原处">收起 <span aria-hidden="true">×</span></button></div>
        <div className={`reader-progress${progress.visible ? '' : ' is-hidden'}`} role={progress.visible ? "progressbar" : undefined} aria-hidden={!progress.visible} aria-label="故事阅读进度" aria-valuenow={progress.visible ? Math.round(progress.value * 100) : undefined}><span style={{ width: `${progress.value * 100}%` }} /></div>
        <motion.div key={story.id} className="story-content" initial={deskTurn ? false : { opacity: 0, y: quiet ? 0 : 7 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }} transition={{ duration: quiet ? 0 : .18 }}>
          <p className="story-thread">{story.thread}</p><h2 id="reader-title" tabIndex={-1} ref={readerHeading}>{story.title}</h2>{story.id === firstStory.id && <p className="first-story-question">{storyOpening}</p>}<p id="reader-body" className="story-body">{story.body}</p>
          {content.contextMap[story.id] && <aside className="story-context" aria-label="这个片段的背景"><span>这个片段的背景</span>{content.contextMap[story.id].map(id => <p key={id}>{content.context[id].body}</p>)}</aside>}
          {storyLink(story.id) && <button ref={association} type="button" className="story-map-link" onClick={() => onAssociation(story.id, copy.current?.scrollTop)}>{story.id === firstStory.id ? <>看{firstEvent.alias}的时间线<span className="first-story-target">{firstEvent.title}</span></> : "对应的人物与事件"} <span aria-hidden="true">↗</span></button>}
          <section className="related-stories" aria-label="相邻的片段"><h3>往旁边，再走一小步</h3>{story.related.map(id => <button key={id} onClick={() => changeLeaf(id)}><span>{BY_ID.get(id).label}</span><span aria-hidden="true">↗</span></button>)}</section>
        </motion.div>
        <div className="reader-bottom">{trail.length > 1 ? <button onClick={onPrevious}>回到上一片</button> : <span>这一页，可以慢慢看。</span>}<small>收起后回到原来的地方</small></div>
      </div>
  );
  if (embedded) {
    return <article className="book-story" aria-labelledby="reader-title" data-story-id={story.id}>{storyCopy}</article>;
  }
  return <motion.div className="reader-overlay" data-desk-turn={deskTurn || undefined} data-desk-fade={deskFade || undefined} inert={!present} layoutRoot initial={{ backgroundColor: 'rgba(36,41,35,0)' }} animate={{ backgroundColor: 'rgba(36,41,35,0.33)' }} exit={{ backgroundColor: 'rgba(36,41,35,0)' }}
    transition={{ duration: quiet ? 0 : 0.2 }} onPointerDown={event => { if (event.target === event.currentTarget) onClose(); }}>
    <ReaderDesk quiet={quiet} present={present} />
    <motion.article ref={panel} className="reader-panel" role="dialog" aria-modal="true" aria-labelledby="reader-title" aria-describedby="reader-body"
      data-story-id={story.id} onKeyDown={handleKeys} layoutId={quiet ? undefined : originLayoutId}
      initial={quiet || deskTurn || originLayoutId ? false : { opacity: 0, scale: .982 }}
      animate={{ opacity: 1, scale: 1 }}
      exit={quiet || originLayoutId ? undefined : { opacity: 0, scale: 0.986 }}
      transition={quiet ? { duration: 0 } : originLayoutId ? SPRING : { duration: deskTurn ? .168 : .18, ease: [0.22, 1, 0.36, 1] }} style={{ y: dragY, '--reader-depth': progress.value }} onAnimationComplete={onExit}>
      <ReaderHours />
      {progress.visible && <span className="reader-ribbon" aria-hidden="true" />}
      <span className="reader-paper-corner" aria-hidden="true" />
      <span className="reader-paper-light" aria-hidden="true" />
      <motion.div className={`reader-photo reader-photo--${story.tone}`} layoutId={quiet || !originLayoutId || originLayoutId.startsWith('sticker-') ? undefined : `photo-${originId}`}>
        <AnimatePresence initial={false} mode="sync">
          <motion.div className="reader-photo-layer" key={story.id}
            initial={deskTurn ? false : {opacity:0}} animate={{opacity:1}} exit={{opacity:0}}
            transition={{duration:quiet ? 0 : .18}}>
            <div className="reader-print-mount" onLoadCapture={() => setPrintReady(story.id)}>
              <Photo story={story} priority />
              {printReady === story.id && <button ref={printTrigger} className="reader-print-trigger"
                type="button" aria-label="放大意象配图" onClick={event => {
                  printSource.current = event.currentTarget.getBoundingClientRect();
                  setInspected(story.id);
                }} />}
            </div>
          </motion.div>
        </AnimatePresence>
        <div className="reader-plate-label"><span>PLATE · {story.id}</span>
          <span>意象配图 · 非本人经历照片</span>
        </div>
        <motion.div className="reader-drag-handle" aria-hidden="true" drag={quiet ? false : 'y'} dragConstraints={{ top: 0, bottom: 0 }} dragElastic={0.25}
          onDrag={(_, info) => dragY.set(Math.max(0, info.offset.y) * 0.35)} onDragEnd={(_, info) => { if (info.offset.y > 115 || info.velocity.y > 900) onClose(); else animate(dragY, 0, SPRING); }}><span /></motion.div>
      </motion.div>
      {storyCopy}
      {present && inspected === story.id && <PrintInspect story={story} quiet={quiet} sourceBox={printSource.current} onClose={putBackPrint} />}
      {sweep === story.id && present && <span key={sweep} className="reader-leaf-sweep" aria-hidden="true"
        onAnimationEnd={() => setSweep(null)} />}
    </motion.article>
  </motion.div>;
}

function readContentHash() {
  const m = location.hash.match(/^#\/?content(?:\/([^/?#]+))?$/);
  if (!m) return null;
  try { return m[1] ? decodeURIComponent(m[1]) : ''; }
  catch { return ''; }
}
function readPeopleHash() {
  const m = location.hash.match(/^#\/?people\/([^/?#]+)/);
  try { return m ? decodeURIComponent(m[1]) : null; }
  catch { return null; }
}

const isAskLink = hash => hash.startsWith('#/?') && new URLSearchParams(hash.slice(3)).get('ask') === '1';
const isDeskHome = hash => !hash || hash === '#cover' || isAskLink(hash);
function readDeskOrigin() {
  const origin = history.state?.v12DeskOrigin;
  return origin?.desk === true && typeof origin.hash === 'string' && isDeskHome(origin.hash) && Number.isFinite(origin.scroll) ? origin : null;
}

const realmIds={study:'I-01',conservatory:'I-08',archive:'I-04'};
function realmRoute() {
  return location.hash.replace(/^#\/?/,'') || 'study';
}
export function RealmApp({mountHost}) {
  const [current,setCurrent]=useState(null), [reader,setReader]=useState(false);
  const [selected,setSelected]=useState(null);
  const [tier,setTier]=useState(null);
  const chooseTier=async grade=>{const host=await ready.current;await host.changeTier(grade);};
  const [title,setTitle]=useState('study'), [titleHidden,setTitleHidden]=useState(false);
  const stage=useRef(null), canvas=useRef(null), ready=useRef(null), layerTitle=useRef(null);
  const positions=useRef(new Map());
  const intentFor=(id,extras={})=>({realm:id,iface:realmIds[id]??'I-11',pose:id+'.overview',
    via:id,route:'#/'+id,focusKey:id,...extras});
  useEffect(()=>{
    const parent=stage.current.parentElement;
    function showReader() {
      parent.dataset.interface='READ_2D';
      setReader(true);
      requestAnimationFrame(()=>layerTitle.current?.focus({preventScroll:true}));
    }
    function fallback() {
      if(realmRoute()!=='magazine')history.replaceState({...history.state,v18ReadOrigin:realmRoute()},'','#/magazine');
      flushSync(()=>{setSelected('magazine');setTier('read');});
      showReader();
    }
    const hostReady=mountHost({onTier:setTier,stage:stage.current,canvas:canvas.current,
      openDomRoute:fallback,openGlobalLayer:showReader,closeGlobalLayer:()=>setReader(false),
      onIntent(intent) { setSelected(intent.realm==='global'?'magazine':intent.realm); },
      onApproach() { setTitleHidden(true); },
      onMount(id) { setTitle(id); setTitleHidden(false); },
      openInterface(intent) {
        if(realmRoute()==='magazine' && intent.realm!=='global') {
          const state={...history.state};delete state.v18ReadOrigin;
          history.replaceState(state,'','#/'+intent.realm);
        }
        parent.dataset.interface='OPEN_3D';setCurrent(intent.realm);setReader(false);
      },
      restoreFocus(intent,signal) {
        if (intent.initial) return;
        return new Promise(resolve=>requestAnimationFrame(()=>{
          if (!signal.aborted) {
            const pos=intent.restore;
            if(pos) window.scrollTo({top:pos.scrollY,behavior:'instant'});
            parent.querySelector('[data-focus-key="'+(pos?.focusKey??intent.focusKey)+'"]')?.focus({preventScroll:true});
            if(pos && scrollY!==pos.scrollY) window.scrollTo({top:pos.scrollY,behavior:'instant'});
          }
          resolve();
        }));
      }});
    ready.current=hostReady;
    async function sync(initial=false) {
      const host=await hostReady;
      const route=realmRoute();
      const id=route==='magazine' && host.state==='READ_ONLY' ? history.state?.v18ReadOrigin??route : route;
      if (!Object.hasOwn(realmLabels,id)) {location.reload();return;}
      const restore=history.state?.v18Position;
      parent.dataset.interface='OPENING';
      await host.request(intentFor(id==='magazine'?'global':id,{initial,restore}));
    }
    const onPop=()=>void sync();
    const onKey=event=>{
      delete parent.dataset.programmatic;
      if(event.key==='Escape' && history.state?.v18Origin) {
        event.preventDefault(); parent.dataset.interface='CLOSING'; history.back();
      }
    };
    window.addEventListener('popstate',onPop);
    window.addEventListener('keydown',onKey);
    void sync(true).catch(fallback);
    return ()=>{window.removeEventListener('popstate',onPop);window.removeEventListener('keydown',onKey);};
  },[mountHost]);
  async function visit(id,event) {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    if (event.nativeEvent.isTrusted) delete stage.current.parentElement.dataset.programmatic;
    else stage.current.parentElement.dataset.programmatic='true';
    const key=event.currentTarget.dataset.focusKey??id;
    const host=await ready.current;
    const fromId=realmRoute();
    const from={route:location.hash,realm:current??'study',iface:realmIds[current??'study'],
      focusKey:key,scrollY,pose:(current??'study')+'.overview'};
    positions.current.set(fromId,from);
    history.replaceState({...history.state,v18Position:from},'');
    const intent=intentFor(id==='magazine'?'global':id,{route:'#/'+id,focusKey:id});
    if (id!==fromId) history.pushState({v18Origin:{v:18,from,to:{route:intent.route,iface:intent.iface,focusKey:id},
      at:performance.now()},v18Position:positions.current.get(id)},'',intent.route);
    stage.current.parentElement.dataset.interface='OPENING';
    await host.request(intent);
  }
  return <main className="realm-page" data-interface="CLOSED">
    <style>{`
      .realm-page{min-height:100svh;background:var(--realm-paper,var(--gallery-boot-bg));color:var(--realm-ink);font-family:"V18 Fangsong",serif}
      .realm-stage{position:relative;height:calc(100svh - 124px);min-height:280px;overflow:hidden}
      .realm-stage>canvas{display:block;width:100%;height:100%}
      .realm-menu{min-height:124px;display:flex;align-items:center;justify-content:space-between;padding:16px clamp(20px,5vw,80px);gap:24px;background:var(--realm-paper);color:var(--realm-ink)}
      .realm-menu h1{font:normal clamp(25px,3vw,44px)/1.05 "V18 Display",serif;margin:0;color:inherit}
      .realm-menu h1{transition:opacity 320ms linear}
      .realm-menu h1[data-leaving=true]{opacity:0;transition-duration:390ms}
      @media(max-width:650px),(pointer:coarse){.realm-menu h1[data-leaving=true]{transition-duration:330ms}}
      @media(prefers-reduced-motion:reduce){.realm-menu h1,.realm-menu h1[data-leaving=true]{opacity:1;transition:none}}
      .realm-menu h1 span{display:block;margin-top:.22em;font:italic .72em/1.2 "V18 Fraunces",Georgia,serif;letter-spacing:.08em}
      .realm-menu nav{display:flex;gap:clamp(8px,2vw,32px);align-items:center}
      .realm-menu a,.realm-reader a{color:inherit;text-decoration:none;display:inline-flex;align-items:center;min-height:44px;border-bottom:1px solid transparent}
      .realm-menu a[aria-current=page]{border-color:var(--realm-accent)}
      .realm-page :focus-visible{outline:2px solid var(--realm-accent);outline-offset:3px}
      .realm-page[data-programmatic=true] .realm-menu a:focus-visible{outline:none}
      .realm-reader{position:fixed;inset:0;z-index:5;background:var(--realm-paper);color:var(--realm-ink);padding:clamp(24px,8vw,100px)}
      @media(max-width:760px){.realm-stage{height:calc(100svh - 145px)}.realm-menu{min-height:145px;align-items:start;flex-direction:column;gap:6px;padding:14px 18px}.realm-menu nav{width:100%;justify-content:space-between;gap:5px}.realm-menu a{font-size:16px}.realm-menu h1 span{font-size:.72em}}
    `}</style>
    <section inert={reader?true:undefined} ref={stage} className="realm-stage" aria-label={realmLabels[current??'study']}>
      <canvas ref={canvas} aria-hidden="true" />
    </section>
    <header inert={reader?true:undefined} className="realm-menu"><h1 data-leaving={titleHidden}>{realmLabels[title]}<span lang="en">{realmCaptions['realm.'+title]}</span></h1>
      {tier && !reader && <RealmQuality value={tier} onChange={chooseTier}/>}
      <nav aria-label="选择空间">{Object.entries(realmLabels).map(([id,name])=>
        <a key={id} href={'#/'+id} data-focus-key={id} aria-current={id===selected?'page':undefined}
          onClick={event=>visit(id,event)}>{name}</a>)}</nav>
    </header>
    {reader && <section className="realm-reader" aria-labelledby="realm-reader-title">
      <h2 ref={layerTitle} id="realm-reader-title" tabIndex="-1">文字版</h2>
      <p><a href="./stories.html">阅读手记</a></p>
      {tier==='read' && <><p>在浏览器中打开可看到完整的立体空间</p>
        <RealmQuality value={tier} onChange={chooseTier}/>
        <button type="button" onClick={()=>chooseTier('lite')}>仍要看 3D</button></>}
      {tier!=='read' && <a href="#/study" onClick={e=>{e.preventDefault();history.state?.v18Origin?history.back():visit('study',e);}}>返回房间</a>}
    </section>}
  </main>;
}

export default function App() {
  const [page, setPage] = useState(() => Math.max(0, Math.floor(STORIES.findIndex(s => s.id === readRoute()) / 4)));
  const [pageDir, setPageDir] = useState(1);
  const [pageCurl, setPageCurl] = useState(null);
  const curlTimer = useRef(null);
  const curlSeq = useRef(0);
  const [cover, setCover] = useState(() => isDeskHome(location.hash) || !!readDeskOrigin());
  const [mode, setMode] = useState('scattered');
  const [hovered, setHovered] = useState(null);
  const [quiet, setQuiet] = useState(false);
  const systemQuiet = useSystemReducedMotion();
  const lessMotion = quiet || !!systemQuiet;
  useEffect(() => {
    document.documentElement.dataset.motion = lessMotion ? 'reduced' : 'normal';
    if (lessMotion && curlTimer.current) {
      clearTimeout(curlTimer.current);
      curlTimer.current = null;
      setPageCurl(null);
    }
    return () => { delete document.documentElement.dataset.motion; };
  }, [lessMotion]);
  const compactPage = window.matchMedia('(max-width: 760px)').matches;
  const pageMotionSeconds = compactPage ? 0.19 : 0.34;
  const [selectedId, setSelectedId] = useState(readRoute);
  const { lastVisit, remember, clear: clearLastVisit } = useLastVisit(BY_ID);
  const [originId, setOriginId] = useState(() => readRoute());
  const [originLayoutId, setOriginLayoutId] = useState(() => readDeskOrigin() ? undefined : `frame-${readRoute()}`);
  const [trail, setTrail] = useState(() => readRoute() ? [readRoute()] : []);
  const [reading, setReading] = useState(() => !!readRoute());
  const [spaceRoute, setSpaceRoute] = useState(() => readSpaceHash() || ((readPeopleHash() || readMapEntry()) ? { kind: 'space', id: 'together' } : null));
  const [initialPerson, setInitialPerson] = useState(() => readPeopleHash());
  const [mapEntry, setMapEntry] = useState(readMapEntry);
  const lastMap = useRef(mapEntry);
  const mapReturning = useRef(false);
  const [associationFocus, setAssociationFocus] = useState(false);
  const [contentRoute, setContentRoute] = useState(() => readContentHash() !== null);
  const [contentPiece, setContentPiece] = useState(() => readContentHash() || null);
  const [searchOpen, setSearchOpen] = useState(false);
  const [ask, setAsk] = useState(null);
  const [AskPanel, setAskPanel] = useState(null);
  const [askLabel, setAskLabel] = useState('问路');
  const askLaunch = useRef(null);
  const askEnabled = new URLSearchParams(location.search).get('ask') === '1' || isAskLink(location.hash);
  const askControl = () => document.querySelector('[data-ask-launch]');
  const openAsk = event => {
    const trigger = event.currentTarget;
    if (askLaunch.current) return;
    if (AskPanel) { setAsk({}); return; }
    const request = import('./scene/a34-lookup.jsx');
    askLaunch.current = request;
    setAskLabel('打开中…');
    request.then(({ default: Panel }) => {
      setAskLabel('问路');
      if (!trigger.isConnected || !isDeskHome(location.hash)) return;
      setAskPanel(() => Panel);
      setAsk({});
    }, () => setAskLabel('重试问路')).finally(() => { askLaunch.current = null; });
  };
  const closeAsk = (restore = true) => {
    setAsk(null);
    if (restore) requestAnimationFrame(() => askControl()?.focus({ preventScroll: true }));
  };
  const book = useBookStory(lessMotion);
  const bookState = book.state;
  const { handleLocation: handleBookLocation, sourceHash: bookSourceHash } = book;
  const searchTrigger = useRef(null);
  const coverScroll = useRef(0);
  const bookOrigin = element => ({ element, page, mode, hash: location.hash, scroll: window.scrollY });
  const openPreview = event => book.showOverview(bookOrigin(event.currentTarget));
  const openSearch = useCallback(event => {
    searchTrigger.current = event?.currentTarget ||
      (document.activeElement !== document.body ? document.activeElement : document.querySelector('[data-search-toggle], .cover-search'));
    setSearchOpen(true);
  }, []);
  const closeSearch = useCallback((restore = true) => {
    setSearchOpen(false);
    if (restore) requestAnimationFrame(() => searchTrigger.current?.focus?.({ preventScroll: true }));
  }, []);
  useEffect(() => {
    if (!searchOpen) return;
    const onEscape = (event) => {
      if (event.key !== 'Escape' || event.target?.closest?.('.search-panel .room-hours[data-open=true]')) return;
      event.preventDefault();
      event.stopImmediatePropagation();
      closeSearch();
    };
    window.addEventListener('keydown', onEscape, true);
    return () => window.removeEventListener('keydown', onEscape, true);
  }, [searchOpen, closeSearch]);
  const workspace = useRef(null);
  const restoreBookOrigin = useCallback(snapshot => {
    setPage(snapshot.page);
    setMode(snapshot.mode);
    requestAnimationFrame(() => {
      const target = snapshot.element?.isConnected ? snapshot.element :
        workspace.current?.querySelector('[data-story-id="P110"]') ?? workspace.current?.querySelector('.book-preview-trigger');
      target?.focus({ preventScroll: true });
      window.scrollTo(0, snapshot.scroll);
    });
  }, []);
  const swipeX = useMotionValue(0);
  const swipeRotate = useMotionValue(0);
  const gesture = useRef(null);
  const origin = useRef({ element: null, scroll: 0, desk: false, ...readDeskOrigin() });
  const restoreStoryFocus = useRef(false);
  const closingStory = useRef(false);
  const pushedSpaces = useRef(false);
  const pushedContent = useRef(false);
  const deskPanelOrigin = useRef(null);
  const [deskPanelReturn, setDeskPanelReturn] = useState(null);
  const readingRef = useRef(reading);
  readingRef.current = reading;

  const blocked = reading || !!spaceRoute;
  const askVisible = !!ask && cover && isDeskHome(location.hash) && !reading && !spaceRoute && !contentRoute && !searchOpen && !bookState;
  useEffect(() => {
    if (!blocked) return;
    const old = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    return () => { document.body.style.overflow = old; };
  }, [blocked]);

  useEffect(() => {
    const sync = () => routeTransition(() => {
      const routeOrigin = history.state?.v15DeskPanel;
      if (routeOrigin) {
        deskPanelOrigin.current = routeOrigin;
        setDeskPanelReturn(null);
      } else if (isDeskHome(location.hash) && deskPanelOrigin.current) {
        setDeskPanelReturn(deskPanelOrigin.current);
        deskPanelOrigin.current = null;
      }
      const next = readMapEntry();
      if (!next) setAssociationFocus(!!lastMap.current && !!storyLink(readRoute()) || Number.isFinite(history.state?.v12ReaderScroll));
      lastMap.current = next;
      mapReturning.current = false;
      setMapEntry(next);
      const person = readPeopleHash();
      setSpaceRoute(readSpaceHash() || ((person || next) ? { kind: 'space', id: 'together' } : null));
      setInitialPerson(person);
      const p = readContentHash();
      setContentRoute(p !== null);
      setContentPiece(p || null);
    }, false);
    window.addEventListener('popstate', sync);
    window.addEventListener('hashchange', sync);
    const unsubscribe = subscribeMap(sync);
    return () => { window.removeEventListener('popstate', sync); window.removeEventListener('hashchange', sync); unsubscribe(); };
  }, []);

  useEffect(() => {
    const pop = event => {
      const id = readRoute();
      if (handleBookLocation(id)) {
        setCover(isDeskHome(bookSourceHash()));
        return;
      }
      if (isDeskHome(location.hash)) setCover(true);
      else if (location.hash === '#fragments') setCover(false);
      if (event.type === 'hashchange') {
        return;
      }
      if (id) {
        const deskOrigin = readDeskOrigin();
        if (deskOrigin) setCover(true);
        closingStory.current = false;
        if (!readingRef.current) {
          setPage(Math.floor(STORIES.findIndex(s => s.id === id) / 4));
          setOriginId(id); setOriginLayoutId(deskOrigin ? undefined : `frame-${id}`);
          origin.current = { element: null, scroll: window.scrollY, desk: false, ...deskOrigin };
        } else if (deskOrigin) {
          origin.current = { ...origin.current, ...deskOrigin };
        }
        setSelectedId(id); setTrail([id]); setReading(true);
      } else if (!readMapEntry()) {
        setSelectedId(null); setTrail([]);
      }
    };
    window.addEventListener('popstate', pop);
    window.addEventListener('hashchange', pop);
    return () => {
      window.removeEventListener('popstate', pop);
      window.removeEventListener('hashchange', pop);
    };
  }, [handleBookLocation, bookSourceHash]);

  const openStory = (id, element, allowBook = true) => {
    if (!BY_ID.has(id) || reading || readRoute() || bookState) return;
    setAssociationFocus(false);
    if (id === BOOK_STORY_ID && allowBook) {
      book.read(bookOrigin(element));
      return;
    }
    const storyPage = Math.max(0, Math.floor(STORIES.findIndex(s => s.id === id) / 4));
    setPageDir(storyPage > page ? 1 : -1);
    setPage(storyPage);
    remember({ storyId: id, page: storyPage });
    const resume = !!element?.classList?.contains('desk-resume-btn');
    const desk = element?.dataset.deskEntry === 'story' || resume;
    const snapshot = { desk, resume, hash: location.hash, scroll: window.scrollY };
    origin.current = { element, ...snapshot };
    setOriginId(id); setOriginLayoutId(desk ? undefined : element?.dataset.layoutKey || `frame-${id}`); setSelectedId(id); setTrail([id]); setReading(true); setHovered(null);
    history.pushState({ fragment: true, ...(desk ? { v12DeskOrigin: snapshot } : {}) }, '', `#story=${id}`);
  };
  const close = () => {
    if (closingStory.current) return;
    closingStory.current = true;
    setSelectedId(null); setTrail([]);
    if (history.state?.fragment && readRoute()) history.back();
    else {
      history.replaceState(null, '', ROOT_URL());
      setCover(true);
      origin.current.desk = true;
    }
  };
  useEffect(() => {
    if (!reading || mapEntry) return;
    // Keep Esc reliable even if a browser temporarily moves focus to the document
    // while a shared element or a related-story button is being replaced.
    const escape = event => { if (event.key === 'Escape' && !event.defaultPrevented) { event.preventDefault(); close(); } };
    document.addEventListener('keydown', escape);
    return () => document.removeEventListener('keydown', escape);
  }, [reading, mapEntry]);
  const finishClose = () => {
    if (selectedId || readMapEntry()) return;
    closingStory.current = false;
    restoreStoryFocus.current = true;
    setReading(false);
  };
  useLayoutEffect(() => {
    if (reading || !restoreStoryFocus.current) return;
    if (spaceRoute || contentRoute || searchOpen || bookState) return;
    restoreStoryFocus.current = false;
    const frame = requestAnimationFrame(() => {
      const selector = origin.current.resume ? '.desk-resume-btn' : origin.current.desk ? '[data-desk-entry=story]' : `[data-story-id="${originId}"]`;
      const target = origin.current.element?.isConnected ? origin.current.element : workspace.current?.querySelector(selector);
      target?.focus({ preventScroll: true });
      window.scrollTo(0, origin.current.scroll);
    });
    return () => cancelAnimationFrame(frame);
  }, [reading, originId, spaceRoute, contentRoute, searchOpen, bookState]);
  useLayoutEffect(() => {
    if (!deskPanelReturn || !cover || reading || spaceRoute || contentRoute || searchOpen || bookState) return;
    setDeskPanelReturn(null);
    if (location.hash !== deskPanelReturn.hash) return;
    workspace.current?.querySelector('[data-desk-entry="' + deskPanelReturn.id + '"]')?.focus({ preventScroll: true });
    window.scrollTo(0, deskPanelReturn.scroll);
  }, [deskPanelReturn, cover, reading, spaceRoute, contentRoute, searchOpen, bookState]);
  const related = id => {
    const storyPage = Math.max(0, Math.floor(STORIES.findIndex(s => s.id === id) / 4));
    setPage(storyPage);
    remember({ storyId: id, page: storyPage });
    setSelectedId(id); setTrail(t => [...t, id]);
    setAssociationFocus(false);
    history.replaceState({ ...history.state, v12ReaderScroll: undefined }, '', `#story=${id}`);
  };
  const previous = () => {
    const next = trail.slice(0, -1), id = next.at(-1);
    if (!id) return;
    setTrail(next); setSelectedId(id);
    const storyPage = Math.max(0, Math.floor(STORIES.findIndex(s => s.id === id) / 4));
    setPage(storyPage);
    remember({ storyId: id, page: storyPage });
    setAssociationFocus(false);
    history.replaceState({ ...history.state, v12ReaderScroll: undefined }, '', `#story=${id}`);
  };
  const turnPage = next => {
    const nextPage = (next + 3) % 3;
    setPageDir(nextPage > page ? 1 : -1);
    setPage(nextPage);
    setHovered(null);
    remember({ storyId: STORIES[nextPage * 4].id, page: nextPage });
    if (!lessMotion) {
      if (curlTimer.current) clearTimeout(curlTimer.current);
      curlSeq.current += 1;
      setPageCurl({ dir: nextPage > page ? 'next' : 'prev', id: curlSeq.current });
      curlTimer.current = setTimeout(() => setPageCurl(null), 370);
    }
  };
  useEffect(() => () => { if (curlTimer.current) clearTimeout(curlTimer.current); }, []);

  const resetSwipe = (instant = false) => {
    if (instant || lessMotion) { swipeX.set(0); swipeRotate.set(0); return; }
    animate(swipeX, 0, { duration: 0.2, ease: [0.22, 1, 0.36, 1] });
    animate(swipeRotate, 0, { duration: 0.2, ease: [0.22, 1, 0.36, 1] });
  };
  const onStagePointerDown = event => {
    if (event.pointerType === 'mouse' || event.button !== 0 || event.isPrimary === false) return;
    const el = event.target instanceof Element ? event.target : null;
    if (el?.closest('.fragment-slot, .sticker, button, a, input, textarea, select, [contenteditable="true"]')) return;
    gesture.current = {
      id: event.pointerId,
      startX: event.clientX,
      startY: event.clientY,
      startT: performance.now(),
      axis: null,
      width: event.currentTarget.getBoundingClientRect().width || 1,
    };
  };
  const onStagePointerMove = event => {
    const g = gesture.current;
    if (!g || g.id !== event.pointerId) return;
    const dx = event.clientX - g.startX;
    const dy = event.clientY - g.startY;
    if (!g.axis) {
      if (Math.hypot(dx, dy) < 8) return;
      g.axis = Math.abs(dx) > Math.abs(dy) ? 'x' : 'y';
      if (g.axis === 'y') return;
      try { event.currentTarget.setPointerCapture?.(event.pointerId); } catch { /* pointer already released */ }
    }
    if (g.axis !== 'x') return;
    event.preventDefault();
    if (lessMotion) return;
    swipeX.set(Math.max(-70, Math.min(70, dx * 0.3)));
    swipeRotate.set(Math.max(-2.4, Math.min(2.4, dx / g.width * 6)));
  };
  const onStagePointerUp = event => {
    const g = gesture.current;
    if (!g || g.id !== event.pointerId) return;
    gesture.current = null;
    try { if (event.currentTarget.hasPointerCapture?.(event.pointerId)) event.currentTarget.releasePointerCapture(event.pointerId); } catch { /* ignore */ }
    if (g.axis !== 'x') return;
    const dx = event.clientX - g.startX;
    const speed = Math.abs(dx) / Math.max(1, performance.now() - g.startT);
    const shouldTurn = Math.abs(dx) > 56 || (Math.abs(dx) > 8 && speed > 0.45);
    if (!shouldTurn) { resetSwipe(); return; }
    swipeX.set(0);
    swipeRotate.set(0);
    turnPage(page + (dx < 0 ? 1 : -1));
  };
  const onStagePointerCancel = () => { if (gesture.current) { gesture.current = null; resetSwipe(); } };
  useEffect(() => {
    const onKey = event => {
      if (event.defaultPrevented || event.metaKey || event.ctrlKey || event.altKey || event.shiftKey) return;
      if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
      if (reading || cover || mode !== 'scattered' || contentRoute || spaceRoute || searchOpen) return;
      const el = event.target instanceof Element ? event.target : null;
      if (el?.closest('input, textarea, select, [contenteditable="true"], [role="dialog"]') || (el && el.isContentEditable)) return;
      event.preventDefault();
      turnPage(page + (event.key === 'ArrowRight' ? 1 : -1));
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [page, reading, cover, mode, contentRoute, spaceRoute, searchOpen]);
  const randomStory = event => {
    const id = STORIES[Math.floor(Math.random() * STORIES.length)].id;
    openStory(id, event.currentTarget);
  };
  const showCover = () => {
    routeTransition(() => setCover(true));
    history.pushState({ cover: true }, '', '#cover');
    window.scrollTo(0, 0);
  };
  const hideCover = () => {
    routeTransition(() => setCover(false), false);
    history.pushState(null, '', '#fragments');
    window.scrollTo(0, 0);
  };
  const continueLastVisit = (event, fromDesk = false) => {
    const visit = lastVisit;
    if (!visit || reading || !BY_ID.has(visit.storyId)) return;
    if (fromDesk && cover) {
      if (spaceRoute) setSpaceRoute(null);
      if (contentRoute) { setContentRoute(false); setContentPiece(null); }
      setHovered(null);
      openStory(visit.storyId, event?.currentTarget || null, false);
      origin.current.desk = true;
      origin.current.resume = true;
      return;
    }
    if (cover) routeTransition(() => setCover(false), false);
    if (spaceRoute) setSpaceRoute(null);
    if (contentRoute) { setContentRoute(false); setContentPiece(null); }
    setMode('scattered');
    setHovered(null);
    window.scrollTo(0, 0);
    openStory(visit.storyId, event?.currentTarget || null, false);
  };
  const openSpaces = (id, options) => {
    if (cover) coverScroll.current = window.scrollY;
    if (readMapEntry()) leaveMapEntry(location.hash);
    if (options?.room) {
      const state = id ? { spaces: true, v11Room: true } : { spaces: true };
      const address = id ? `#space=${id}` : '#spaces';
      if (options.room === 'push') history.pushState(state, '', address);
      else history.replaceState(state, '', address);
      setSpaceRoute(readSpaceHash());
      setHovered(null);
      return;
    }
    const hash = spaceHash(id);
    if (location.hash !== hash) {
      if (spaceRoute) history.replaceState({ spaces: true }, '', hash);
      else { history.pushState({ spaces: true }, '', hash); pushedSpaces.current = true; }
    }
    routeTransition(() => { setSpaceRoute(readSpaceHash()); setHovered(null); });
  };
  const spacesRestore = useRef(null);
  const workRestore = useRef(false);
  const cancelSpacesRestore = useCallback(() => {
    const pending = spacesRestore.current;
    spacesRestore.current = null;
    if (!pending) return;
    cancelAnimationFrame(pending.frame);
    pending.timers.forEach(clearTimeout);
  }, []);
  useEffect(() => cancelSpacesRestore, [cancelSpacesRestore]);
  useLayoutEffect(() => {
    if (!workRestore.current || contentRoute || spaceRoute || reading) return;
    workRestore.current = false;
    document.querySelector('[data-content-toggle], [data-cover-content]')?.focus({ preventScroll: true });
  }, [contentRoute, spaceRoute, reading, cover]);
  const closeSpaces = () => {
    cancelSpacesRestore();
    const fromDesk = deskPanelOrigin.current?.id === 'people';
    routeTransition(() => { setInitialPerson(null); setSpaceRoute(null); }, false);
    if (pushedSpaces.current) { pushedSpaces.current = false; history.back(); }
    else {
      history.replaceState(null, '', ROOT_URL());
      setCover(true);
    }

    if (fromDesk) return;
    const pending = { frame: 0, timers: [] };
    spacesRestore.current = pending;
    const stillReturning = () => spacesRestore.current === pending && !readSpaceHash() &&
      !readPeopleHash() && readContentHash() === null && !location.hash.startsWith('#story=');
    const focusSpaces = () => {
      if (!stillReturning() || document.activeElement?.closest('.spaces-overlay')) return;
      (workspace.current?.querySelector('[data-spaces-toggle]') || document.querySelector('[data-cover-spaces]'))?.focus({ preventScroll: true });
    };
    pending.frame = requestAnimationFrame(focusSpaces);
    pending.timers.push(setTimeout(focusSpaces, 140), setTimeout(focusSpaces, 360));
    if (cover) {
      window.scrollTo(0, coverScroll.current);
      pending.timers.push(setTimeout(() => { if (stillReturning()) window.scrollTo(0, coverScroll.current); }, 150));
    }
  };
  const openContent = (pieceId) => {
    cancelSpacesRestore();
    workRestore.current = false;
    if (lastMap.current) { lastMap.current = null; setMapEntry(null); }
    const id = typeof pieceId === 'string' ? pieceId : null;
    if (spaceRoute) { setSpaceRoute(null); setInitialPerson(null); }
    const hash = id ? `#/content/${encodeURIComponent(id)}` : '#/content';
    if (location.hash !== hash) {
      const indexDepth = id && contentRoute
        ? (!contentPiece ? 1 : history.state?.contentIndexDepth ? history.state.contentIndexDepth + 1 : 0)
        : 0;
      history.pushState({ content: true, contentIndexDepth: indexDepth }, '', hash);
      if (!contentRoute) pushedContent.current = true;
    }
    routeTransition(() => { setContentPiece(id); setContentRoute(true); setHovered(null); });
  };
  const openPerson = (alias) => {
    if (readMapEntry() && isAlias(alias)) { navigateMap({ kind: 'person', alias }); return; }
    if (contentRoute) { setContentRoute(false); setContentPiece(null); }
    const hash = `#/people/${encodeURIComponent(alias)}`;
    if (location.hash !== hash) history.pushState({ people: true }, '', hash);
    routeTransition(() => { setSpaceRoute({ kind: 'space', id: 'together' }); setInitialPerson(alias); setHovered(null); });
  };
  const openAssociation = (id, scroll) => {
    const link = storyLink(id);
    if (!link || readMapEntry()) return;
    const desk = readDeskOrigin();
    if (Number.isFinite(scroll)) history.replaceState({ ...history.state, v12ReaderScroll: scroll }, '');
    setAssociationFocus(false);
    writeMapEntry({ kind: 'person', alias: link.alias, highlight: eventKey(link), desk });
  };
  const backToDesk = () => {
    const desk = readMapEntry()?.desk;
    if (!desk || mapReturning.current) return;
    mapReturning.current = true;
    origin.current = { element: null, desk: true, scroll: desk.scroll };
    restoreStoryFocus.current = true;
    setSelectedId(null);
    setTrail([]);
    setReading(false);
    history.go(-desk.depth);
  };
  const navigateMap = intent => {
    if (mapReturning.current) return;
    const current = readMapEntry();
    if (current?.kind === intent.kind && current.alias === intent.alias && current.event === intent.event && current.tie === intent.tie) return;
    const replace = !current ? !intent.fromFeatured : current.kind === intent.kind && intent.kind !== 'directory';
    writeMapEntry(intent, replace);
  };
  const backMap = () => {
    const current = readMapEntry();
    if (!current || mapReturning.current) return;
    if (hasMapParent(current)) {
      mapReturning.current = true;
      history.back();
    } else if (current.kind === 'event') {
      leaveMapEntry(current.hash, { kind: 'person', alias: current.alias });
    } else if (current.kind === 'person') {
      leaveMapEntry('#space=together', { kind: 'directory' });
    } else {
      leaveMapEntry(current.hash);
    }
  };
  useEffect(() => {
    const onKey = (event) => {
      if (event.target?.closest?.('.book-preview, dialog[data-ask-dialog]') || event.repeat) return;
      if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k') {
        event.preventDefault();
        if (searchOpen) closeSearch();
        else openSearch();
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [searchOpen, openSearch, closeSearch]);
  const closeContent = () => {
    cancelSpacesRestore();
    workRestore.current = !deskPanelOrigin.current;
    routeTransition(() => { setContentPiece(null); setContentRoute(false); }, false);
    if (pushedContent.current) { pushedContent.current = false; history.back(); }
    else {
      history.replaceState(null, '', ROOT_URL());
      setCover(true);
    }
  };
  const selected = BY_ID.get(selectedId);
  const openDeskEntry = (id, element) => {
    cancelSpacesRestore();
    if (id === 'story') {
      openStory(BOOK_STORY_ID, element, false);
      return;
    }
    if (id !== 'people' && id !== 'work') return;
    const entry = { id, hash: location.hash, scroll: window.scrollY };
    if (id === 'people') openSpaces('together');
    else openContent();
    if (location.hash !== entry.hash) {
      deskPanelOrigin.current = entry;
      history.replaceState({ ...history.state, v15DeskPanel: entry }, '');
    }
  };
  const bookStory = bookState?.phase === 'reading' ? BY_ID.get(bookState.trail.at(-1)) : null;
  useEffect(() => {
    if (!bookStory) return;
    remember({ storyId: bookStory.id, page: Math.floor(STORIES.indexOf(bookStory) / 4) });
  }, [bookStory, remember]);
  const lastVisitTitle = lastVisit ? BY_ID.get(lastVisit.storyId)?.title : null;

  return <MotionConfig reducedMotion={lessMotion ? 'always' : 'user'} transition={lessMotion ? { duration: 0 } : SPRING}>
    <LayoutGroup id="yao-fragments">
      {!contentRoute && (cover ? <div ref={workspace} inert={blocked}>
        <DeskHome active={!reading && !spaceRoute && !bookState && !searchOpen} reducedMotion={lessMotion}
          holdScene={reading && origin.current.desk && !spaceRoute && !bookState && !searchOpen}
          storyVisible={!!selected && reading && origin.current.desk}
          lastVisit={lastVisit} lastVisitTitle={lastVisitTitle} onContinueLastVisit={continueLastVisit}
          onEntrance={openDeskEntry} onBrowse={hideCover} onSearch={openSearch} onAsk={askEnabled ? openAsk : undefined} askLabel={askLabel} />
      </div> : <div className={`workspace ${reading ? 'workspace--reading' : ''}`} ref={workspace} inert={blocked} style={contentRoute ? { display: 'none' } : undefined}>
        <Atlas name={content.name} stories={STORIES} hovered={hovered} quiet={lessMotion} onOpen={openStory} onHover={setHovered} onRandom={randomStory} lastVisit={lastVisit} lastVisitTitle={lastVisitTitle} onContinueLastVisit={continueLastVisit} onClearLastVisit={clearLastVisit} />
        {lastVisit && lastVisitTitle && <div className="atlas-last-visit atlas-last-visit--mobile">
          <button type="button" className="atlas-last-continue" onClick={continueLastVisit}>上次翻到《{lastVisitTitle}》 · 继续 <span aria-hidden="true">↗</span></button>
          <button type="button" className="atlas-last-clear" onClick={clearLastVisit} aria-label="清除上次阅读位置">清除</button>
        </div>}
        <main className="fragments-panel panel" aria-label="生活与探索片段">
          <header className="fragments-header">
            <button className="mobile-brand" type="button" onClick={showCover}>封面</button>
            <button className="search-toggle" data-search-toggle aria-haspopup="dialog" onClick={openSearch}>搜索 <kbd aria-hidden="true">⌘K</kbd></button>
            <nav aria-label="浏览方式"><button onClick={showCover}>封面</button><button aria-pressed={mode === 'scattered'} onClick={() => setMode('scattered')}>散页</button><button aria-pressed={mode === 'index'} onClick={() => setMode('index')}>目录</button></nav>
            <button className="spaces-toggle content-toggle" data-content-toggle aria-expanded={!!contentRoute} onClick={() => openContent()}>内容试写 <span aria-hidden="true">↗</span></button>
            <button className="spaces-toggle" data-spaces-toggle aria-expanded={!!spaceRoute} onClick={() => openSpaces()}>六空间 <span aria-hidden="true">↗</span></button>
            <button type="button" className="book-preview-trigger" aria-haspopup="dialog" onClick={openPreview}>3D 手记</button>
            <span className="page-note">一点经历，一点还没想完的事</span>
          </header>
          {mode === 'scattered' ? <div className="scatter-stage" role="group" aria-label={`第${page + 1}组故事`} onPointerDown={onStagePointerDown} onPointerMove={onStagePointerMove} onPointerUp={onStagePointerUp} onPointerCancel={onStagePointerCancel}>
            <motion.div className={`page-swipe ${pageCurl ? `is-turning-${pageCurl.dir}` : ''}`} style={{ x: swipeX, rotate: swipeRotate }}>
            <AnimatePresence mode="wait" initial={false}><motion.div key={page} className="page-layer" style={{ transformPerspective: 1200 }} initial={{ opacity: 0, x: lessMotion ? 0 : 44 * pageDir, rotateY: lessMotion ? 0 : 5 * pageDir }} animate={{ opacity: 1, x: 0, rotateY: 0 }} exit={{ opacity: 0, x: lessMotion ? 0 : -34 * pageDir, rotateY: lessMotion ? 0 : -4 * pageDir }} transition={{ duration: lessMotion ? 0 : pageMotionSeconds, ease: [0.22, 1, 0.36, 1] }}>
              {STORIES.slice(page * 4, page * 4 + 4).map((story, index) => <Fragment key={story.id} story={story} index={index} quiet={lessMotion} pageMovesAsGroup={compactPage} onOpen={openStory} onHover={setHovered} hidden={reading && originId === story.id} />)}
            </motion.div></AnimatePresence>
            {pageCurl && !lessMotion ? <div key={pageCurl.id} className={`page-curl page-curl--${pageCurl.dir}`} aria-hidden="true" /> : null}
            <Sticker quiet={lessMotion} onOpen={openStory} onHover={setHovered} hidden={reading && originId === 'P102'} />
            </motion.div>
            <p className="stage-aside" aria-hidden="true">随手翻翻。<br />碰到哪一页，就从哪一页开始。</p>
          </div> : <motion.div key="index" className="story-index" aria-label="全部十二个片段" initial={{ opacity: 0, y: lessMotion ? 0 : 12 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: lessMotion ? 0 : 0.24 }}>{STORIES.map((story, i) => <button key={story.id} data-story-id={story.id} onClick={e => openStory(story.id, e.currentTarget)} onPointerEnter={() => setHovered(story.id)} onPointerLeave={() => setHovered(null)} onFocus={() => setHovered(story.id)} onBlur={() => setHovered(null)}><span className="index-position">{String(i + 1).padStart(2, '0')}</span><span>{story.label}</span><small>{story.tags[0]}</small><span aria-hidden="true">↗</span></button>)}</motion.div>}
          <footer className="fragments-footer"><div className="page-controls">{mode === 'scattered' ? <><button onClick={() => turnPage(page - 1)} aria-label="上一组故事"><span aria-hidden="true">←</span></button><span>{String(page + 1).padStart(2, '0')} <span className="page-total">/ 03</span></span><button onClick={() => turnPage(page + 1)} aria-label="下一组故事"><span aria-hidden="true">→</span></button></> : <span className="index-count">12 个片段</span>}</div><div className="footer-links"><button className="mode-toggle" onClick={() => setMode(mode === 'scattered' ? 'index' : 'scattered')}>{mode === 'scattered' ? '目录' : '散页'}</button><button aria-pressed={lessMotion} onClick={() => setQuiet(q => !q)}>{lessMotion ? '已经静下来了' : '静一点'}</button><a href="./stories.html">文字版</a><div className="secondary-hours"><RoomHours /></div><SoundControl /></div></footer>
        </main>
      </div>)}
      {spaceRoute && <RoutePanel panel={spacesPanel} label="六空间" onClose={mapEntry ? backMap : closeSpaces}>{SpacesLayer => <SpacesLayer route={spaceRoute} fromDesk={cover} initialPerson={initialPerson} onOpenContent={openContent} onOpenSearch={openSearch} onNavigate={openSpaces} onClose={closeSpaces}
        mapEntry={mapEntry} onMap={navigateMap} onMapBack={backMap} onDesk={mapEntry?.desk ? backToDesk : undefined} quiet={lessMotion} />}</RoutePanel>}
      {AskPanel && ask && <AskPanel visible={askVisible} onDismiss={closeAsk}
        onSearch={() => { closeAsk(false); openSearch({ currentTarget: askControl() }); }}
        onDirectory={() => { closeAsk(false); hideCover(); setMode('index'); }}
        onResult={item => {
          if (item.kind === 'story') openStory(item.id, askControl(), false);
          else if (item.kind === 'content') { setAsk({...ask,contentId:item.id}); openContent(item.id); }
          else if (item.kind === 'event') writeMapEntry({ kind: 'event', alias: item.alias, event: eventKey(item), fromAsk: true });
          else writeMapEntry({ kind: 'person', alias: item.id, fromAsk: true });
        }} />}
      <GlobalSearch open={searchOpen} onClose={closeSearch} onOpenContent={openContent} onOpenPerson={openPerson} onOpenSpace={openSpaces} />
      {contentRoute && <RoutePanel panel={contentPanel} label="内容试写" onClose={closeContent}>{ContentLayer => <ContentLayer onOpenSearch={openSearch} onClose={closeContent} fromDesk={cover} returnToAsk={ask?.contentId === contentPiece ? closeContent : undefined} pieceId={contentPiece} onOpenPiece={openContent} onIndex={() => { const depth = history.state?.contentIndexDepth; if (depth > 0) history.go(-depth); else { history.replaceState({ content: true }, '', '#/content'); setContentPiece(null); } }} />}</RoutePanel>}
      {bookState && !reading && !spaceRoute && !contentRoute && !searchOpen && (
        <BookScenePreview state={bookState} onOpen={sound => book.read(undefined, sound)} onSettle={book.settle} onShowText={book.showText}
          onBack={book.back} onRestore={restoreBookOrigin} reducedMotion={lessMotion}>
          {bookStory && <Reader story={bookStory} quiet embedded trail={bookState.trail} onClose={() => book.back()}
            onAssociation={openAssociation} associationFocus={associationFocus} associationScroll={history.state?.v12ReaderScroll}
            onRelated={id => book.changeTrail([...bookState.trail, id])}
            onPrevious={() => book.changeTrail(bookState.trail.slice(0, -1))} />}
        </BookScenePreview>
      )}
      {createPortal(<AnimatePresence onExitComplete={finishClose}>{selected && !mapEntry && <Reader key="reader" deskTurn={origin.current.desk && selected.id === BOOK_STORY_ID && deskV17Enabled()} story={selected} originId={originId} originLayoutId={originLayoutId} quiet={lessMotion || associationFocus} trail={trail} onPrevious={previous} onRelated={related} onClose={close}
        onAssociation={openAssociation} associationFocus={associationFocus} associationScroll={history.state?.v12ReaderScroll} />}</AnimatePresence>, document.body)}
    </LayoutGroup>
  </MotionConfig>;
}
