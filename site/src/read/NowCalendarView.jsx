import { useEffect, useLayoutEffect, useMemo, useRef } from 'react';
import site from '../content-site.json';
import copyOverrides from './public-copy-overrides.v1.json';
import { PAPER, MAGAZINE_INK, accentText, rememberScroll, recallScroll } from './read-model.mjs';
import { ensureReadFonts } from './fonts.mjs';
import { markMagazineOrigin, clearMagazineOrigin } from './magazine-origin.mjs';
import './magazine.css';
import './now-calendar.css';

const FOCUS_KEY = 'v18:now:focus:1';
const nowCopy = copyOverrides.now;
const more = nowCopy.more;
const storage = () => { try { return sessionStorage; } catch { return null; } };
const pad = n => String(n).padStart(2, '0');
const pieceLine = item => copyOverrides.pieces[item.piece_id] ?? item.one_line;
const shortDate = date => (date ? date.slice(5).replace('-', '.') : '');

function todayMeta(date) {
  const y = date.getFullYear();
  const m = pad(date.getMonth() + 1);
  const d = pad(date.getDate());
  const w = nowCopy.weekdays[date.getDay()];
  return { year: String(y), month: m, day: d, weekday: w, iso: `${y}-${m}-${d}`, dayNum: date.getDate() };
}

// #/now letterpress daily calendar. Fixed paper/ink, period-adaptive AA accent; reads public C2-NOW only.
export default function NowCalendarView({
  sections = site.sections,
  accent = '#2f3e5c',
  nowDate,
  titleRef,
  rooms,
  activeRoom = 'now',
  onVisit,
  onBack,
  onRetry3d,
  route = '#/now',
}) {
  const scroller = useRef(null);
  const own = useRef(null);
  const title = titleRef ?? own;
  const accentInk = accentText(accent, MAGAZINE_INK, PAPER);

  const today = useMemo(() => todayMeta(nowDate instanceof Date ? nowDate : new Date()), [nowDate]);
  const nowSection = useMemo(
    () => sections.find(s => s.id === 'now') ?? sections[0],
    [sections],
  );
  const items = useMemo(() => (nowSection?.cards ?? []).slice(0, 6), [nowSection]);
  const leadIndex = items.length ? (today.dayNum - 1) % items.length : 0;
  const lead = items[leadIndex] ?? null;
  const rest = useMemo(() => items.filter((_, idx) => idx !== leadIndex), [items, leadIndex]);

  useLayoutEffect(() => {
    ensureReadFonts();
    clearMagazineOrigin();
    const y = recallScroll(storage(), route);
    if (scroller.current) scroller.current.scrollTop = y;
    const opened = y && storage()?.getItem(FOCUS_KEY);
    const back = opened && [...scroller.current.querySelectorAll('a[href^="#/content/"]')]
      .find(a => a.getAttribute('href') === '#/content/' + opened);
    (back || title.current)?.focus({ preventScroll: !back });
  }, [route]);

  useEffect(() => {
    const el = scroller.current;
    if (!el) return;
    let frozenUntil = 0;
    const leave = event => {
      const link = event.target.closest?.('a[href^="#/content/"]');
      if (!link) return;
      rememberScroll(storage(), el.scrollTop, route);
      markMagazineOrigin(storage());
      try { storage()?.setItem(FOCUS_KEY, decodeURIComponent(link.getAttribute('href').slice('#/content/'.length))); } catch {}
      frozenUntil = Date.now() + 2000;
    };
    const save = () => { if (Date.now() > frozenUntil && el.clientHeight > 0) rememberScroll(storage(), el.scrollTop, route); };
    el.addEventListener('scroll', save, { passive: true });
    el.addEventListener('click', leave, true);
    return () => { el.removeEventListener('scroll', save); el.removeEventListener('click', leave, true); };
  }, [route]);

  return (
    <div
      className="v18-magazine v18-now"
      ref={scroller}
      style={{ '--mag-paper': PAPER, '--mag-ink': MAGAZINE_INK, '--mag-accent': accent, '--mag-accent-ink': accentInk }}
    >
      {rooms && (
        <nav className="v18-room-nav" aria-label={nowCopy.navLabel}>
          {Object.entries(rooms).map(([id, label]) => (
            <a
              key={id}
              href={'#/' + id}
              data-read-route={id}
              aria-current={id === activeRoom ? 'page' : undefined}
              onClick={event => onVisit?.(id, event)}
            >
              {label}
            </a>
          ))}
          {onBack && <button type="button" className="v18-textbtn" onClick={onBack}>{nowCopy.backRoom}</button>}
        </nav>
      )}

      <article className="v18-now-sheet" aria-labelledby="v18-now-title">
        <header className="v18-now-dateblock">
          <div className="v18-now-perforation" aria-hidden="true">
            <span /><span />
          </div>
          <div className="v18-now-cal-head">
            <div className="v18-now-daywrap">
              <span className="v18-now-ym v18-num">{today.year}.{today.month}</span>
              <time className="v18-now-day v18-num" dateTime={today.iso}>{today.day}</time>
            </div>
            <div className="v18-now-daymeta">
              <span className="v18-now-stamp">{nowCopy.stamp}</span>
              <span className="v18-now-weekday">{today.weekday}</span>
              <h1 id="v18-now-title" ref={title} tabIndex="-1">{nowCopy.title}</h1>
            </div>
          </div>

          <p className="v18-now-intro">{nowSection?.intro}</p>

          <p className="v18-now-count">
            <span className="v18-num">{pad(items.length)}</span> {nowCopy.countSuffix}
          </p>

          <div className="v18-now-actions">
            {onVisit
              ? <a className="v18-now-link" href="#/magazine" onClick={event => onVisit('magazine', event)}>{nowCopy.magLink}</a>
              : <a className="v18-now-link" href="#/magazine">{nowCopy.magLink}</a>}
            {onRetry3d && <button type="button" className="v18-textbtn" onClick={onRetry3d}>{nowCopy.retry3d}</button>}
          </div>
        </header>

        <section className="v18-now-ledger" aria-label={nowCopy.ledgerLabel}>
          {lead && (
            <div className="v18-now-lead">
              <a href={'#/content/' + lead.piece_id}>
                <span className="v18-now-meta">
                  <span className="v18-now-badge">{nowCopy.leadBadge}</span>
                  <span className="v18-num">{shortDate(lead.date)}</span>
                  {lead.tags?.[0] && <span>{lead.tags[0]}</span>}
                </span>
                <span className="v18-now-lead-title">{lead.title}</span>
                <span className="v18-now-line">{pieceLine(lead)}</span>
              </a>
            </div>
          )}

          <ol className="v18-now-list">
            {rest.map((item, index) => (
              <li key={item.piece_id} className="v18-now-item">
                <a href={'#/content/' + item.piece_id}>
                  <span className="v18-now-index v18-num">{pad(index + 1)}</span>
                  <span className="v18-now-body">
                    <span className="v18-now-meta">
                      <span className="v18-num">{shortDate(item.date)}</span>
                      {item.tags?.slice(0, 2).map(tag => <span key={tag}>{tag}</span>)}
                    </span>
                    <span className="v18-now-item-title">{item.title}</span>
                    <span className="v18-now-line">{pieceLine(item)}</span>
                  </span>
                </a>
              </li>
            ))}
          </ol>

          {more?.items?.length > 0 && (
            <section className="v18-now-more" aria-labelledby="v18-now-more-title">
              <h2 id="v18-now-more-title">{more.heading}</h2>
              <p className="v18-now-more-intro">{more.intro}</p>
              <ol className="v18-now-list v18-now-more-list" aria-label={more.label}>
                {more.items.map(item => (
                  <li key={item.piece} className="v18-now-item">
                    <a href={'#/content/' + item.piece}>
                      <span className="v18-now-index v18-now-tag">{item.label}</span>
                      <span className="v18-now-body"><span className="v18-now-line">{item.text}</span></span>
                    </a>
                  </li>
                ))}
              </ol>
            </section>
          )}
        </section>
      </article>
    </div>
  );
}
