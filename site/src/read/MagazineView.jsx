import { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react';
import site from '../content-site.json';
import copy from './read-copy.v1.json';
import copyOverrides from './public-copy-overrides.v1.json';
import { MODES, PAPER, MAGAZINE_INK, arrange, featured, flatten, accentText, rememberScroll, recallScroll } from './read-model.mjs';
import { ensureReadFonts } from './fonts.mjs';
import { markMagazineOrigin, clearMagazineOrigin } from './magazine-origin.mjs';
import './magazine.css';

const base = import.meta.env?.BASE_URL ?? './';
const text = copy.magazine;
const pieceLine = item => copyOverrides.pieces[item.piece_id] ?? item.one_line;
const pad = n => String(n).padStart(2, '0');
const day = date => date.slice(5).replace('-', '.');
const FOCUS_KEY = 'v18:magazine:focus:1';
const storage = () => { try { return sessionStorage; } catch { return null; } };

// #/magazine。纸与墨固定，宿主只传随时段变化的 accent 和海报。
export default function MagazineView({
  sections = site.sections,
  accent = '#2f3e5c',
  poster = { wide: 'v18/poster/study-afternoon-1440w.webp', narrow: 'v18/poster/study-afternoon-1440w.webp' },
  peopleHref = null,
  peopleCount = null,
  titleRef,
  rooms,
  activeRoom,
  onVisit,
  onBack,
  onRetry3d,
  route = '#/magazine',
  initialMode = 'section',
}) {
  const [mode, setMode] = useState(MODES.includes(initialMode) ? initialMode : 'section');
  const scroller = useRef(null);
  const own = useRef(null);
  const title = titleRef ?? own;
  const groups = useMemo(() => arrange(sections, mode), [sections, mode]);
  const [lead, ...picks] = useMemo(() => featured(sections, 4), [sections]);
  const total = useMemo(() => flatten(sections).length, [sections]);
  const accentInk = accentText(accent, MAGAZINE_INK, PAPER);

  useLayoutEffect(() => {
    ensureReadFonts();
    clearMagazineOrigin(); // the magazine is on screen again: the next piece decides afresh
    const y = recallScroll(storage(), route);
    if (scroller.current) scroller.current.scrollTop = y;
    // Back from a piece: the card that was opened takes focus again (§1.7); a fresh visit focuses the title.
    const opened = y && storage()?.getItem(FOCUS_KEY);
    const back = opened && [...scroller.current.querySelectorAll('a[href^="#/content/"]')].find(a => a.getAttribute('href') === '#/content/' + opened);
    (back || title.current)?.focus({ preventScroll: true });
  }, []);
  useEffect(() => {
    const el = scroller.current;
    let frozenUntil = 0;
    // Opening a piece hides this page; the scroll events of that teardown must not overwrite the reader's place.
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

  const card = (item, i) => (
    <li key={item.piece_id} className="v18-card" data-size={item.size} style={item.tilt != null ? { '--tilt': item.tilt + 'deg', '--drop': item.drop + 'px' } : undefined}>
      <a href={'#/content/' + item.piece_id}>
        <span className="v18-meta"><span className="v18-num">{mode === 'section' ? pad(i + 1) : day(item.date)}</span>{mode !== 'section' && <span>{item.sectionName}</span>}</span>
        <span className="v18-card-title">{item.title}</span>
        <span className="v18-card-line">{pieceLine(item)}</span>
      </a>
    </li>
  );

  return (
    <div className="v18-magazine" ref={scroller} style={{ '--mag-paper': PAPER, '--mag-ink': MAGAZINE_INK, '--mag-accent': accent, '--mag-accent-ink': accentInk }}>
      <p className="v18-mag-hint">{text.phoneHint}</p>
      {rooms && <nav className="v18-room-nav" aria-label="选择空间">
        {Object.entries(rooms).map(([id, label]) => <a key={id} href={'#/' + id} data-read-route={id}
          aria-current={id === activeRoom ? 'page' : undefined} onClick={event => onVisit(id, event)}>{label}</a>)}
        {onBack && <button type="button" className="v18-textbtn" onClick={onBack}>返回房间</button>}
      </nav>}
      <article className="v18-spread" aria-labelledby="v18-mag-title">
        <div className="v18-page v18-page-left">
          <header className="v18-mast">
            <p className="v18-kicker"><span className="v18-num">{pad(total)}</span> {text.count} · {text.kicker}</p>
            <h1 id="v18-mag-title" ref={title} tabIndex={-1}>{text.title}</h1>
            <p className="v18-subtitle" lang="en">{text.subtitle}</p>
          </header>
          <nav aria-label={text.toc} className="v18-toc">
            <ol>
              {sections.map((section, i) => (
                <li key={section.id}><a href={'#mag-' + section.id} onClick={e => { e.preventDefault(); setMode('section'); requestAnimationFrame(() => document.getElementById('mag-' + section.id)?.scrollIntoView()); }}>
                  <span className="v18-num">{pad(i + 1)}</span><span>{section.name}</span><span className="v18-num v18-toc-count">{pad(section.cards.length)}</span>
                </a></li>
              ))}
            </ol>
            {peopleHref && <a className="v18-people" href={peopleHref}><span>{text.people}</span>{peopleCount != null && <span className="v18-num">{peopleCount}</span>}</a>}
          </nav>
          <p className="v18-page-actions">
            {!rooms && onBack && <button type="button" className="v18-textbtn" onClick={onBack}>{text.back}</button>}
            {onRetry3d && <button type="button" className="v18-textbtn" onClick={onRetry3d}>{text.retry3d}</button>}
          </p>
        </div>
        <section className="v18-page v18-page-right" aria-label={text.feature}>
          <a className="v18-feature" href={'#/content/' + lead.piece_id}>
            <span className="v18-meta"><span>{text.feature}</span><span>{lead.sectionName}</span><span className="v18-num">{lead.date.replaceAll('-', '.')}</span></span>
            <span className="v18-feature-title">{lead.title}</span>
            <span className="v18-card-line">{pieceLine(lead)}</span>
          </a>
          <picture className="v18-slot">
            {poster.narrow !== poster.wide && <source media="(max-width: 760px)" srcSet={base + poster.narrow} />}
            <img src={base + poster.wide} alt="" width="1440" height="900" loading="lazy" decoding="async" />
          </picture>
          <ol className="v18-picks">
            {picks.map(item => (
              <li key={item.piece_id}><a href={'#/content/' + item.piece_id}>
                <span className="v18-meta"><span className="v18-num">{day(item.date)}</span><span>{item.sectionName}</span></span>
                <span className="v18-card-title">{item.title}</span>
              </a></li>
            ))}
          </ol>
        </section>
      </article>

      <div className="v18-modes" role="group" aria-label={text.modesLabel}>
        {MODES.map(id => <button key={id} type="button" aria-pressed={mode === id} onClick={() => setMode(id)}>{text.modes[id]}</button>)}
      </div>

      <div className="v18-body" data-mode={mode}>
        {groups.map(group => (
          <section key={group.id} id={group.name ? 'mag-' + group.id : undefined} className="v18-group" aria-label={group.name ?? text.modes[mode]}>
            {group.name && <header className="v18-group-head"><h2>{group.name}</h2>{group.intro && <p>{group.intro}</p>}</header>}
            <ol className="v18-cards">{group.cards.map(card)}</ol>
          </section>
        ))}
      </div>
    </div>
  );
}
