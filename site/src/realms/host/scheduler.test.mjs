import test from 'node:test';
import assert from 'node:assert/strict';
import {createScheduler} from './scheduler.mjs';
import {capGrade,deviceCap,frameMonitor} from './tier-probe.mjs';

function browser(t) {
  const callbacks=new Map();
  let next=1,time=0;
  for(const [key,value] of Object.entries({
    window:new EventTarget(),document:new EventTarget(),IntersectionObserver:class {observe(){} disconnect(){}},
    requestAnimationFrame:fn=>{callbacks.set(next,fn);return next++;},
    cancelAnimationFrame:id=>callbacks.delete(id),
  })) {
    const old=Object.getOwnPropertyDescriptor(globalThis,key);
    Object.defineProperty(globalThis,key,{configurable:true,value});
    t.after(()=>{if(old)Object.defineProperty(globalThis,key,old);else delete globalThis[key];});
  }
  t.mock.method(performance,'now',()=>time);
  return {callbacks, tick(ms){
    time+=ms;
    const frame=Array.from(callbacks.values());callbacks.clear();frame.forEach(fn=>fn(time));
  }};
}

test('ambient stops after 20s, caps at 30 fps, and never starts in lite or reduced motion', t=>{
  const b=browser(t);
  let draws=0, reduced=false;
  const s=createScheduler({canvas:{},draw:()=>draws++,reduced:()=>reduced});
  s.setTier('light');
  const stop=s.begin('ambient');
  b.tick(1);b.tick(16);b.tick(18);
  assert.equal(draws,2);
  b.tick(20000);assert.equal(b.callbacks.size,0);
  s.setTier('lite');b.tick(1);assert.deepEqual(s.reasons,[]);
  reduced=true;s.setTier('cinema');b.tick(1);assert.equal(b.callbacks.size,0);
  stop();s.dispose();
});

test('overlapping media owners and full cover stop callbacks; tween pauses its clock while hidden', async t=>{
  const b=browser(t), progress=[];
  const s=createScheduler({canvas:{},draw:()=>{},reduced:()=>false});
  s.setTier('light');b.tick(1);
  const a=s.begin('media'),z=s.begin('media');
  b.tick(1);a();assert.equal(b.callbacks.size,1);
  s.release('media');z();assert.equal(b.callbacks.size,0);
  const motion=s.animate(40,new AbortController().signal,p=>progress.push(p));
  b.tick(10);s.suspend('layer',true);
  b.tick(5000);assert.equal(b.callbacks.size,0);
  s.suspend('layer',false);b.tick(10);b.tick(30);await motion;
  assert.deepEqual(progress,[.25,.25,1]);
  b.tick(1);assert.equal(b.callbacks.size,0);s.dispose();
});

test('browser family ceilings, unsupported versions and mobile caps',()=>{
  for (const [ua,touch,grade] of [
    ['Chrome/110 Safari/537',0,'cinema'],['Chrome/109',0,'read'],['Firefox/115.0',0,'light'],
    ['Firefox/114.0',0,'read'],['Macintosh Version/16.4 Safari/605',0,'light'],
    ['Macintosh Version/16.3 Safari/605',5,'read'],['iPhone OS 16_4 MicroMessenger/8.0',1,'lite'],
    ['Android Chrome/140 MicroMessenger/7.9',1,'read'],['Android Chrome/140',1,'light'],
  ])assert.equal(deviceCap(ua,touch),grade,ua);
  assert.equal(capGrade('cinema','lite'),'lite');
});

test('frame monitor measures real work and drops a full second on both sides of visibility events',t=>{
  const b=browser(t);
  t.mock.timers.enable({apis:['setTimeout']});
  let drops=0;
  const m=frameMonitor({getExtension:()=>null},()=>drops++);
  const draw=ms=>m.measure(()=>b.tick(ms));
  for(let i=0;i<120;i++)draw(1);
  b.tick(1001);t.mock.timers.tick(1001);
  assert.deepEqual(m.windows,[1]);
  for(let i=0;i<30;i++)draw(30);
  m.visibility();for(let i=0;i<30;i++)draw(30);
  b.tick(1001);
  for(let i=0;i<240;i++)draw(30);
  b.tick(1001);t.mock.timers.tick(8000);
  assert.deepEqual(m.windows,[1,30,30]);assert.equal(drops,1);
  m.reset();
});
