import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import * as T from 'three';
import {HOTSPOTS, MIN_TARGET, projectPoints, projectRect, sameRect, worldPoints} from './hotspots.mjs';

const pub = name => new URL('../../../public/v18/study-blender/' + name, import.meta.url);
const scene = JSON.parse(readFileSync(pub('scene.json'), 'utf8'));
const pieces = JSON.parse(readFileSync(new URL('../../content-pieces.json', import.meta.url), 'utf8')).map(p => p.piece_id);
const glb = readFileSync(pub('study-desktop.glb'));
const nodeNames = new Set(JSON.parse(glb.subarray(20, 20 + glb.readUInt32LE(12)).toString()).nodes.map(n => n.name));

test('hotspot table: unique ids, every route is a room or an existing content piece, every id has an aria-label in scene.json', () => {
  assert.equal(new Set(HOTSPOTS.map(h => h.id)).size, HOTSPOTS.length);
  for (const h of HOTSPOTS) {
    if (h.toggle) { assert.equal(h.route, undefined); continue; }
    assert.ok(['magazine', 'now'].includes(h.route) || (h.route.startsWith('content/') && pieces.includes(h.route.slice(8))), h.id + ' route ' + h.route);
    assert.ok(scene.text.labels[h.id]?.length > 3, h.id + ' label');
  }
  assert.deepEqual(HOTSPOTS.filter(h => h.route === 'magazine' || h.route === 'now').map(h => h.id), ['magazine', 'calendar']);
  assert.ok(HOTSPOTS.filter(h => h.route?.startsWith('content/')).length >= 3, 'at least three still lifes lead into content');
});

test('every hotspot node exists in the GLB (the calendar is added by the realm)', () => {
  for (const h of HOTSPOTS) for (const n of h.nodes) assert.ok(n === 'Calendar' || nodeNames.has(n), h.id + ' node ' + n);
});

test('scene.json: all seven periods have the light-map ratio and a shimmer amplitude; night periods do not shimmer', () => {
  for (const p of ['late_night', 'predawn', 'morning', 'noon', 'afternoon', 'dusk', 'night']) {
    assert.ok(scene.periods[p].lmr > 0, p); assert.equal(typeof scene.periods[p].shimmer, 'number', p);
  }
  for (const p of ['late_night', 'predawn', 'night']) assert.equal(scene.periods[p].shimmer, 0, p);
  assert.equal(scene.text.month.length, 12); assert.equal(scene.text.week.length, 7);
});

test('projected rect is grown to a 44 px touch target and comparable', () => {
  const cam = new T.PerspectiveCamera(37, 1.6, .05, 30); cam.position.set(0, 1, 0); cam.lookAt(0, 1, -2); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  const small = projectRect(new T.Box3(new T.Vector3(-.01, .99, -2.01), new T.Vector3(.01, 1.01, -1.99)), cam, 1440, 900);
  assert.ok(small.width >= MIN_TARGET && small.height >= MIN_TARGET);
  assert.equal(sameRect(small, {...small, left: small.left + .2}), true);
});

test('tight projection follows a thin diagonal object, not its 3D bounding box', () => {
  const cam = new T.PerspectiveCamera(37, 1.6, .05, 30); cam.position.set(0, 1, 0); cam.lookAt(0, 1, -2); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  const mesh = new T.Mesh(new T.BoxGeometry(.4, .02, .02)); mesh.name = 'bar'; mesh.position.set(0, 1, -2); mesh.rotation.y = Math.PI / 4;
  const scn = new T.Scene(); scn.add(mesh);
  const pts = worldPoints(['bar'], scn);
  assert.ok(pts.length >= 24);
  const tight = projectPoints(pts, cam, 1440, 900), box = projectRect(new T.Box3().setFromObject(mesh), cam, 1440, 900);
  assert.ok(tight.width <= box.width + .01 && tight.width >= MIN_TARGET);
});
