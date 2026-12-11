// Serialized into index.html so the preferred image can start before React.
// The desktop study is the only room with a Poster; phones and narrow windows read the magazine, so they get none.
export function pickPoster(manifest, period, narrow) {
  if (narrow) return undefined;
  const sizes = manifest.study[period] ?? manifest.study[manifest.fallback];
  return sizes?.['1440w'];
}

export function attachPoster(image, manifest) {
  const narrow = matchMedia('(max-width: 760px)');
  const root = document.documentElement;
  let visibleCanvas;
  let frameReady = false;
  let pendingSource;

  function update() {
    if (frameReady) return;
    const poster = pickPoster(manifest, root.dataset.period, narrow.matches);
    if (!poster) return;
    const source = new URL(poster.src, document.baseURI).href;
    if (source === pendingSource) return;
    pendingSource = source;
    if (source === image.src && image.hasAttribute('data-decoded')) return;
    const next = image.hasAttribute('data-decoded') ? new Image() : image;
    next.decoding = 'async';
    next.src = source;
    next.decode().then(() => {
      if (pendingSource !== source) return;
      if (!frameReady) {
        if (next !== image) image.src = source;
        image.dataset.decoded = '';
      }
    }).catch(() => {
      if (pendingSource === source) pendingSource = undefined;
    });
  }

  narrow.addEventListener('change', update);
  new MutationObserver(update).observe(root, { attributes: true, attributeFilter: ['data-period'] });
  update();
  return {
    reveal(canvas) {
      if (frameReady) return;
      frameReady = true;
      visibleCanvas = canvas;
      canvas.dataset.v18FirstFrame = '';
      image.dataset.revealed = '';
    },
    restore() {
      if (visibleCanvas) delete visibleCanvas.dataset.v18FirstFrame;
      visibleCanvas = undefined;
      frameReady = false;
      pendingSource = undefined;
      delete image.dataset.revealed;
      update();
    },
  };
}
