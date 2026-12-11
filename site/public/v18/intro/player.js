export function connectIntro(allowed, firstDeadline) {
  if (!allowed() || typeof HTMLDialogElement === 'undefined' || !HTMLDialogElement.prototype.showModal) return;
  const root = document.querySelector('#realm-root');
  const page = root?.querySelector('.realm-page');
  if (!page) return;
  const attrs = (element, values) => Object.assign(element, values);
  const style = attrs(document.createElement('style'), { textContent: [
    '.intro-dialog{position:fixed;inset:0;width:100%;height:100%;max-width:none;max-height:none;margin:0;padding:0;border:0;overflow:hidden;background:#181310;color:#2d2118;font:14px system-ui,sans-serif}',
    '.intro-dialog::backdrop{background:transparent}',
    '.intro-dialog video,.intro-shade{position:absolute;inset:0;width:100%;height:100%;object-fit:contain}',
    '.intro-shade{background:#181310;pointer-events:none}',
    '.intro-tag,.intro-footer button{background:#f7f1e3;color:#2d2118;border:1px solid #2d2118;font:inherit}',
    '.intro-tag{position:absolute;bottom:24px;padding:8px 12px;margin:0}',
    '.intro-tag:focus-visible,.intro-footer button:focus-visible{outline:3px solid #74421e;outline-offset:3px}',
    'button.intro-tag{right:24px;min-height:44px;cursor:pointer}',
    'p.intro-tag{left:24px}',
    '.intro-footer:not([hidden]){padding:12px 24px;text-align:right;background:#f7f1e3;color:#2d2118;font:inherit}',
    '.intro-footer button{min-height:44px;padding:0 12px;cursor:pointer}'
  ].join('\n') });
  document.head.append(style);
  const footer = attrs(document.createElement('footer'), { className:'intro-footer', hidden:true });
  const replay = attrs(document.createElement('button'), { type:'button', textContent:'重看开场' });
  footer.append(replay);
  root.after(footer);
  const inStudy = () => allowed() && page.isConnected && !document.documentElement.hasAttribute('data-v18-cover') &&
    !page.querySelector('.realm-reader') && ['OPEN_3D','READ_2D'].includes(page.dataset.interface);
  const refresh = () => { footer.hidden = !inStudy(); };
  const mo = new MutationObserver(refresh);
  mo.observe(document.documentElement,{ attributes:true,attributeFilter:['data-v18-cover'] });
  mo.observe(page,{ attributes:true,attributeFilter:['data-interface','data-realm'],childList:true });
  for (const type of ['popstate','hashchange','resize','online','offline']) addEventListener(type,refresh);
  document.addEventListener('visibilitychange',refresh);
  matchMedia('(prefers-reduced-motion: reduce)').addEventListener('change',refresh);
  navigator.connection?.addEventListener?.('change',refresh);
  refresh();

  let active = false;
  function start(deadline) {
    if (active || !allowed() || performance.now() >= deadline) return;
    const previous = document.activeElement;
    const dialog = attrs(document.createElement('dialog'), { className:'intro-dialog' });
    dialog.dataset.introPhase = 'loading';
    dialog.setAttribute('aria-label','书房开场');
    const video = attrs(document.createElement('video'), { muted:true, defaultMuted:true, playsInline:true, preload:'auto', disablePictureInPicture:true });
    video.setAttribute('aria-hidden','true');
    const shade = attrs(document.createElement('div'), { className:'intro-shade' });
    const credit = attrs(document.createElement('p'), { className:'intro-tag', textContent:'影像由 AI 生成', hidden:true });
    const skip = attrs(document.createElement('button'), { type:'button', className:'intro-tag', textContent:'跳过', autofocus:true });
    dialog.append(video,shade,credit,skip);
    document.body.append(dialog);
    try { dialog.showModal(); } catch { dialog.remove(); return; }
    active = true;
    const controller = new AbortController(), {signal} = controller;
    let stall, cap, frame, shown = false, finishing = false;
    const timer = setTimeout(done,Math.max(0,deadline-performance.now()));

    function done(restore = true) {
      if (signal.aborted) return;
      controller.abort();
      clearTimeout(timer); clearTimeout(stall); clearTimeout(cap);
      if (frame !== undefined) video.cancelVideoFrameCallback?.(frame);
      video.pause(); video.removeAttribute('src'); video.load();
      dialog.close(); dialog.remove(); active = false;
      if (restore && allowed()) {
        (previous === replay && !footer.hidden ? replay : page.querySelector('.realm-menu [data-focus-key="study"]'))?.focus({preventScroll:true});
      }
    }
    const ev = (el, name, fn) => el.addEventListener(name,fn,{signal});
    ev(skip,'click',() => done());
    ev(dialog,'cancel',e => { e.preventDefault(); done(); });
    ev(dialog,'keydown',e => { if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); done(); } });
    const check = () => { if (!allowed()) done(false); };
    for (const name of ['popstate','hashchange','resize','offline']) ev(window,name,check);
    ev(document,'visibilitychange',check);
    ev(matchMedia('(prefers-reduced-motion: reduce)'),'change',check);
    if (navigator.connection?.addEventListener) ev(navigator.connection,'change',check);

    const hasFrame = typeof video.requestVideoFrameCallback === 'function';
    function display() {
      if (signal.aborted || finishing || shown) return;
      if (performance.now() >= deadline || !allowed()) { done(); return; }
      shown = true;
      clearTimeout(timer);
      shade.style.opacity = '0';
      credit.hidden = false;
      dialog.dataset.introPhase = 'playing';
      cap = setTimeout(done,11000);
    }
    ev(video,'playing',() => { clearTimeout(stall); if (!hasFrame) display(); });
    ev(video,'waiting',() => { if (shown && !finishing) { clearTimeout(stall); stall = setTimeout(done,1700); } });
    ev(video,'error',() => done());
    ev(video,'ended',async () => {
      if (finishing || signal.aborted) return;
      if (!shown) { done(); return; }
      finishing = true;
      clearTimeout(stall); clearTimeout(cap);
      credit.hidden = true;
      dialog.dataset.introPhase = 'black';
      try {
        await shade.animate([{opacity:0},{opacity:1}],{duration:400,easing:'ease-in',fill:'forwards'}).finished;
        if (signal.aborted) return;
        skip.hidden = true;
        dialog.dataset.introPhase = 'reveal';
        await dialog.animate([{opacity:1},{opacity:0}],{duration:400,easing:'ease-out',fill:'forwards'}).finished;
      } catch {} finally { done(); }
    });
    if (hasFrame) frame = video.requestVideoFrameCallback(display);
    video.src = new URL('./intro-v2-1280.mp4',import.meta.url);
    video.play().catch(() => done());
  }
  replay.onclick = () => { if (inStudy()) start(performance.now()+1500); };
  if (firstDeadline) start(firstDeadline);
}
