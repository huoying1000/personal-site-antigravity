// `?debug=hud` overlay. Loaded only through a dynamic import() from realm-host.mjs; never on ordinary routes.
// Read-only: it samples a snapshot every 500 ms with a timer (no rAF, so G3 static 0 fps is untouched).
const STYLE = [
  'position:fixed', 'top:8px', 'right:8px', 'z-index:2147483000', 'margin:0', 'padding:6px 8px',
  'font:11px/1.35 "IBM Plex Mono",ui-monospace,Consolas,monospace', 'font-variant-numeric:tabular-nums',
  'white-space:pre', 'pointer-events:none', 'border-radius:3px',
  'background:color-mix(in srgb,var(--realm-paper,#f7f1e3) 85%,transparent)', 'color:var(--realm-ink,#2a2620)',
].join(';');

export function formatHud(s) {
  const kinds = Object.entries(s.ledger ?? {}).map(([k, v]) => `${k}:${v}`).join(' ') || '-';
  const info = s.info ?? {};
  const n = value => value == null ? '-' : value;
  return [
    `tier ${n(s.tier)}  host ${n(s.state)}  gen ${n(s.generation)}`,
    `realm ${n(s.realm)}  palette ${n(s.palette)}`,
    `ledger ${kinds}`,
    `stills ${n(s.stills)}  geo ${n(info.geometries)}  tex ${n(info.textures)}  prog ${n(info.programs)}`,
    `frame P95 ${s.p95 == null ? '-' : s.p95.toFixed(1) + ' ms'}  rAF/s ${n(s.rafPerSecond)}`,
  ].join('\n');
}

export function mountHud(read, doc = document) {
  const el = doc.createElement('div');
  el.setAttribute('aria-hidden', 'true');
  el.dataset.v18Hud = '';
  el.style.cssText = STYLE;
  const paint = () => { el.textContent = formatHud(read()); };
  paint();
  doc.body.append(el);
  const timer = setInterval(paint, 500);
  let live = true;
  return () => { if (!live) return; live = false; clearInterval(timer); el.remove(); };
}
