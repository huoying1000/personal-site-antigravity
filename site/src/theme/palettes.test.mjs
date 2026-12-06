import test from 'node:test';
import assert from 'node:assert/strict';
import palettes from './palettes.v1.json' with { type: 'json' };
import { roles, periodColors, mixColor } from './palette-runtime.mjs';

function luminance(color) {
  return color.slice(1).match(/../g).map(part => parseInt(part,16)/255)
    .map(v => v <= .04045 ? v/12.92 : ((v+.055)/1.055)**2.4)
    .reduce((sum,v,i) => sum + v*[.2126,.7152,.0722][i],0);
}
test('six registered palettes provide five roles and AA text in both periods', () => {
  assert.deepEqual(Object.keys(palettes).sort(), ['daiqing','mizong','qunqing','shilv','xiangse','yanzhi']);
  for (const id of Object.keys(palettes)) for (const night of [false,true]) {
    assert.equal(palettes[id].id, id);
    assert.match(palettes[id].name, /^\p{Script=Han}{2}$/u);
    const values = periodColors(id, night);
    assert.deepEqual(Object.keys(values).sort(), [...roles].sort());
    for (const role of roles) assert.match(values[role], /^#[\da-f]{6}$/);
    const [lo,hi] = [values.ink,values.paper].map(luminance).sort((a,b)=>a-b);
    assert.ok((hi+.05)/(lo+.05) >= 4.5, id);
    if (night) assert.equal(values.support,mixColor(values.dominant,values.paper,.5));
  }
});
