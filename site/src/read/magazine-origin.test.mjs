import test from 'node:test';
import assert from 'node:assert/strict';
import { ORIGIN_KEY, markMagazineOrigin, clearMagazineOrigin, fromMagazine, backToMagazine } from './magazine-origin.mjs';

const memory = () => { const map = new Map(); return { getItem: k => map.get(k) ?? null, setItem: (k, v) => map.set(k, v), removeItem: k => map.delete(k) }; };

test('只有 v18 内容页且带杂志标记才算从杂志进入', () => {
  const storage = memory();
  assert.equal(fromMagazine({ search: '?v18=1', hash: '#/content/P110', storage }), false);
  markMagazineOrigin(storage);
  assert.equal(storage.getItem(ORIGIN_KEY), 'magazine');
  assert.equal(fromMagazine({ search: '?v18=1', hash: '#/content/P110', storage }), true);
  assert.equal(fromMagazine({ search: '?v18=1', hash: '#/content', storage }), true);
  assert.equal(fromMagazine({ search: '', hash: '#/content/P110', storage }), false);
  assert.equal(fromMagazine({ search: '?v18=1', hash: '#/magazine', storage }), false);
  clearMagazineOrigin(storage);
  assert.equal(fromMagazine({ search: '?v18=1', hash: '#/content/P110', storage }), false);
});

test('存储不可用时不抛错也不误判', () => {
  const broken = { getItem() { throw new Error('blocked'); }, setItem() { throw new Error('blocked'); }, removeItem() { throw new Error('blocked'); } };
  markMagazineOrigin(broken); clearMagazineOrigin(broken);
  assert.equal(fromMagazine({ search: '?v18=1', hash: '#/content/x', storage: broken }), false);
});

test('第一篇用 history.back，之后的篇目按地址回杂志', () => {
  let went = null;
  const location = { pathname: '/', search: '?v18=1', assign: url => { went = url; } };
  const first = { state: null, back() { went = 'back'; } };
  assert.equal(backToMagazine({ history: first, location }), 'back'); assert.equal(went, 'back');
  const later = { state: { content: true }, back() { throw new Error('must not go back'); } };
  assert.equal(backToMagazine({ history: later, location }), 'assign'); assert.equal(went, '/?v18=1#/magazine');
});
