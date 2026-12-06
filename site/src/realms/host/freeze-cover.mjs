import { ResourceLedger } from './resource-ledger.mjs';

// Rendering and copying must share a task on a non-preserved drawing buffer.
export function captureStill(realm, {maxEdge}) {
  const source = realm.draw();
  const scale = Math.min(1, maxEdge / Math.max(source.width, source.height));
  const still = document.createElement('canvas');
  still.width = Math.max(1, Math.round(source.width * scale));
  still.height = Math.max(1, Math.round(source.height * scale));
  still.getContext('2d', {alpha:false}).drawImage(source, 0, 0, still.width, still.height);
  return still;
}

export function animateFrames(duration, signal, step) {
  signal.throwIfAborted();
  if (!duration) { step(1); return Promise.resolve(); }
  return new Promise((resolve, reject) => {
    const started = performance.now();
    let frame;
    function abort() { cancelAnimationFrame(frame); reject(signal.reason); }
    signal.addEventListener('abort', abort, {once:true});
    function tick(now) {
      const t = Math.min(1, Math.max(0,(now - started)/duration));
      try { step(t); }
      catch (error) { signal.removeEventListener('abort',abort); reject(error); return; }
      if (t < 1) frame = requestAnimationFrame(tick);
      else { signal.removeEventListener('abort', abort); resolve(); }
    }
    frame = requestAnimationFrame(tick);
  });
}

export function createCover(stage, palette, reduced, draw) {
  const holds = new ResourceLedger();
  let layer, line, timer, waitingFrame, waitMotion;
  function stopWait() {
    clearTimeout(timer);
    cancelAnimationFrame(waitingFrame);
  }
  function clear() {
    stopWait();
    waitMotion?.cancel();
    holds.drain();
    layer = line = waitMotion = null;
  }
  return {
    clear,
    get visible() { return Boolean(layer?.isConnected); },
    async show(still, signal) {
      if (layer) { still.width = still.height = 0; still.remove(); return; }
      holds.track('still', still);
      layer = holds.track('dom', document.createElement('div'));
      layer.className = 'realm-freeze';
      layer.style.cssText = 'position:absolute;inset:0;overflow:hidden;pointer-events:none;z-index:1;';
      still.style.cssText = 'width:100%;height:100%;display:block;';
      still.setAttribute('aria-hidden','true');
      layer.append(still);
      stage.append(layer);
      const start = performance.now();
      function waiting(now) {
        palette.advance(.55 + .27 * Math.min(1, (now-start)/8000));
        waitingFrame = requestAnimationFrame(waiting);
      }
      waitingFrame = requestAnimationFrame(waiting);
      timer = setTimeout(() => {
        line = document.createElement('div');
        line.style.cssText = 'position:absolute;bottom:0;left:0;opacity:.4;';
        line.style.color = 'var(--realm-target-ink)';
        if (reduced()) {
          line.setAttribute('role','status');
          line.textContent = '正在走过去…';
          line.style.cssText += 'bottom:6%;left:50%;transform:translateX(-50%);white-space:nowrap;font:15px/1.4 "V18 Fangsong",serif;';
        } else {
          line.style.cssText += 'height:1px;width:100%;background:currentColor;transform-origin:left;';
          waitMotion = line.animate([{transform:'scaleX(0)',easing:'ease-out'},
            {transform:'scaleX(.70)',offset:1800/7800},{transform:'scaleX(.92)'}],
          {duration:7800,fill:'both'});
        }
        layer.append(line);
      },400);
      // The first rAF precedes paint. Retain the old scene until the following one.
      await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
      signal.throwIfAborted();
    },
    async fadeOut(duration, signal) {
      stopWait();
      if (!layer) { palette.advance(1); return; }
      if (line && waitMotion) {
        const current = getComputedStyle(line).transform;
        waitMotion.cancel();
        waitMotion = line.animate([{transform:current},{transform:'scaleX(1)'}], {duration:120,fill:'both'});
      }
      const start = palette.progress;
      try {
        await animateFrames(duration,signal,t => {
          layer.style.opacity = String(1-t);
          palette.advance(start + (1-start)*t);
          draw();
        });
        signal.throwIfAborted();
        clear();
      } catch (error) {
        if (layer) layer.style.opacity = '1';
        throw error;
      }
    },
  };
}
