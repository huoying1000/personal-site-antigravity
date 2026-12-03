import { beginCue, cancelCue, playCue } from '../audio/site-audio.js';
import { prepare } from './a24-hybrid-renderer.mjs';
import { nightMix, duskMix } from './a24-hybrid-clock.mjs';

const ease=t=>t*t*(3-2*t);
const half=ease(14/24);
function angleAt(t){
  const d=ease(t);
  return d<=half?25.8*d/half:25.8+17.2*(d-half)/(1-half);
}

export async function mountHomeScene(canvas,{signal,fit,light,quality,onSelect,onHover,onFrame,onFailure,onFoldReady}){
  const host=await prepare(canvas,fit,signal);
  const {time,fps,poseSchedule}=host.setup;
  const openMs=time.readerEnter*1000/fps;
  const returnMs=(time.home-time.returnStart+1)*1000/fps;
  const pushLimit=new URLSearchParams(location.search).get('push')==='1'?(fit==='narrow'?.4:1):0;
  let phase='idle', sequence=0, angle=0, push=0, frame=0, count=0, move, cue, cuePlayed=false, foldHandedOff=false, startPoint;
  let disposed=false, currentMinute=light, currentQuality=quality, dirty=true, reason='';

  let densityQuery, observedSize;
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
    const [x,y]=host.project(host.anchors.board.world);
    const desk=canvas.closest('.desk-frame');
    desk?.style.setProperty('--d2-board-x',x/info.size[0]*100+'%');
    desk?.style.setProperty('--d2-board-y',y/info.size[1]*100+'%');
    const stats=info.lastStats;
    onFrame({frameCount:++count,prototype:'v14-d2',calls:stats.calls,triangles:stats.triangles,
      view:fit,quality:currentQuality,drawMs:stats.submitMs});
  }
  function draw(now){
    frame=0;
    if(disposed||document.hidden)return;
    let commit=false;
    if(move){
      let t=Math.max(0,Math.min(1,(now-move.start)/move.duration));
      if(phase==='opening'){
        if(!foldHandedOff&&t>=0.72){
          if(t>0.76){
            t=0.76;
            move.start=now-t*move.duration;
          }
          foldHandedOff=true;
          commit=true;
        }
        const i=t*time.readerEnter, index=Math.floor(i);
        const interpolation=i-index;
        const sample=poseSchedule[index]+(poseSchedule[Math.min(time.readerEnter,index+1)]-poseSchedule[index])*interpolation;
        const x=sample/24;
        setPose(move.angle+(43-move.angle)*angleAt(x)/43,move.push+(pushLimit-move.push)*ease(x));
        if(commit){
          canvas.dataset.foldHandoff=JSON.stringify({t:+t.toFixed(3),angle:+angle.toFixed(2),elapsedMs:Math.round(now-move.start),sequence});
        }
        if(t>=1){phase='reading';move=null;if(!foldHandedOff){foldHandedOff=true;commit=true;}}
      }else{
        const remainder=ease(1-t);
        setPose(move.angle*remainder,move.push*remainder);
        if(t>=1){phase='idle';move=null;}
      }
    }
    if(dirty){
      host.configure(nightMix(currentMinute),currentQuality,duskMix(currentMinute));
      host.resize(phase,currentQuality);
      host.draw(angle,push);
      hint();
      dirty=false;
    }
    canvas.dataset.foldFrame=JSON.stringify({index:count,now,angle,push,phase,sequence,cancelReason:reason,
      buffer:[canvas.width,canvas.height],submitMs:+canvas.closest('.desk-frame')?.dataset.drawMs||0});
    if(cue&&!cuePlayed&&phase==='opening'&&angle>=3.44){
      playCue(cue);
      canvas.dataset.foldCue=JSON.stringify({angle,now,sequence,index:count});
      cuePlayed=true;
    }
    if(commit)onFoldReady();
    if(move)invalidate();
  }
  function invalidate(){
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
    phase='opening';
    dirty=true;
    reason='';
    sequence++;
    move={angle,push,start:performance.now(),duration:openMs};
    invalidate();
    return true;
  }
  function cancelFold(cause,instant=false){
    reason=cause;
    dirty=true;
    foldHandedOff=false;
    if(cue)cancelCue(cue,instant);
    cue=null;
    if(!instant&&(angle>0||push>0)){
      phase='returning';
      move={angle,push,start:performance.now(),duration:returnMs};
    }else{
      phase='idle';
      move=null;
      setPose(0,0);
    }
    invalidate();
  }
  function syncReading(shown){
    if(shown){
      if(phase==='opening'&&foldHandedOff&&move)return;
      if(phase!=='reading'){
        if(cue)cancelCue(cue);
        cue=null;
        phase='reading';
        move=null;
        setPose(43,pushLimit);
        invalidate();
      }
    }else if(phase==='reading'||(phase==='opening'&&foldHandedOff)){
      cancelFold('reading-closed');
    }
  }
  function pick(event){
    const r=canvas.getBoundingClientRect();
    return host.pick((event.clientX-r.x)/r.width,(event.clientY-r.y)/r.height);
  }
  function hover(event){if(event.pointerType!=='touch')onHover(pick(event));}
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
      cancelAnimationFrame(frame);frame=0;
      if(phase==='opening'&&foldHandedOff){
        if(cue)cancelCue(cue,true);
        cue=null;
        phase='reading';
        move=null;
        setPose(43,pushLimit);
      }else if(phase==='opening'||phase==='returning'){
        cancelFold('hidden',true);
      }
    }else invalidate();
  }
  function loss(event){event.preventDefault();onFailure();}
  const handlers={pointermove:hover,pointerleave:()=>onHover(null),pointerdown:down,pointercancel:clear,
    click,webglcontextlost:loss};
  function dispose(){
    if(disposed)return;
    disposed=true;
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
    a1Pose:degrees=>{
      if (phase!=='idle'||move) throw Error('A1 requires the idle scene');
      host.configure(nightMix(currentMinute),currentQuality,duskMix(currentMinute));
      host.draw(degrees,0);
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
    window.addEventListener('resize',densityChanged);
  }catch(error){dispose();throw error;}
  return {openFold,cancelFold,syncReading,dispose,
    setLight(minute){if(minute!==currentMinute){currentMinute=minute;dirty=true;invalidate();}},
    setQuality(value){if(value!==currentQuality){currentQuality=value;dirty=true;invalidate();}}
  };
}
