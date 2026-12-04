import {paperPreview} from './v17-desk-motion.mjs';
import { beginCue, cancelCue, playCue } from '../audio/site-audio.js';
import { prepare } from './a24-hybrid-renderer.mjs';
import { nightMix, duskMix } from './a24-hybrid-clock.mjs';

const ease=t=>t*t*(3-2*t);
const half=ease(14/24);
function angleAt(t){
  const d=ease(t);
  return d<=half?25.8*d/half:25.8+17.2*(d-half)/(1-half);
}

export async function mountHomeScene(canvas,{signal,fit,light,quality,onSelect,onHover,onFrame,onFailure,onAssetFailure,onFoldReady,version}){
  let lightReady;
  const host=await prepare(canvas,fit,signal,{
    version,minute:light,onFailure:onAssetFailure,onLightReady:()=>lightReady?.(),
  });
  const {time,fps,poseSchedule}=host.setup;
  const isV17=version==='v17';
  const openMs=isV17?560:time.readerEnter*1000/fps;
  const returnMs=isV17?440:(time.home-time.returnStart+1)*1000/fps;
  const pushLimit=new URLSearchParams(location.search).get('push')==='1'?(fit==='narrow'?.4:1):0;
  let phase='idle', sequence=0, angle=0, push=0, frame=0, count=0, move, cue, cuePlayed=false, foldHandedOff=false, startPoint;
  let disposed=false, currentMinute=light, currentQuality=quality, dirty=true, reason='';

  let turn=0;
  const handoffStyle=document.documentElement.style;
  const clearHandoff=()=>handoffStyle.removeProperty('--desk-read-mix');
  const parallax=isV17&&fit==='wide';
  const paper=isV17?paperPreview():null;
  let canvasStory=false, entryHover=false, entryFocus=false, lampHover=false, snapLamp=false;
  const pointer={x:0,y:0,targetX:0,targetY:0,updatedAt:null};
  let densityQuery, observedSize;
  let ambientTimer=0, ambientDue=0, inView=true, ambientSeconds=0, ambientTimestamp=null;
  const visibilityObserver=new IntersectionObserver(([entry])=>{
    inView=entry.isIntersecting;
    dirty=true;
    invalidate();
  });
  function stopAmbient(){
    clearTimeout(ambientTimer);
    ambientTimer=0;
    ambientTimestamp=null;
    ambientDue=0;
  }
  let lastHint='';
  lightReady=()=>{dirty=true;invalidate();};

  function advancePointer(now){
    if(!parallax)return false;
    const elapsed=pointer.updatedAt===null?1/60:Math.min(.065,(now-pointer.updatedAt)/1000);
    pointer.updatedAt=now;
    const gain=1-Math.exp(-elapsed*6.5);
    const dx=pointer.targetX-pointer.x,dy=pointer.targetY-pointer.y;
    const unsettled=Math.max(Math.abs(dx),Math.abs(dy))>=.0002;
    if(dx||dy){
      pointer.x=unsettled?pointer.x+gain*dx:pointer.targetX;
      pointer.y=unsettled?pointer.y+gain*dy:pointer.targetY;
      dirty=true;
    }
    if(!unsettled)pointer.updatedAt=null;
    return unsettled;
  }
  function resetPointer(){
    pointer.targetX=pointer.targetY=0;
    if(pointer.x||pointer.y)invalidate();
  }
  function resize(){
    const {width,height}=canvas.getBoundingClientRect();
    const signature=width+'x'+height+'@'+window.devicePixelRatio;
    if(signature===observedSize)return;
    observedSize=signature;
    dirty=true;
    invalidate();
  }
  function densityChanged(){
    densityQuery?.removeEventListener('change',densityChanged);
    densityQuery=matchMedia('(resolution: '+window.devicePixelRatio+'dppx)');
    densityQuery.addEventListener('change',densityChanged);
    resize();
  }
  const sizeObserver=new ResizeObserver(resize);

  function setPose(value,shift){
    if(value===angle&&shift===push)return;
    angle=value;
    push=shift;
    dirty=true;
  }
  function hint(){
    const info=host.info();
    canvas.dataset.lightSummary=JSON.stringify({minute:currentMinute,mix:nightMix(currentMinute),
      shadowSource:info.shadowSource,shadowStrength:info.shadowStrength});
    const desk=canvas.closest('.desk-frame');
    const wrapper=desk?.parentElement;
    const [x,y]=host.project(host.anchors.board.world);
    const [sx,sy]=host.project(host.anchors.hinge.world);
    const [w,h]=info.size;
    const [bx,by]=host.anchors.board.pixel;
    const [hx,hy]=host.anchors.hinge.pixel;
    const offsets=[(x-bx)/w,(y-by)/h,(sx-hx)/w,(sy-hy)/h]
      .map(value=>Math.round(value*1000)/1000);
    const signature=offsets.join(',');
    if(signature!==lastHint){
      lastHint=signature;
      for(const [i,name] of ['board-x','board-y','story-x','story-y'].entries()){
        wrapper?.style.setProperty('--projected-'+name,String(offsets[i]));
      }
    }
    const stats=info.lastStats;
    onFrame({frameCount:++count,prototype:version==='v17'?'v17-desk':'v14-d2',profile:info.clock?info.clock.first+'→'+info.clock.second:'',calls:stats.calls,triangles:stats.triangles,
      view:fit,quality:currentQuality,drawMs:stats.submitMs});
  }
  function draw(now){
    frame=0;
    if(disposed||document.hidden)return;
    let commit=false;
    const settling=phase==='idle' && advancePointer(now);
    if(move){
      let t=Math.max(0,Math.min(1,(now-move.start)/move.duration));
      if(phase==='opening'){
        if(!foldHandedOff && t >= (isV17 ? .70 : .72)){
          if(!isV17&&t>0.76){
            t=0.76;
            move.start=now-t*move.duration;
          }
          foldHandedOff=true;
          commit=true;
        }
        if(isV17 && t>=.70){
          handoffStyle.setProperty('--desk-read-mix', String(ease(Math.min(1,(t-.70)/.30))));
        }
        const i=t*time.readerEnter, index=Math.floor(i);
        const interpolation=i-index;
        const sample=poseSchedule[index]+(poseSchedule[Math.min(time.readerEnter,index+1)]-poseSchedule[index])*interpolation;
        const x=sample/24;
        if(isV17){
          turn=move.turn+(1-move.turn)*ease(t);
          setPose(move.angle+(43-move.angle)*ease(t),0);
        }else setPose(move.angle+(43-move.angle)*angleAt(x)/43,move.push+(pushLimit-move.push)*ease(x));
        if(commit){
          canvas.dataset.foldHandoff=JSON.stringify({t:+t.toFixed(3),angle:+angle.toFixed(2),elapsedMs:Math.round(now-move.start),sequence});
        }
        if(t>=1){phase='reading';move=null;if(!foldHandedOff){foldHandedOff=true;commit=true;}}
      }else{
        const remainder=ease(1-t);
        turn=move.turn*remainder;
        setPose(move.angle*remainder,move.push*remainder);
        if(t>=1){phase='idle';move=null;}
      }
    }
    const clockChanged=host.updateClock(now,!inView||phase==='reading');
    if(clockChanged)dirty=true;
    const lampChanged=host.updateLamp(now,phase==='idle'&&inView&&lampHover,snapLamp||clockChanged||!inView||phase==='reading');
    snapLamp=false;
    const lampMoving=host.lampMoving();
    const ambient=host.hasAtmosphere && currentQuality!=='low' && inView && phase!=='reading';
    const previousFold=paper?.fold;
    const previousRibbon=paper?.ribbon;
    const paperMoving=paper?.step(now,phase==='idle'&&inView&&(canvasStory||entryHover||entryFocus),
      ambient?ambientSeconds:null);
    dirty ||= lampChanged || paper?.fold!==previousFold || (!ambient && paper?.ribbon!==previousRibbon);
    if(ambient){
      // Wake just ahead of the next ambient tick; the display's RAF decides
      // the actual paint. Carry deadlines forward to avoid a 60 -> 20 Hz beat.
      if(!dirty && !move && !settling && !paperMoving && !lampMoving && now+.5<ambientDue){
        invalidate();
        return;
      }
      if(ambientTimestamp!==null)ambientSeconds+=Math.min(.1,(now-ambientTimestamp)/1000);
      ambientTimestamp=now;
      dirty=true;
    }else stopAmbient();
    if(dirty){
      host.configure(nightMix(currentMinute),currentQuality,duskMix(currentMinute));
      host.resize(phase,currentQuality);
      host.draw(phase==='idle'?angle+(paper?.fold||0):angle,push,pointer.x,pointer.y,ambientSeconds,ambient,paper?.ribbon||0,turn);
      hint();
      dirty=false;
    }
    canvas.dataset.foldFrame=JSON.stringify({index:count,now,angle,push,turn,phase,sequence,cancelReason:reason,
      buffer:[canvas.width,canvas.height],submitMs:+canvas.closest('.desk-frame')?.dataset.drawMs||0});
    if(cue&&!cuePlayed&&phase==='opening'&&angle>=3.44){
      playCue(cue);
      canvas.dataset.foldCue=JSON.stringify({angle,now,sequence,index:count});
      cuePlayed=true;
    }
    if(commit)onFoldReady();
    if(move||(phase==='idle'&&(pointer.x!==pointer.targetX||pointer.y!==pointer.targetY))||settling||paperMoving||lampMoving||host.clockMoving())invalidate();
    else if(ambient){
      const tick=1000/30;
      ambientDue=(ambientDue>0 && Math.abs(now-ambientDue)<tick ? ambientDue : now)+tick;
      ambientTimer=setTimeout(()=>{ambientTimer=0;invalidate();},Math.max(0,ambientDue-performance.now()-10));
    }
  }
  function invalidate(){
    clearTimeout(ambientTimer);ambientTimer=0;
    if(!frame&&!disposed&&!document.hidden)frame=requestAnimationFrame(draw);
  }
  function openFold(){
    if(disposed||document.hidden||phase==='opening'||phase==='reading')return false;
    if(cue)cancelCue(cue);
    cue=beginCue('card');
    cuePlayed=false;
    foldHandedOff=false;
    delete canvas.dataset.foldCue;
    delete canvas.dataset.foldHandoff;
    if(paper){
      if(phase==='idle')setPose(angle+paper.fold,push);
      paper.reset();
    }
    canvasStory=entryHover=entryFocus=lampHover=false;
    resetPointer();
    phase='opening';
    dirty=true;
    reason='';
    sequence++;
    move={angle,push,turn,start:performance.now(),duration:openMs};
    invalidate();
    return true;
  }
  function cancelFold(cause,instant=false){
    if(isV17)clearHandoff();
    reason=cause;
    dirty=true;
    foldHandedOff=false;
    if(cue)cancelCue(cue,instant);
    cue=null;
    if(!instant&&(angle>0||push>0)){
      phase='returning';
      move={angle,push,turn,start:performance.now(),duration:returnMs};
    }else{
      phase='idle';
      move=null;
      turn=0;
      setPose(0,0);
    }
    invalidate();
  }
  function syncReading(shown){
    if(shown){
      canvasStory=entryHover=entryFocus=lampHover=false;
      resetPointer();
      if(phase==='opening'&&foldHandedOff&&move)return;
      if(phase!=='reading'){
        if(cue)cancelCue(cue);
        cue=null;
        phase='reading';
        move=null;
        turn=isV17?1:0;
        setPose(43,isV17?0:pushLimit);
        invalidate();
      }
    }else if(phase==='reading'||(phase==='opening'&&foldHandedOff)){
      cancelFold('reading-closed');
    }
  }
  function pick(event,preview=false){
    const r=canvas.getBoundingClientRect();
    return host.pick((event.clientX-r.x)/r.width,(event.clientY-r.y)/r.height,preview);
  }
  function hover(event){
    if(event.pointerType==='touch')return;
    const target=pick(event,true);
    onHover(target==='lamp'?null:target);
    if(phase!=='idle')return;
    const r=canvas.getBoundingClientRect();
    if(paper){
      canvasStory=target==='story';
      lampHover=target==='lamp';
      paper.movePointer((event.clientX-r.x)/r.width,performance.now());
      invalidate();
    }
    if(!parallax)return;
    pointer.targetX=2*Math.min(1,Math.max(0,(event.clientX-r.x)/r.width))-1;
    pointer.targetY=2*Math.min(1,Math.max(0,(event.clientY-r.y)/r.height))-1;
    invalidate();
  }
  function down(event){if(event.isPrimary)startPoint=[event.clientX,event.clientY];}
  function clear(){startPoint=undefined;}
  function click(event){
    const point=startPoint;
    clear();
    if(!point||Math.hypot(point[0]-event.clientX,point[1]-event.clientY)>10)return;
    const target=pick(event);
    if(target)onSelect(target);
  }
  function visibility(){
    if(document.hidden){
      stopAmbient();
      canvasStory=entryHover=lampHover=false;
      paper?.reset();
      snapLamp=true;
      cancelAnimationFrame(frame);frame=0;
      pointer.x=pointer.y=pointer.targetX=pointer.targetY=0;
      pointer.updatedAt=null;
      dirty=true;
      if(phase==='opening'&&foldHandedOff){
        if(isV17)clearHandoff();
        if(cue)cancelCue(cue,true);
        cue=null;
        phase='reading';
        move=null;
        turn=isV17?1:0;
        setPose(43,isV17?0:pushLimit);
      }else if(phase==='opening'||phase==='returning'){
        cancelFold('hidden',true);
      }
    }else invalidate();
  }
  function loss(event){event.preventDefault();onFailure();}
  function leaveCanvas(){
    canvasStory=lampHover=false;
    paper?.leavePointer();
    resetPointer();
    onHover(null);
    invalidate();
  }
  const handlers={pointermove:hover,pointerleave:leaveCanvas,pointerdown:down,pointercancel:clear,
    click,webglcontextlost:loss};
  function dispose(){
    if(disposed)return;
    disposed=true;
    if(isV17)clearHandoff();
    stopAmbient();
    visibilityObserver.disconnect();
    cancelAnimationFrame(frame);
    if(cue)cancelCue(cue,true);
    signal.removeEventListener('abort',dispose);
    sizeObserver.disconnect();
    window.removeEventListener('resize',densityChanged);
    densityQuery?.removeEventListener('change',densityChanged);
    document.removeEventListener('visibilitychange',visibility);
    for(const [event,callback] of Object.entries(handlers))canvas.removeEventListener(event,callback);
    delete canvas.d2Inspect;
    host.dispose();
  }
  if(signal.aborted){dispose();signal.throwIfAborted();}
  signal.addEventListener('abort',dispose,{once:true});
  document.addEventListener('visibilitychange',visibility);
  for(const [event,callback] of Object.entries(handlers))canvas.addEventListener(event,callback);
  canvas.d2Inspect={
    pick:host.pick,info:host.info,
    pointer:()=>({...pointer,enabled:parallax}),
    a1Pose:degrees=>{
      if (phase!=='idle'||move) throw Error('A1 requires the idle scene');
      host.configure(nightMix(currentMinute),currentQuality,duskMix(currentMinute));
      host.draw(degrees,0,pointer.x,pointer.y);
      canvas.dataset.a1MeasuredPose=String(degrees);
    },
    anchors:()=>Object.fromEntries(Object.entries(host.anchors).map(([name,a])=>[name,
      {expected:a.pixel,actual:host.project(a.world)}]))
  };
  try{
    densityChanged();
    cancelAnimationFrame(frame);
    draw(performance.now());
    sizeObserver.observe(canvas);
    visibilityObserver.observe(canvas);
    window.addEventListener('resize',densityChanged);
  }catch(error){dispose();throw error;}
  return {openFold,cancelFold,syncReading,dispose,
    setStoryPreview(source,active){
      if(!paper)return;
      if(source==='focus')entryFocus=active&&phase==='idle';
      else entryHover=active&&phase==='idle';
      invalidate();
    },
    setLight(minute,manual=false){
      if(minute===currentMinute)return;
      currentMinute=minute;
      if(version==='v17')host.setClock(minute,manual);
      else{dirty=true;invalidate();}
    },
    setQuality(value){if(value!==currentQuality){currentQuality=value;dirty=true;invalidate();}}
  };
}
