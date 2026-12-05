import content from '../content.json';

import ties from './a31-public-ties.json';
import { linksFromGraph, uniqueArchiveMatch, withoutDuplicateKeys } from './a31-map-from-ties.mjs';
export { withoutDuplicateKeys };
export const mapLinks = linksFromGraph(ties);

const stories = new Map(content.stories.map(story => [story.id, story]));
export const isAlias = alias => typeof alias === 'string' && /^人物\d{3}$/.test(alias);
export const personHash = alias => `#/people/${encodeURIComponent(alias)}`;
export const eventKey = event => JSON.stringify([event.date ?? null, event.rank, event.title]);
export const storyLink = id => mapLinks.find(link => link.storyId === id);

export function linkedStory(alias, event, records) {
  if (!uniqueArchiveMatch(records, item => item.date === event.date && item.rank === event.rank)) return null;
  const hits = mapLinks.filter(link => alias === link.alias && eventKey(link) === eventKey(event));
  return hits.length === 1 ? stories.get(hits[0].storyId) : null;
}

export function orderEvents(events) {
  return [...events].sort((a, b) =>
    String(a.date || '9999').localeCompare(String(b.date || '9999')) || a.rank - b.rank ||
    a.title.localeCompare(b.title, 'zh-CN'));
}

const changeEvent = 'v11:map-location';
const views = new Map();

function deskSnapshot(entry) {
  const desk = entry.desk;
  if (!desk || !Number.isFinite(desk.scroll) || desk.scroll < 0) return undefined;
  const depth = entry.kind === 'person' ? 2 : entry.kind === 'event' ? 3 : 0;
  return depth && desk.depth === depth ? desk : undefined;
}

export function subscribeMap(listener) {
  window.addEventListener(changeEvent, listener);
  return () => window.removeEventListener(changeEvent, listener);
}

function mapPerson(hash) {
  const match=/^#map\/person\/(\d{3})$/.exec(hash);
  return match ? '人物'+match[1] : null;
}

export function readMapEntry() {
  const entry = history.state?.v11Map;
  const direct = mapPerson(location.hash);
  if (entry?.v !== 1 || typeof entry.key !== 'string' || entry.hash !== location.hash) {
    return direct ? {v:1,kind:'person',alias:direct,key:location.hash,hash:location.hash} : null;
  }
  if (entry.kind === 'directory' && (entry.hash === '#people' || new URLSearchParams(entry.hash.slice(1)).get('space') === 'together' ||
      new URLSearchParams(entry.hash.slice(1)).get('space') === '一起走过')) return entry;
  if (!isAlias(entry.alias) || (entry.hash !== personHash(entry.alias) && direct !== entry.alias)) return null;
  if (entry.kind === 'person' || (entry.kind === 'event' && typeof entry.event === 'string')) return { ...entry, desk: deskSnapshot(entry) };
  return null;
}

export function writeMapEntry(intent, replace = false) {
  const previous = readMapEntry();
  const fromDirect = mapPerson(location.hash) === intent.alias && isAlias(intent.alias);
  const hash = intent.kind === 'directory' ? (intent.fromUnavailable ? '#space=together' : location.hash)
    : fromDirect ? location.hash : personHash(intent.alias);
  const parent = replace ? previous?.parent ?? null : {
    hash: location.hash, key: previous?.key ?? null,
  };
  const entry = {
    v: 1, key: replace && previous ? previous.key : crypto.randomUUID(), hash, parent,
    kind: intent.kind, alias: intent.alias, event: intent.event, tie: intent.tie, fromAsk: intent.fromAsk === true || (replace && previous?.fromAsk === true), highlight: intent.highlight, fromFeatured: intent.fromFeatured === true || (replace && previous?.fromFeatured === true),
  };
  if (replace && previous?.desk) entry.desk = previous.desk;
  else if (intent.kind === 'event' && previous?.kind === 'person' && previous.desk) {
    entry.desk = { ...previous.desk, depth: 3 };
  } else if (intent.kind === 'person' && intent.desk) {
    entry.desk = { depth: 2, scroll: intent.desk.scroll };
  }
  const state = replace ? { ...history.state, v11Map: entry } : { v11Map: entry };
  history[replace ? 'replaceState' : 'pushState'](state, '', hash);
  window.dispatchEvent(new Event(changeEvent));
}

export function hasMapParent(entry) {
  const parent = entry.parent;
  if (!parent || typeof parent.hash !== 'string') return false;
  if (entry.fromAsk && !parent.key && (!parent.hash || parent.hash === '#cover')) return true;
  if (entry.kind === 'event') return parent.hash === entry.hash && typeof parent.key === 'string';
  if (entry.kind !== 'person') return false;
  if (typeof parent.key === 'string') {
    return parent.hash === '#people' || /^#space=/.test(parent.hash) || /^#\/people\//.test(parent.hash);
  }
  const original = new URLSearchParams(parent.hash.slice(1));
  const space = original.get('space');
  if (entry.fromFeatured && (parent.hash === '#people' || space === 'together' || space === '一起走过')) return true;
  return !!storyLink(original.get('story'));
}

export function leaveMapEntry(hash, intent) {
  const { v11Map, ...state } = history.state ?? {};
  history.replaceState(state, '', hash);
  if (intent) writeMapEntry(intent, true);
  else window.dispatchEvent(new Event(changeEvent));
}

function snapshotKey(key, hash) {
  return `v11:map-view:1:${key}:${hash}`;
}

export function readMapView(entry) {
  const key = entry?.key;
  if (!key) return {};
  try {
    const storageKey = snapshotKey(key, entry.hash);
    const value = views.get(storageKey) ?? JSON.parse(sessionStorage.getItem(storageKey));
    if (!value || typeof value !== 'object') return {};
    const { query, group, theme, level, year, page, spatial, scroll, focus, selectedTie, panelScroll } = value;
    return {
      query: typeof query === 'string' ? query.slice(0, 160) : '',
      group: typeof group === 'string' ? group : '',
      theme: typeof theme === 'string' ? theme : '',
      level: typeof level === 'string' ? level : '',
      year: typeof year === 'string' ? year : '',
      page: Number.isSafeInteger(page) && page >= 0 ? page : null,
      spatial: spatial !== false,
      scroll: Number.isFinite(scroll) && scroll >= 0 ? scroll : 0,
      focus: typeof focus === 'string' ? focus : '',
    selectedTie: typeof selectedTie === 'string' ? selectedTie.slice(0, 240) : '',
    panelScroll: Number.isFinite(panelScroll) && panelScroll >= 0 ? panelScroll : null,
    };
  } catch { return {}; }
}

export function saveMapView(entry, view) {
  const key = snapshotKey(entry.key, entry.hash);
  views.delete(key);
  views.set(key, view);
  if (views.size > 100) views.delete(views.keys().next().value);
  try { sessionStorage.setItem(key, JSON.stringify(view)); }
  catch { /* The route still works when storage is unavailable. */ }
}
