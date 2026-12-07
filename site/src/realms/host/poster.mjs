// Serialized into index.html so the preferred image can start before React.
export function pickPoster(manifest, period, narrow) {
  const sizes = manifest.study[period] ?? manifest.study[manifest.fallback];
  return sizes?.[narrow ? '780w' : '1440w'];
}

export function attachPoster(image, manifest) {
  const narrow = matchMedia('(max-width: 760px)');
  const root = document.documentElement;
  let frameReady = false;

  function update() {
    if (frameReady) return;
    const poster = pickPoster(manifest, root.dataset.period, narrow.matches);
    if (!poster) return;
    const source = new URL(poster.src, document.baseURI).href;
    if (image.src !== source) image.src = source;
    image.decode().then(() => {
      if (image.src === source) image.dataset.decoded = '';
    }).catch(() => { /* Keep the time-of-day background if the image is unavailable. */ });
  }

  narrow.addEventListener('change', update);
  new MutationObserver(update).observe(root, { attributes: true, attributeFilter: ['data-period'] });
  update();
  return {
    reveal(canvas) {
      if (frameReady) return;
      frameReady = true;
      canvas.dataset.v18FirstFrame = '';
      image.dataset.revealed = '';
    },
    restore() {
      frameReady = false;
      delete image.dataset.revealed;
      update();
    },
  };
}
