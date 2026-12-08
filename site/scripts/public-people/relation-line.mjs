import { readFileSync } from 'node:fs';

// relation_line drafting + self-check. Input is strictly { alias?, label, themes: string[] } (theme NAMES only).
// The phrase bank below was drafted by the AI; the checks below are the self-check (<=20 chars, no forbidden word, no digit).
export const MAX_LINE = 20;

export const RELATION_LINE_OVERRIDES = JSON.parse(
  readFileSync(new URL('./relation-line-overrides.json', import.meta.url), 'utf8'),
);

// Short forms of the three public labels. A label without an entry falls back to the label itself.
const LABEL_SHORT = { '学习与协作': '并肩学习', '日常交流': '日常往来', '社群交流': '社群相识' };

// Each template gets (short label, theme A, theme B). Order is rotated by a hash of the inputs, so lines vary but stay reproducible.
const TWO = [
  (s, a, b) => `${s}，话题绕着${a}和${b}`,
  (s, a, b) => `${s}，聊过${a}也聊${b}`,
  (s, a, b) => `${a}与${b}，是这段${s}的底色`,
];
const ONE = [
  (s, a) => `${s}，话题多落在${a}`,
  (s, a) => `${s}，常聊到${a}`,
  (s, a) => `因${a}而熟起来的${s}`,
];
const NONE = [s => `${s}，不多言说`, s => `一段${s}的缘分`];

// Self-check vocabulary: no private-fact claims, no relationship verdicts, no time/count words.
export const FORBIDDEN = [
  '隐私', '秘密', '真名', '姓名', '手机', '电话', '微信', '住址', '家庭', '父母', '生病', '借钱',
  '吵架', '争吵', '冲突', '矛盾', '道歉', '原谅', '分手', '恋爱', '恋人', '情侣', '暧昧', '暗恋', '表白', '告白',
  '喜欢', '最好', '最爱', '亲密', '密友', '想念',
  '事件', '记录', '聊天', '原话', '截图', '对话',
  '年', '月份', '星期', '周', '昨天', '今天', '明天', '去年', '今年', '曾经', '那次', '某次',
  '第一', '总共', '一共', '次数', '多少',
];

const hash = text => [...text].reduce((h, ch) => (h * 31 + ch.codePointAt(0)) >>> 0, 7);

export function draftRelationLine({ alias, label, themes }) {
  if (alias && Object.hasOwn(RELATION_LINE_OVERRIDES, alias)) {
    const curated = RELATION_LINE_OVERRIDES[alias];
    if (!lineProblems(curated).length) return curated;
  }
  const short = LABEL_SHORT[label] ?? label;
  const names = [...new Set(themes)].filter(name => name !== '其他' && name !== label).sort();
  const seed = hash(label + '|' + names.join('|'));
  const pick = (list, ...args) => {
    for (let i = 0; i < list.length; i++) {
      const line = list[(seed + i) % list.length](short, ...args);
      if (!lineProblems(line).length) return line;
    }
    return null;
  };
  if (names.length >= 2) {
    const a = names[seed % names.length];
    const rest = names.filter(name => name !== a);
    // try several partners so a long pair can still fit in 20 characters
    for (let i = 0; i < rest.length; i++) {
      const line = pick(TWO, a, rest[(seed + i) % rest.length]);
      if (line) return line;
    }
  }
  for (const name of names) {
    const line = pick(ONE, name);
    if (line) return line;
  }
  return pick(NONE);
}

export function lineProblems(line) {
  const problems = [];
  if (typeof line !== 'string' || !line) return ['empty'];
  if ([...line].length > MAX_LINE) problems.push('too-long');
  if (/\p{N}/u.test(line)) problems.push('digit');
  for (const word of FORBIDDEN) if (line.includes(word)) problems.push('forbidden:' + word);
  return problems;
}
