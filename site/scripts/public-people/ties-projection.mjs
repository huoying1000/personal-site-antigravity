// Public copy of the author's public-ties graph (src/scene/a31-public-ties.json is protected and stays as it is).
// The bundle imports a projection of it: person nodes carry only alias-derived structure, and every event node and
// every edge that touches an event is dropped, so no event title, date or rank (all derived from a person's events) ships.
const PERSON_NODE_KEYS = ['id', 'kind', 'label', 'href'];

export function projectTies(graph) {
  const events = new Set(graph.nodes.filter(node => node.kind === 'event').map(node => node.id));
  const nodes = graph.nodes.filter(node => node.kind !== 'event').map(node =>
    node.kind === 'person' ? Object.fromEntries(PERSON_NODE_KEYS.map(key => [key, node[key]])) : node);
  const edges = graph.edges.filter(edge => !events.has(edge.from) && !events.has(edge.to)
    && edge.kind !== 'person_event' && edge.kind !== 'event_story');
  return { ...graph, nodes, edges };
}

export function tiesProblems(graph) {
  const problems = [];
  if (graph.nodes.some(node => node.kind === 'event' || 'date' in node || 'rank' in node || 'precision' in node)) problems.push('event-node');
  if (graph.edges.some(edge => ['person_event', 'event_story'].includes(edge.kind) || /^event:/u.test(edge.from + edge.to))) problems.push('event-edge');
  if (graph.nodes.some(node => node.kind === 'person' && Object.keys(node).some(key => !PERSON_NODE_KEYS.includes(key) && key !== 'ring'))) problems.push('person-node-field');
  return problems;
}
