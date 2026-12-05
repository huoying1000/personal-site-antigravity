import React, { useEffect, useMemo, useRef, useState } from 'react';
import { AnimatePresence, motion, useReducedMotion } from 'motion/react';
import content from './content.json';
import { routeTransition } from './route-transition.js';
import contentSite from './content-site.json';
import cardsFile from './public-content.json';
import relationship from './relationship.json';
import SlotImage from './SlotImage';
import FirstVisitCard from './FirstVisitCard.jsx';
import { firstEvent, firstPersonIntent } from './first-visit.js';
import { RoomStage, useRoomStage } from './scene/RoomStage.jsx';
import RelationshipMap from './scene/RelationshipMap.jsx';
import { isAlias } from './scene/map-data.js';
import LightingControl, { RoomHours } from './lighting/LightingControl.jsx';
import SoundControl from './audio/SoundControl.jsx';
import { SPACES } from './space-routes.js';

const STORY_BY_ID = new Map(content.stories.map(story => [story.id, story]));
const CARD_BY_ID = new Map(cardsFile.cards.map(card => [card.id, card]));
const CARD_ORDER = cardsFile.cards.map(card => card.id);

const INTEREST_STATE = {
  P105: ['过去', '拼过一辆积木车，也说过拼积木很有趣。'],
  P106: ['曾经的愿望', '想在喜欢的球员退役前去现场看一场球。'],
  P107: ['变化', '有一段时间，原来熟悉的游戏不再那么想玩，开始想试别的。'],
  P108: ['曾列入愿望清单', '把学做饭放进了考试后的愿望清单。'],
};

const MAKE_STAGE = { P101: '尝试', P102: '求助与学习', P103: '设想', P104: '迭代' };

const THOUGHT = {
  P111: { question: '合理短离与长时间占座，边界放在哪里？', note: '关注过怎样区分两者；具体方案与现状待补。' },
  P104: { question: '备考时，怎样让提问更快得到有用的练习？', note: '改过提示词；效果和后续方法还没有写。' },
};

const UNFINISHED_STATE = { P106: '曾经的愿望', P108: '曾列入愿望清单', P112: '正在探索' };

const spaceById = id => SPACES.find(item => item.id === id) || SPACES[0];
const cardOf = id => CARD_BY_ID.get(id);
const storyOf = id => STORY_BY_ID.get(id);

function SpaceImage({ story, className }) {
  const [failed, setFailed] = useState(false);
  if (failed) return <div className={`${className} space-image-fallback`} role="img" aria-label="配图未加载，故事仍可阅读">{story.label}</div>;
  return <img className={className} src={story.image} alt="" loading="lazy" draggable="false" onError={() => setFailed(true)} />;
}

function CardButton({ cardId, onOpen, meta }) {
  const card = cardOf(cardId);
  const story = storyOf(cardId);
  if (!card) return null;
  return (
    <button className={`space-card space-card--${story ? story.tone : 'plain'}`} data-card-id={card.id} onClick={event => onOpen(card.id, event.currentTarget)}>
      <SlotImage slotId={`card-${card.id}`} ratio="4:3" className="space-card-img" />
      <span className="space-card-head">
        <span className="space-card-index">{String(CARD_ORDER.indexOf(card.id) + 1).padStart(2, '0')}</span>
        <span className="space-card-tag">{card.tags?.[0] || card.kind}</span>
      </span>
      <strong className="space-card-title">{card.title}</strong>
      <p className="space-card-body">{card.body}</p>
      {meta ? <span className="space-card-meta">{meta}</span> : null}
      <span className="space-card-open" aria-hidden="true">↗</span>
    </button>
  );
}

function MissingNote({ children }) {
  return <p className="space-missing"><span>待本人补充</span>{children}</p>;
}

function Overview({ onNavigate, onOpenSearch }) {
  return (
    <div className="spaces-overview" aria-label="六个空间入口">
      <p className="spaces-overview-lead">六个空间不是六份简历。它们更像六条线，各自从一个问题开始，走到现在还没有结束。</p>
      {SPACES.map(space => {
        const count = space.context.length + space.stories.length;
        return (
          <button key={space.id} className="space-row" data-space-id={space.id} onClick={event => onNavigate(space.id, event)}>
            <span className="space-row-index">{space.index}</span>
            <span className="space-row-main">
              <strong>{space.name}</strong>
              <span className="space-row-note">{space.note}</span>
            </span>
            <span className="space-row-count">{count} 张公开卡片</span>
            <span className="space-row-arrow" aria-hidden="true">↗</span>
          </button>
        );
      })}
    </div>
  );
}

function NowSpace({ onOpen }) {
  return (
    <div className="now-space">
      <div className="now-anon">
        <span className="now-label">一个还在探索的人</span>
        <p>从正在尝试的事情，走进这一刻。</p>
      </div>
      <div className="space-cards">
        {['P112', 'P110'].map(id => <CardButton key={id} cardId={id} onOpen={onOpen} />)}
      </div>
      <MissingNote>{spaceById('now').missing}</MissingNote>
    </div>
  );
}

function ListSpace({ space, onOpen }) {
  return (
    <div className="space-cards">
      {space.stories.map(id => {
        const meta = space.id === 'interest' ? INTEREST_STATE[id]?.[0] : space.id === 'make' ? MAKE_STAGE[id] : space.id === 'unfinished' ? UNFINISHED_STATE[id] : null;
        return <CardButton key={id} cardId={id} onOpen={onOpen} meta={meta} />;
      })}
      <MissingNote>{space.missing}</MissingNote>
    </div>
  );
}

function ThoughtSpace({ onOpen }) {
  return (
    <div className="thought-space">
      {['P111', 'P104'].map(id => {
        const frame = THOUGHT[id];
        const card = cardOf(id);
        return (
          <article className="thought-note" key={id}>
            <span className="space-card-tag">问题</span>
            <h4>{frame.question}</h4>
            <button className="thought-body" onClick={event => onOpen(id, event.currentTarget)}>
              <span className="thought-caption">当时写下的</span>
              {card.body}
            </button>
            <p className="thought-foot">问题由公开正文整理；后记仍空着。</p>
          </article>
        );
      })}
      <MissingNote>{spaceById('thought').missing}</MissingNote>
    </div>
  );
}

const CONTENT_CARDS = contentSite.sections.flatMap(section => section.cards.map(card => ({ ...card, sectionName: section.name })));
let directoryScrollMemo = 0;
const THEME_TAG = { '学业与课程': '学习', '游戏与娱乐': '游戏', '出行与旅行': '旅行', '情感与亲密关系': '人际', '家庭与亲人': '日常', '数码与设备': '数码', '阅读与写作': '阅读' };

function PersonPage({ alias, onBack, onOpenContent, onMap }) {
  const [person, setPerson] = useState(null);
  const [failed, setFailed] = useState(false);
  const [attempt, setAttempt] = useState(0);
  const [level, setLevel] = useState('all');
  const [theme, setTheme] = useState('');
  const [show, setShow] = useState(40);
  const backRef = useRef(null);
  useEffect(() => { backRef.current?.focus({ preventScroll: true }); }, []);
  useEffect(() => {
    let alive = true;
    setPerson(null); setFailed(false);
    fetch(`${import.meta.env.BASE_URL}people/${alias}.json`)
      .then(r => { if (!r.ok) throw new Error(String(r.status)); return r.json(); })
      .then(d => { if (!d || !d.alias || !Array.isArray(d.events)) throw new Error('invalid person data'); if (alive) setPerson(d); })
      .catch(() => { if (alive) setFailed(true); });
    return () => { alive = false; };
  }, [alias, attempt]);
  useEffect(() => {
    const onKey = event => { if (event.key === 'Escape') { event.stopPropagation(); onBack(); } };
    document.addEventListener('keydown', onKey, true);
    return () => document.removeEventListener('keydown', onKey, true);
  }, [onBack]);
  if (failed) return (
    <section className="person-page"><button className="person-back" onClick={onBack}>← 回到一起走过</button>
      <div className="person-error" role="alert">
        <p>人物页数据没有加载成功。可能是网络中断，或这个人物数据文件不存在。</p>
        <button className="person-retry" onClick={() => { setFailed(false); setPerson(null); setAttempt(n => n + 1); }}>重试读取</button>
      </div></section>
  );
  if (!person) return (
    <section className="person-page" aria-busy="true"><button className="person-back" onClick={onBack}>← 回到一起走过</button>
      <p className="person-note">正在读取人物页…</p></section>
  );
  const filtered = person.events.filter(ev => (level === 'all' || ev.level === level) && (!theme || ev.themes.includes(theme)));
  const visible = filtered.slice(0, show);
  const LV_ORDER = { S: 0, A: 1, B: 2, C: 3 };
  const majors = person.events.filter(ev => ev.major).sort((a, b) => (LV_ORDER[a.level] - LV_ORDER[b.level]) || (a.rank - b.rank)).slice(0, 8);
  const pathThemes = person.themes.slice(0, 6).map(t => ({ ...t, first: person.events.find(ev => ev.themes.includes(t.name)) }));
  const wanted = person.themes.slice(0, 3).map(t => THEME_TAG[t.name]).filter(Boolean);
  const related = [...CONTENT_CARDS].map(card => {
    let score = (card.tags || []).filter(t => wanted.includes(t)).length * 2;
    if (wanted.some(w => card.title.includes(w))) score += 1;
    return { card, score };
  }).sort((a, b) => b.score - a.score || String(b.card.date || '').localeCompare(String(a.card.date || ''))).slice(0, 3).map(x => x.card);
  let lastYear = '';
  return (
    <section className="person-page" aria-label={`${person.display || person.alias} 的关系档案`}>
      <button ref={backRef} className="person-back" onClick={onBack}>← 回到一起走过</button>
      {isAlias(alias) && <button type="button" className="map-launch" onClick={() => onMap({ kind: 'person', alias })}>在立体地图中查看</button>}
      <header className="person-head">
        <div>
          <span className="person-kicker">{person.label}</span>
          <h3>{person.display || person.alias}</h3>
          <p className="person-intro">{person.intro}</p>
        </div>
        <span className="person-num" aria-hidden="true">{person.alias.slice(-3)}</span>
      </header>
      <SlotImage slotId={`person-${person.alias.slice(-3)}`} ratio="3:2" className="person-hero-img" />
      <div className="person-stats">
        <span><b>{person.total}</b>事件</span><span><b>{person.levels.S}</b>S 级</span>
        <span><b>{person.levels.A}</b>A 级</span><span><b>{person.major_count}</b>页顶重大</span>
        <span><b>{person.span}</b></span>
      </div>
      {person.total <= 2 ? <p className="person-low">此档案公开 {person.total} 条交流记录。</p> : null}
      <div className="person-toolbar">
        <div className="person-tabs" role="group" aria-label="按等级筛选">
          {['all', 'S', 'A', 'B', 'C'].map(lv => (
            <button key={lv} data-lv={lv} className={level === lv ? 'is-on' : ''} aria-pressed={level === lv}
              onClick={() => { setLevel(lv); setShow(40); }}>{lv === 'all' ? '全部' : lv}<em>{lv === 'all' ? person.total : person.levels[lv]}</em></button>
          ))}
        </div>
        <select className="person-theme" value={theme} onChange={event => { setTheme(event.target.value); setShow(40); }} aria-label="按主题筛选">
          <option value="">全部主题</option>
          {person.themes.map(t => <option key={t.name} value={t.name}>{t.name}（{t.n}）</option>)}
        </select>
      </div>
      <details className="person-paths">
        <summary>关系路径 · 主题到事件（{pathThemes.length}）</summary>
        <div className="person-path">
          {pathThemes.map(t => (
            <button key={t.name} className="person-path-item" onClick={() => { setTheme(t.name); setLevel('all'); setShow(40); }}>
              <span className="person-path-theme">{t.name}<em>{t.n}</em></span>
              <span className="person-path-event">{t.first ? `${t.first.date || '时间不明'} · ${t.first.title}` : '暂无事件'}</span>
            </button>
          ))}
        </div>
      </details>
      <h4 className="person-sec">页顶 · 重大事件</h4>
      <div className="person-major">
        {majors.map((ev, i) => (
          <article className="person-ev" key={`${ev.date}-${ev.title}-${i}`}>
            <div className="person-ev-head"><span className={`person-lv person-lv--${ev.level}`} /><time>{ev.date || '时间不明'}</time><span className="person-major-tag">重大</span><span className="person-idx">{String(i + 1).padStart(2, '0')}</span></div>
            <h5>{ev.title}</h5>
            {ev.before ? <p><span>前因</span>{ev.before}</p> : null}
            {ev.what ? <p><span>经过</span>{ev.what}</p> : null}
            {ev.outcome ? <p><span>结果</span>{ev.outcome}</p> : null}
            <div className="person-ev-meta">{ev.themes.join(' · ') || '未标注主题'}</div>
          </article>
        ))}
      </div>
      <h4 className="person-sec">关联内容</h4>
      <div className="person-related">
        {related.map(card => (
          <button key={card.piece_id} className="person-related-card" onClick={() => onOpenContent?.(card.piece_id)}>
            <span>{card.sectionName}</span>
            <strong>{card.title}</strong>
            <small>{card.one_line}</small>
          </button>
        ))}
      </div>
      <h4 className="person-sec">完整时间线</h4>
      <div className="person-timeline">
        {visible.map((ev, i) => {
          const year = (ev.date || '时间不明').slice(0, 4);
          const mark = year !== lastYear; lastYear = year;
          return (
            <div key={`${ev.date}-${ev.title}-${i}`}>
              {mark ? <h5 className="person-year">{year}</h5> : null}
              <article className={`person-row person-row--${ev.level}`}>
                <div className="person-row-date">{ev.date || '时间不明'}</div>
                <div className="person-row-body">
                  <div className="person-row-title">{ev.title}{ev.major ? <i>重大</i> : null}</div>
                  {ev.before ? <p><span>前因</span>{ev.before}</p> : null}
                  {ev.what ? <p><span>经过</span>{ev.what}</p> : null}
                  {ev.outcome ? <p><span>结果</span>{ev.outcome}</p> : null}
                </div>
              </article>
            </div>
          );
        })}
      </div>
      {show < filtered.length ? <button className="person-more" onClick={() => setShow(show + 40)}>展开更早事件（{filtered.length - show}）</button> : null}
      <p className="person-note">人物页使用关系中的显示名；手机号、证件号、口令与详细地址仍不导出；图片、语音、文件未解读。隐私级别只在本地标注，不随本页导出。</p>
    </section>
  );
}

function RelationshipPanel({ onOpen, initialPerson, onOpenContent, onMap }) {
  const [mode, setMode] = useState('list');
  const [query, setQuery] = useState('');
  const [personAlias, setPersonAlias] = useState(initialPerson || null);
  const [directory, setDirectory] = useState(null);
  const [directoryFailed, setDirectoryFailed] = useState(false);
  const [dirAttempt, setDirAttempt] = useState(0);
  const [group, setGroup] = useState('全部');
  const [showPeople, setShowPeople] = useState(20);
  const personRef = useRef(null);
  useEffect(() => {
    setDirectoryFailed(false);
    fetch(`${import.meta.env.BASE_URL}people/index.json`)
      .then(r => { if (!r.ok) throw new Error(String(r.status)); return r.json(); })
      .then(setDirectory)
      .catch(() => { setDirectory({ people: [], count: 0 }); setDirectoryFailed(true); });
  }, [dirAttempt]);
  const people = relationship.people;
  const events = relationship.events;
  const stories = relationship.stories;
  const pending = relationship.pending_counts || {};
  const confirmed = relationship.confirmed || {};
  const hits = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return { people, events };
    return {
      people: people.filter(person => (String(person.public_alias || '').toLowerCase().includes(q) || String(person.display || '').toLowerCase().includes(q))),
      events: events.filter(event => String(event.title || '').toLowerCase().includes(q)),
    };
  }, [query, people, events]);
  const empty = people.length === 0 && events.length === 0;
  const directoryPeople = directory?.people || [];
  const groups = ['全部', ...Array.from(new Set(directoryPeople.map(item => item.label)))];
  const pool = directoryPeople.filter(item => (group === '全部' || item.label === group) && (!query.trim() || (item.alias.includes(query.trim()) || String(item.display || '').includes(query.trim()))));
  const directoryTotal = directory?.count || 0;
  const directoryEvents = directoryPeople.reduce((n, item) => n + (item.total || 0), 0);
  const shownPeople = pool.slice(0, showPeople);
  personRef.current = personAlias;
  useEffect(() => { if ('scrollRestoration' in history) history.scrollRestoration = 'manual'; }, []);
  const closePerson = () => {
    routeTransition(() => setPersonAlias(null), false);
    if (location.hash.startsWith('#/people/')) {
      if (history.state?.person) history.back();
      else history.replaceState({ spaces: true }, '', spaceHash('together'));
    }
    const y = directoryScrollMemo;
    const restore = () => { const el = document.querySelector('.spaces-overlay'); if (el) el.scrollTop = y; };
    requestAnimationFrame(() => requestAnimationFrame(restore));
    setTimeout(restore, 380);
  };
  const openPerson = alias => {
    const el = document.querySelector('.spaces-overlay');
    directoryScrollMemo = el ? el.scrollTop : window.scrollY;
    routeTransition(() => setPersonAlias(alias));
  };
  useEffect(() => {
    if (!personAlias) {
      if (location.hash.startsWith('#/people/')) history.replaceState({ spaces: true }, '', '#spaces');
      return;
    }
    const target = `#/people/${encodeURIComponent(personAlias)}`;
    if (location.hash !== target) history.pushState({ person: personAlias }, '', target);
  }, [personAlias]);
  useEffect(() => {
    const on = () => {
      const m = location.hash.match(/^#\/?people\/([^/?#]+)/);
      setPersonAlias(m ? decodeURIComponent(m[1]) : null);
    };
    window.addEventListener('popstate', on);
    return () => window.removeEventListener('popstate', on);
  }, []);
  if (personAlias) return <PersonPage alias={personAlias} onBack={closePerson} onOpenContent={onOpenContent} onMap={onMap} />;
  return (
    <section className="together-space" aria-label="一起走过：人物与关系">
      {firstPersonIntent && <FirstVisitCard marker="person" title={firstEvent.alias + "的时间线"} summary={"先看" + firstEvent.title + "，再按时间翻其他交流记录。"} onOpen={() => onMap(firstPersonIntent)} />}
      <button type="button" className="map-launch" onClick={() => onMap({ kind: 'directory' })}>打开立体关系地图</button>
      <div className="relation-stats relation-stats--split">
        <span><b>{confirmed.people || directoryTotal || 0}</b> 份公开人物档案</span>
        <span><b>{pending.windows || 0}</b> 个候选窗口待核</span>
        <span><b>{confirmed.events || directoryEvents || '…'}</b> 个事件 · <b>{confirmed.stories || 0}</b> 篇公开内容</span>
      </div>
      <div className="relation-tools">
        <div className="relation-toggle" role="group" aria-label="关系视图切换">
          <button aria-pressed={mode === 'list'} onClick={() => setMode('list')}>列表</button>
          <button aria-pressed={mode === 'graph'} onClick={() => setMode('graph')}>图谱</button>
        </div>
        <label className="relation-search">
          <span>搜索人物或事件</span>
          <input type="search" value={query} onChange={event => setQuery(event.target.value)} placeholder="输入化名或事件关键词" />
        </label>
      </div>
      <div className="person-cards">
        <div className="person-cards-head"><span>关系档案 · 公开人物页</span><small>{directoryFailed ? '目录加载失败' : directory ? `共 ${directory.count} 位` : '读取中…'}</small></div>
        {directoryFailed ? <div className="person-error" role="alert">
          <p>人物目录没有加载成功。请确认网络连接后重试。</p>
          <button className="person-retry" onClick={() => setDirAttempt(n => n + 1)}>重试目录</button>
        </div> : null}
        <div className="person-filters">
          <label className="relation-search person-search"><span>搜索人物</span>
            <input type="search" value={query} onChange={event => { setQuery(event.target.value); setShowPeople(20); }} placeholder="输入化名，如 人物052" />
          </label>
          <select value={group} onChange={event => { setGroup(event.target.value); setShowPeople(20); }} aria-label="按关系类型筛选">
            {groups.map(g => <option key={g} value={g}>{g}</option>)}
          </select>
        </div>
        <div className="person-rows" role="list">
          {shownPeople.map((item, i) => (
            <div key={item.alias} role="listitem"><button type="button" className="person-row-card" style={{ '--i': Math.min(i, 12) }} data-alias={item.alias} onClick={() => openPerson(item.alias)}>
              <span className="person-row-name">{item.display || item.alias}</span>
              <span className="person-row-kind">{item.label}</span>
              <span className="person-row-count">{item.total} 个事件</span>
              <span className="person-row-span">{item.span}</span>
              <span className="person-row-arrow" aria-hidden="true">↗</span>
            </button></div>
          ))}
        </div>
        {shownPeople.length < pool.length ? (
          <button className="person-more" onClick={() => setShowPeople(showPeople + 40)}>加载更多人物（剩余 {pool.length - shownPeople.length}）</button>
        ) : null}
      </div>
      {mode === 'list' ? (
        <div className="relation-list" aria-live="polite">
          {!empty ? (
            <ul>
              {hits.people.map(person => <li key={person.public_alias}>{person.public_alias}<small>{person.role_label}</small></li>)}
              {hits.events.map(event => <li key={event.title}>{event.title}<small>{event.time_scope}</small></li>)}
            </ul>
          ) : query.trim() ? (
            <p className="relation-empty">没有匹配的已确认人物或事件。</p>
          ) : (
            <>
              <p className="relation-empty">可从下方目录打开化名档案。</p>
            </>
          )}
        </div>
      ) : (
        <div className="relation-graph-wrap">
          <svg className="relation-graph" viewBox="0 0 720 420" role="img" aria-label={`关系图谱：本人已确认 ${confirmed.people || 0} 位人物、${confirmed.events || 0} 个事件、${confirmed.stories || 0} 篇内容；${pending.windows || 0} 个候选窗口待核`}>
            <defs>
              <marker id="rel-arrow" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6" fill="#b6b9ac" /></marker>
            </defs>
            <circle cx="360" cy="196" r="34" className="graph-self" />
            <text x="360" y="192" textAnchor="middle" className="graph-self-label">公开页</text>
            <text x="360" y="208" textAnchor="middle" className="graph-self-sub">已批准内容</text>
            {[
              ['人物', 150, 82],
              ['事件', 560, 82],
              ['故事', 150, 306],
              ['主题', 560, 306],
            ].map(([label, x, y], i) => (
              <g key={label}>
                <rect x={x - 62} y={y - 26} width="124" height="52" rx="10" className="graph-pending" />
                <text x={x} y={y - 4} textAnchor="middle" className="graph-pending-label">{label}</text>
                <text x={x} y={y + 15} textAnchor="middle" className="graph-pending-sub">{i === 0 ? (confirmed.people || 0) : i === 1 ? (confirmed.events || 0) : i === 2 ? (confirmed.stories || 0) : (confirmed.themes || 0)} 已确认</text>
                <line x1="360" y1="196" x2={x + (x < 360 ? 62 : -62)} y2={y + (y < 196 ? 26 : -26)} className="graph-edge" />
              </g>
            ))}
            <text x="360" y="384" textAnchor="middle" className="graph-caption">图谱只呈现已核对的公开关联。</text>
          </svg>
        </div>
      )}
      <div className="together-stories">
        <h4>已公开的关系故事</h4>
        <p className="together-stories-note">公开档案使用化名，保留整理后的事件和故事。</p>
        <div className="space-cards">
          {['P109', 'P110'].map(id => <CardButton key={id} cardId={id} onOpen={onOpen} meta="已确认公开" />)}
        </div>
      </div>
      <MissingNote>{spaceById('together').missing}</MissingNote>
    </section>
  );
}

function Detail({ cardId, onClose, onOpen }) {
  const card = cardOf(cardId);
  const story = storyOf(cardId);
  const closeRef = useRef(null);
  useEffect(() => { closeRef.current?.focus({ preventScroll: true }); }, [cardId]);
  if (!card) return null;
  return (
    <div className="space-detail-overlay" role="dialog" aria-modal="true" aria-label={`片段：${card.title}`}>
      <article className="space-detail">
        <button ref={closeRef} className="space-detail-close" onClick={onClose} aria-label="关闭这个片段">×</button>
        <SlotImage key={cardId} slotId={`card-${cardId}`} ratio="4:3" className="space-detail-img" />
        <span className="space-card-tag">{card.tags?.[0] || card.kind}</span>
        <h3>{card.title}</h3>
        <p className="space-detail-body">{card.body}</p>
        {content.contextMap?.[cardId]?.map(id => <p className="space-detail-note" key={id}>{content.context[id]?.body}</p>)}
        {story?.related?.length ? (
          <div className="space-detail-related">
            <span>往旁边</span>
            {story.related.map(id => {
              const related = storyOf(id);
              return related ? <button key={id} onClick={() => onOpen(id)}>{related.label}</button> : null;
            })}
          </div>
        ) : null}
      </article>
    </div>
  );
}

export default function SpacesLayer({ route, onNavigate, onClose, initialPerson, onOpenContent, onOpenSearch,
  mapEntry, onMap, onMapBack, onDesk, quiet, fromDesk }) {
  const reducedMotion = useReducedMotion();
  const [detail, setDetail] = useState(null);
  const [foldedFor, setFoldedFor] = useState(null);
  const tabRefs = useRef({});
  const overlayRef = useRef(null);
  const detailTrigger = useRef(null);
  const previousMap = useRef(null);
  const room = useRoomStage({ route, onNavigate, overlayRef, reducedMotion: quiet || !!reducedMotion });
  const visibleId = mapEntry ? 'together' : room.enabled ? room.shown : route.id;
  const space = visibleId ? spaceById(visibleId) : null;
  const theatre = !mapEntry;
  const hasDrawer = theatre && room.enabled && !!room.target;
  const drawerOpen = hasDrawer && foldedFor !== room.target;
  const spaceImage = space && !mapEntry &&
    <SlotImage slotId={`space-${space.id}`} ratio="3:1" className="space-hero-img" />;
  useEffect(() => { setFoldedFor(null); }, [room.target]);
  const openDetail = (id, trigger) => { if (!detail) detailTrigger.current = trigger || document.activeElement; setDetail(id); };
  const closeDetail = () => { setDetail(null); requestAnimationFrame(() => detailTrigger.current?.focus({ preventScroll: true })); };

  useEffect(() => {
    const onKey = event => {
      if (event.key === 'Tab') {
        const panel = detail ? document.querySelector('.space-detail') : overlayRef.current;
        const focusable = [...(panel?.querySelectorAll('button:not([disabled]),a[href],input:not([disabled]),select:not([disabled]),[tabindex="0"]') || [])].filter(el => el.getClientRects().length && el.tabIndex >= 0 && !el.closest('[inert]'));
        const first = focusable[0], last = focusable.at(-1);
        if (event.shiftKey && (document.activeElement === first || !panel?.contains(document.activeElement))) { event.preventDefault(); last?.focus(); }
        else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first?.focus(); }
        return;
      }
      if (event.key !== 'Escape' || event.defaultPrevented || event.repeat) return;
      if (detail) {
        event.preventDefault();
        closeDetail();
      } else {
        event.preventDefault();
        if (mapEntry) onMapBack();
        else if (!room.escape()) onClose();
      }
    };
    document.addEventListener('keydown', onKey);
    return () => document.removeEventListener('keydown', onKey);
  }, [detail, onClose, room.escape, mapEntry, onMapBack]);

  useEffect(() => {
    const returningFromMap = previousMap.current && !mapEntry && space?.id === 'together';
    const featured = previousMap.current?.fromFeatured;
    previousMap.current = mapEntry;
    if (returningFromMap) {
      overlayRef.current?.querySelector(featured ? '[data-first-visit=person]' : '.map-launch')?.focus({ preventScroll: true });
      return;
    }
    if (room.enabled || mapEntry) return;
    if (space) tabRefs.current[space.id]?.focus({ preventScroll: true });
    else overlayRef.current?.querySelector('[data-space-id]')?.focus?.({ preventScroll: true });
  }, [space?.id, room.enabled, mapEntry]);

  return (
    <div className="spaces-overlay" ref={overlayRef} role="dialog" aria-modal="true" aria-label="六个空间">
      <div className="spaces-shell" data-room-gallery={theatre ? "" : undefined} inert={!!detail}>
        <header className="spaces-head">
          <button className="spaces-back" onClick={mapEntry ? onMapBack : room.target ? room.back : onClose}>
            {mapEntry ? (mapEntry.kind === 'event' ? '← 回到时间线' : mapEntry.desk ? '← 回到故事' : mapEntry.fromFeatured ? '← 回到人物列表' : '← 返回')
              : room.target ? '← 回到全景' : fromDesk ? '← 回书桌' : '← 返回'}
          </button>
          <div className="spaces-heading">
            {!theatre && space?.id !== 'together' && <span className="spaces-kicker">从这里慢慢走</span>}
            <h2>{space?.id === 'together' ? '人物与事件' : '六个空间'}</h2>
          </div>
          <div className="spaces-audio-light">
            {theatre && room.target && <button className="spaces-home" onClick={onClose}>回书桌</button>}
            <button type="button" className="spaces-search" onClick={onOpenSearch} aria-label="搜索全站">搜索</button>
            {theatre ? <RoomHours /> : <LightingControl />}
            <SoundControl />
          </div>
        </header>
        <div className="spaces-layout">
        <aside className="spaces-aside">
          <p className="spaces-aside-intro">散页之外，沿着感兴趣的线索再走一遍。左边是目录，右边是正文。</p>
        <nav className="spaces-tabs" role="tablist" aria-label="六个空间">
          {SPACES.map(item => (
            <button
              key={item.id}
              ref={node => { tabRefs.current[item.id] = node; }}
              role="tab"
              aria-selected={space?.id === item.id}
              className={space?.id === item.id ? 'is-active' : ''}
              onClick={event => room.navigate(item.id, event)}
              onKeyDown={event => {
                if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
                event.preventDefault();
                const current = SPACES.findIndex(s => s.id === item.id);
                const next = SPACES[(current + (event.key === 'ArrowRight' ? 1 : -1) + SPACES.length) % SPACES.length];
                room.navigate(next.id, event);
              }}
            >
              <span>{item.index}</span>{item.name}
            </button>
          ))}
        </nav>
          <p className="spaces-aside-note">从 01 读到 06，也可以跳着看。没有规定的起点。</p>
        </aside>
        <main className="spaces-body" data-room-drawer={drawerOpen ? 'open' : undefined}>
          {room.enabled || theatre ? <div className="room-stage-host" hidden={!!mapEntry}>
            <RoomStage room={room} drawer={drawerOpen} withDrawer={drawerOpen}
              onToggle={() => setFoldedFor(drawerOpen ? room.target : null)} />
          </div> : null}
          <div id="room-paper-drawer" className={hasDrawer ? 'room-paper-drawer' : undefined}
            hidden={hasDrawer && !drawerOpen}>
          <AnimatePresence initial={false} mode={room.enabled ? 'sync' : 'wait'}>
            <motion.div key={space?.id || 'overview'} className="space-view"
              inert={room.enabled && (room.phase === 'opening' || room.phase === 'returning')}
              initial={reducedMotion || room.enabled ? false : { opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              exit={reducedMotion || room.enabled ? {} : { opacity: 0, transition: { duration: 0.12 } }}
              transition={{ duration: reducedMotion || room.enabled ? 0 : 0.21, ease: [0.22, 1, 0.36, 1] }}>
              {!space ? <Overview onNavigate={room.navigate} onOpenSearch={onOpenSearch} /> : (
                <>
                  {!hasDrawer && spaceImage}
                  <div className="spaces-space-head">
                    <h3 data-room-reader={room.enabled ? '' : undefined} tabIndex={room.enabled ? -1 : undefined}>
                      {hasDrawer ? <><span className="room-folio-index">{space.index}</span>{space.name}</> : space.index + ' · ' + space.name}
                    </h3>
                    <p>{space.note}</p>
                  </div>
                  {hasDrawer && spaceImage}
                  {space.id === 'now' ? <NowSpace onOpen={openDetail} /> : null}
                  {space.id === 'interest' || space.id === 'make' || space.id === 'unfinished' ? <ListSpace space={space} onOpen={openDetail} /> : null}
                  {space.id === 'thought' ? <ThoughtSpace onOpen={openDetail} /> : null}
                  {space.id === 'together' ? mapEntry
                    ? <RelationshipMap entry={mapEntry} onNavigate={onMap} onBack={onMapBack} onDesk={onDesk} reduced={quiet || !!reducedMotion} />
                    : <RelationshipPanel onOpen={openDetail} initialPerson={initialPerson} onOpenContent={onOpenContent} onMap={onMap} /> : null}
                </>
              )}
            </motion.div>
          </AnimatePresence>
          </div>
        </main>
        </div>
        <footer className="spaces-foot">
          <span>一些片段，一些还没有写完的事。</span>
        </footer>
      </div>
      {detail ? <Detail cardId={detail} onClose={closeDetail} onOpen={openDetail} /> : null}
    </div>
  );
}
