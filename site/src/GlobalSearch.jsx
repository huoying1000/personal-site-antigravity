import { RoomHours } from './lighting/LightingControl.jsx';
import React, { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react';
import contentSite from './content-site.json';
import { SPACES } from './space-routes.js';
import './search.css';

const SECTION_NAME = new Map(contentSite.sections.map(s => [s.id, s.name]));
const CONTENT = contentSite.sections.flatMap(section =>
  section.cards.map(card => ({ ...card, sectionName: section.name, section: section.id }))
);

function normalize(value) {
  return String(value || '').toLowerCase().replace(/\s+/g, ' ').trim();
}

function hit(text, q) {
  return normalize(text).includes(q);
}

function highlightText(text, rawQuery) {
  const source = String(text || '');
  const q = normalize(rawQuery);
  if (!q || !source) return source;
  const escaped = q.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const parts = source.split(new RegExp(`(${escaped})`, 'gi'));
  if (parts.length === 1) return source;
  return parts.map((part, i) => (
    i % 2 === 1 ? <mark className="search-mark" key={i}>{part}</mark> : part
  ));
}

const QUICK_CLUES = ['人物052', '积木', '计分', '宿舍'];

export default function GlobalSearch({ open, onClose, onOpenContent, onOpenPerson, onOpenSpace }) {
  const [query, setQuery] = useState('');
  const [people, setPeople] = useState(null);
  const [peopleError, setPeopleError] = useState('');
  const [active, setActive] = useState(0);
  const panelRef = useRef(null);
  const inputRef = useRef(null);
  useLayoutEffect(() => {
    if (!open) return;
    setQuery('');
    setActive(0);
    inputRef.current?.focus();
  }, [open]);

  useEffect(() => {
    if (!open || people) return;
    let cancelled = false;
    fetch(`${import.meta.env.BASE_URL}people/index.json`)
      .then(r => { if (!r.ok) throw new Error(String(r.status)); return r.json(); })
      .then(data => { if (!cancelled) setPeople(Array.isArray(data) ? data : data.people || []); })
      .catch(() => { if (!cancelled) setPeopleError('人物索引没有加载成功，请确认预览服务在运行。'); });
    return () => { cancelled = true; };
  }, [open, people]);

  const groups = useMemo(() => {
    const q = normalize(query);
    if (!q) return [];
    const content = CONTENT.filter(c => hit(c.title, q) || hit(c.one_line, q) || hit((c.tags || []).join(' '), q) || hit(c.sectionName, q))
      .slice(0, 8)
      .map(c => ({ key: `content-${c.piece_id}`, type: 'content', id: c.piece_id, title: c.title, meta: `${c.sectionName} · ${c.date || '日期未定'}`, sub: c.one_line }));
    const personList = (people || []).filter(p => hit(p.display || p.alias, q) || hit(p.alias, q) || hit(p.label, q))
      .slice(0, 8)
      .map(p => ({ key: `person-${p.alias}`, type: 'person', id: p.alias, title: p.display || p.alias, meta: `${p.label || '人物'} · ${p.total || 0} 个事件`, sub: Array.isArray(p.top) ? p.top.map(t => t.name).slice(0, 3).join(' / ') : (p.top || '') }));
    const spaces = SPACES.filter(s => hit(s.name, q) || hit(s.note, q))
      .map(s => ({ key: `space-${s.id}`, type: 'space', id: s.id, title: s.name, meta: `空间 ${s.index}`, sub: s.note }));
    return [
      content.length ? { name: '内容', items: content } : null,
      personList.length ? { name: '人物', items: personList } : null,
      spaces.length ? { name: '空间', items: spaces } : null,
    ].filter(Boolean);
  }, [query, people]);

  const flat = useMemo(() => groups.flatMap(g => g.items), [groups]);
  useEffect(() => { setActive(0); }, [query]);
  useEffect(() => { if (active >= flat.length) setActive(Math.max(0, flat.length - 1)); }, [flat.length, active]);

  const choose = (item) => {
    if (!item) return;
    onClose(false);
    if (item.type === 'content') onOpenContent(item.id);
    else if (item.type === 'person') onOpenPerson(item.id);
    else if (item.type === 'space') onOpenSpace(item.id);
  };

  const onKeyDown = (event) => {
    if (event.key === 'Escape') { event.preventDefault(); onClose(); return; }
    const fromInput = event.target === inputRef.current;
    const results = [...panelRef.current.querySelectorAll('.search-group button')];
    const focused = results.indexOf(event.target);
    if ((event.key === 'ArrowDown' || event.key === 'ArrowUp') && results.length && (fromInput || focused !== -1)) {
      event.preventDefault();
      const forward = event.key === 'ArrowDown';
      const next = fromInput ? (forward ? 0 : results.length - 1) :
        (focused + (forward ? 1 : -1) + results.length) % results.length;
      results[next].focus();
      results[next].scrollIntoView({ block: 'nearest' });
      return;
    }
    if (event.key === 'Enter' && fromInput && !event.nativeEvent.isComposing) {
      event.preventDefault();
      choose(flat[active]);
      return;
    }
    if (event.key === 'Tab') {
      const nodes = panelRef.current?.querySelectorAll('button, input, [tabindex]:not([tabindex="-1"])');
      if (!nodes?.length) return;
      const list = [...nodes].filter(n => !n.disabled && n.tabIndex >= 0 && n.getClientRects().length);
      if (!list.length) return;
      const first = list[0], last = list[list.length - 1];
      if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
      else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
    }
  };

  if (!open) return null;

  let index = -1;
  return (
    <div className="search-overlay" role="presentation" onMouseDown={(e) => { if (e.target === e.currentTarget) onClose(); }}>
      <div className="search-panel" role="dialog" aria-modal="true" aria-label="全站搜索" ref={panelRef} onKeyDown={onKeyDown}>
        <div className="search-input-row">
          <span className="search-icon" aria-hidden="true">⌕</span>
          <input
            ref={inputRef}
            type="search"
            value={query}
            onChange={e => setQuery(e.target.value)}
            placeholder="搜索内容、人物或空间…"
            aria-label="搜索内容、人物或空间"
            autoComplete="off"
          />
          <button type="button" className="search-close" aria-label="关闭搜索" onClick={() => onClose()}>关闭</button>
        </div>
        <div className="search-clock"><div className="secondary-hours"><RoomHours /></div></div>
        <div className="search-body">
          {!query && <div className="search-initial">
            <p className="search-hint">输入关键词即可跨内容、155 份化名档案与六个空间检索。↑↓ 选择，Enter 打开，Esc 关闭。</p>
            <div className="search-clues" aria-label="常见线索">
              {QUICK_CLUES.map(clue => (
                <button key={clue} type="button" className="search-clue-btn" onClick={() => { setQuery(clue); inputRef.current?.focus(); }}>{clue}</button>
              ))}
            </div>
          </div>}
          {query && peopleError && <p className="search-error">{peopleError}</p>}
          {query && !people && !peopleError && <p className="search-hint">正在载入人物索引…</p>}
          {query && !flat.length && !peopleError && <div className="search-empty-wrap" role="status">
            <p className="search-empty">没有找到“{query}”相关的内容。</p>
            <button type="button" className="search-clear-btn" data-search-clear onClick={() => { setQuery(''); inputRef.current?.focus(); }}>清空关键词</button>
          </div>}
          {groups.map(group => (
            <section className="search-group" key={group.name} aria-label={group.name}>
              <h2>{group.name} <span>{group.items.length}</span></h2>
              <ul>
                {group.items.map(item => {
                  index += 1;
                  const itemIndex = index;
                  return (
                    <li key={item.key}>
                      <button
                        type="button"
                        className={itemIndex === active ? 'is-active' : ''}
                        onPointerEnter={() => setActive(itemIndex)}
                        onFocus={() => setActive(itemIndex)}
                        onClick={() => choose(item)}
                      >
                        <span className="search-item-title">{highlightText(item.title, query)}</span>
                        <span className="search-item-meta">{item.meta}</span>
                        {item.sub && <span className="search-item-sub">{highlightText(item.sub, query)}</span>}
                      </button>
                    </li>
                  );
                })}
              </ul>
            </section>
          ))}
        </div>
        <div className="search-foot"><span>内容 · 人物 · 空间</span><span><kbd>Enter</kbd> 打开 · <kbd>Esc</kbd> 关闭</span></div>
      </div>
    </div>
  );
}
