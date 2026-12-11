import assert from 'node:assert/strict';
import test from 'node:test';
import { realmScreen, resolveV18Route, routeContracts } from './v18-routes.mjs';
import { SPACES } from '../space-routes.js';

test('all V17 entry forms keep their address and map to the intended feature', () => {
  const cases = [
    ['', 'I-01'], ['#cover', 'I-01'], ['#/?ask=1', 'I-01'], ['#fragments', 'I-11'],
    ['#story=P110', 'I-02', 'P110'], ['#spaces', 'I-03'], ['#space=make', 'I-03', 'make'],
    ['#people', 'I-04'], ['#/people/人物052', 'I-06', '人物052'],
    ['#people/%E4%BA%BA%E7%89%A9052', 'I-06', '人物052'], ['#map/person/005', 'I-06', '人物005'],
    ['#/content', 'I-11'], ['#content', 'I-11'], ['#/content/piece-1', 'I-11', 'piece-1'],
    ['#content/piece-1', 'I-11', 'piece-1'],
    ...SPACES.map(({id, name}) => ['#space=' + encodeURIComponent(name), 'I-03', id]),
  ];
  for (const [hash, iface, target = null] of cases) {
    const route = resolveV18Route(hash);
    assert.equal(route.iface, iface, hash);
    assert.equal(route.target, target, hash);
    assert.equal(route.route, hash);
  }
  assert.equal(resolveV18Route('', '?v18=1&ask=1').via, 'ask');
  assert.equal(resolveV18Route('#fragments').mode, 'scattered');
});

test('canonical interface contracts resolve, including counterparts without a leading slash', () => {
  const cases = [
    ['study/now', 'I-01'], ['shelf', 'I-03'], ['shelf/vol-1', 'I-03'], ['shelf/bay/interest', 'I-03'],
    ['archive/wall', 'I-04'], ['archive/catalog/year/2026', 'I-05'], ['archive/catalog/label/%E6%9C%AA%E5%88%86', 'I-05'],
    ['people/人物005', 'I-06'], ['vitrine/obj-1', 'I-07'], ['lighttable', 'I-08'],
    ['ephemera', 'I-09a'], ['timeline/2026-11', 'I-09b'], ['postbox', 'I-10'], ['magazine', 'I-11'],
  ];
  for (const [path, iface] of cases) {
    for (const prefix of ['#/', '#']) assert.equal(resolveV18Route(prefix + path).iface, iface);
  }
  assert.equal(routeContracts.length, 12);
  assert.equal(realmScreen('#/archive/wall', '?v18=1'), 'archive');
  assert.equal(realmScreen('#/now', '?v18=1'), 'now');
  assert.equal(realmScreen('#now', '?v18=1'), 'now');
  assert.equal(realmScreen('#/study/now', '?v18=1'), 'now');
  assert.equal(resolveV18Route('#/now').iface, 'I-01');
  assert.equal(resolveV18Route('#/now').realm, 'global');
  assert.equal(realmScreen('#/people/人物005', '?v18=1'), null);
  assert.equal(resolveV18Route('#/not-a-route'), null);
  assert.equal(resolveV18Route('#people/%aa').target, null);
});
