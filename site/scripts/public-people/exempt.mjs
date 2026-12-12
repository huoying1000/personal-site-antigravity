// The only things the private-fragment scan does not report. Every entry is an explicit author ruling; nothing else is exempt.
// Rulings are literal and narrow, and never remove a window from the lexicon: an approved sentence only silences the windows
// that lie inside that sentence, at a position that traces back to the author's own content (an id or field-name anchor right
// before it). The same sentence anywhere else, and anything in people/, still fails the scan.
import { createHash } from 'node:crypto';

// 作者 2026-12-08 裁定放行（误报类 1）：纯日期片段。只排除形如 YYYY-MM 的月份串（数字加连字符、月份 01–12），不含汉字，不泛化为任意数字。
export const DATE_MONTH = /^\d{4}-(0[1-9]|1[0-2])$/;

// 作者 2026-12-08 裁定放行（误报类 2）：标准 HTML/ARIA 值 role="presentation"。只排除这一个恰为 12 字母的窗口，不排除其它任何英文子串。
export const EXEMPT_LETTER_GRAMS = new Set(['presentation']);

// 作者 2026-12-12 裁定：只放行固定位置的 Basis Universal v1.50.0 官方许可原文。
// 字节、署名标题和位置先在原始文件上核对；规范化偏移只用于定位已核的六个英文窗口。
export const BASIS_LICENSE_FILE = 'third-party-notices.txt';
export const BASIS_LICENSE_OFFSET = 109647;
export const BASIS_LICENSE_LETTER_OFFSETS = new Set([2835, 2836, 2935, 2936, 3171, 3172]);
const BASIS_LICENSE_BYTES = 11357;
const BASIS_LICENSE_SHA = 'c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4';
const BASIS_LICENSE_PREFIX = Buffer.from('\n================\n\nBasis Universal v1.50.0 / Apache License 2.0\n' +
  'Source: https://raw.githubusercontent.com/BinomialLLC/basis_universal/v1_50_0/LICENSE\n\n');
const BASIS_LICENSE_SUFFIX = Buffer.from('\n================\n\n<<< V18 BEGIN · 由 npm run pack:sync 自动生成，请勿手改 >>>\n');

export function verifyBasisLicense(raw) {
  const offset = BASIS_LICENSE_OFFSET;
  const end = offset + BASIS_LICENSE_BYTES;
  const license = raw.subarray(offset, end);
  if (license.length !== BASIS_LICENSE_BYTES ||
      !raw.subarray(offset - BASIS_LICENSE_PREFIX.length, offset).equals(BASIS_LICENSE_PREFIX) ||
      !raw.subarray(end, end + BASIS_LICENSE_SUFFIX.length).equals(BASIS_LICENSE_SUFFIX) ||
      createHash('sha256').update(license).digest('hex') !== BASIS_LICENSE_SHA ||
      raw.indexOf(license) !== offset || raw.indexOf(license, offset + 1) !== -1) {
    throw new Error(`[public-people] expected one unmodified Basis v1.50.0 LICENSE at byte ${offset} in ${BASIS_LICENSE_FILE}`);
  }
  return license;
}

// 作者 2026-12-08 裁定放行：以下作者故事原句逐句放行。text 是完整字面值（构建时对照 source 核对，对不上则构建失败）；
// anchor 必须出现在该句之前 600 个字符内（同一对象里的 id 或字段名），否则同一句话出现在别处仍然拦截。
export const AUTHOR_APPROVED = [
  { id: 'C2-THOUGHT-05', text: '如果转不了，我能接受电子工程；还可以试 CEPG，或大二申请人工智能延伸辅修', anchor: /C2-THOUGHT-05/,
    source: { file: 'src/content-pieces.json', piece: 'C2-THOUGHT-05', field: 'one_line' } },
  { id: 'C2-INTEREST-05', text: '自我介绍里的兴趣清单：篮球、跑步和几款游戏', anchor: /C2-INTEREST-05/,
    source: { file: 'src/content-pieces.json', piece: 'C2-INTEREST-05', field: 'title' } },
  { id: 'C2-NOW-03', text: '26 个人竞争，我的活动方案没有入选', anchor: /C2-NOW-03/,
    source: { file: 'src/content-pieces.json', piece: 'C2-NOW-03', field: 'body' } },
  { id: 'P001', text: '港科大 ECE 大一', anchor: /P001/,
    source: { file: 'src/public-content.json', card: 'P001', field: 'body' } },
  { id: 'P001-intro', text: '港科大 ECE 大一，正在探索微电子／IC，同时继续学习编程与 AI。', anchor: /\bintro["'`]?\s*[:=]\s*["'`]$|display_name/,
    source: { file: 'src/public-content.json', field: 'intro', whole: true } },
  { id: 'C2-MAKE-02', text: '活动网站当时已在自有服务器上运行，校方入口接入仍待确认。', anchor: /C2-MAKE-02/,
    source: { file: 'src/first-visit.js', contains: true } },
  { id: 'C2-INTEREST-02', text: '被删之后又发好友申请，顺手发现购物车里的电脑涨了几百到一千块。', anchor: /C2-INTEREST-02/,
    source: { file: 'src/content-pieces.json', piece: 'C2-INTEREST-02', field: 'one_line' } },
];

export function approvedRanges(nfcText) {
  const ranges = [];
  for (const rule of AUTHOR_APPROVED) {
    let from = 0;
    for (let at = nfcText.indexOf(rule.text, from); at >= 0; at = nfcText.indexOf(rule.text, from)) {
      from = at + rule.text.length;
      if (rule.anchor.test(nfcText.slice(Math.max(0, at - 600), at))) ranges.push([at, from]);
    }
  }
  return ranges;
}

// siteRoot = the site/ directory. Returns the ids of approvals whose literal text is not in the author content they cite.
export function verifyApprovals(siteRoot, read) {
  const bad = [];
  for (const rule of AUTHOR_APPROVED) {
    const { file, piece, card, field, whole, contains } = rule.source;
    const raw = read(siteRoot + '/' + file);
    let ok;
    if (contains) ok = raw.normalize('NFC').includes(rule.text);
    else {
      const data = JSON.parse(raw);
      const host = piece ? data.find(item => item.piece_id === piece) : card ? data.cards.find(item => item.id === card) : data;
      const value = host?.[field];
      ok = typeof value === 'string' && (whole ? value.normalize('NFC') === rule.text : value.normalize('NFC').includes(rule.text));
    }
    if (!ok) bad.push(rule.id);
  }
  return bad;
}
