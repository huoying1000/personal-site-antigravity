import { useEffect, useRef } from 'react';
import './atlas.css';

const POINTS = [
  [53,12], [79,20], [90,43], [83,69], [66,86], [43,91],
  [22,80], [9,59], [12,34], [28,16], [68,47], [34,57],
];
const LABELS = ['两条路','手边','声音','一起'];

function curve(index) {
  const [x,y]=POINTS[index].map(value=>value*4);
  const dx=x-200,dy=y-204;
  const bow=index%2===0?.19:-.19;
  const a=[200+dx*.30+dy*bow,204+dy*.30-dx*bow];
  const b=[200+dx*.72+dy*bow,204+dy*.72-dx*bow];
  return `M 200 204 C ${a[0]} ${a[1]}, ${b[0]} ${b[1]}, ${x} ${y}`;
}

function useDialParallax(quiet) {
  const panel=useRef(null);
  const motion=useRef({frame:0,x:0,y:0,targetX:0,targetY:0});
  function reset() {
    const state=motion.current;
    cancelAnimationFrame(state.frame);
    Object.assign(state,{frame:0,x:0,y:0,targetX:0,targetY:0});
    panel.current?.style.removeProperty('--dial-x');
    panel.current?.style.removeProperty('--dial-y');
  }
  useEffect(()=>{
    reset();
    const media=matchMedia('(min-width:761px) and (hover:hover) and (pointer:fine)');
    media.addEventListener('change',reset);
    return ()=>{
      media.removeEventListener('change',reset);
      reset();
    };
  },[quiet]);

  function step() {
    const state=motion.current;
    const node=panel.current;
    state.frame=0;
    if(!node) return;
    state.x+=(state.targetX-state.x)*.19;
    state.y+=(state.targetY-state.y)*.19;
    if(Math.hypot(state.targetX-state.x,state.targetY-state.y)<.06) {
      state.x=state.targetX;
      state.y=state.targetY;
    } else state.frame=requestAnimationFrame(step);
    node.style.setProperty('--dial-x',`${state.x}px`);
    node.style.setProperty('--dial-y',`${state.y}px`);
  }
  function aim(event) {
    if(quiet || event.pointerType!=='mouse' || !matchMedia('(min-width:761px) and (hover:hover) and (pointer:fine)').matches) return;
    const rect=event.currentTarget.getBoundingClientRect();
    const state=motion.current;
    state.targetX=((event.clientX-rect.left)/rect.width-.5)*24;
    state.targetY=((event.clientY-rect.top)/rect.height-.5)*24;
    if(!state.frame) state.frame=requestAnimationFrame(step);
  }
  function rest() {
    const state=motion.current;
    state.targetX=state.targetY=0;
    if(!state.frame && (state.x || state.y)) state.frame=requestAnimationFrame(step);
  }
  return {panel,aim,rest};
}

export default function Atlas({name,stories,hovered,quiet,onOpen,onHover,onRandom,lastVisit,lastVisitTitle,onContinueLastVisit,onClearLastVisit}) {
  const active=stories.find(story=>story.id===hovered);
  const dial=useDialParallax(quiet);
  const related=story=>hovered===story.id || active?.related.includes(story.id);
  return <aside id="atlas" className="atlas-panel astrolabe-panel panel" aria-label="探索线索">
    <header className="signature">
      <span className="signature-dot" aria-hidden="true" /><h1>{name}</h1>
      <span className="signature-note">一页未完的旁枝</span>
    </header>
    <div className="astrolabe-instrument">
      <div className="atlas astrolabe" ref={dial.panel} data-quiet={quiet || undefined}
        onPointerMove={dial.aim} onPointerLeave={dial.rest}>
        <div className="astrolabe-bed" data-dial-layer="bed" aria-hidden="true">
          <div className="astrolabe-aperture" />
          <div className="astrolabe-ticks" />
          <div className="astrolabe-rose"><span>N</span><span>E</span><span>S</span><span>W</span></div>
        </div>
        <svg viewBox="0 0 400 400" className="atlas-lines astrolabe-tracks" data-dial-layer="tracks" aria-hidden="true">
          {stories.map((story,i)=><g key={story.id} data-track={story.id} data-lit={related(story) || undefined}
            data-muted={!!active && !related(story) || undefined}>
            <path d={curve(i)} className="atlas-thread-shadow" />
            <path d={curve(i)} className="atlas-thread" pathLength="100" />
            <path d={curve(i)} className="atlas-thread-weave" pathLength="100" />
            <path d={curve(i)} className="atlas-pulse" pathLength="100" />
          </g>)}
          <circle cx="200" cy="204" r="8" className="atlas-hub" />
          <circle cx="200" cy="204" r="2" className="atlas-hub-core" />
        </svg>
        <div className="astrolabe-stars" data-dial-layer="stars">
          {stories.map((story,i)=><button key={story.id} type="button"
            className={`atlas-node ${hovered===story.id?'is-active':''}`} data-atlas-id={story.id}
            data-muted={!!active && !related(story) || undefined}
            style={{left:`${POINTS[i][0]}%`,top:`${POINTS[i][1]}%`}}
            aria-label={`${LABELS[i]?LABELS[i]+' · ':''}沿线打开：${story.title}`}
            onClick={event=>onOpen(story.id,event.currentTarget)}
            onPointerEnter={event=>{if(event.pointerType==='mouse') onHover(story.id);}}
            onPointerLeave={event=>{if(document.activeElement!==event.currentTarget) onHover(null);}}
            onFocus={()=>onHover(story.id)} onBlur={()=>onHover(null)}>
            <span className="astrolabe-medallion" aria-hidden="true" />
          </button>)}
        </div>
      </div>
      <div className="astrolabe-caption">
        {active?<div key={active.id} className="astrolabe-ticket" data-atlas-preview={active.id}>
          <span>{active.id}</span><strong>{active.label}</strong><small>{active.thread}</small>
        </div>:<p>每一段，都可以走近一点</p>}
      </div>
      <details className="astrolabe-index">
        <summary>故事列表</summary>
        <ul>{stories.map(story=><li key={story.id}>
          <button type="button" onClick={event=>onOpen(story.id,event.currentTarget)}>
            <span>{story.id}</span>{story.label}
          </button>
        </li>)}</ul>
      </details>
    </div>
    {lastVisit && lastVisitTitle && <div className="atlas-last-visit">
      <button type="button" className="atlas-last-continue" onClick={onContinueLastVisit}>上次翻到《{lastVisitTitle}》 · 继续 <span aria-hidden="true">↗</span></button>
      <button type="button" className="atlas-last-clear" onClick={onClearLastVisit} aria-label="清除上次阅读位置">清除</button>
    </div>}
    <footer className="atlas-footer">
      <p>有些在尝试，有些还只是一个念头。<br />都先放在这里。</p>
      <button className="random-link" onClick={onRandom}>替我翻一页 <span aria-hidden="true">↗</span></button>
    </footer>
  </aside>;
}
