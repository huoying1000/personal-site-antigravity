import { test } from 'node:test';
import assert from 'node:assert/strict';
import { introPermitted, claimIntro } from './intro-boot.mjs';

function fixture(options = {}) {
  const tab = { location:{search:'?v18=1&intro=1',hash:''}, navigator:{userAgent:'Windows',onLine:true,connection:{}},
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
    {location:{search:'?v18=1&intro=1',hash:'#/magazine'}},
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
