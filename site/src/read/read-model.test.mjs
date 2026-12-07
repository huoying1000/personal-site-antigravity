import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { PAPER, FAULT_PAPER, arrange, feature, featured, pieces, accentText, contrast, lineProblems, rememberScroll, recallScroll, flatten } from './read-model.mjs';

const json = path => JSON.parse(readFileSync(new URL(path, import.meta.url), 'utf8'));
const site = json('../content-site.json');
const copy = json('./read-copy.v1.json');
const palettes = json('../theme/palettes.v1.json');

test('三种排列都不丢篇目、不重复', () => {
  const total = flatten(site.sections).length;
  for (const mode of ['section', 'time', 'scatter']) {
    const ids = arrange(site.sections, mode).flatMap(group => group.cards.map(card => card.piece_id));
    assert.equal(ids.length, total, mode);
    assert.equal(new Set(ids).size, total, mode);
  }
});

test('按时间从新到旧，散页每次排得一样', () => {
  const dates = arrange(site.sections, 'time')[0].cards.map(card => card.date);
  assert.deepEqual(dates, [...dates].sort().reverse());
  assert.deepEqual(arrange(site.sections, 'scatter'), arrange(site.sections, 'scatter'));
});

test('主篇和目录失败时的三篇都存在', () => {
  assert.ok(feature(site.sections).piece_id);
  const picks = featured(site.sections, 4);
  assert.equal(picks.length, 4);
  assert.equal(new Set(picks.map(card => card.section)).size, 4);
  assert.equal(pieces(site.sections, copy.faults.manifest404.pieces).length, 3);
});

test('附录 B 文案逐字对上，句长 ≤30，无技术词', () => {
  assert.deepEqual(lineProblems(copy), []);
  assert.equal(copy.faults.nowebgl.line, '这台设备暂时看不了立体的房间，内容都在，换成纸本来读。');
  assert.equal(copy.faults.contextlost.line, '画面刚刚停了一下，你看到的内容都还在。');
  assert.equal(copy.faults.assets404.line, '这个房间的东西没有送到，先看纸本版吧。');
  assert.equal(copy.faults.manifest404.line, '目录没有加载出来，先从这几篇读起。');
  assert.equal(copy.audio.unavailable, '声音暂时不可用');
  assert.equal(copy.inapp.line, '在浏览器中打开可看到完整的立体空间');
  assert.equal(copy.reducedWait, '正在走过去…');
  for (const fault of Object.values(copy.faults)) assert.ok(fault.actions.length >= 1 && fault.actions.length <= 2);
});

test('所有调色板在白底上的字色都过 AA', () => {
  for (const palette of Object.values(palettes)) for (const accent of [palette.accent, palette.night.accent]) {
    assert.ok(contrast(accentText(accent, palette.ink), PAPER) >= 4.5, palette.id + ' ' + accent);
  }
  assert.ok(contrast(palettes.shilv.ink, PAPER) >= 4.5);
  assert.ok(contrast('#2a2620', FAULT_PAPER) >= 4.5);
  assert.ok(contrast('#6f675c', PAPER) >= 4.5);
  assert.equal(accentText('bad', '#222222'), '#222222');
});

test('散页有大小和落差，且每次一样', () => {
  const cards = arrange(site.sections, 'scatter')[0].cards;
  assert.ok(new Set(cards.map(card => card.size)).size >= 3);
  assert.ok(cards.every(card => Number.isFinite(card.drop)));
});

test('返回时按路由取回滚动位置', () => {
  const store = new Map();
  const storage = { getItem: k => store.get(k) ?? null, setItem: (k, v) => store.set(k, v) };
  rememberScroll(storage, 812.4, '#/magazine');
  assert.equal(recallScroll(storage, '#/magazine'), 812);
  assert.equal(recallScroll(storage, '#fragments'), 0);
  assert.equal(recallScroll({ getItem() { throw new Error('blocked'); } }, '#/magazine'), 0);
});
