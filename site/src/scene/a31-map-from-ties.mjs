export function linksFromGraph(graph) {
  const nodes = new Map(graph.nodes.map(node => [node.id, node]));
  return graph.edges.filter(edge => edge.kind === 'event_story').flatMap(edge => {
    const event = nodes.get(edge.from);
    const story = nodes.get(edge.to);
    const owners = graph.edges.filter(owner => owner.kind === 'person_event' && owner.to === edge.from);
    const person = owners.length === 1 ? nodes.get(owners[0].from) : null;
    if (event?.kind !== 'event' || story?.kind !== 'story' || person?.kind !== 'person') return [];
    return [{ alias: person.label, date: event.date, rank: event.rank, title: event.label, storyId: story.id.slice('story:'.length) }];
  });
}

export function uniqueArchiveMatch(records, selector) {
  const matches = records.filter(selector);
  return matches.length === 1 ? matches[0] : null;
}

export function withoutDuplicateKeys(records, keyOf) {
  const groups = new Map();
  for (const record of records) {
    const key = keyOf(record);
    groups.set(key, groups.has(key) ? null : record);
  }
  return [...groups.values()].filter(Boolean);
}
