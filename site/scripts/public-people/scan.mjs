// Private-fragment scan. The lexicon is derived from the private person files at build time (never hand-written),
// lives only in memory, and is never printed or written. Reports carry counts and file paths only.
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { join, extname, relative, sep } from 'node:path';

export const WINDOW = 6;            // minimum fragment length, in characters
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

export function lexiconFields(person) {
  const texts = [person.intro, person.span];
  for (const event of person.events ?? []) for (const key of FIELDS) texts.push(event[key]);
  return texts.filter(text => typeof text === 'string' && text);
}

export function buildLexicon(people) {
  const grams = new Set();
  const spans = new Set();
  for (const person of people) {
    for (const text of lexiconFields(person)) for (const w of windows(stream(text))) grams.add(w);
    if (typeof person.span === 'string' && [...person.span].length >= WINDOW) spans.add(person.span.normalize('NFC'));
  }
  return { grams, spans, size: grams.size + spans.size };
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

export function scanText(lexicon, text) {
  let hits = 0;
  const chars = stream(text);
  for (const w of windows(chars)) if (lexicon.grams.has(w)) hits++;
  const normalised = text.normalize('NFC');
  for (const span of lexicon.spans) if (normalised.includes(span)) hits++;
  return hits;
}

function* walkFiles(dir) {
  for (const name of readdirSync(dir)) {
    const path = join(dir, name);
    if (statSync(path).isDirectory()) yield* walkFiles(path);
    else yield path;
  }
}

export function scanDist(lexicon, dist) {
  const files = [];
  let scanned = 0;
  let skipped = 0;
  for (const path of walkFiles(dist)) {
    const ext = extname(path).toLowerCase();
    if (!TEXT_EXT.has(ext)) { skipped++; continue; }
    scanned++;
    const hits = scanText(lexicon, decodeText(readFileSync(path, 'utf8'), ext));
    if (hits) files.push({ file: relative(dist, path).replaceAll(sep, '/'), hits });
  }
  return { scanned, skippedBinary: skipped, lexiconSize: lexicon.size, window: WINDOW, files, totalHits: files.reduce((n, f) => n + f.hits, 0) };
}

export function loadPrivatePeople(peopleDir) {
  return readdirSync(peopleDir).filter(name => /^人物\d+\.json$/u.test(name))
    .map(name => JSON.parse(readFileSync(join(peopleDir, name), 'utf8')));
}
