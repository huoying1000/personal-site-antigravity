// 19.4b 纸本层的纯逻辑：排列、对比度、文案检查、滚动记忆。不碰 DOM 之外的全局状态。
export const MODES = ['section', 'time', 'scatter'];
export const SCROLL_KEY = 'v18:magazine:scroll:1';
export const MAX_LINE = 30;

export function flatten(sections) {
  return sections.flatMap(section => section.cards.map(card => ({ ...card, section: section.id, sectionName: section.name })));
}

export function arrange(sections, mode) {
  if (mode === 'time') return [{ id: 'time', name: null, cards: flatten(sections).sort((a, b) => b.date.localeCompare(a.date) || a.piece_id.localeCompare(b.piece_id)) }];
  if (mode === 'scatter') {
    const cards = flatten(sections);
    // 固定洗牌：同一份内容每次排出来一样，避免回来时找不到刚才那张。
    const keyed = cards.map(card => [hash(card.piece_id), card]).sort((a, b) => a[0] - b[0]).map(([, card], i) => ({ ...card, tilt: ((hash(card.piece_id + i) % 5) - 2) * 0.6, size: ['s', 'm', 'l', 'm'][hash(card.piece_id + 'size') % 4], drop: (hash(card.piece_id + 'drop') % 4) * 8 }));
    return [{ id: 'scatter', name: null, cards: keyed }];
  }
  return sections.map(section => ({ ...section, cards: section.cards.map(card => ({ ...card, section: section.id, sectionName: section.name })) }));
}

export function featured(sections, n = 4) {
  const seen = new Set();
  // 主篇 + 三张小卡，每栏最多一篇，免得右页被一个栏目占满。
  return [...flatten(sections)].sort((a, b) => b.confidence - a.confidence || b.date.localeCompare(a.date))
    .filter(card => !seen.has(card.section) && seen.add(card.section)).slice(0, n);
}
export function feature(sections) { return featured(sections, 1)[0]; }

export function pieces(sections, ids) {
  const all = new Map(flatten(sections).map(card => [card.piece_id, card]));
  return ids.map(id => all.get(id)).filter(Boolean);
}

function hash(text) {
  let h = 2166136261;
  for (const ch of text) h = Math.imul(h ^ ch.codePointAt(0), 16777619) >>> 0;
  return h;
}

const channel = v => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; };
export function luminance(hex) {
  const [r, g, b] = hex.replace('#', '').match(/../g).map(v => channel(parseInt(v, 16)));
  return .2126 * r + .7152 * g + .0722 * b;
}
export function contrast(a, b) {
  const [x, y] = [luminance(a), luminance(b)].sort((m, n) => n - m);
  return (x + .05) / (y + .05);
}
// accent 只在过 AA 时才拿来当字色，否则字用墨色，accent 退到线和底纹。
export const PAPER = '#fbfaf6';
export const MAGAZINE_INK = '#2a2620';
export const FAULT_PAPER = '#f7f1e3';
export function accentText(accent, ink, paper = PAPER) {
  return /^#[0-9a-f]{6}$/i.test(accent || '') && contrast(accent, paper) >= 4.5 ? accent : ink;
}

const TECH = /WebGL|GPU|3D 渲染|context|manifest|404|error|错误|异常|加载失败|代码/i;
export function lineProblems(copy) {
  const out = [];
  const walk = (value, path) => {
    if (typeof value === 'string') {
      if (/^(schema|pieces)/.test(path.split('.').pop()) || /^C2-/.test(value) || /^v18\//.test(value)) return;
      for (const sentence of value.split(/(?<=[。！？])/).filter(Boolean)) if ([...sentence].length > MAX_LINE) out.push(path + ': 超过 ' + MAX_LINE + ' 字');
      if (TECH.test(value) && !/重试 3D/.test(value)) out.push(path + ': 含技术词');
    } else if (value && typeof value === 'object') for (const [k, v] of Object.entries(value)) walk(v, path ? path + '.' + k : k);
  };
  walk(copy, '');
  return out;
}

export function rememberScroll(storage, y, hash) {
  try { storage.setItem(SCROLL_KEY, JSON.stringify({ y: Math.max(0, Math.round(y)), hash })); } catch {}
}
export function recallScroll(storage, hash) {
  try {
    const saved = JSON.parse(storage.getItem(SCROLL_KEY) || 'null');
    return saved && saved.hash === hash ? saved.y : 0;
  } catch { return 0; }
}
