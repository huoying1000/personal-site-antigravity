import { qualityKey, lowSceneQuality } from '../scene-quality.js';
import GalleryPoster from './GalleryPoster.jsx';
import {AmbientLife} from './v17-ambient-life.mjs';
import {galleryBackground} from '../lighting/gallery-periods.js';
import {currentPlate,deskV17Enabled} from './v17-clock.mjs';
import {mediaMode,mediaPath,mediaScale} from './a24-media-b1.mjs';
import React, { useCallback, useEffect, useLayoutEffect, useRef, useState, useSyncExternalStore } from 'react';
import LightingControl, { GalleryHours } from '../lighting/LightingControl.jsx';
import SoundControl from '../audio/SoundControl.jsx';
import { lightingStore } from '../lighting/lighting-store.js';
import { posterAtMinute } from './a22-poster.mjs';
import { useDeskIntent } from './a23-intent.mjs';
import { nightMix } from './a24-hybrid-clock.mjs';
import './desk-home.css';
import './gallery-home.css';

const base=import.meta.env.BASE_URL;
const compact=matchMedia('(max-width: 760px)');
const subscribeLayout=fn=>{
  compact.addEventListener('change',fn);
  return ()=>compact.removeEventListener('change',fn);
};
const compactLayout=()=>compact.matches;
const readDensity=()=>window.devicePixelRatio;
function subscribeDensity(notify){
  let query;
  function change(){
    query?.removeEventListener('change',change);
    query=matchMedia('(resolution: '+readDensity()+'dppx)');
    query.addEventListener('change',change);
    notify();
  }
  change();
  window.addEventListener('resize',change);
  return ()=>{
    window.removeEventListener('resize',change);
    query.removeEventListener('change',change);
  };
}
const entries=[
  ['story','读这页','读这页，打开故事先把问题问清楚'],
  ['people','人物与事件','查看人物与事件'],
  ['work','近况与作品','查看近况与作品']
];

function DeskPoster({clock,fit,primary}){
  const mode=mediaMode();
  const scale=mediaScale('poster',mode,fit);
  const [fallback,setFallback]=useState(0);
  const first=mediaPath(base,'poster',clock,fit,scale);
  const old=mediaPath(base,'poster',clock,fit,0);
  const sources=scale===3?[first,mediaPath(base,'poster',clock,fit,2),old]:scale?[first,old]:[old];
  sources.push(base+'v13/poster/hybrid-'+clock+'-'+fit+'.webp');
  const source=sources[fallback];
  if(!source)return null;
  return <img src={source} data-d2-poster={clock} data-b1-poster-fallback={fallback}
    fetchPriority={primary?'high':'low'} decoding="async" onError={()=>setFallback(step=>step+1)} alt="" />;
}

export default function DeskHome({onEntrance,onBrowse,onSearch,onAsk,askLabel,lastVisit,lastVisitTitle,onContinueLastVisit,active,holdScene,storyVisible,reducedMotion}){
  const {minute,mode,gallery}=useSyncExternalStore(lightingStore.subscribe,lightingStore.getSnapshot);
  const fit=useSyncExternalStore(subscribeLayout,compactLayout)?'narrow':'wide';
  const density=useSyncExternalStore(subscribeDensity,readDensity);
  const plateDensity=mediaScale('plate',mediaMode(),fit);
  const [version,setVersion]=useState(()=>deskV17Enabled()?'v17':'v14');
  const [state,setState]=useState('poster');
  const posterFailed=useCallback(()=>setVersion('v14'),[]);
  const [hover,setHover]=useState(null);
  const [retry,setRetry]=useState(0);
  const [quality,setQuality]=useState(()=>lowSceneQuality()?'low':'default');
  const [pageHidden,setPageHidden]=useState(()=>typeof document!=='undefined'&&document.hidden);
  const canvas=useRef(null);
  const buttons=useRef({});
  const frame=useRef(null);
  const live=useRef(null);
  const props=useRef(null);
  const action=useRef(onEntrance);
  props.current={minute,quality,storyVisible};
  action.current=onEntrance;
  const {choose,commit,cancelPending}=useDeskIntent({active,reducedMotion,live,action,buttons,storyVisible});
  const loadScene=(active||(holdScene&&state==='ready'))&&!reducedMotion;
  const atmosphereActive=active&&!storyVisible&&!reducedMotion&&!pageHidden&&quality!=='low'&&state==='ready';
  useEffect(()=>{
    const sync=()=>setPageHidden(document.hidden);
    document.addEventListener('visibilitychange',sync);
    return ()=>document.removeEventListener('visibilitychange',sync);
  },[]);
  useEffect(()=>{live.current?.setLight(minute,mode!=='auto');},[minute,mode]);
  useEffect(()=>{live.current?.setQuality(quality);},[quality]);

  useLayoutEffect(()=>{
    setState('poster');
    setHover(null);
    if(!loadScene)return;
    const control=new AbortController();
    const {signal}=control;
    let timeout;
    let frameId;
    let attached=false;
    const fail=()=>{
      if(signal.aborted)return;
      document.documentElement.dataset.deskGraphics='unavailable';
      setState('fallback');
      control.abort();
      live.current=null;
      commit();
    };
    const assetFailure=()=>{
      if(signal.aborted)return;
      if(version==='v17'){
        control.abort();
        live.current=null;
        setVersion('v14');
        commit();
      }else fail();
    };
    async function launch(){
      if (typeof window.v15A1Gate==='function') await window.v15A1Gate();
      if (signal.aborted) return;
      timeout=setTimeout(fail,12000);
      try{
        const {mountHomeScene}=await import('./home-scene.js');
        signal.throwIfAborted();
        const host=await mountHomeScene(canvas.current,{
          signal,fit,version,light:props.current.minute,quality:props.current.quality,
          onSelect:id=>choose(id,buttons.current[id]),
          onFoldReady:commit,onHover:setHover,onFailure:fail,onAssetFailure:assetFailure,
          onFrame:stats=>{
            if(signal.aborted)return;
            clearTimeout(timeout);
            if(frame.current)Object.assign(frame.current.dataset,stats);
            if(!attached){attached=true;setState('ready');}
          }
        });
        if(signal.aborted) host.dispose();
        else{
          document.documentElement.dataset.deskGraphics='ready';
          live.current=host;
          host.setLight(props.current.minute);
          host.setQuality(props.current.quality);
          host.syncReading(props.current.storyVisible);
          if(buttons.current.story?.matches(':focus-visible'))host.setStoryPreview('focus',true);
        }
      }catch(error){
        if(!signal.aborted){
          if(error?.noDeskGraphics)fail();
          else assetFailure();
        }
      }
    }
    frameId=requestAnimationFrame(()=>{frameId=requestAnimationFrame(launch);});
    return ()=>{
      cancelAnimationFrame(frameId);
      clearTimeout(timeout);
      control.abort();
      live.current=null;
    };
  },[loadScene,retry,fit,plateDensity,version,choose,commit]);

  function changeQuality(event){
    const next=event.currentTarget.value;
    setQuality(navigator.connection?.saveData?'low':next);
    try{localStorage.setItem(qualityKey,next);}catch{}
  }
  const [arrivalMinute]=useState(minute);
  const singlePlate=minute===arrivalMinute || quality==='low';
  const clock=version==='v17'?(singlePlate?currentPlate(gallery):gallery):null;
  const vignette=clock && new URLSearchParams(location.search).get('atmosphere')!=='off'
    ? (['night','late_night'].includes(clock.first)?1-clock.mix:0)+(['night','late_night'].includes(clock.second)?clock.mix:0) : 0;
  const poster=clock?(clock.mix<.5?clock.first:clock.second):posterAtMinute(minute);
  const flags=new URLSearchParams(location.search);

  const layoutParam=flags.get('layout');
  const styleParam=flags.get('style');
  const defaultStyle=layoutParam==='A'?'unified':'editorial';
  const initialStyle=['physical','editorial','unified'].includes(styleParam)
    ? styleParam
    : defaultStyle;
  const [styleMode,setStyleMode]=useState(initialStyle);
  const edition=layoutParam==='B'?'B':'A';
  function changeStyle(event){
    const next=event.currentTarget.value;
    setStyleMode(next);
    try{
      const url=new URL(location.href);
      if(next===defaultStyle)url.searchParams.delete('style');
      else url.searchParams.set('style',next);
      history.replaceState(history.state,'',url.pathname+url.search+url.hash);
    }catch{}
  }
  function dismissSettings(event){
    if (event.key!=='Escape'||!event.currentTarget.open) return;
    event.preventDefault();
    event.stopPropagation();
    event.currentTarget.open=false;
    event.currentTarget.querySelector('summary').focus();
  }
  const entryMeta={
    story:{hint:'先把问题问清楚',tag:'手记右页'},
    people:{hint:'时间线与线索板',tag:'桌面图板'},
    work:{hint:'六空间 · 作品与手记',tag:'书桌下沿'}
  };
  return <main className="desk-home v14-desk a2-home redesign-desk" data-layout={edition} data-style={styleMode}
    data-desk-version={version} data-desk-light={poster} data-gallery-hour={poster} style={clock?{'--gallery-bg':galleryBackground(clock.first,clock.second,clock.mix)}:undefined}>
    <header className="desk-top">
      <div className="a2-masthead">
        <h1>立体手记</h1>
        <span className="a2-masthead-sep" aria-hidden="true" />
        <span className="desk-signed">姚承瀚</span>
      </div>
      <div className="desk-top-actions">
        <button type="button" className="cover-search" onClick={event=>{cancelPending('search');onSearch(event);}}>搜索</button>
        {onAsk && <button type="button" data-ask-launch="" onClick={event=>{cancelPending('ask');onAsk(event);}}>{askLabel||'问路'}</button>}
        <button type="button" onClick={()=>{cancelPending('browse');onBrowse();}}>散页</button>
        <details className="a2-settings" onKeyDown={dismissSettings}>
          <summary>场景设置</summary>
          <div className="a2-settings-panel">
            <LightingControl />
            <label className="desk-quality">画质
              <select aria-label="场景画质" value={quality} onChange={changeQuality}>
                <option value="default">默认</option><option value="low">低档</option>
              </select>
            </label>
            <label className="desk-quality">版式对照
              <select aria-label="首页版式对照" value={styleMode} onChange={changeStyle}>
                <option value="editorial">编辑式手记（默认）</option>
                <option value="unified">融合候选</option>
                <option value="physical">实物手记</option>
              </select>
            </label>
            <SoundControl />
          </div>
        </details>
      </div>
    </header>
    <div className="desk-body">
      {clock && <GalleryHours />}
      <div className="a2-edition" data-desk-version={version}>
      <div ref={frame} className="desk-frame" data-d2="" data-desk-version={version} data-mode={loadScene?state:'poster'}
          data-light={poster} data-atmosphere={atmosphereActive?'on':'off'} data-poster-minute={minute} data-poster-mix={nightMix(minute)} data-hover={hover||''}
          style={{'--night-mix':nightMix(minute),'--lamp-edge':vignette}}>
        <div className="v14-stage">
        <picture aria-hidden="true">
          {clock?<GalleryPoster base={base} fit={fit} clock={clock} manual={mode!=='auto'}
            reduced={reducedMotion} onError={posterFailed} />:<>
          <DeskPoster key={density+fit+'-day'} clock="day" fit={fit} primary={poster==='day'} />
          <DeskPoster key={density+fit+'-night'} clock="night" fit={fit} primary={poster==='night'} />
          </>}
        </picture>
        {loadScene&&<canvas key={version+'-'+retry+'-'+fit+'-'+plateDensity} ref={canvas} className="desk-canvas" aria-hidden="true" />}
        <div className="desk-atmosphere" aria-hidden="true" />
        {clock && <AmbientLife frame={frame} active={atmosphereActive && new URLSearchParams(location.search).get('atmosphere')!=='off'}
          period={poster} fit={fit} base={base} />}
        {loadScene&&state==='fallback'&&
          <button type="button" className="desk-retry" onClick={()=>setRetry(current=>current+1)}>重试三维</button>}
        </div>
      </div>
        <nav className="desk-entries" aria-label="书桌入口">
          {entries.map(([id,title,name],index)=><button type="button" key={id} ref={node=>{buttons.current[id]=node;}}
            aria-label={name} data-desk-entry={id} data-highlighted={hover===id}
            data-cover-spaces={id==='people'?'':undefined}
            data-cover-content={id==='work'?'':undefined}
            onPointerEnter={event=>{
              if(event.pointerType==='touch')return;
              setHover(id);
              if(id==='story')live.current?.setStoryPreview('pointer',true);
            }}
            onPointerLeave={()=>{
              setHover(null);
              if(id==='story')live.current?.setStoryPreview('pointer',false);
            }}
            onFocus={event=>{
              if(id==='story')live.current?.setStoryPreview('focus',event.currentTarget.matches(':focus-visible'));
            }}
            onBlur={()=>{if(id==='story')live.current?.setStoryPreview('focus',false);}}
            onClick={event=>choose(id,event.currentTarget)}>
              <span className="desk-entry-chip">
                {version==='v17' && styleMode==='editorial' && <span className="gallery-entry-number" aria-hidden="true">0{index+1}</span>}
                <span className="desk-entry-title">{title}</span>
                <small className="desk-entry-meta">{entryMeta[id].hint}</small>
                <span className="desk-entry-arrow" aria-hidden="true">↗</span>
              </span>
            </button>)}
          </nav>
      </div>
      {lastVisit&&lastVisitTitle&&onContinueLastVisit&&
        <div className="desk-resume">
          <button type="button" className="desk-resume-btn" onClick={event=>{cancelPending('resume');onContinueLastVisit(event,true);}}>
            <span className="desk-resume-label">上次翻到</span>
            <strong className="desk-resume-title">《{lastVisitTitle}》</strong>
            <span className="desk-resume-go" aria-hidden="true">继续 ↗</span>
          </button>
        </div>}
      <footer className="desk-colophon" aria-label="纯文字与许可说明">
        <a href={base+'stories.html'}>文字版</a>
        <span className="desk-colophon-sep" aria-hidden="true">·</span>
        <a href={base+'audio-credits.html'}>声音来源</a>
      </footer>
    </div>
  </main>;
}
