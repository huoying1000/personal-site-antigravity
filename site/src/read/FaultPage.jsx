import { useEffect, useRef } from 'react';
import site from '../content-site.json';
import copy from './read-copy.v1.json';
import copyOverrides from './public-copy-overrides.v1.json';
import { pieces } from './read-model.mjs';
import { ensureReadFonts } from './fonts.mjs';
import './magazine.css';

const base = import.meta.env?.BASE_URL ?? './';

// kind: nowebgl | contextlost | assets404 | manifest404
// onAction(id): 'read' | 'retry3d' | 'retry'。宿主决定 retry3d 走 READ_ONLY → LOADING。
export default function FaultPage({ kind = 'nowebgl', onAction = () => {}, titleRef, autoFocus = true, sections = site.sections }) {
  const fault = copy.faults[kind] ?? copy.faults.nowebgl;
  const faultLine = copyOverrides.faults?.[kind] ?? fault.line;
  const own = useRef(null);
  const ref = titleRef ?? own;
  useEffect(() => { ensureReadFonts(['F6-400', 'F1-400']); }, []);
  useEffect(() => { if (autoFocus) ref.current?.focus({ preventScroll: true }); }, [kind]);
  const list = kind === 'manifest404' ? pieces(sections, fault.pieces) : [];
  return (
    <section className="v18-fault" data-kind={kind} aria-labelledby="v18-fault-title" style={{ '--fault-paper': `url("${base}v18/curated/textures/paper-cotton-color-512.webp")` }}>
      <img className="v18-fault-ephemera" src={base + 'v18/curated/ephemera/stub-02-800.webp'} alt="" width="400" height="400" decoding="async" />
      <div className="v18-fault-sheet">
        <h1 id="v18-fault-title" ref={ref} tabIndex={-1}>{faultLine}</h1>
        {list.length > 0 && (
          <ol className="v18-fault-pieces">
            {list.map(card => <li key={card.piece_id}><a href={'#/content/' + card.piece_id}><span>{card.sectionName}</span>{card.title}</a></li>)}
          </ol>
        )}
        <p className="v18-fault-actions">
          {fault.actions.map(([id, label]) => <button key={id} type="button" className="v18-textbtn" onClick={() => onAction(id)}>{label}</button>)}
        </p>
      </div>
    </section>
  );
}

// 声音不可用时没有整页：宿主给声音开关加 disabled 与这句悬停提示。
export const audioUnavailable = { title: copy.audio.unavailable, 'aria-disabled': 'true' };

// 应用内浏览器提示条（§2.9）。dismissed 状态由宿主保存。
export function InAppHint({ onDismiss = () => {} }) {
  return (
    <div className="v18-inapp" role="note">
      <span>{copyOverrides.inapp ?? copy.inapp.line}</span>
      <button type="button" className="v18-textbtn" onClick={onDismiss}>{copy.inapp.action}</button>
    </div>
  );
}

export const reducedWaitText = copy.reducedWait;
