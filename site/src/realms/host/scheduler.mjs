import {createDemandFrames} from '../../scene/demand-frames.js';

export function createScheduler({canvas, draw, resetClock=()=>{}, reduced, clock, onIdle}) {
  const active=new Map(), blocked=new Set(), events=new AbortController();
  let lastInput=performance.now(), lastAmbient=-Infinity, inputTimer, ambientTimer, beat;
  let tier='read', dirty=false, clockDue=false;
  const steps=new Set(), leases=new Map();
  let previousTime=null;
  const visible=()=>!document.hidden && !blocked.size && tier!=='read';
  function ambientAllowed() {return !reduced() && tier!=='lite' && performance.now()-lastInput<20000;}
  function running() {
    return active.has('input') || active.has('tween') || active.has('media') ||
      (active.has('ambient') && ambientAllowed());
  }
  const frames=createDemandFrames(time=>{
    if(!visible())return false;
    const continuous=running();
    const onlyAmbient=continuous && !['input','tween','media'].some(k=>active.has(k));
    if(dirty || (continuous && (!onlyAmbient || time-lastAmbient>=33))) {
      dirty=false; lastAmbient=time;
      const delta=previousTime===null ? 0 : time-previousTime;
      previousTime=time;
      if(steps.size) for(const step of [...steps])step(delta);
      else draw(time);
    }
    if(clockDue){clockDue=false;heartbeat();}
    return running();
  },resetClock);
  function invalidate() {if(visible()){dirty=true;frames.invalidate();}}
  function settle() {
    if(!visible() || (!running() && !dirty)) frames.stop();
    if(!running())onIdle?.();
  }
  function begin(reason) {
    active.set(reason,(active.get(reason)??0)+1);
    if(running())invalidate();
    const owners=leases.get(reason)??new Set();
    leases.set(reason,owners);
    function release(){
      if(!owners.delete(release))return;
      if(!owners.size)leases.delete(reason);
      const count=active.get(reason)-1;
      if(count)active.set(reason,count);else active.delete(reason);
      settle();
    }
    owners.add(release);
    return release;
  }
  function input() {
    if(!visible())return;
    lastInput=performance.now(); active.set('input',1); invalidate();
    clearTimeout(inputTimer);clearTimeout(ambientTimer);
    inputTimer=setTimeout(()=>{active.delete('input');settle();},300);
    ambientTimer=setTimeout(settle,20001);
  }
  function animate(duration,signal,update) {
    signal.throwIfAborted();
    if(!duration){update(1);return Promise.resolve();}
    return new Promise((resolve,reject)=>{
      let elapsed=0;
      const finish=begin('tween');
      if(!steps.size)previousTime=visible()?performance.now():null;
      function cleanup(){steps.delete(step);finish();signal.removeEventListener('abort',abort);}
      function abort(){cleanup();reject(signal.reason);}
      function step(delta){
        elapsed+=Math.max(0,delta);
        try{update(Math.min(1,elapsed/duration));}
        catch(e){cleanup();reject(e);return;}
        if(elapsed>=duration){cleanup();resolve();}
      }
      steps.add(step);signal.addEventListener('abort',abort,{once:true});
    });
  }
  function heartbeat() {
    clearInterval(beat);
    if(visible() && clock) beat=setInterval(()=>{
      // Anchor the next beat to the delivered frame. A delayed frame must never
      // be followed by a catch-up callback less than a second later.
      clockDue=true;clock();invalidate();
    },1000);
  }
  function suspend(key,on) {
    if(on===blocked.has(key))return;
    if(on)blocked.add(key);else blocked.delete(key);
    if(!visible()){frames.stop();dirty=false;previousTime=null;resetClock();}else invalidate();
    heartbeat();
  }
  const io=new IntersectionObserver(([entry])=>suspend('offscreen',!entry.isIntersecting),{threshold:0});
  io.observe(canvas);
  for(const name of ['pointerdown','pointermove','wheel','keydown','touchstart','touchmove'])
    window.addEventListener(name,input,{passive:true,signal:events.signal});
  document.addEventListener('visibilitychange',()=>suspend('hidden',document.hidden),{signal:events.signal});
  return {begin,invalidate,suspend,visible,animate,
    release(reason){leases.get(reason)?.values().next().value?.();},
    get reasons(){return [...active.keys()].filter(k=>k!=='ambient'||ambientAllowed());},
    setTier(value) {tier=value;heartbeat();if(visible())invalidate();else {dirty=false;frames.stop();}},
    dispose(){events.abort();io.disconnect();clearInterval(beat);clearTimeout(inputTimer);
      clearTimeout(ambientTimer);frames.dispose();},
  };
}
