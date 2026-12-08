import test from 'node:test';
import assert from 'node:assert/strict';
import { formatHud, mountHud } from './debug-hud.mjs';

const snapshot = { tier: 'lite', state: 'LIVE_IDLE', generation: 7, realm: 'study', palette: 'qunqing',
  ledger: { geometry: 4, texture: 3 }, stills: 0, info: { geometries: 4, textures: 3, programs: 5 }, p95: 8.25, rafPerSecond: 0 };

test('HUD text lists tier, host, generation, ledger kinds, stills, renderer.info, P95, rAF/s and palette id', () => {
  const text = formatHud(snapshot);
  for (const part of ['tier lite', 'host LIVE_IDLE', 'gen 7', 'geometry:4', 'texture:3', 'stills 0', 'geo 4', 'tex 3', 'prog 5', 'P95 8.3 ms', 'rAF/s 0', 'palette qunqing']) {
    assert.ok(text.includes(part), part);
  }
});

test('HUD stays alive without data and never receives pointer events or the accessibility tree', () => {
  assert.ok(formatHud({}).includes('ledger -'));
  const created = [];
  const doc = { createElement: () => { const el = { style: {}, dataset: {}, attrs: {}, setAttribute(k, v) { this.attrs[k] = v; }, remove() { this.removed = true; }, set textContent(v) { this.text = v; } }; created.push(el); return el; }, body: { append() {} } };
  const dispose = mountHud(() => snapshot, doc);
  const el = created[0];
  assert.equal(el.attrs['aria-hidden'], 'true');
  for (const rule of ['pointer-events:none', 'font:11px', 'IBM Plex Mono', 'tabular-nums', 'top:8px', 'right:8px', '85%']) assert.ok(el.style.cssText.includes(rule), rule);
  dispose();
  assert.equal(el.removed, true);
});
