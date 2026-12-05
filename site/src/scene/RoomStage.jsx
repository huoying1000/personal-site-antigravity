import { lowSceneQuality } from '../scene-quality.js';
import { useEffect, useLayoutEffect, useRef, useState } from 'react';
import { beginCue, cancelCue } from '../audio/site-audio.js';
import { SPACES } from '../space-routes.js';
import { roomHotspots } from './room-hotspots.js';
import './room-stage.css';

const isRoomTarget = id => Object.hasOwn(roomHotspots, id);

function shouldAutoOpenRoom(reducedMotion) {
  if (typeof window === 'undefined' || window.innerWidth < 960 || reducedMotion) return false;
  try {
    if (lowSceneQuality()) return false;
    if (sessionStorage.getItem('v16:room-closed:1') === '1') return false;
  } catch {}
  return true;
}

export function useRoomStage({ route, onNavigate, overlayRef, reducedMotion, suspended }) {
  const [requested, setEnabled] = useState(() => !suspended && route.kind === 'overview' && shouldAutoOpenRoom(reducedMotion));
  const enabled = requested && !suspended;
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
  const gesture = useRef(null);
  const target = enabled && isRoomTarget(route.id) ? route.id : null;

  useEffect(() => {
    if (!enabled) return;
    setStatus('loading');
    const controller = new AbortController();
    const fail = reason => {
      if (controller.signal.aborted) return;
      engine.current = null;
      setStatus(reason);
    };
    import('./room-scene.js').then(({ mountRoomScene }) => {
      controller.signal.throwIfAborted();
      return mountRoomScene(canvas.current, { signal: controller.signal, onFailure: fail });
    })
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

  useEffect(() => {
    const surface = canvas.current;
    if (!enabled || !surface) return;
    function wheel(event) {
      if (!gesture.current || target || event.ctrlKey || !event.deltaY) return;
      event.preventDefault();
      gesture.current.dragged = true;
      engine.current?.zoom(event.deltaY > 0 ? 1.10 : 1/1.10);
    }
    const cancel = () => {
      gesture.current = null;
      delete surface.dataset.dragging;
      engine.current?.hover(null);
    };
    surface.addEventListener('wheel', wheel, { passive: false });
    window.addEventListener('blur', cancel);
    return () => {
      cancel();
      surface.removeEventListener('wheel', wheel);
      window.removeEventListener('blur', cancel);
    };
  }, [enabled, target, status, reducedMotion]);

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

  function pointerDown(event) {
    if (!event.isPrimary || event.button !== 0) return;
    const { pointerId, clientX: x, clientY: y } = event;
    engine.current?.hover(null);
    gesture.current = { pointerId, startX:x, startY:y, x, y, dragged:false };
    event.currentTarget.setPointerCapture(pointerId);
  }

  function pointerMove(event) {
    const g = gesture.current;
    if (!g || g.pointerId !== event.pointerId) {
      if (!g && event.pointerType === 'mouse') {
        const hit = engine.current?.pick(event.clientX, event.clientY);
        event.currentTarget.dataset.hit = hit || '';
        engine.current?.hover(hit);
      }
      return;
    }
    const { clientX:x, clientY:y } = event;
    if (!g.dragged && Math.hypot(x-g.startX, y-g.startY) < 6) return;
    g.dragged = true;
    event.currentTarget.dataset.dragging = 'true';
    engine.current?.orbit(x-g.x, y-g.y);
    g.x = x;
    g.y = y;
  }

  function release(event) {
    const g = gesture.current;
    if (!g || g.pointerId !== event.pointerId) return;
    gesture.current = null;
    delete event.currentTarget.dataset.dragging;
    if (event.type !== 'pointerup' || g.dragged ||
        Math.hypot(event.clientX-g.startX,event.clientY-g.startY) >= 6) return;
    const id = engine.current?.pick(event.clientX,event.clientY);
    if (!id) return;
    go(id, root.current?.querySelector(`[data-room-hotspot="${id}"]`));
  }

  return { enabled, target, shown, status, phase, root, canvas, launch, userActivated, activate, go, back, close, navigate, reset, escape,
    pointerDown, pointerMove, release, leave: event => {
      delete event.currentTarget.dataset.hit;
      engine.current?.hover(null);
    }, zoom: factor => engine.current?.zoom(factor) };
}

// A tap immediately after a touch orbit can finish without a compatibility click.
function CameraButton({ onActivate, children, ...props }) {
  const touch = useRef(null);
  const handled = useRef(false);
  return <button type="button" {...props}
    onPointerDown={event => {
      handled.current = false;
      touch.current = event.pointerType === 'touch' && event.isPrimary
        ? [event.pointerId, event.clientX, event.clientY] : null;
    }}
    onPointerCancel={() => { touch.current = null; }}
    onPointerUp={event => {
      const start = touch.current;
      touch.current = null;
      if (!start || start[0] !== event.pointerId) return;
      handled.current = true;
      if (Math.hypot(event.clientX-start[1], event.clientY-start[2]) < 6) onActivate();
    }}
    onClick={event => {
      if (!handled.current || event.detail === 0) onActivate();
      handled.current = false;
    }}>{children}</button>;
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
      <nav className="room-hotspots" aria-label="房间的六个入口">
        {SPACES.map(({ id, index, name }) => <button key={id} type="button" data-room-hotspot={id}
          aria-pressed={room.target === id} onClick={event => room.go(id, event.currentTarget)}>
          <span aria-hidden="true">{index}</span>{name}
        </button>)}
      </nav>
      <div className="room-tools" role="group" aria-label="房间操作">
        {room.target && <button type="button" aria-controls="room-paper-drawer" aria-expanded={drawer}
          onClick={onToggle}>{drawer ? '收起文案' : '显示文案'}</button>}
        {!room.target && room.status === 'ready' && <>
          <CameraButton aria-label="拉近房间" onActivate={() => room.zoom(.88)}>＋</CameraButton>
          <CameraButton aria-label="拉远房间" onActivate={() => room.zoom(1/.88)}>−</CameraButton>
        </>}
        {!room.target && <CameraButton onActivate={room.reset}>复位视角</CameraButton>}
        {room.target || room.phase === 'returning'
          ? <button type="button" onClick={room.back} disabled={!room.target}>← 回到全景</button>
          : <button type="button" onClick={room.close}>关闭 3D</button>}
      </div>
    </div>
    <div className="room-window" data-drawer={withDrawer ? 'open' : undefined}>
      <canvas ref={room.canvas} className="room-canvas" data-phase={room.phase} aria-hidden="true" hidden={failed}
        onPointerDown={room.pointerDown} onPointerMove={room.pointerMove} onPointerUp={room.release}
        onPointerLeave={room.leave} onPointerCancel={room.release} onLostPointerCapture={room.release} onDoubleClick={room.reset} />
      {failed && <div className="room-portrait" role="img" aria-label="微缩房间全开静帧" />}
      {room.status !== 'ready' ? <p className="room-message" role="status">
        {failed ? '三维房间暂不可用，栏目可直接打开。' : '正在载入纸木房间…'}
      </p> : null}
    </div>
  </section>;
}
