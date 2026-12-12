// Private-fragment scan. The lexicon is derived from the private person files at build time (never hand-written),
// lives only in memory, and is never printed or written. Reports carry counts and file paths only.
import { existsSync, readFileSync, readdirSync, statSync } from 'node:fs';
import { join, extname, relative, sep } from 'node:path';
import { BASIS_LICENSE_FILE, BASIS_LICENSE_LETTER_OFFSETS, BASIS_LICENSE_OFFSET, DATE_MONTH, EXEMPT_LETTER_GRAMS,
  approvedRanges, verifyBasisLicense } from './exempt.mjs';

export const WINDOW = 6;            // minimum fragment length, in characters
export const EN_LETTERS = 12;       // English rule A: this many consecutive letters
export const EN_WORDS = 12;         // English rule B: this many consecutive words
const MIN_HAN = 2;                  // a window must hold this many Han characters to count (keeps minified code out)
const TEXT_EXT = new Set(['.html', '.js', '.mjs', '.css', '.json', '.txt', '.svg', '.xml', '.map', '.md', '.webmanifest']);
const HAN = /\p{Script=Han}/u;
const KEEP = /[\p{L}\p{N}\p{M}]/u;

const FIELDS = ['title', 'before', 'what', 'outcome'];
const hanCount = text => { let n = 0; for (const ch of text) if (HAN.test(ch)) n++; return n; };

// Letters and digits only, NFC: punctuation and spacing differences cannot hide a fragment.
export function stream(text) {
  const out = [];
  for (const ch of text.normalize('NFC')) if (KEEP.test(ch)) out.push(ch);
  return out;
}

function* windows(chars) {
  for (let i = 0; i + WINDOW <= chars.length; i++) {
    const w = chars.slice(i, i + WINDOW).join('');
    if (hanCount(w) >= MIN_HAN) yield w;
  }
}

// English rules A and B (the 6-character Han rule above is untouched).
// Normalisation: NFKC (full-width and compatibility forms fold to ASCII), zero-width characters and soft hyphens removed
// (they cannot split a word), NFD with combining marks dropped (accents cannot hide a letter), lower-case, literal \n \r \t
// escapes read as whitespace, and the HTML entities &nbsp; &amp; &quot; &apos; &lt; &gt; read as what they mean.
// Letters are a-z after that. A letter run ends at the first non-letter (digit, "_", "/", "<", Han, any other character).
//   Rule A: every 12-letter window inside a letter run of at least 12 letters. Case never matters.
// Words are maximal letter runs. Two words are consecutive only when the gap between them holds nothing but whitespace and
// the punctuation . , ; : ! ? ' " ( ) - or typographic quotes and dashes. A Han character, digit, tag or any other symbol
// breaks the sequence, and fields are never joined to each other.
//   Rule B: every window of 12 consecutive words, compared as lower-case words joined by single spaces.
// Both are counted once per window occurrence, like the Han windows. Not covered: text deliberately split by markup,
// string concatenation in code, or character substitution beyond NFKC.
const INVISIBLE = /[­​-‏⁠﻿]/g;
const NAMED = { nbsp: ' ', amp: '&', quot: '"', apos: "'", lt: '<', gt: '>' };
const GAP = /^[\s.,;:!?'"()\-‘’“”–—]*$/u;

export function englishText(text) {
  return text.normalize('NFKC').replace(INVISIBLE, '')
    .replace(/&(nbsp|amp|quot|apos|lt|gt);/gi, (_, name) => NAMED[name.toLowerCase()])
    .replace(/\\[nrt]/g, ' ').normalize('NFD').replace(/\p{M}/gu, '').toLowerCase();
}

function* letterWindows(normalized) {
  for (const run of normalized.matchAll(/[a-z]{12,}/g)) {
    for (let i = 0; i + EN_LETTERS <= run[0].length; i++) yield [run[0].slice(i, i + EN_LETTERS), run.index + i];
  }
}

function* wordWindows(text) {
  const norm = englishText(text);
  let current = [];
  let end = 0;
  const flush = function* () {
    for (let i = 0; i + EN_WORDS <= current.length; i++) yield current.slice(i, i + EN_WORDS).join(' ');
  };
  for (const m of norm.matchAll(/[a-z]+/g)) {
    if (current.length && !GAP.test(norm.slice(end, m.index))) { yield* flush(); current = []; }
    current.push(m[0]);
    end = m.index + m[0].length;
  }
  yield* flush();
}

export function lexiconFields(person) {
  const texts = [person.intro, person.span];
  for (const event of person.events ?? []) for (const key of FIELDS) texts.push(event[key]);
  return texts.filter(text => typeof text === 'string' && text);
}

export function buildLexicon(people) {
  const grams = new Set();
  const spans = new Set();
  const letters = new Set();
  const words = new Set();
  for (const person of people) {
    for (const text of lexiconFields(person)) {
      for (const w of windows(stream(text))) grams.add(w);
      for (const [w] of letterWindows(englishText(text))) if (!EXEMPT_LETTER_GRAMS.has(w)) letters.add(w);
      for (const w of wordWindows(text)) words.add(w);
    }
    if (typeof person.span === 'string' && [...person.span].length >= WINDOW && !DATE_MONTH.test(person.span)) spans.add(person.span.normalize('NFC'));
  }
  return { grams, spans, letters, words, size: grams.size + spans.size, englishSize: letters.size + words.size };
}

const ESC = /\\(?:u\{([0-9a-fA-F]+)\}|u([0-9a-fA-F]{4})|x([0-9a-fA-F]{2}))/g;
const ENT = /&#(?:x([0-9a-fA-F]+)|(\d+));/g;
export function decodeText(raw, ext) {
  let text = raw;
  if (ext === '.json') {
    try {
      const parts = [];
      const walk = value => {
        if (typeof value === 'string') parts.push(value);
        else if (Array.isArray(value)) value.forEach(walk);
        else if (value && typeof value === 'object') for (const [k, v] of Object.entries(value)) { parts.push(k); walk(v); }
      };
      walk(JSON.parse(raw));
      return parts.join('\n');
    } catch { /* fall through to the raw text */ }
  }
  text = text.replace(ESC, (_, a, b, c) => String.fromCodePoint(parseInt(a ?? b ?? c, 16)));
  if (ext === '.html') text = text.replace(ENT, (_, h, d) => String.fromCodePoint(h ? parseInt(h, 16) : Number(d)));
  return text;
}

function scanLegacy(lexicon, text, approve, onHit) {
  const nfc = text.normalize('NFC');
  const ranges = approve ? approvedRanges(nfc) : [];
  const chars = [];
  const offs = [];
  let at = 0;
  for (const ch of nfc) { if (KEEP.test(ch)) { chars.push(ch); offs.push(at); } at += ch.length; }
  let hits = 0;
  let approved = 0;
  for (let i = 0; i + WINDOW <= chars.length; i++) {
    const w = chars.slice(i, i + WINDOW).join('');
    if (hanCount(w) < MIN_HAN || !lexicon.grams.has(w)) continue;
    const first = offs[i];
    const last = offs[i + WINDOW - 1];
    // an author-approved sentence silences only the windows lying wholly inside it
    if (ranges.some(([from, to]) => first >= from && last < to)) approved++;
    else {
      hits++;
      onHit?.('han', w);
    }
  }
  for (const span of lexicon.spans) {
    const first = nfc.indexOf(span);
    if (first < 0) continue;
    hits++; // Historical ceiling counts a whole span once per file.
    if (onHit) {
      for (let pos = first; pos >= 0; pos = nfc.indexOf(span, pos + 1)) onHit('span', span);
    }
  }
  return { hits, approved };
}

// legacy = Han 6-character windows plus whole spans (rule unchanged); letters = rule A; words = rule B.
// approve = false for people/ outputs: an author-approved sentence never excuses anything there.
function scanWithLicense(lexicon, text, approve, onHit, licenseRange) {
  const { hits: legacy, approved } = scanLegacy(lexicon, text, approve, onHit);
  let letters = 0;
  let words = 0;
  let licenseLetterHits = 0;
  for (const [w, pos] of letterWindows(englishText(text))) if (lexicon.letters?.has(w)) {
    if (licenseRange && pos + EN_LETTERS <= licenseRange.end && BASIS_LICENSE_LETTER_OFFSETS.has(pos - licenseRange.start)) {
      licenseLetterHits++;
      continue;
    }
    letters++;
    onHit?.('letters', w);
  }
  for (const w of wordWindows(text)) if (lexicon.words?.has(w)) {
    words++;
    onHit?.('words', w);
  }
  return { legacy, letters, words, approved, total: legacy + letters + words, licenseLetterHits };
}

export function scanDetail(lexicon, text, approve = true, onHit) {
  const { legacy, letters, words, approved, total } = scanWithLicense(lexicon, text, approve, onHit);
  return { legacy, letters, words, approved, total };
}

export function scanText(lexicon, text) { return scanDetail(lexicon, text).total; }

function* walkFiles(dir) {
  for (const name of readdirSync(dir)) {
    const path = join(dir, name);
    if (statSync(path).isDirectory()) yield* walkFiles(path);
    else yield path;
  }
}

export function scanDist(lexicon, dist, onHit) {
  const notice = join(dist, BASIS_LICENSE_FILE);
  const hasBasis = ['js', 'wasm'].some(ext => existsSync(join(dist, `v18/study-blender/basis/basis_transcoder.${ext}`)));
  const noticeBytes = hasBasis && existsSync(notice) ? readFileSync(notice) : null;
  const license = hasBasis ? verifyBasisLicense(noticeBytes ?? Buffer.alloc(0)) : null;
  const files = [];
  const sum = { legacy: 0, letters: 0, words: 0 };
  let approvedWindows = 0;
  let licenseLetterHits = 0;
  let scanned = 0;
  let skipped = 0;
  for (const path of walkFiles(dist)) {
    const ext = extname(path).toLowerCase();
    const rel = relative(dist, path).replaceAll(sep, '/');
    const isNotice = rel === BASIS_LICENSE_FILE;
    const raw = isNotice && noticeBytes ? noticeBytes : (license || TEXT_EXT.has(ext)) ? readFileSync(path) : null;
    if (license && !isNotice && raw.includes(license)) {
      throw new Error(`[public-people] duplicate Basis v1.50.0 LICENSE outside approved notice`);
    }
    if (!TEXT_EXT.has(ext)) { skipped++; continue; }
    scanned++;
    const record = onHit && ((rule, fragment) => onHit(rel, rule, fragment));
    const text = decodeText(raw.toString('utf8'), ext);
    let licenseRange;
    if (license && isNotice) {
      const before = englishText(decodeText(raw.subarray(0, BASIS_LICENSE_OFFSET).toString('utf8'), ext));
      const inside = englishText(decodeText(license.toString('utf8'), ext));
      if (!englishText(text).startsWith(before + inside)) throw new Error('[public-people] cannot locate the Basis license in scan text');
      licenseRange = { start: before.length, end: before.length + inside.length };
    }
    const d = scanWithLicense(lexicon, text, !rel.startsWith('people/'), record, licenseRange);
    sum.legacy += d.legacy; sum.letters += d.letters; sum.words += d.words; approvedWindows += d.approved;
    licenseLetterHits += d.licenseLetterHits;
    if (d.total) files.push({ file: rel, hits: d.total, legacy: d.legacy, letters: d.letters, words: d.words });
  }
  return {
    scanned, skippedBinary: skipped, lexiconSize: lexicon.size, englishSize: lexicon.englishSize ?? 0, window: WINDOW,
    englishLetters: EN_LETTERS, englishWords: EN_WORDS, files, approvedWindows, licenseLetterHits,
    legacyHits: sum.legacy, letterHits: sum.letters, wordHits: sum.words, totalHits: sum.legacy + sum.letters + sum.words,
  };
}

export function loadPrivatePeople(peopleDir) {
  return readdirSync(peopleDir).filter(name => /^人物\d+\.json$/u.test(name))
    .map(name => JSON.parse(readFileSync(join(peopleDir, name), 'utf8')));
}
