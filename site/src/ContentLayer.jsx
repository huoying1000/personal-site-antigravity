import { RoomHours } from './lighting/LightingControl.jsx';
import SoundControl from './audio/SoundControl.jsx';
import React, { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react';
import { AnimatePresence, motion, useReducedMotion } from 'motion/react';
import data from './content-site.json';
import pieces from './content-pieces.json';
import SlotImage from './SlotImage';
import FirstVisitCard from './FirstVisitCard.jsx';
import { firstWork, nextWork } from './first-visit.js';
import { fromMagazine } from './read/magazine-origin.mjs';
import { ensureReadFonts } from './read/fonts.mjs';
import './read/content-magazine.css';

const SECTIONS = data.sections;
const PIECES = Object.fromEntries(pieces.map(p => [p.piece_id, p]));
const ALL = SECTIONS.flatMap((s) => s.cards.map((c) => ({ ...c, sectionName: s.name })));
const readMinutes = (p) => {
  const full = PIECES[p.piece_id] || {};
  const text = [full.body, full.one_line, p.title].filter(Boolean).join('');
  return Math.max(1, Math.round(text.length / 380));
};

export default function ContentLayer({ onClose, pieceId, onOpenPiece, onIndex, fromDesk, returnToAsk, onOpenSearch }) {
  const magazine = useMemo(() => fromMagazine(), []);
  useEffect(() => { if (magazine) ensureReadFonts(); }, [magazine]);
  const [section, setSection] = useState(0);
  const [query, setQuery] = useState('');
  const [order, setOrder] = useState('theme');
  const [sheetOpen, setSheetOpen] = useState(false);
  const [copied, setCopied] = useState(false);
  const [progress, setProgress] = useState(0);
  const reducedMotion = useReducedMotion();
  const tabRefs = useRef([]);
  const searchRef = useRef(null);
  const origin = useRef(null);
  const filterButton = useRef(null);
  const sheetRef = useRef(null);
  const readingTitle = useRef(null);
  const indexTitle = useRef(null);
  const rows = useRef(new Map());
  const workStart = useRef(null);

  const detail = pieceId ? ALL.find(c => c.piece_id === pieceId) : null;
  const full = detail ? { ...(PIECES[detail.piece_id] || {}), ...detail } : null;

  useLayoutEffect(() => {
    if (detail) {
      const i = SECTIONS.findIndex(s => s.cards.some(c => c.piece_id === pieceId));
      if (i >= 0 && !origin.current) setSection(i);
      window.scrollTo(0, 0);
      readingTitle.current?.focus({ preventScroll: true });
      setProgress(0);
      setCopied(false);
      return;
    }
    const previous = origin.current;
    const frame = requestAnimationFrame(() => {
      const row = previous?.featured ? workStart.current : previous ? rows.current.get(previous.id) : null;
      window.scrollTo(0, row ? previous.scroll : 0);
      (row || indexTitle.current)?.focus({ preventScroll: true });
    });
    return () => cancelAnimationFrame(frame);
  }, [pieceId, detail]);

  const closeSheet = () => {
    setSheetOpen(false);
    requestAnimationFrame(() => filterButton.current?.focus({ preventScroll: true }));
  };
  useLayoutEffect(() => {
    if (sheetOpen) sheetRef.current?.querySelector('button')?.focus();
  }, [sheetOpen]);

  useEffect(() => {
    if (!detail) { setProgress(0); return; }
    const onScroll = () => {
      const h = document.documentElement.scrollHeight - window.innerHeight;
      setProgress(h > 0 ? Math.min(1, Math.max(0, window.scrollY / h)) : 0);
    };
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
    return () => window.removeEventListener('scroll', onScroll);
  }, [detail]);

  useEffect(() => {
    const onKey = e => {
      if (e.defaultPrevented || e.target.closest?.('.search-panel')) return;
      if (e.key === 'Escape' && !sheetOpen) {
        e.preventDefault();
        if (returnToAsk) returnToAsk(); else if (detail) onIndex(); else onClose();
        return;
      }
      if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
        if (detail || query || !e.target.closest?.('[role="tab"]')) return;
        e.preventDefault();
        const next = (section + (e.key === 'ArrowRight' ? 1 : -1) + SECTIONS.length) % SECTIONS.length;
        setSection(next);
        tabRefs.current[next]?.focus();
      }
    };
    document.addEventListener('keydown', onKey);
    return () => document.removeEventListener('keydown', onKey);
  }, [detail, onClose, onIndex, section, query, sheetOpen, returnToAsk]);

  const sec = SECTIONS[section];
  const q = query.trim().toLowerCase();
  const matches = q
    ? ALL.filter(c => [c.title, c.one_line, c.body].some(t => (t || '').toLowerCase().includes(q)))
    : sec.cards;
  const list = useMemo(() => order === 'date'
    ? [...matches].sort((a, b) => (b.date || '').localeCompare(a.date || ''))
    : matches, [matches, order]);

  const open = (item, featured = false) => {
    origin.current = { id: item.piece_id, scroll: window.scrollY, featured };
    onOpenPiece(item.piece_id);
  };
  const copyLink = async () => {
    try {
      await navigator.clipboard.writeText(location.href);
      setCopied(true);
      setTimeout(() => setCopied(false), 1800);
    } catch {
      setCopied(false);
    }
  };

  if (detail) {
    const at = ALL.findIndex(c => c.piece_id === detail.piece_id);
    const prev = at > 0 ? ALL[at - 1] : null;
    const next = at >= 0 && at < ALL.length - 1 ? ALL[at + 1] : null;
    return (
      <main className="content-page content-page--reading" data-from-magazine={magazine || undefined}>
        <div className="content-progress" role="progressbar" aria-label="正文阅读进度" aria-valuenow={Math.round(progress * 100)}><i style={{ width: `${progress * 100}%` }} /></div>
        <article className="content-reading">
          <div className="content-reading-top">
            <button className="content-back" onClick={returnToAsk || onIndex}>{returnToAsk ? "← 回到问路结果" : "← 返回内容索引"}</button>
            <div className="secondary-hours"><RoomHours /></div><button className="content-global-search" type="button" onClick={onOpenSearch}>搜索</button><SoundControl />
            <button className="content-copy" onClick={copyLink}>{copied ? '链接已复制' : '复制链接'}</button>
          </div>
          <div className="content-detail-meta">
            {detail.piece_id === firstWork.id && <span data-first-visit-status>{firstWork.status}</span>}
            {detail.piece_id === nextWork.id && <span data-first-visit-status>{nextWork.status}</span>}
            <span>{detail.sectionName}</span>
            {detail.date ? <span className="content-date">{detail.date}</span> : null}
            <span>{readMinutes(detail)} 分钟</span>
            {detail.tags.map(t => <span key={t}>{t}</span>)}
          </div>
          <SlotImage slotId={`content-${detail.piece_id}`} ratio="16:9" className="content-detail-img" />
          <h1 tabIndex={-1} ref={readingTitle}>{detail.title}</h1>
          <p className="content-lead">{full.one_line}</p>
          <div className="content-body">{(full.body || '').split('\n').filter(Boolean).map((p, i) => <p key={i}>{p}</p>)}</div>
          <dl className="content-facts">
            <dt>我做了什么</dt><dd>{full.what_i_did}</dd>
            <dt>为什么重要</dt><dd>{full.why_it_matters}</dd>
            <dt>结果</dt><dd>{full.outcome}</dd>
            <dt>不确定</dt><dd>{full.uncertainty || '无'}</dd>
          </dl>
          {detail.piece_id === firstWork.id && <section className="first-visit-recommendation" aria-label="接着读">
            <h2>接着读</h2><FirstVisitCard marker="work-next" title={nextWork.title} summary={nextWork.summary} date={nextWork.date} status={nextWork.status} onOpen={() => onOpenPiece(nextWork.id)} />
          </section>}
          <nav className="content-pager" aria-label="上一篇与下一篇">
            {prev ? <button onClick={() => onOpenPiece(prev.piece_id)}><small>上一篇</small><span>{prev.title}</span></button> : <span />}
            {next && !(detail.piece_id === firstWork.id && next.piece_id === nextWork.id) ? <button className="is-next" onClick={() => onOpenPiece(next.piece_id)}><small>下一篇</small><span>{next.title}</span></button> : <span />}
          </nav>
          <button className="content-back content-back--bottom" onClick={onIndex}>← 返回内容索引</button>
        </article>
      </main>
    );
  }

  return (
    <div className="content-page">
      <main className="content-shell" inert={sheetOpen || undefined}>
        <header className="content-head">
          <div className="content-head-actions"><button className="content-back" onClick={onClose}>{fromDesk ? '← 回书桌' : '← 回到散页'}</button><div className="secondary-hours"><RoomHours /></div><button className="content-global-search" type="button" onClick={onOpenSearch}>搜索</button><SoundControl /></div>
          <div>
            {!fromDesk && <span className="content-kicker">内容档案</span>}
            <h1 tabIndex={-1} ref={indexTitle}>{fromDesk ? '近况与作品' : '内容试写'}</h1>
          </div>
          <p>按板块查经历、想法和计划。</p>
        </header>

        <FirstVisitCard marker="work" title={firstWork.title} summary={firstWork.summary} date={firstWork.date} status={firstWork.status}
          control={workStart} onOpen={() => open({piece_id:firstWork.id}, true)} />
        <nav className="content-tabs" role="tablist" aria-label="内容板块">
          {SECTIONS.map((s, i) => (
            <button
              key={s.id}
              ref={node => { tabRefs.current[i] = node; }}
              role="tab"
              type="button"
              aria-selected={i === section}
              tabIndex={i === section ? 0 : -1}
              id={`content-tab-${s.id}`}
              aria-controls="content-section"
              className={i === section ? 'is-active' : ''}
              onClick={() => { setSection(i); setSheetOpen(false); }}
            >
              {s.name}<span>{s.cards.length}</span>
            </button>
          ))}
        </nav>

        <div className="content-tools">
          <div className="content-search">
            <label htmlFor="content-search-input">搜索</label>
            <input id="content-search-input" ref={searchRef} type="search" value={query} onChange={e => setQuery(e.target.value)}
              placeholder="标题、一句话或正文" aria-label="搜索内容" />
            {query ? <button type="button" onClick={() => { setQuery(''); searchRef.current?.focus(); }}>清除</button> : null}
          </div>
          <div className="content-order" role="group" aria-label="排序">
            <button type="button" className={order === 'theme' ? 'is-active' : ''} onClick={() => setOrder('theme')}>按板块</button>
            <button type="button" className={order === 'date' ? 'is-active' : ''} onClick={() => setOrder('date')}>按时间</button>
          </div>
          <button className="content-filter-btn" type="button" ref={filterButton} aria-haspopup="dialog" onClick={() => setSheetOpen(true)}>筛选</button>
          <span className="content-count" aria-live="polite">{q ? `找到 ${list.length} 条` : `${list.length} 条`}</span>
        </div>

        <div className="content-body" id="content-section" role="tabpanel" aria-labelledby={`content-tab-${sec.id}`}>
          <div className="content-sec-head">
            <span className="content-num">{q ? '⌕' : `0${section + 1}`}</span>
            <div>
              <h3>{q ? '搜索结果' : sec.name}</h3>
              <p>{q ? `关键词“${query.trim()}”` : sec.intro}</p>
              {!q && sec.id === 'travel' ? <p className="content-gap-note">旅行目前 6 条：澳门一条是计划，贵阳一条是生日短途；证据不足处已在正文标注。</p> : null}
            </div>
          </div>
          {list.length === 0 ? (
            <p className="content-empty">没有找到匹配的内容，换一个词试试。</p>
          ) : (
            <div className="content-list content-list--motion" role="list">
              <AnimatePresence initial={false} mode="wait">
              {list.map((c, i) => (
                <motion.div key={c.piece_id} role="listitem" style={{ '--i': Math.min(i, 12) }}
                  layout="position"
                  initial={reducedMotion ? false : { opacity: 0 }}
                  animate={{ opacity: 1 }}
                  exit={reducedMotion ? {} : { opacity: 0, transition: { duration: 0.14 } }}
                  transition={reducedMotion ? { duration: 0 } : { opacity: { duration: 0.19 }, layout: { duration: 0.18 } }}>
                  <button type="button" className="content-row" data-piece-id={c.piece_id} ref={node => {
                    if (node) rows.current.set(c.piece_id, node);
                    else rows.current.delete(c.piece_id);
                  }} onClick={() => open(c)}>
                  <span className="content-row-date">{c.date || '—'}</span>
                  <span className="content-row-thumb"><SlotImage slotId={`content-${c.piece_id}`} ratio="4:3" /></span>
                  <span className="content-row-main">
                    <strong>{c.title}</strong>
                    <span className="content-row-line">{c.one_line}</span>
                    <span className="content-tags">{c.tags.map(t => <span key={t}>{t}</span>)}</span>
                  </span>
                  <span className="content-row-meta">{readMinutes(c)} 分钟 <i aria-hidden="true">↗</i></span>
                  </button>
                </motion.div>
              ))}
              </AnimatePresence>
            </div>
          )}
          <p className="content-note">当前 30 篇；旅行 6 篇，其余每板块 6 篇。本页只展示整理后的公开内容。</p>
        </div>
        <footer className="content-foot"><span>内容档案 · 公开版</span><span>仅显示公开内容</span></footer>
      </main>

      {sheetOpen ? (
        <div className="content-sheet-backdrop" onClick={closeSheet}>
          <div ref={sheetRef} className="content-sheet" role="dialog" aria-modal="true" aria-label="筛选内容" onClick={e => e.stopPropagation()} onKeyDown={event => {
            if (event.key === 'Escape') { event.preventDefault(); event.stopPropagation(); closeSheet(); return; }
            if (event.key !== 'Tab') return;
            const buttons = sheetRef.current.querySelectorAll('button');
            const first = buttons[0], last = buttons[buttons.length - 1];
            if ((event.shiftKey && event.target === first) || (!event.shiftKey && event.target === last)) {
              event.preventDefault();
              (event.shiftKey ? last : first).focus();
            }
          }}>
            <header><strong>筛选</strong><button onClick={closeSheet} aria-label="关闭筛选">×</button></header>
            <p>板块</p>
            <div className="content-sheet-tabs">
              {SECTIONS.map((s, i) => <button key={s.id} className={i === section ? 'is-active' : ''} onClick={() => setSection(i)}>{s.name}<span>{s.cards.length}</span></button>)}
            </div>
            <p>排序</p>
            <div className="content-sheet-order">
              <button className={order === 'theme' ? 'is-active' : ''} onClick={() => setOrder('theme')}>按板块</button>
              <button className={order === 'date' ? 'is-active' : ''} onClick={() => setOrder('date')}>按时间</button>
            </div>
            <button className="content-sheet-done" onClick={closeSheet}>完成</button>
          </div>
        </div>
      ) : null}
    </div>
  );
}
