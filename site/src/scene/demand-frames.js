export function createDemandFrames(draw, resetClock, onVisibility) {
  let frame = 0;
  let disposed = false;

  function stop() {
    if (frame) cancelAnimationFrame(frame);
    frame = 0;
  }

  function invalidate() {
    if (disposed || document.hidden || frame) return;
    frame = requestAnimationFrame(time => {
      frame = 0;
      if (!document.hidden && draw(time)) invalidate();
    });
  }

  function visibility() {
    onVisibility?.(document.visibilityState);
    if (document.hidden) {
      stop();
      resetClock();
    } else {
      invalidate();
    }
  }
  document.addEventListener('visibilitychange', visibility);
  visibility();

  return {
    invalidate,
    stop,
    dispose() {
      disposed = true;
      stop();
      document.removeEventListener('visibilitychange', visibility);
    },
  };
}

export function sampleTransition(action, time) {
  action.elapsed += action.last === null ? 0 : time - action.last;
  action.last = time;
  const progress = action.duration ? Math.min(1, action.elapsed / action.duration) : 1;
  return progress * progress * (3 - 2 * progress);
}
