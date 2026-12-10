import { SPACES } from '../space-routes.js';

// Shared with the inline bootstrap. Keep this function self-contained.
export function realmScreen(hash, search) {
  if (new URLSearchParams(search).get('ask') === '1') return null;
  if (/^#\/?(?:study\/)?now$/.test(hash)) return 'now';
  if (!hash || hash === '#cover' || /^#\/?(?:study)?$/.test(hash)) return 'study';
  if (/^#\/?conservatory$/.test(hash)) return 'conservatory';
  if (/^#\/?(?:archive(?:\/wall)?|people)$/.test(hash)) return 'archive';
  if (/^#\/?magazine$/.test(hash)) return 'magazine';
  return null;
}

export const realmIds = { study: 'I-01', now: 'I-01', conservatory: 'I-08', archive: 'I-04', magazine: 'I-11' };

const contracts = [
  ['I-01', 'study', 'study-objects', [/^$|^#(?:cover|\/?(?:study(?:\/now)?|now)|\/?)$/, /^#\/\?.*$/]],
  ['I-02', 'study', 'reader-article', [/^#story=(?<id>P\d{3})(?:&.*)?$/]],
  ['I-03', 'study', 'shelf-list', [/^#\/?shelf(?:\/(?:(?:bay\/(?<space>[^/?#]+))|(?<id>[^/?#]+)))?$/, /^#\/?spaces$/, /^#space=(?<space>[^&#]+)(?:&.*)?$/]],
  ['I-04', 'archive', 'wall-list', [/^#\/?(?:archive(?:\/wall)?|people)$/]],
  ['I-05', 'archive', 'catalog-drawers', [/^#\/?archive\/catalog\/year\/(?<id>\d{4})$/, /^#\/?archive\/catalog\/label\/(?<id>[^/?#]+)$/]],
  ['I-06', 'archive', 'dossier', [/^#\/?people\/(?<alias>[^/?#]+)(?:[/?].*)?$/, /^#\/?map\/person\/(?<number>\d{3})$/]],
  ['I-07', 'archive', 'vitrine-list', [/^#\/?vitrine(?:\/(?<id>[^/?#]+))?$/]],
  ['I-08', 'conservatory', 'lighttable-program', [/^#\/?conservatory$/, /^#\/?lighttable(?:\/(?<id>[^/?#]+))?$/]],
  ['I-09a', 'conservatory', 'ephemera-list', [/^#\/?ephemera$/]],
  ['I-09b', 'archive', 'timeline-months', [/^#\/?timeline(?:\/(?<id>\d{4}-\d{2}))?$/]],
  ['I-10', 'conservatory', 'postbox-form', [/^#\/?postbox$/]],
  ['I-11', 'global', 'magazine-index', [/^#\/?(?:fragments|magazine)$/, /^#\/?content(?:\/(?<id>[^/?#]+))?$/]],
];

export const routeContracts = contracts.map(([id, realm, domEntry, routes]) => ({ id, realm, domEntry, routes }));

function decode(value) {
  try { return decodeURIComponent(value); } catch { return null; }
}

export function resolveV18Route(hash, search = '') {
  const ask = new URLSearchParams(search).get('ask') === '1' ||
    (hash.startsWith('#/?') && new URLSearchParams(hash.slice(3)).get('ask') === '1');
  for (const contract of routeContracts) {
    const match = contract.routes.map(route => route.exec(hash)).find(Boolean);
    if (!match || (hash.startsWith('#/?') && !ask)) continue;
    const {id, alias, number, space} = match.groups ?? {};
    const spaceName = space && decode(space.replaceAll('+', ' '));
    const bay = spaceName && SPACES.find(item => item.id === spaceName || item.name === spaceName);
    const target = number ? '人物' + number : alias ? decode(alias) : bay?.id ?? (id ? decode(id) : null);
    const screen = realmScreen(hash, search);
    const via = ask && contract.id === 'I-01' ? 'ask' : screen ?? contract.domEntry;
    const realm = screen === 'now' ? 'global' : contract.realm;
    const pose = contract.realm + '.overview';
    return { realm, iface: contract.id, focusKey: screen ?? contract.domEntry,
      route: hash, pose, via, screen, target,
      mode: /^#\/?fragments$/.test(hash) ? 'scattered' : undefined };
  }
  return null;
}
