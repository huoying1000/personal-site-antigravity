import { useCallback, useEffect, useRef, useSyncExternalStore } from 'react';

const reducedQuery=globalThis.matchMedia?.('(prefers-reduced-motion: reduce)');
const reducedSnapshot=()=>reducedQuery?.matches??false;
function subscribeReduced(listener) {
  reducedQuery?.addEventListener('change',listener);
  return ()=>reducedQuery?.removeEventListener('change',listener);
}
export function useSystemReducedMotion(){
  return useSyncExternalStore(subscribeReduced,reducedSnapshot,()=>false);
}

export function useDeskIntent({ active, reducedMotion, live, action, buttons, storyVisible }) {
  const state=useRef({active,reducedMotion});
  state.current={active,reducedMotion};
  const pending=useRef(null);
  const commit=useCallback(()=>{
    const entry=pending.current;
    pending.current=null;
    if(entry&&entry.url===location.href&&state.current.active&&!document.hidden)
      action.current('story',entry.element);
  },[action]);
  const choose=useCallback((id,element)=>{
    if(!state.current.active||document.hidden)return;
    if(id==='story'&&pending.current)return;
    if(id==='story'&&!state.current.reducedMotion&&live.current){
      const request={element,url:location.href,scroll:window.scrollY};
      pending.current=request;
      if(live.current.openFold())return;
      pending.current=null;
    }
    if(pending.current){
      pending.current=null;
      live.current?.cancelFold('another-entry');
    }
    action.current(id,element);
  },[action,live]);
  const cancelPending=useCallback((reason, restore=false)=>{
    const entry=pending.current;
    if(!entry)return;
    pending.current=null;
    live.current?.cancelFold(reason,document.hidden);
    if(restore){
      (entry.element?.isConnected?entry.element:buttons.current.story)?.focus({preventScroll:true});
      window.scrollTo(0,entry.scroll);
    }
  },[live,buttons]);
  useEffect(()=>{
    if(reducedMotion)commit();
  },[reducedMotion,commit]);
  useEffect(()=>{
    if(!active)cancelPending('inactive');
  },[active,cancelPending]);
  useEffect(()=>{
    live.current?.syncReading(storyVisible);
  },[live,storyVisible]);
  useEffect(()=>{
    const escape=event=>{
      if(event.key==='Escape'&&pending.current&&!event.defaultPrevented){
        event.preventDefault();
        cancelPending('escape',true);
      }
    };
    const history=()=>cancelPending('history');
    const visibility=()=>{if(document.hidden)cancelPending('hidden');};
    const departure=()=>cancelPending('pagehide');
    document.addEventListener('keydown',escape);
    document.addEventListener('visibilitychange',visibility);
    window.addEventListener('popstate',history);
    window.addEventListener('hashchange',history);
    window.addEventListener('pagehide',departure);
    return ()=>{
      pending.current=null;
      document.removeEventListener('keydown',escape);
      document.removeEventListener('visibilitychange',visibility);
      window.removeEventListener('popstate',history);
      window.removeEventListener('hashchange',history);
      window.removeEventListener('pagehide',departure);
    };
  },[cancelPending]);
  return {choose,commit,cancelPending};
}
