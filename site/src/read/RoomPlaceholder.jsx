import { useEffect, useRef } from 'react';
import { ensureReadFonts } from './fonts.mjs';
import './magazine.css';

const base = import.meta.env?.BASE_URL ?? './';

// 未建成的房间（花房、人物档案馆）在纸本层的入口：写明房间名和「还在布置」，给两条出路。
// 不会静默落回杂志；两个按钮由宿主接到真实的书房和杂志入口。
export const PLACEHOLDER_NOTE = '还在布置';

export default function RoomPlaceholder({ name, titleRef, onStudy, onMagazine }) {
  const own = useRef(null);
  const ref = titleRef ?? own;
  useEffect(() => { ensureReadFonts(['F6-400', 'F1-400']); }, []);
  useEffect(() => { ref.current?.focus({ preventScroll: true }); }, [name]);
  return (
    <section className="v18-fault v18-placeholder" data-placeholder="room" aria-labelledby="v18-room-title" style={{ '--fault-paper': `url("${base}v18/curated/textures/paper-cotton-color-512.webp")` }}>
      <img className="v18-fault-ephemera" src={base + 'v18/curated/ephemera/stub-02-800.webp'} alt="" width="400" height="400" decoding="async" />
      <div className="v18-fault-sheet">
        <p className="v18-kicker">{PLACEHOLDER_NOTE}</p>
        <h1 id="v18-room-title" ref={ref} tabIndex={-1}>{name}</h1>
        <p className="v18-placeholder-line">这间屋子还没布置好，先回书房坐坐，或者翻翻杂志。</p>
        <p className="v18-fault-actions">
          <button type="button" className="v18-textbtn" data-placeholder-action="study" onClick={onStudy}>回书房</button>
          <button type="button" className="v18-textbtn" data-placeholder-action="magazine" onClick={onMagazine}>去杂志</button>
        </p>
      </div>
    </section>
  );
}
