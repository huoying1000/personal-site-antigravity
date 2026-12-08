import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import * as T from 'three';
import {buildAtlas, lightsFromPeriod, sunDirection} from './lightmap.mjs';
import {periods} from '../../lighting/gallery-periods.js';

const scene = JSON.parse(readFileSync(new URL('../../../public/v18/study-c/scene.json', import.meta.url), 'utf8'));

test('period table covers the seven gallery periods and afternoon reproduces the fixed 20.1a lights', () => {
  assert.deepEqual(Object.keys(scene.periods).sort(), periods.map(p => p[1]).sort());
  const L = lightsFromPeriod(scene.lights, scene.periods.afternoon);
  assert.deepEqual(L, scene.lights);
});

test('every period has the sun entering through the left window (negative x) and a night darker than noon', () => {
  for (const [id, p] of Object.entries(scene.periods)) {
    const d = sunDirection(p.sun.position, scene.lights.sun.target);
    assert.ok(d.x < -.3 && d.y > 0, id);
  }
  const lum = p => p.sun.intensity + p.hemi.intensity * 4;
  assert.ok(lum(scene.periods.night) < lum(scene.periods.noon) / 4);
});

test('atlas: deterministic, inside 0..1, one uv1 per vertex, constant meshes share one texel', () => {
  const make = () => {
    const root = new T.Group();
    const mat = new T.MeshStandardMaterial();
    for (const [name, x] of [['Desk', 0], ['Prints_Frames', 2], ['FG_Shelf', 4]]) {
      const m = new T.Mesh(new T.BoxGeometry(1, .5, 2), mat); m.name = name; m.position.x = x; root.add(m);
    }
    return root;
  };
  const a = buildAtlas(make(), {size: 512, fg: ['FG_']}), b = buildAtlas(make(), {size: 512, fg: ['FG_']});
  assert.equal(a.density, b.density);
  const uv = m => Array.from(m.geometry.getAttribute('uv1').array);
  assert.deepEqual(a.meshes.map(uv), b.meshes.map(uv));
  for (const m of a.meshes) for (const v of uv(m)) assert.ok(v >= 0 && v <= 1);
  const fg = uv(a.constMeshes[0]);
  assert.ok(new Set(fg).size === 1 || fg.every((v, i) => v === a.constUV[i % 2]));
  assert.equal(a.meshes[0].geometry.getAttribute('uv1').count, a.meshes[0].geometry.attributes.position.count);
});
