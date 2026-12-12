import { test } from 'node:test';
import assert from 'node:assert/strict';
import { introEligible } from './study-c/interact.mjs';
import { introPermitted, claimIntro, cameraIntroSearch } from './intro-boot.mjs';

function fixture(options = {}) {
  const tab = { location:{search:'?v18=1&aiintro=1',hash:''}, navigator:{userAgent:'Windows',onLine:true,connection:{}},
    document:{hidden:false}, history:{state:null}, performance:{getEntriesByType:()=>[]},
    localStorage:new Map(), sessionStorage:new Map(), matchMedia:()=>({matches:true}), ...options };
  for (const s of [tab.localStorage, tab.sessionStorage]) if (s instanceof Map) {
    s.getItem = s.get.bind(s); s.setItem = s.set.bind(s);
  }
  return tab;
}
test('feature flag, route, device and network eligibility',()=>{
  assert.equal(introPermitted(fixture()),true);
  for (const entry of [
    {location:{search:'?v18=1',hash:''}},
    {location:{search:'?v18=1&aiintro=1',hash:'#/magazine'}},
    {matchMedia:()=>({matches:false})},
    {navigator:{userAgent:'MicroMessenger',connection:{}}},
    {navigator:{userAgent:'Windows',connection:{effectiveType:'3g'}}},
    {navigator:{userAgent:'Windows',connection:{effectiveType:'2g'}}},
    {navigator:{userAgent:'Windows',connection:{saveData:true}}},
    {navigator:{userAgent:'Windows',onLine:false}},
  ]) assert.equal(introPermitted(fixture(entry)),false);
});
test('once, blocked storage, history entry and magazine reload',()=>{
  const t=fixture();
  assert.equal(claimIntro(t),true);
  assert.equal(claimIntro(t),false);
  assert.equal(claimIntro(fixture({localStorage:{getItem(){throw Error('unavailable')}}})),false);
  assert.equal(claimIntro(fixture({history:{state:{v18Origin:{}}}})),false);
  const m=fixture({performance:{getEntriesByType:()=>[{type:'reload'}]}});
  m.sessionStorage.setItem('v18:intro:magazine','1');
  assert.equal(claimIntro(m),false);
});


test('legacy AI query preserves the public camera policy', () => {
  const search = '?v18=1&aiintro=1';
  assert.equal(cameraIntroSearch(search), search);
  assert.equal(introEligible({ search: cameraIntroSearch(search) }), true);
  assert.equal(introEligible({ search: cameraIntroSearch(search), reduced: true }), false);
});
test('experiment-only AI query opts in to video and suppresses the automatic camera entrance', () => {
  const search = '?v18=1&aiintro=1';
  assert.equal(introPermitted(fixture({ location: { search, hash: '' } })), true);
  assert.equal(introEligible({ search }), true);
  assert.equal(introEligible({ search: cameraIntroSearch(search, true) }), false);
});
test('camera-only enables the original camera without opting in to video', () => {
  const search = '?v18=1&intro=1';
  assert.equal(introPermitted(fixture({ location: { search, hash: '' } })), false);
  assert.equal(cameraIntroSearch(search, true), search);
  assert.equal(introEligible({ search: cameraIntroSearch(search, true), seen: true }), true);
});
test('normal camera defaults and explicitly combined options are unchanged', () => {
  for (const search of ['?v18=1', '?v18=1&intro=0', '?v18=1&aiintro=1&intro=1']) {
    assert.equal(cameraIntroSearch(search, true), search);
  }
});
