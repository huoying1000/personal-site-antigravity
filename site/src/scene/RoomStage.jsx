import { useEffect, useLayoutEffect, useRef, useState } from 'react';
import { beginCue, cancelCue } from '../audio/site-audio.js';
import { roomHotspots } from './room-hotspots.js';
import './room-stage.css';

const isRoomTarget = id => Object.hasOwn(roomHotspots, id);

function shouldAutoOpenRoom(reducedMotion) {
  if (typeof window === 'undefined' || window.innerWidth < 960 || reducedMotion) return false;
  try {
    if (localStorage.getItem('v12:desk-quality:1') === 'low') return false;
    if (sessionStorage.getItem('v16:room-closed:1') === '1') return false;
  } catch {}
  return true;
}

export function useRoomStage({ route, onNavigate, overlayRef, reducedMotion }) {
  const [enabled, setEnabled] = useState(() => route.kind === 'overview' && shouldAutoOpenRoom(reducedMotion));
  const [shown, setShown] = useState(null);
  const [status, setStatus] = useState('loading');
  const [phase, setPhase] = useState('overview');
  const canvas = useRef(null);
  const root = useRef(null);
  const launch = useRef(null);
  const engine = useRef(null);
  const origin = useRef(null);
  const sequence = useRef(0);
  const returning = useRef(false);
  const requestedCue = useRef(null);
  const pendingFocus = useRef(null);
  const userActivated = useRef(false);
  const target = enabled && isRoomTarget(route.id) ? route.id : null;

  useEffect(() => {
    if (!enabled) return;
    const controller = new AbortController();
    const fail = reason => {
      if (controller.signal.aborted) return;
      engine.current = null;
      setStatus(reason);
    };
    import('./room-scene.js').then(({ mountRoomScene }) =>
      mountRoomScene(canvas.current, { signal: controller.signal, onFailure: fail }))
      .then(instance => {
        if (controller.signal.aborted) { instance.dispose(); return; }
        engine.current = instance;
        setStatus('ready');
      }).catch(error => fail(error.message));
    return () => {
      controller.abort();
      engine.current = null;
    };
  }, [enabled]);

  useLayoutEffect(() => {
    if (!enabled) return;
    const id = ++sequence.current;
    const cue = requestedCue.current?.target === target ? requestedCue.current.cue : undefined;
    requestedCue.current = null;
    if (target) {
      origin.current ??= { target, scroll: overlayRef.current?.scrollTop ?? 0 };
      setPhase('opening');
    }
    else if (origin.current) {
      setPhase('returning');
      root.current?.scrollIntoView({ block: 'nearest', behavior: 'instant' });
    }
    const settled = () => {
      if (sequence.current !== id) return;
      if (!target) returning.current = false;
      setShown(target);
      setPhase(target ? 'reading' : 'overview');
    };
    if (engine.current) {
      engine.current.move({ target: target ?? 'overview', id, reduced: !!reducedMotion, onSettled: settled, cue });
    }
    if (!engine.current || reducedMotion) settled();
    return () => {
      sequence.current++;
      if (cue) cancelCue(cue);
    };
  }, [enabled, target, reducedMotion, status]);

  useEffect(() => {
    if (!enabled || phase === 'opening' || phase === 'returning') return;
    const frame = requestAnimationFrame(() => {
      if (phase === 'reading' && target) {
        const heading = overlayRef.current?.querySelector('[data-room-reader]');
        heading?.focus({ preventScroll: true });
        const drawer = heading?.closest('.room-paper-drawer');
        if (drawer && matchMedia('(min-width: 1024px)').matches) drawer.scrollTop = 0;
        else heading?.scrollIntoView({ block: 'nearest', behavior: 'instant' });
      } else if (phase === 'overview' && origin.current) {
        const previous = origin.current;
        const trigger = previous.trigger?.isConnected ? previous.trigger
          : root.current?.querySelector(`[data-room-hotspot="${previous.target}"]`);
        trigger?.focus({ preventScroll: true });
        if (overlayRef.current) overlayRef.current.scrollTop = previous.scroll;
        origin.current = null;
      }
      returning.current = false;
    });
    return () => cancelAnimationFrame(frame);
  }, [enabled, phase, target, overlayRef]);

  useEffect(() => {
    if (enabled || !pendingFocus.current) return;
    const frame = requestAnimationFrame(() => {
      launch.current?.focus({ preventScroll: true });
      if (overlayRef.current) overlayRef.current.scrollTop = pendingFocus.current.scroll;
      pendingFocus.current = null;
    });
    return () => cancelAnimationFrame(frame);
  }, [enabled, overlayRef]);

  function activate() {
    try { sessionStorage.removeItem('v16:room-closed:1'); } catch {}
    userActivated.current = true;
    setStatus('loading');
    setShown(null);
    setPhase('overview');
    setEnabled(true);
  }

  function go(id, trigger) {
    if (!isRoomTarget(id) || returning.current || location.hash === `#space=${id}`) return;
    const cue = engine.current && !reducedMotion ? beginCue(id) : undefined;
    if (!cue) cancelCue();
    requestedCue.current = { target: id, cue };
    origin.current ??= { trigger, target: id, scroll: overlayRef.current?.scrollTop ?? 0 };
    onNavigate(id, { room: history.state?.v11Room ? 'replace' : 'push' });
  }

  function back() {
    if (returning.current) return;
    cancelCue();
    if (history.state?.person) {
      history.back();
      return;
    }
    returning.current = true;
    if (history.state?.v11Room) history.back();
    else onNavigate(null, { room: 'replace' });
  }

  function close() {
    try { sessionStorage.setItem('v16:room-closed:1', '1'); } catch {}
    cancelCue();
    ++sequence.current;
    pendingFocus.current = { scroll: overlayRef.current?.scrollTop ?? 0 };
    setEnabled(false);
  }

  function navigate(id, event) {
    if (enabled && isRoomTarget(id)) { go(id, event?.currentTarget); return; }
    if (enabled) {
      origin.current = null;
      returning.current = false;
      setEnabled(false);
      setShown(null);
    }
    onNavigate(id);
  }

  function reset() {
    if (target) return back();
    engine.current?.move({ target: 'overview', id: ++sequence.current,
      reduced: !!reducedMotion, onSettled() {} });
  }

  function escape() {
    if (!enabled) return false;
    if (target || history.state?.v11Room) back();
    else if (phase !== 'returning') close();
    return true;
  }

  function pointer(event, preview) {
    const id = engine.current?.pick(event.clientX, event.clientY);
    if (preview) event.currentTarget.dataset.hit = id || '';
    else if (id) go(id, root.current?.querySelector(`[data-room-hotspot="${id}"]`));
  }

  return { enabled, target, shown, status, phase, root, canvas, launch, userActivated, activate, go, back, close, navigate, reset, escape, pointer };
}

export function RoomStage({ room, drawer, onToggle, withDrawer }) {
  useEffect(() => {
    if (room.enabled && room.userActivated.current) {
      room.userActivated.current = false;
      room.root.current?.querySelector('[data-room-hotspot]')?.focus({ preventScroll: true });
    }
  }, [room.enabled, room.root, room.userActivated]);

  if (!room.enabled) {
    return <button type="button" ref={room.launch} className="room-launch" onClick={room.activate}>打开 3D 房间 <span aria-hidden="true">↗</span></button>;
  }
  const failed = room.status !== 'ready' && room.status !== 'loading';
  return <section ref={room.root} className="room-stage" aria-label="纸木房间" data-phase={room.phase} data-status={room.status}>
    <div className="room-caption">
      <p>纸木房间</p>
      <div className="room-tools">
        {room.target && <button type="button" aria-controls="room-paper-drawer" aria-expanded={drawer}
          onClick={onToggle}>{drawer ? '收起文案' : '显示文案'}</button>}
        {!room.target && <button type="button" onClick={room.reset}>复位视角</button>}
        {room.target || room.phase === 'returning'
          ? <button type="button" onClick={room.back} disabled={!room.target}>← 回到全景</button>
          : <button type="button" onClick={room.close}>关闭 3D</button>}
      </div>
    </div>
    <div className="room-hotspots" role="group" aria-label="房间的六个入口">
      {Object.entries(roomHotspots).map(([id, { label, object }]) => <button key={id} type="button" data-room-hotspot={id}
        aria-pressed={room.target === id} onClick={event => room.go(id, event.currentTarget)}>
        {label}<span aria-hidden="true">{object}</span>
      </button>)}
    </div>
    <div className="room-window" data-drawer={withDrawer ? 'open' : undefined}>
      <canvas ref={room.canvas} className="room-canvas" data-phase={room.phase} aria-hidden="true" hidden={failed}
        onClick={event => room.pointer(event, false)}
        onPointerMove={event => room.pointer(event, true)} />
      {failed && <div className="room-portrait" role="img" aria-label="微缩房间全开静帧" />}
      {room.status !== 'ready' ? <p className="room-message" role="status">
        {failed ? '三维房间暂不可用，栏目可直接打开。' : '正在载入纸木房间…'}
      </p> : null}
    </div>
  </section>;
}
