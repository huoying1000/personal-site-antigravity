// Relation data in the existing public-ties contract (a31-public-ties.json: { schema, release, nodes, edges }).
// Every person connects to the author. Two people also share a coarse circle line only when they have the same label
// and at least two different theme names in common. Nobody gets a new public field; this is a separate file.
import { PUBLIC_KEYS } from './whitelist.mjs';

const href = alias => '#/people/' + encodeURIComponent(alias);

export function buildRelations(publicPeople) {
  const nodes = [{ id: 'author', kind: 'author', label: '我', href: '#cover' }];
  const edges = [];
  for (const person of publicPeople) {
    nodes.push({ id: 'person:' + person.alias, kind: 'person', label: person.alias, href: href(person.alias),
      ring: { kind: person.kind, label: person.label } });
    edges.push({ id: `public_exchange:author>person:${person.alias}`, kind: 'public_exchange', from: 'author',
      to: 'person:' + person.alias, label: `有已公开的${person.label}记录`, category: person.label });
  }
  let circle = 0;
  for (let i = 0; i < publicPeople.length; i++) {
    for (let j = i + 1; j < publicPeople.length; j++) {
      const a = publicPeople[i];
      const b = publicPeople[j];
      if (a.label !== b.label) continue;
      const shared = a.themes.filter(name => b.themes.includes(name)).length;
      if (shared < 2) continue;
      circle++;
      edges.push({ id: `circle:person:${a.alias}>person:${b.alias}`, kind: 'circle', from: 'person:' + a.alias,
        to: 'person:' + b.alias, label: '同一圈层', category: a.label });
    }
  }
  const rings = new Map();
  for (const person of publicPeople) {
    const key = person.kind + '/' + person.label;
    rings.set(key, (rings.get(key) ?? 0) + 1);
  }
  return {
    schema: 1,
    release: 'V18-20.0',
    nodes,
    edges,
    rings: [...rings].sort(([a], [b]) => (a < b ? -1 : 1)).map(([key, count]) => {
      const [kind, label] = key.split('/');
      return { kind, label, count };
    }),
    counts: { people: publicPeople.length, public_exchange: publicPeople.length, circle },
  };
}

export function checkRelations(graph, publicPeople) {
  const problems = [];
  const aliases = new Set(publicPeople.map(person => person.alias));
  const linked = new Set(graph.edges.filter(edge => edge.kind === 'public_exchange' && edge.from === 'author').map(edge => edge.to));
  for (const alias of aliases) if (!linked.has('person:' + alias)) problems.push('no author line: ' + alias);
  if (linked.size !== aliases.size) problems.push('author line count mismatch');
  const byAlias = new Map(publicPeople.map(person => [person.alias, person]));
  const circles = graph.edges.filter(edge => edge.kind === 'circle');
  const seen = new Set();
  for (const edge of circles) {
    const a = byAlias.get(edge.from.slice('person:'.length));
    const b = byAlias.get(edge.to.slice('person:'.length));
    if (!a || !b || a.label !== b.label || a.themes.filter(name => b.themes.includes(name)).length < 2) problems.push('invalid circle: ' + edge.id);
    seen.add(`${edge.from}>${edge.to}`);
  }
  // completeness: every qualifying pair is present
  let expected = 0;
  for (let i = 0; i < publicPeople.length; i++) for (let j = i + 1; j < publicPeople.length; j++) {
    const a = publicPeople[i];
    const b = publicPeople[j];
    if (a.label === b.label && a.themes.filter(name => b.themes.includes(name)).length >= 2) expected++;
  }
  if (expected !== circles.length) problems.push(`circle count ${circles.length} != expected ${expected}`);
  if (seen.size !== circles.length) problems.push('duplicate circle');
  for (const edge of graph.edges) if (edge.kind !== 'public_exchange' && edge.kind !== 'circle') problems.push('unexpected edge kind');
  // outer ring people with no qualifying partner are linked to the author only
  return { problems, circleEdges: circles.length, authorEdges: linked.size };
}

export { PUBLIC_KEYS };
