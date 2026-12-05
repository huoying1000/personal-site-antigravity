import { RoomHours } from '../lighting/LightingControl.jsx';
import React, { useEffect, useLayoutEffect, useRef, useState } from 'react';
import { createPortal } from 'react-dom';
import { lookup, topicButtons } from './a34-search.mjs';
import './a34-lookup.css';

const kinds = {story:'故事',content:'手记',person:'人物档案',event:'公开事件'};

export default function AskDesk({visible,onDismiss,onResult,onSearch,onDirectory}) {
  const dialog = useRef(null);
  const input = useRef(null);
  const sheet = useRef(null);
  const pending = useRef(null);
  const archive = useRef(null);
  const returnTo = useRef(null);
  const [query,setQuery] = useState('');
  const [status,setStatus] = useState('idle');
  const [result,setResult] = useState(null);
  const [activeTopic,setActiveTopic] = useState(null);

  useLayoutEffect(() => {
    const panel=dialog.current;
    if(!visible) {
      if(panel.open) {
        if(pending.current) cancel();
        panel.close();
      }
      return;
    }
    if(panel.open) return;
    panel.showModal();
    const previous=returnTo.current;
    const link=previous && [...sheet.current.querySelectorAll('[data-ask-result]')].find(button=>button.dataset.askResult===previous.id);
    if(previous) sheet.current.scrollTop=previous.scroll;
    (link ?? input.current)?.focus({preventScroll:true});
  },[visible]);
  useEffect(() => () => pending.current?.abort(), []);

  function cancel() {
    pending.current?.abort();
    pending.current=null;
    setStatus('cancelled');
    if(dialog.current.open) input.current.focus({preventScroll:true});
  }

  function leave(action) {
    pending.current?.abort();
    pending.current=null;
    dialog.current.close();
    action();
  }

  async function submit(topicId) {
    pending.current?.abort();
    const request=new AbortController();
    pending.current=request;
    setActiveTopic(topicId ?? null);
    setStatus('loading');
    setResult(null);
    try {
      let rows=archive.current;
      if(!rows) {
        const response=await fetch(import.meta.env.BASE_URL+'ask/index.json',{signal:request.signal});
        if(!response.ok) throw Error('Local index unavailable');
        const data=await response.json();
        if(data.schema!==1 || !Array.isArray(data.rows)) throw Error('Unknown local index');
        if(pending.current!==request) return;
        archive.current=rows=data.rows;
      }
      const next=lookup(rows,query,topicId);
      if(pending.current!==request) return;
      setResult(next);
      setStatus(next.items.length?'ready':'empty');
    } catch {
      if(pending.current===request) setStatus('failed');
    } finally {
      if(pending.current===request) pending.current=null;
    }
  }

  function choose(item) {
    returnTo.current={id:item.id,scroll:sheet.current.scrollTop};
    leave(()=>onResult(item));
  }

  return createPortal(<dialog className="ask-desk" ref={dialog} data-ask-dialog aria-labelledby="ask-title"
    onCancel={event=>{event.preventDefault();leave(()=>onDismiss());}}>
    <div className="ask-sheet" ref={sheet}>
      <header className="ask-head">
        <h2 id="ask-title">问路</h2>
        <button type="button" data-ask-close onClick={()=>leave(()=>onDismiss())}>收回问路台</button>
      </header>
      <div className="ask-clock"><div className="secondary-hours"><RoomHours /></div></div>
      <form onSubmit={event=>{event.preventDefault();if(query.trim()) void submit();}}>
        <label htmlFor="ask-query">想找哪篇故事、人物或手记？</label>
        <div className="ask-slot">
          <input id="ask-query" ref={input} type="search" maxLength={80} value={query}
            onChange={event=>setQuery(event.target.value)} placeholder="例如 活动计分规则" autoComplete="off" />
          <button type="submit" data-ask-submit disabled={!query.trim()}>找一找</button>
        </div>
      </form>
      <div className="ask-topics" aria-label="按主题找">
        {topicButtons.map(topic=><button type="button" key={topic.id} data-ask-topic={topic.id}
          aria-pressed={activeTopic===topic.id} onClick={()=>void submit(topic.id)}>{topic.title}</button>)}
      </div>
      <div className="ask-output" data-ask-state={status}>
        <p className="ask-state" role="status">
          {status==='loading' && '正在查站内索引…'}
          {status==='cancelled' && '已取消，可以修改问题后再试。'}
          {status==='failed' && '站内索引暂时读不到。可以重试，或从搜索和目录继续。'}
          {status==='empty' && '站内没有匹配。试试短一点的词，或打开搜索和目录。'}
          {status==='ready' && (result.mode==='topic' ? '主题荐读 · '+result.topic : '站内匹配')}
        </p>
        {status==='loading' && <button type="button" data-ask-cancel onClick={cancel}>取消查找</button>}
        {status==='failed' && <button type="button" data-ask-retry onClick={()=>void submit(activeTopic ?? undefined)}>重试查找</button>}
        {status==='ready' && <ul className="ask-tickets">
          {result.items.map(item=><li key={item.id}>
            <button type="button" data-ask-result={item.id} onClick={()=>choose(item)}>
              <span className="ask-ticket-meta">{kinds[item.kind]}{item.section && ' · '+item.section}{item.alias && ' · '+item.alias}{item.date && ' · '+item.date}</span>
              <strong>{item.title}</strong>
              <span className="ask-ticket-reason">{item.reason}</span>
              {item.summary && <span className="ask-ticket-extract">{item.summary}</span>}
              {item.id!==item.title && <small className="ask-ticket-id">{item.id}</small>}
            </button>
          </li>)}
        </ul>}
      </div>
      <footer className="ask-alternatives">
        <button type="button" data-ask-search onClick={()=>leave(onSearch)}>普通搜索</button>
        <button type="button" data-ask-directory onClick={()=>leave(onDirectory)}>故事目录</button>
      </footer>
    </div>
  </dialog>, document.body);
}
