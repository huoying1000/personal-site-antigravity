import React, { useEffect, useLayoutEffect, useRef, useState } from 'react';
import { BOOK_STORY_ID } from './useBookStory.js';
import LightingControl from '../lighting/LightingControl.jsx';
import SoundControl from '../audio/SoundControl.jsx';
import { cancelCue } from '../audio/site-audio.js';
import './book-preview.css';

export default function BookScenePreview({ state, onOpen, onSettle, onShowText, onBack, onRestore, reducedMotion, children }) {
  const dialog = useRef(null);
  const closeButton = useRef(null);
  const storyButton = useRef(null);
  const canvas = useRef(null);
  const scene = useRef(null);
  const startPointer = useRef(null);
  const latest = useRef(null);
  latest.current = { state, onSettle, onShowText, reducedMotion };
  const [shouldLoad] = useState(() => state.returnTo === 'overview' || !reducedMotion);
  const [attempt, setAttempt] = useState(0);
  const [status, setStatus] = useState(shouldLoad ? 'loading' : 'plain');
  const { phase, transitionId, origin, cue } = state;
  const ready = status === 'ready';
  const loading = status === 'loading';
  const reading = phase === 'reading';
  const failed = !ready && !loading;
  const initialTransition = useRef(transitionId);

  useLayoutEffect(() => {
    const element = dialog.current;
    const overflow = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    element.showModal();
    closeButton.current.focus({ preventScroll: true });
    return () => {
      element.close();
      document.body.style.overflow = overflow;
      if (location.hash === origin.hash) onRestore(origin);
    };
  }, [origin, onRestore]);

  useLayoutEffect(() => {
    if (phase === 'overview' && transitionId !== initialTransition.current) storyButton.current?.focus({ preventScroll: true });
    if (phase === 'opening' || phase === 'returning') closeButton.current.focus({ preventScroll: true });
  }, [phase, transitionId]);

  useEffect(() => {
    if (!shouldLoad) return;
    const controller = new AbortController();
    const { signal } = controller;
    const surface = canvas.current;
    let hasFailed = false;
    function failure(reason) {
      if (signal.aborted || hasFailed) return;
      hasFailed = true;
      if (latest.current.state.cue) cancelCue(latest.current.state.cue);
      scene.current = null;
      setStatus(reason === 'webgl-unavailable' || reason === 'webgl-lost' ? 'webgl-error' : 'load-error');
    }

    import('./book-scene.js').then(async ({ mountBookScene }) => {
      if (signal.aborted) return;
      const api = await mountBookScene(surface, {
        signal,
        reducedMotion: latest.current.reducedMotion,
        onFailure: failure,
        onSettled: intent => { if (!signal.aborted) latest.current.onSettle(intent); },
      });
      if (signal.aborted) {
        api.dispose();
        return;
      }
      scene.current = api;
      api.setReducedMotion(latest.current.reducedMotion);
      setStatus('ready');
    }).catch(error => failure(error.message));

    return () => {
      controller.abort();
      scene.current = null;
    };
  }, [shouldLoad, attempt]);

  useEffect(() => () => { if (cue) cancelCue(cue); }, [cue]);

  useEffect(() => {
    scene.current?.setReducedMotion(reducedMotion);
    if (reducedMotion && cue) cancelCue(cue);
    if (phase === 'opening' && (failed || reducedMotion)) {
      latest.current.onShowText();
    } else if (phase === 'returning' && !ready) {
      latest.current.onSettle({ phase, transitionId });
    } else if (ready && phase !== 'overview') {
      scene.current?.move({ storyId: BOOK_STORY_ID, phase, transitionId, cue: phase === 'opening' ? cue : undefined });
    }
  }, [phase, transitionId, ready, failed, reducedMotion, cue]);

  function retry() {
    setStatus('loading');
    setAttempt(value => value + 1);
    closeButton.current.focus({ preventScroll: true });
  }

  function beginInspect(event) {
    if (phase !== 'overview' || !ready || !event.isPrimary || event.button !== 0) return;
    const [yaw,pitch] = scene.current.getOrbit();
    startPointer.current = { id:event.pointerId, x:event.clientX, y:event.clientY, yaw, pitch, moved:false };
    event.currentTarget.setPointerCapture(event.pointerId);
  }

  function moveInspect(event) {
    const start = startPointer.current;
    if (!start || start.id !== event.pointerId || phase !== 'overview') return;
    const dx = event.clientX-start.x, dy = event.clientY-start.y;
    start.moved ||= Math.hypot(dx,dy) >= 6;
    if (start.moved) scene.current?.rotate(start.yaw-dx*.36,start.pitch+dy*.27);
  }

  function inspectWithKeys(event) {
    const step = { ArrowLeft: [-7,0], ArrowRight: [7,0], ArrowUp: [0,-4], ArrowDown: [0,4] }[event.key];
    if (!step || phase !== 'overview' || !ready) return;
    event.preventDefault();
    const [yaw,pitch] = scene.current.getOrbit();
    scene.current.rotate(yaw+step[0],pitch+step[1]);
  }

  function endInspect(event) {
    const start = startPointer.current;
    if (!start || start.id !== event.pointerId) return;
    startPointer.current = null;
    if (phase !== 'overview' || start.moved || Math.hypot(event.clientX-start.x,event.clientY-start.y) >= 6) return;
    if (scene.current?.hitCard(event.clientX,event.clientY)) onOpen(ready);
  }

  return (
    <dialog ref={dialog} className="book-preview" role="dialog" aria-labelledby="book-preview-title" data-book-phase={phase}
      onCancel={event => { event.preventDefault(); onBack(); }}
      onKeyDown={event => {
        if (event.key === 'Escape') {
          event.preventDefault();
          event.stopPropagation();
          if (!event.repeat) onBack();
        }
      }}>
      <header className="book-preview-header">
        <h2 id="book-preview-title">3D 手记</h2>
        <div className="book-lighting-actions">
          <LightingControl /><SoundControl />
          <button ref={closeButton} type="button" className="book-preview-close" onClick={() => onBack(true)}>收起预览</button>
        </div>
      </header>
      <div className={`book-preview-body ${shouldLoad ? 'book-has-viewport' : ''} ${reading ? 'book-is-reading' : ''} ${ready ? 'book-has-scene' : ''}`}>
        {shouldLoad && <div className="book-preview-viewport" data-book-status={status} aria-busy={loading && !reading}>
          <canvas key={attempt} ref={canvas} className="book-preview-canvas" role="img" aria-label="手记中的意象插画卡"
            aria-hidden={!ready} tabIndex={ready && phase === 'overview' ? 0 : undefined}
            aria-description="拖拽或用方向键调整手记视角。" onKeyDown={inspectWithKeys} onPointerDown={beginInspect} onPointerMove={moveInspect} onPointerUp={endInspect}
            onPointerCancel={() => { startPointer.current = null; }}
            onLostPointerCapture={() => { startPointer.current = null; }} />
          {!ready && !reading && <div className="book-preview-message">
            {loading ? <div role="status">正在打开手记…</div> : <>
              <div role="status">{status === 'webgl-error' ? '3D 图形暂时不可用。' : '手记模型暂时无法打开。'}</div>
              <button type="button" onClick={retry}>重试</button>
            </>}
          </div>}
        </div>}
        {children}
        {phase === 'overview' && <aside className="book-exhibit-label">
          <h3>先把问题问清楚</h3>
          {ready && <p>拖拽旋转 · 方向键微调 · 点击右页展开纸雕</p>}
          <div className="book-preview-controls">
            {ready && <button type="button" onClick={() => scene.current?.rotate(0,0)}>复位视角</button>}
            <button ref={storyButton} type="button" className="book-preview-motion" onClick={() => onOpen(ready)}
              onKeyDown={event => {
                if (event.key !== 'Enter' && event.key !== ' ') return;
                event.preventDefault();
                if (!event.repeat) onOpen(ready);
              }}>阅读《先把问题问清楚》</button>
          </div>
        </aside>}
      </div>
      {phase === 'opening' && loading && <div className="book-preview-controls">
        <button type="button" className="book-preview-direct" onClick={onShowText}>直接阅读</button>
      </div>}
    </dialog>
  );
}
