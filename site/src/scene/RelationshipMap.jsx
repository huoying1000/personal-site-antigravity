import { beginCue, cancelCue, playCue } from '../audio/site-audio.js';
import { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react';
import { eventKey, linkedStory, mapLinks, orderEvents, withoutDuplicateKeys, readMapEntry, readMapView, saveMapView } from './map-data.js';
import './relationship-map.css';
import TieControls, { tiesFor } from './a32-tie-controls.jsx';

const cache = new Map();
const defaults = { query: '', group: '', theme: '', level: '', year: '', page: null, spatial: true, scroll: 0, focus: '' };
const empty = [];
const contains = (value, query) => String(value ?? '').toLowerCase().includes(query);

function usePublicRecords(file, validate) {
  const [response, setResponse] = useState(null);
  const [attempt, setAttempt] = useState(0);
  useEffect(() => {
    if (cache.has(file)) return;
    const controller = new AbortController();
    const stamp = [file, attempt];
    fetch(`${import.meta.env.BASE_URL}people/${encodeURIComponent(file)}.json`, { signal: controller.signal })
      .then(result => {
        if (!result.ok) throw new Error(String(result.status));
        return result.json();
      })
      .then(data => {
        if (!validate(data)) throw new Error('public-map-data');
        if (controller.signal.aborted) return;
        cache.set(file, data);
        setResponse({ stamp, data });
      })
      .catch(() => { if (!controller.signal.aborted) setResponse({ stamp, failed: true }); });
    return () => controller.abort();
  }, [file, attempt, validate]);
  const failed = response?.stamp[0] === file && response.stamp[1] === attempt && response.failed;
  return { data: cache.get(file), failed, retry: () => setAttempt(attempt + 1) };
}

const validDirectory = value => Array.isArray(value?.people);
const validPerson = value => Array.isArray(value?.events) && typeof value.alias === 'string';

function useSmallMap() {
  const [small, setSmall] = useState(() => matchMedia('(max-width: 600px)').matches);
  useEffect(() => {
    const media = matchMedia('(max-width: 600px)');
    const change = () => setSmall(media.matches);
    media.addEventListener('change', change);
    return () => media.removeEventListener('change', change);
  }, []);
  return small;
}

function EventReader({ entry, event, records, onBack, onDirectory, ties, tie, heading }) {
  const story = linkedStory(entry.alias, event, records);
  return (
    <article className="map-reader" aria-labelledby="map-reader-title" data-map-event={entry.event} data-linked-story={story?.id}>
      <header className="map-folder-tab">
        <span className="map-dossier-label" lang="en">DOSSIER</span><strong>{entry.alias}</strong>
        <span>{ties ? `${ties.edges.length} 条纽带` : `${records.length} 条事件`}</span>
      </header>
      <div className="map-folder-paper">
        <span className="map-paperclip" aria-hidden="true" />
        <div className="map-reader-head">
          <time className="map-date-stamp" dateTime={event.date || undefined}>{event.date ? <><span lang="en">DATE</span> · {event.date}</> : '时间不明'}</time>
          <button type="button" data-map-close-reading onClick={onBack}>{entry.fromAsk ? '回到问路结果' : '回到时间线'}</button>
        </div>
        <h4 id="map-reader-title" ref={heading} tabIndex={-1} data-map-focus="event-heading">{event.title}</h4>
        {event.before && <p><strong>前因</strong> {event.before}</p>}
        {event.what && <p><strong>经过</strong> {event.what}</p>}
        {event.outcome && <p><strong>结果</strong> {event.outcome}</p>}
        {tie && <p className="map-reader-basis" data-map-basis>公开关联 · {tie.label}</p>}
        {story ? <section className="map-reader-story">
          <h5>{story.title}</h5>
          <p>{story.body}</p>
        </section> : <div className="map-note">这条事件暂无关联故事。 <button type="button" data-map-directory onClick={onDirectory}>返回人物目录</button></div>}
      </div>
    </article>
  );
}

export default function RelationshipMap({ entry, onNavigate, onBack, onDesk, reduced }) {
  const directory = entry.kind === 'directory';
  const { data, failed, retry } = usePublicRecords(directory ? 'index' : entry.alias, directory ? validDirectory : validPerson);
  const validData = directory || data?.alias === entry.alias;
  const small = useSmallMap();
  const pageSize = small ? 3 : 5;
  const token = `${entry.key}:${entry.event ?? entry.kind}`;
  const run = useMemo(() => ({}), [token]);
  const [saved, setSaved] = useState(null);
  const baseline = useMemo(() => ({
    ...defaults,
    ...(entry.kind === 'event' ? { ...readMapView(entry.parent), focus: '', panelScroll: null } : {}),
    ...readMapView(entry),
  }), [entry]);
  const view = saved?.token === token ? saved.value : baseline;
  const live = useRef(null);
  const root = useRef(null);
  const scroller = useRef(null);
  const sceneSurface = useRef(null);
  const scene = useRef(null);
  const pointerDown = useRef(null);
  const hoverFrame = useRef(0);
  const [departing,setDeparting]=useState(null);
  const [cameraView,setCameraView]=useState(null);
  const focusCue = useRef(null);
  const restored = useRef(null);
  const [settled, setSettled] = useState(null);
  const [status, setStatus] = useState('loading');
  const heading = useRef(null);
  const readerHeading = useRef(null);
  const hasGraphics = view.spatial && !['webgl-unavailable', 'webgl-lost', 'load-failed'].includes(status);
  const records = validData && !directory && data ? data.events : empty;
  const visibleEvents = useMemo(() => orderEvents(withoutDuplicateKeys(records, eventKey)), [records]);
  const people = directory && data ? data.people : empty;
  const activeEvent = entry.kind === 'event' ? visibleEvents.find(event => eventKey(event) === entry.event) : null;
  const query = view.query.trim().toLowerCase();
  const filterItems = useMemo(() => directory
    ? people.filter(person => (!view.group || person.label === view.group) &&
        [person.alias, person.display].some(value => contains(value, query)))
    : visibleEvents.filter(event => (!view.level || event.level === view.level) &&
        (!view.theme || event.themes?.includes(view.theme)) && (!view.year || event.date?.startsWith(view.year)) &&
        [event.title, event.date, ...(event.themes ?? [])].some(value => contains(value, query))),
  [directory, people, visibleEvents, query, view.group, view.level, view.theme, view.year]);
  const verifiedTies = useMemo(() => tiesFor(entry.alias, records), [entry.alias, records]);
  const ties = verifiedTies && (activeEvent ? entry.event === verifiedTies.eventKey :
    filterItems.some(item => eventKey(item) === verifiedTies.eventKey)) ? verifiedTies : null;
  const activeTie = activeEvent && ties ? ties.edges.slice(1).find(edge => edge.id === entry.tie) ?? ties.edges[1] : null;
  const [hoveredTie, setHoveredTie] = useState('');
  useEffect(() => { cancelAnimationFrame(hoverFrame.current); setHoveredTie(''); }, [entry.key]);
  const selectedTie = activeTie?.id ?? ties?.edges.find(edge => edge.id === view.selectedTie)?.id;
  const departure=departing?.run===run ? departing.id : '';
  const canInspect=entry.kind==='person' && !!ties && view.spatial && status==='ready';
  const inspect=canInspect && selectedTie===ties.edges[0].id ? entry.alias : '';
  const cameraState=cameraView?.run===run ? cameraView.mode : '';
  const effectiveTieFocus = hoveredTie || selectedTie;
  const hasActiveFilter = !!(view.query || view.group || view.theme || view.year || view.level);
  const anchor = entry.event ?? entry.highlight;
  const initialEvent = anchor ?? ties?.eventKey;
  const focusedIndex = directory ? -1 : filterItems.findIndex(event => eventKey(event) === initialEvent);
  const maxPage = Math.max(0, Math.ceil(filterItems.length / pageSize) - 1);
  const page = Math.min(maxPage, view.page ?? Math.max(0, Math.floor(focusedIndex / pageSize)));
  const entries = useMemo(() => filterItems.slice(page * pageSize, (page + 1) * pageSize), [filterItems, page, pageSize]);
  const cards = useMemo(() => entries.map(item => directory
    ? { id: item.alias, title: item.alias, note: item.label, link: mapLinks.some(link => link.alias === item.alias), font: 'person' }
    : { id: eventKey(item), title: item.title, note: item.date || '时间不明',
        link: !!linkedStory(entry.alias, item, records), font: 'event' }), [entries, directory, entry.alias, records]);
  const graphicCards = useMemo(() => activeEvent && !cards.some(card => card.id === entry.event)
    ? [...cards.slice(0, pageSize - 1), { id: entry.event, title: activeEvent.title, note: activeEvent.date || '时间不明',
        link: !!linkedStory(entry.alias, activeEvent, records), font: 'event' }]
    : cards, [activeEvent, cards, pageSize, entry.event, entry.alias, records]);
  const readyToRead = activeEvent && (!hasGraphics || reduced || settled === run || status !== 'ready');
  const groups = useMemo(() => [...new Set(people.map(person => person.label))], [people]);
  const years = useMemo(() => [...new Set(visibleEvents.flatMap(event => /^\d{4}/.test(event.date || '') ? [event.date.slice(0, 4)] : []))], [visibleEvents]);
  live.current = { entry, view, token, run };

  function clearFocusCue() {
    if (focusCue.current?.ticket) cancelCue(focusCue.current.ticket);
    focusCue.current = null;
  }

  function update(changes, resetScroll = false) {
    clearFocusCue();
    if(departure) setDeparting(null);
    const scroll = resetScroll ? 0 : (scroller.current?.scrollTop ?? view.scroll);
    const next = { ...live.current.view, scroll, ...changes };
    live.current.view = next;
    if (resetScroll && scroller.current) scroller.current.scrollTop = 0;
    saveMapView(entry, next);
    setSaved({ token, value: next });
  }

  function stash(focus, selected) {
    const { entry: current, view: value, token: savedToken } = live.current;
    const active = root.current?.contains(document.activeElement) ? document.activeElement.dataset.mapFocus : '';
    const next = { ...value, focus: focus || active || value.focus,
      selectedTie: selected ?? value.selectedTie, scroll: scroller.current?.scrollTop ?? value.scroll,
      panelScroll: root.current?.closest('.spaces-overlay')?.scrollTop ?? value.panelScroll };
    live.current.view = next;
    saveMapView(current, next);
    return { token: savedToken, value: next };
  }

  function select(id, trigger = id, sourceTie) {
    if (directory) {
      if (!people.some(person => person.alias === id)) return;
      clearFocusCue();
      setSaved(stash(id));
      if (view.spatial && status==='ready' && !reduced) {
        const ticket=beginCue('person');
        focusCue.current={ticket};
        setDeparting({run,id});
      } else onNavigate({kind:'person',alias:id});
    } else {
      if (!visibleEvents.some(event => eventKey(event) === id)) return;
      clearFocusCue();
      const tie = sourceTie ?? (id === ties?.eventKey ? ties.edges[1].id : undefined);
      if (entry.kind === 'person' && readMapEntry()?.key === entry.key) setSaved(stash(trigger, tie));
      onNavigate({ kind: 'event', alias: entry.alias, event: id, tie });
    }
  }

  function selectTie(id) {
    const edge = ties?.edges.find(item => item.id === id);
    if (!edge) return;
    if (edge.kind !== 'public_exchange') {
      select(ties.eventKey, id, id);
      return;
    }
    if (entry.kind !== 'person' || readMapEntry()?.key !== entry.key) return;
    update({ focus: id, selectedTie: id });
    const control = [...root.current?.querySelectorAll('[data-tie-id]') ?? []]
      .find(target => target.dataset.tieId === id);
    control?.focus({ preventScroll: true });
  }

  function back() { clearFocusCue(); setSaved(stash()); onBack(); }

  function openDirectory() {
    clearFocusCue();
    stash();
    onNavigate({ kind: 'directory', fromUnavailable: true });
  }

  useEffect(() => {
    const save = () => stash();
    window.addEventListener('pagehide', save);
    return () => { clearFocusCue(); cancelAnimationFrame(hoverFrame.current); window.removeEventListener('pagehide', save); };
  }, []);

  useEffect(() => {
    if (!view.spatial) return;
    const canvas = sceneSurface.current;
    const abort = new AbortController();
    setStatus('loading');
    import('./map-scene.js').then(({ mountMapScene }) => {
      if (abort.signal.aborted) return;
      scene.current = mountMapScene(canvas, abort.signal, reason => {
        if (abort.signal.aborted) return;
        scene.current = null;
        setStatus(reason);
      });
      setStatus('ready');
    }).catch(error => {
      if (!abort.signal.aborted) setStatus(error.message === 'webgl-unavailable' ? error.message : 'load-failed');
    });
    return () => { abort.abort(); scene.current = null; };
  }, [view.spatial]);

  useEffect(() => {
    if(departure && (!view.spatial || !hasGraphics || reduced)) {
      clearFocusCue();
      setDeparting(null);
      onNavigate({kind:'person',alias:departure});
      return;
    }
    if (status !== 'ready' || !view.spatial) {
      if (activeEvent) setSettled(run);
      return;
    }
    scene.current?.present({
      cards:graphicCards,directory,alias:entry.alias,active:activeEvent && entry.event,
      departure,inspect,ties,tieFocus:effectiveTieFocus,reduced,resetDrag:cameraState==='reset',
      onSettled: () => {
        if(live.current.run!==run) return;
        if(departure) {
          if(focusCue.current?.ticket) playCue(focusCue.current.ticket);
          focusCue.current=null;
          setDeparting(null);
          onNavigate({kind:'person',alias:departure});
        }
        if(cameraState==='reset') setCameraView(null);
        setSettled(run);
      },
    });
  }, [status, view.spatial, ties, effectiveTieFocus, graphicCards, directory, entry.alias, activeEvent,
    entry.event, inspect, departure, reduced, run, cameraState, hasGraphics, onNavigate]);

  function hoverTie(id) {
    cancelAnimationFrame(hoverFrame.current);
    hoverFrame.current=requestAnimationFrame(()=>setHoveredTie(id));
  }

  function overview(event) {
    event.currentTarget.focus({preventScroll:true});
    hoverTie('');
    update({selectedTie:'',focus:'heading'});
    setCameraView({run,mode:'reset'});
    heading.current?.focus({preventScroll:true});
  }

  function moveOnBoard(event) {
    const {clientX:x,clientY:y,pointerType,pointerId,currentTarget:canvas}=event;
    const press=pointerDown.current;
    if(press && pointerType==='mouse' && !press.dragging && Math.hypot(x-press.x,y-press.y)>6) {
      press.dragging=scene.current?.startDrag(press.x,press.y);
      if(press.dragging) {
        canvas.setPointerCapture(pointerId);
        hoverTie('');
        setCameraView({run,mode:'panned'});
      }
    }
    if(press?.dragging) {
      scene.current?.dragTo(x,y);
      canvas.style.cursor='grabbing';
      return;
    }
    const id=scene.current?.pick(x,y);
    canvas.style.cursor=id ? 'pointer' : '';
    if(ties && pointerType!=='touch') hoverTie(id || '');
  }

  useLayoutEffect(() => {
    if (((!data || !validData) && !failed) || restored.current === run || (activeEvent && !readyToRead)) return;
    const frame = requestAnimationFrame(() => {
      const focused = document.activeElement;
      if (!activeEvent && root.current?.contains(focused) && focused.dataset.mapFocus === 'search') {
        restored.current = run;
        return;
      }
      if (scroller.current) scroller.current.scrollTop = view.scroll;
      const candidates = [...(root.current?.querySelectorAll('[data-map-focus]:not(:disabled)') ?? [])];
      const previous = candidates.find(node => node.dataset.mapFocus === view.focus && !node.closest('[inert]') && node.getClientRects().length > 0);
      if (previous && Number.isFinite(view.panelScroll)) root.current.closest('.spaces-overlay').scrollTop = view.panelScroll;
      const focus = (activeEvent ? readerHeading.current : previous) ?? heading.current;
      focus?.focus({ preventScroll: true });
      if (!previous || activeEvent) (activeEvent ? focus?.closest('.map-reader') : focus)
        ?.scrollIntoView({ block: 'start', behavior: 'instant' });
      restored.current = run;
    });
    return () => cancelAnimationFrame(frame);
  }, [run, data, validData, failed, activeEvent, readyToRead, view.scroll, view.focus, view.panelScroll]);

  const label = directory ? '人物地图' : data?.alias || entry.alias;
  const error = failed || (!!data && !validData);
  const matches = data && validData ? filterItems.length : 0;
  return (
    <section className="relationship-map" ref={root} aria-label="立体关系地图"
      data-map-kind={entry.kind} data-map-stage={activeEvent ? (readyToRead ? 'reading' : 'opening') : directory ? 'overview' : 'focus'}
      data-map-selection={selectedTie} data-map-status={view.spatial ? status : 'list'}>
      <header className="map-header">
        <div>
          <h4 ref={heading} tabIndex={-1} data-map-focus="heading">{label}</h4>
          {!directory && data?.label && <p>{data.label} · {visibleEvents.length} 条事件</p>}
        </div>
        <div className="map-controls">
          <button type="button" data-map-toggle data-map-focus="toggle" aria-pressed={!view.spatial}
            onClick={event => { event.currentTarget.focus({ preventScroll: true }); update({ spatial: !view.spatial, focus: 'toggle' }); }}>{view.spatial ? '只看列表' : '显示立体地图'}</button>
          <button type="button" data-map-back onClick={back}>{entry.fromAsk ? '回到问路结果' : entry.kind === 'event' ? '回到时间线' : entry.desk ? '回到故事' : entry.fromFeatured ? '回到人物列表' : '返回'}</button>
          {(inspect || cameraState==='panned') && <button type="button" data-map-overview onClick={overview}>返回全景</button>}
          {onDesk && <button type="button" data-map-desk onClick={onDesk}>回书桌</button>}
        </div>
      </header>
      {view.spatial && <div className="map-viewport" inert={!!readyToRead}>
        <canvas ref={sceneSurface} className="map-canvas" aria-hidden="true"
          hidden={status !== 'ready'}
          onPointerDown={event => { if(event.button===0) pointerDown.current={x:event.clientX,y:event.clientY}; }}
          onPointerUp={() => scene.current?.endDrag()}
          onPointerCancel={() => { pointerDown.current=null; scene.current?.endDrag(); }}
          onPointerLeave={event => {
            if(event.pointerType==='mouse' && !pointerDown.current?.dragging) pointerDown.current=null;
            event.currentTarget.style.cursor='';
            hoverTie('');
          }}
          onPointerMove={moveOnBoard}
          onClick={event => {
            const start=pointerDown.current;
            pointerDown.current=null;
            if(!start || start.dragging || Math.hypot(start.x-event.clientX,start.y-event.clientY)>9) return;
            const id = scene.current?.pick(event.clientX, event.clientY);
            if (id) ties ? selectTie(id) : select(id);
          }} />
        {status !== 'ready' && <p className="map-fallback" role="status">{hasGraphics ? '正在准备纸签…' : '立体地图暂不可用，可以继续浏览列表。'}</p>}
        {entry.kind === 'person' && (ties?.story.id === 'story:P110' || (new URLSearchParams(location.search).get('ties') === 'e3' && ["story:P110","story:P105"].includes(ties?.story.id))) && status === 'ready' &&
          <div className="map-current-strip" data-e3-title={(new URLSearchParams(location.search).get('ties') === 'e3' && ["story:P110","story:P105"].includes(ties?.story.id)) || undefined}>
            <button type="button" data-map-current-event data-map-focus="current-event"
              onClick={() => select(ties.eventKey, 'current-event')}>
              <strong>{ties.event.label}</strong><span aria-hidden="true">↗</span>
            </button>
          </div>}
      </div>}
      {ties && !activeEvent && <TieControls ties={ties} focus={effectiveTieFocus} activate={selectTie} onHover={hoverTie} />}
      {activeEvent && !readyToRead && <p className="a41-map-opening" role="status">正在打开《{activeEvent.title}》</p>}
      {readyToRead && <EventReader entry={entry} event={activeEvent} records={records} heading={readerHeading} ties={ties} tie={activeTie} onBack={back} onDirectory={openDirectory} />}
      {data && entry.kind === 'event' && !activeEvent && <div className="map-note"><p role="status">这个事件在当前公开档案中已不可用。</p><button type="button" data-map-directory onClick={openDirectory}>返回人物目录</button></div>}
      {error ? <p className="map-note" role="alert">公开档案加载失败。 <button type="button" onClick={retry}>重试</button></p> : !data ?
        <p className="map-note" role="status">正在读取公开档案…</p> : <div hidden={!!readyToRead} className="map-timeline">
          <div className="map-filters">
            <label>{directory ? '搜索人物' : '搜索事件'}<input type="search" value={view.query} data-map-focus="search"
              onChange={event => update({ query: event.target.value, page: 0, focus: 'search' }, true)} /></label>
            {directory ? <label>关系类型<select value={view.group} data-map-focus="group"
              onChange={event => update({ group: event.target.value, page: 0, focus: 'group' }, true)}>
              <option value="">全部类型</option>{groups.map(group => <option key={group}>{group}</option>)}
            </select></label> : <>
              <label>主题<select value={view.theme} data-map-focus="theme" onChange={event => update({ theme: event.target.value, page: 0, focus: 'theme' }, true)}>
                <option value="">全部主题</option>{(data.themes ?? []).map(theme => <option key={theme.name}>{theme.name}</option>)}
              </select></label>
              <label>年份<select value={view.year} data-map-focus="year" onChange={event => update({ year: event.target.value, page: 0, focus: 'year' }, true)}>
                <option value="">全部年份</option>{years.map(year => <option key={year}>{year}</option>)}
              </select></label>
              <label>等级<select value={view.level} data-map-focus="level" onChange={event => update({ level: event.target.value, page: 0, focus: 'level' }, true)}>
                <option value="">全部等级</option>{['S', 'A', 'B', 'C'].map(level => <option key={level}>{level}</option>)}
              </select></label>
            </>}
          </div>
          <p className="map-count" aria-live="polite">{matches} {directory ? '位人物' : '条事件'}{!directory && matches > 1 ? ' · 从早到晚' : ''}</p>
          <ul className="map-list" ref={scroller} aria-label={directory ? '人物列表' : '事件时间线'}
            onScroll={event => {
              if (restored.current !== run || readMapEntry()?.key !== entry.key) return;
              const current = live.current.view;
              saveMapView(entry, { ...current, scroll: event.currentTarget.scrollTop,
                focus: root.current?.contains(document.activeElement) ? document.activeElement.dataset.mapFocus ?? current.focus : current.focus });
            }}>
            {cards.map(card => {
              const isTieEvent = !directory && !!ties && card.id === ties.eventKey;
              const isTieHighlighted = isTieEvent && (effectiveTieFocus === ties.edges[1]?.id || effectiveTieFocus === ties.edges[2]?.id);
              return <li key={card.id}>
                <button type="button" data-map-item={card.id} data-map-focus={card.id} data-story-link={card.link || undefined}
                  data-tie-linked={isTieEvent ? 'true' : undefined}
                  data-tie-highlighted={isTieHighlighted ? 'true' : undefined}
                  aria-current={card.id === anchor ? 'true' : undefined}
                  onPointerEnter={isTieEvent ? () => hoverTie(ties.edges[1].id) : undefined}
                  onPointerLeave={isTieEvent ? () => hoverTie('') : undefined}
                  onFocus={isTieEvent ? () => hoverTie(ties.edges[1].id) : undefined}
                  onBlur={isTieEvent ? () => hoverTie('') : undefined}
                  onClick={() => select(card.id)}>
                  <span className={directory ? undefined : "map-date-stamp"}>{card.note}</span><strong>{card.title}</strong>
                  {card.link && !directory ? <small>查看故事</small> : null}
                </button>
              </li>;
            })}
          </ul>
          {!cards.length && <div className="map-note map-empty" role="status">
            <p>当前筛选条件下暂无公开{directory ? '人物' : '事件'}。</p>
            {hasActiveFilter && <button type="button" className="map-reset-btn" data-map-reset
              onClick={() => update({ query: '', group: '', theme: '', year: '', level: '', page: 0, focus: 'search' }, true)}>重置筛选</button>}
          </div>}
          {maxPage > 0 && <div className="map-pagination">
            <button type="button" data-map-focus="prev" disabled={page <= 0} onClick={() => update({ page: page - 1 }, true)}>上一页</button>
            <span>{page + 1} / {maxPage + 1}</span>
            <button type="button" data-map-focus="next" disabled={page >= maxPage} onClick={() => update({ page: page + 1 }, true)}>下一页</button>
          </div>}
        </div>}
    </section>
  );
}
