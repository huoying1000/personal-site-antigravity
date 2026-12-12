import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { create as readFont } from 'fontkit';
import subsetFont from 'subset-font';
import { jsonBytes } from './outputs.mjs';

const hash = bytes => createHash('sha256').update(bytes).digest('hex');
const json = path => JSON.parse(readFileSync(path, 'utf8'));
const cjk = face => /^F[1236]-/.test(face);
const displayNames = { F1: 'V18 Serif', F2: 'V18 Fangsong', F3: 'V18 Hand', F4: 'V18 Fraunces', F5: 'V18 Mono', F6: 'V18 Display' };
const requiredFeatures = ['vert', 'vrt2', 'smcp', 'kern'];
const smallerFeatures = ['kern', 'liga', 'vert', 'vrt2', 'locl', 'ccmp'];
export const limits = { slice: 60_000, first: 60_000, all: 4_500_000, video: 6_000_000, packs: 17_000_000 };

function strings(value) {
  if (typeof value === 'string') return [value];
  if (value && typeof value === 'object') return Object.values(value).flatMap(strings);
  return [];
}

function sourcesIn(dir) {
  return readdirSync(dir, { withFileTypes: true }).flatMap(entry => {
    const file = join(dir, entry.name);
    if (entry.isDirectory()) return sourcesIn(file);
    return /\.(?:js|jsx|mjs)$/.test(file) ? [file] : [];
  });
}

function uiStrings(source) {
  const literals = source.matchAll(/"(?:[^"\\\r\n]|\\[\s\S])*"|'(?:[^'\\\r\n]|\\[\s\S])*'|\x60(?:[^\x60\\]|\\[\s\S])*\x60/g);
  return Array.from(literals, m => m[0].slice(1, -1).replace(/\\u(?:\{([\da-f]+)\}|([\da-f]{4}))/gi,
    (_, point, unit) => {
      const code = Number.parseInt(point ?? unit, 16);
      return code <= 0x10ffff ? String.fromCodePoint(code) : '';
    })).filter(text => /\p{Script=Han}/u.test(text));
}

const distinct = values => [...new Set(values)].sort((a, b) => a - b);
const points = texts => distinct(texts.flatMap(text => typeof text === 'string'
  ? Array.from(text, char => char.codePointAt(0)).filter(code => code >= 32 && (code < 0x7f || code >= 0xa0) &&
    !(code >= 0xd800 && code <= 0xdfff)) : []));
const glyphs = codes => codes.map(code => String.fromCodePoint(code)).join('');

export function fontDemand(repo, entries, mode = 0) {
  const directory = join(repo, 'tools/fonts');
  const scope = json(join(directory, 'font-scopes.json'));
  const { faces } = json(join(directory, 'fonts.lock.json'));
  if (!faces.length) return new Map();

  const content = json(join(repo, 'site/src/content.json'));
  const pieces = json(join(repo, 'site/src/content-pieces.json'));
  const legacy = json(join(repo, 'site/src/public-content.json'));
  const { people } = json(join(repo, 'site/public/people/index.json'));
  const profiles = readdirSync(join(repo, 'site/public/people')).filter(name => /^人物\d+\.json$/.test(name))
    .flatMap(name => strings(json(join(repo, 'site/public/people', name))));
  const ui = sourcesIn(join(repo, 'site/src')).flatMap(file => uiStrings(readFileSync(file, 'utf8')));
  const data = key => entries.filter(entry => entry.key === key).map(entry => entry.data);
  const captions = data('captions')[0] ?? {};
  const realmTitles = Object.values(json(join(repo, 'site/src/theme/realm-labels.json')));
  // 19.4b read layer: its copy (fault lines, magazine labels) lives in JSON, which the literal scan above never sees,
  // and its column names head the magazine in V18 Display. A repo without the read layer simply has none of it.
  const optional = path => (existsSync(join(repo, path)) ? json(join(repo, path)) : null);
  const readCopy = strings(optional('site/src/read/read-copy.v1.json'));
  const sectionNames = (optional('site/src/content-site.json')?.sections ?? []).map(section => section.name);
  const titledContent = [...content.stories, ...pieces, ...legacy.cards.filter(card => card.kind === 'story'),
    ...entries.map(entry => entry.data)];
  const level1 = points([readFileSync(join(directory, 'tygf-level1-3500.txt'), 'utf8')]);
  if (level1.length !== 3500) throw new Error('通用规范汉字表一级字必须恰含 3500 个不同字符');

  const values = {
    body: [content, pieces, legacy, profiles, ...entries.map(entry => entry.data)].flatMap(strings),
    interface: [...ui, ...realmTitles, ...readCopy],
    titles: [...realmTitles, '杂志', ...readCopy, ...sectionNames, ...titledContent.map(item => item.title)],
    peopleIndex: people.flatMap(person => [person.label, person.top, person.span]),
    artifacts: data('artifact').flatMap(item => [item.role, item.note]),
    clippings: data('ephemera').flatMap(item => [item.kind, item.medium, item.credit]),
    digits: ['0123456789'],
    level1: [glyphs(level1)],
    empty: strings(data('empty')),
    postcards: strings(data('postcards')),
    clippingText: data('ephemera').map(item => item.text),
    now: strings(data('now')),
    captions: strings(captions),
    titleEn: entries.map(entry => entry.data.titleEn),
    latin: [],
  };
  const basic = Array.from({ length: scope.universals.basicLatin[1] - scope.universals.basicLatin[0] + 1 },
    (_, i) => scope.universals.basicLatin[0] + i);
  const punctuation = points(Object.values(values).flat()).filter(code => scope.universals.cjkPunctuation
    .some(([first, last]) => code >= first && code <= last));
  return new Map(faces.map(({ face }) => {
    const first = scope.firstScreen.find(item => item.face === face);
    const firstCodes = points([first?.caption ? (captions[first.caption] ?? first.text) : first?.text]);
    const readerCodes = points([first?.readerText]).filter(code => !firstCodes.includes(code));
    const selectors = scope.faces[face];
    const chosen = selectors.flatMap(key => mode === 2 && key === 'interface' && face === 'F2-400'
      ? ui.filter(text => Array.from(text).length <= 12) : values[key]);
    const common = face === 'F5-400' ? basic.filter(code => /[A-Za-z0-9]/.test(String.fromCodePoint(code))) : basic;
    const requested = distinct([...common, ...firstCodes, ...readerCodes, ...points(chosen), ...(cjk(face) ? punctuation : [])]);
    return [face, { requested, first: firstCodes, reader: readerCodes, title: points([...values.titles, ...scope.firstScreen.map(rule => captions[rule.caption] ?? rule.text)]), charsetSha256: hash(glyphs(requested)), level1 }];
  }));
}

export function fontFeatures(font) {
  const tags = new Set();
  for (const table of [font.GSUB, font.GPOS]) {
    for (const feature of table?.featureList ?? []) tags.add(feature.tag);
  }
  if (font.directory.tables.kern) tags.add('kern');
  return [...tags].filter(tag => requiredFeatures.includes(tag)).sort();
}

export function originalFontDir(repo) {
  return join(process.env.V18_SOURCES ?? join(repo, '../v18-sources'), 'fonts');
}

function fontCache(repo) {
  return join(repo, '../website-cache/tmp/font-cache');
}

const cp = code => code.toString(16).toUpperCase();
function ranges(codes, excluded = []) {
  const holes = excluded.filter(value => value > codes[0] && value < codes.at(-1));
  const first = codes[0];
  let rangeStart = first;
  const result = [];
  for (const hole of holes) {
    if (rangeStart < hole) result.push([rangeStart, hole - 1]);
    rangeStart = hole + 1;
  }
  if (rangeStart <= codes.at(-1)) result.push([rangeStart, codes.at(-1)]);
  return result.map(([low, high]) => 'U+' + cp(low) + (low === high ? '' : '-' + cp(high)));
}

function declarations(face, slice, unicodeRanges) {
  const [family, variant] = face.split('-');
  const rules = face === 'F1-400' ? [unicodeRanges.join(', ')] : unicodeRanges;
  return rules.map(range => [
    '@font-face {',
    '  font-family: "' + displayNames[family] + '";',
    '  font-weight: ' + Number.parseInt(variant, 10) + ';',
    '  font-style: ' + (variant.endsWith('i') ? 'italic' : 'normal') + ';',
    '  font-display: swap;',
    '  src: url("./' + slice + '") format("woff2");',
    '  unicode-range: ' + range + ';',
    '}',
  ].join('\n')).join('\n');
}

async function subset(entry, source, sourceSha, codes, cache, mode) {
  const options = { targetFormat: 'woff2', noHinting: cjk(entry.face) };
  if (mode >= 1) options.keepFeatures = entry.face.startsWith('F4-')
    ? [...smallerFeatures, 'smcp', 'c2sc', 'onum'] : smallerFeatures;
  const selected = glyphs(codes);
  const key = hash(JSON.stringify(['subset-font@2.10.0-v1', entry.sha256, selected, options, sourceSha]));
  const cached = join(cache, key + '.woff2');
  if (existsSync(cached)) return readFileSync(cached);
  const buffer = await subsetFont(source, selected, options);
  writeFileSync(cached, buffer);
  return buffer;
}

async function sliceFace(entry, original, source, request, cache, mode) {
  const { face } = entry;
  const font = readFont(original);
  const sourceSha = source === original ? entry.sha256 : hash(source);
  if (Object.keys(readFont(source).variationAxes).length) throw new Error(face + ' 必须是静态源字体');
  const covered = new Set(font.characterSet);
  const missing = request.requested.filter(code => !covered.has(code));
  if (face === 'F6-400') {
    const selected = request.title;
    const absent = selected.filter(code => !covered.has(code));
    if (absent.length / selected.length > .005) throw new Error(face + ' 标题缺字超 0.5%: ' + glyphs(absent));
  }
  const first = request.first.filter(code => covered.has(code));
  const reader = request.reader.filter(code => covered.has(code));
  const reserved = distinct([...first, ...reader]);
  const remaining = request.requested.filter(code => covered.has(code) && !reserved.includes(code));
  const slices = [];
  const out = new Map();
  const css = [];
  const store = (tag, data, neededRanges) => {
    const path = face + '/' + face + '-' + tag + '.woff2';
    out.set(path, data);
    slices.push({ path, bytes: data.length, sha256: hash(data), ranges: neededRanges });
    css.push(declarations(face, path, neededRanges));
  };

  for (let start = 0, n = 1; start < remaining.length; n++) {
    let count = cjk(face) ? Math.min(180, remaining.length - start) : remaining.length - start;
    for (;;) {
      const selected = remaining.slice(start, start + count);
      const bytes = await subset(entry, source, sourceSha, selected, cache, mode);
      if (bytes.length <= limits.slice) {
        store(String(n).padStart(2, '0'), bytes, face === 'F5-400' ? selected.map(code => 'U+' + cp(code)) : ranges(selected, reserved));
        start += count;
        break;
      }
      if (count <= 1) throw new Error(face + ' 有单字切片超过 60 kB');
      count = Math.max(1, Math.floor(count * 0.8));
    }
  }
  let firstScreen = null;
  if (reader.length) {
    const bytes = await subset(entry, source, sourceSha, reader, cache, mode);
    if (bytes.length > limits.slice) throw new Error(face + ' 纸本切片超过 60 kB');
    store('reader', bytes, reader.map(code => 'U+' + cp(code)));
  }
  if (first.length) {
    const bytes = await subset(entry, source, sourceSha, first, cache, mode);
    if (bytes.length > limits.slice) throw new Error(face + ' 首屏切片超过 60 kB');
    store('first', bytes, first.map(code => 'U+' + cp(code)));
    firstScreen = slices.at(-1);
  }
  if (face === 'F4-400' && !fontFeatures(font).includes('smcp')) {
    css.push('.v18-caption-small-caps { font-variant-caps: normal; text-transform: uppercase; letter-spacing: .08em; }');
  }
  const cssPath = face + '.css';
  const cssBytes = Buffer.from(css.join('\n') + '\n');
  out.set(cssPath, cssBytes);
  return { out, info: { css: cssPath, cssSha256: hash(cssBytes), count: slices.length,
    bytes: [...out.values()].reduce((sum, bytes) => sum + bytes.length, 0),
    charsetSha256: request.charsetSha256, sourceSha256: entry.sha256,
    missing: missing.map(code => 'U+' + cp(code)), firstScreen, slices, sourceFeatures: fontFeatures(font) } };
}

function walk(folder, prefix = '') {
  if (!existsSync(folder)) return [];
  return readdirSync(folder, { withFileTypes: true }).flatMap(entry => entry.isDirectory()
    ? walk(join(folder, entry.name), prefix + entry.name + '/') : [prefix + entry.name]);
}

function planFiles(dir, files, managed) {
  const changes = [];
  for (const [name, data] of files) {
    const path = join(dir, name);
    if (!existsSync(path) || !readFileSync(path).equals(data)) changes.push([name, data]);
  }
  const removed = walk(dir).filter(name => managed.test(name) && !files.has(name));
  return { changes, removed };
}

const managedFonts = /^(?:index\.v1\.json|F\d-\d+i?\.css|F\d-\d+i?\/F\d-\d+i?-(?:\d+|first|reader)\.woff2)$/;

export async function planFonts({ repo, entries, check, err }) {
  const lock = json(join(repo, 'tools/fonts/fonts.lock.json'));
  const families = new Set(lock.faces.map(face => face.family));
  if (families.size > 6 || (families.size === 6 && !lock.faces.some(face => face.face === 'F5-400'))) {
    throw err(6, 5, 'fonts', '', '字体家族数超过 §4.7，或缺少限定为英文与数字的编号字体', '复核字体锁');
  }
  const destination = join(repo, 'site/public/fonts');
  const indexPath = join(destination, 'index.v1.json');
  const notices = lock.faces.length ? [
    ...[...new Map(lock.faces.map(face => [face.family, face])).values()]
      .map(face => '[OFL-1.1] ' + face.family + ' — ' + face.copyright),
    '', 'V18 网页字体版本和产物 / Web font versions and outputs',
    ...lock.faces.map(({ face, family, version, url, licenseUrl }) =>
      `${face} ${family} ${version} — fonts/${face}.css、fonts/${face}/*.woff2 — ${url} — ${licenseUrl}`),
    '', lock.oflText.trimEnd(),
  ] : [];

  if (check) {
    const stale = () => err(10, 7, indexPath, '', '字体字集或切片与内容不一致', '运行 npm run pack:sync');
    if (!existsSync(indexPath)) throw stale();
    const index = json(indexPath);
    if (![0, 1, 2].includes(index.mode)) throw stale();
    const demands = fontDemand(repo, entries, index.mode);
    if (demands.size !== Object.keys(index.faces).length) throw stale();
    const files = new Set(['index.v1.json']);
    for (const entry of lock.faces) {
      const face = entry.face;
      const info = index.faces[face];
      if (info?.charsetSha256 !== demands.get(face).charsetSha256 || info.sourceSha256 !== entry.sha256) throw stale();
      for (const { path, sha256 } of [{ path: info.css, sha256: info.cssSha256 }, ...info.slices]) {
        const asset = join(destination, path);
        if (!managedFonts.test(path) || !existsSync(asset) || sha256 !== hash(readFileSync(asset))) throw stale();
        files.add(path);
      }
    }
    if (walk(destination).some(path => managedFonts.test(path) && !files.has(path))) throw stale();
    return { destination, notices, changes: [], removed: [], stats: index.stats };
  }

  const cache = fontCache(repo);
  mkdirSync(cache, { recursive: true });
  const inputs = lock.faces.map(entry => {
    const path = join(originalFontDir(repo), entry.filename);
    const renamed = entry.webName || entry.staticAxes ? join(cache, entry.face + '-' + entry.sha256 + '-web.otf') : path;
    if (!existsSync(path) || !existsSync(renamed)) {
      throw err(6, 5, path, '', '缺少锁定的字体源文件', '先运行 python tools/fonts/fetch_fonts.py');
    }
    const original = readFileSync(path);
    if (hash(original) !== entry.sha256 || original.length !== entry.bytes) {
      throw err(6, 5, path, '', '字体源文件散列或长度不符', '先运行 python tools/fonts/fetch_fonts.py');
    }
    return { entry, original, source: renamed === path ? original : readFileSync(renamed) };
  });

  const attempts = [];
  for (const mode of [0, 1, 2]) {
    const demands = fontDemand(repo, entries, mode);
    const files = new Map();
    const faces = {};
    try {
      for (const { entry, original, source } of inputs) {
        const { info, out } = await sliceFace(entry, original, source, demands.get(entry.face), cache, mode);
        faces[entry.face] = info;
        for (const [name, data] of out) files.set(name, data);
      }
    } catch (error) {
      attempts.push({ mode, error: error.message });
      if (mode < 2) continue;
      throw err(6, 5, 'fonts', '', 'CONSTITUTION-CONFLICT §4.7 ' + JSON.stringify(attempts), '交作者核对字体切片预算');
    }
    const fontBytes = Object.fromEntries(Object.entries(faces).map(([face, info]) => [face, info.bytes]));
    const firstScreenFontBytes = Object.values(faces).reduce((total, info) => total + (info.firstScreen?.bytes ?? 0), 0);
    attempts.push({ mode, fontBytes, firstScreenFontBytes });
    const stats = { fontBytes, firstScreenFontBytes, fontsBytes: 0, fontFamilies: new Set(lock.faces.map(f => f.family)).size,
      missingGlyphs: Object.fromEntries(Object.entries(faces).map(([face, info]) => [face, info.missing])),
      subsetAttempts: attempts };
    const index = { schema: 'v18/font-index@1', mode, faces, stats };
    const fontFiles = [...files.values()].reduce((sum, bytes) => sum + bytes.length, 0);
    do {
      files.set('index.v1.json', jsonBytes(index));
      const actual = files.get('index.v1.json').length + fontFiles;
      if (actual === stats.fontsBytes) break;
      stats.fontsBytes = actual;
    } while (true);
    if (stats.fontsBytes <= limits.all && firstScreenFontBytes <= limits.first) {
      return { destination, notices, ...planFiles(destination, files, managedFonts), stats };
    }
  }
  throw err(8, 5, 'fonts', '', 'CONSTITUTION-CONFLICT §4.7 ' + JSON.stringify(attempts),
    '交作者核对字体总量与首屏预算');
}

export function planVideos(entries, outDir, check, err) {
  const files = new Map();
  const packages = {};
  let total = 0;
  for (const entry of entries) {
    for (const media of (entry.media ?? []).filter(item => item.isVideo)) {
      const { id } = entry.data;
      const prefix = 'media/' + id + '/';
      const target = prefix + media.value.file;
      if (files.has(target)) continue;
      const video = readFileSync(media.source);
      total += video.length;
      packages[id] = (packages[id] ?? 0) + video.length;
      if (video.length > limits.video || total > limits.video) {
        throw err(6, 5, media.source, '', '视频单件或合计超过 6 MB ' + JSON.stringify(packages), '减小批准视频的体积');
      }
      files.set(target, video);
      files.set(prefix + media.value.captions, readFileSync(media.captions));
    }
  }
  const plan = planFiles(outDir, files, /^media\/[^/]+\/[^/]+\.(mp4|webm|vtt)$/);
  if (check && (plan.changes.length || plan.removed.length)) {
    throw err(10, 7, 'packs/media', '', '视频或字幕已修改', '运行 npm run pack:sync');
  }
  return { ...plan, bytes: [...files.values()].reduce((sum, data) => sum + data.length, 0),
    videoBytes: total, videoPackageBytes: packages };
}
