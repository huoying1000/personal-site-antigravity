import { draftRelationLine, lineProblems } from './relation-line.mjs';

export const PUBLIC_KEYS = ['alias', 'display', 'label', 'kind', 'themes', 'relation_line'];

// Only these private fields are ever read to build a public person; everything else is dropped by construction.
export function projectPerson(person) {
  const { alias, display, label, kind } = person;
  // Theme NAMES only, in a fixed (code point) order, so neither counts nor ranking can be read back from the array.
  const themes = [...new Set((person.themes ?? []).map(theme => theme.name))].sort();
  const relation_line = draftRelationLine({ alias, label, themes });
  const problems = lineProblems(relation_line);
  if (problems.length) throw new Error(`relation_line self-check failed for ${alias}: ${problems.join(',')}`);
  return { alias, display, label, kind, themes, relation_line };
}

export function sameKeys(value, keys = PUBLIC_KEYS) {
  const actual = Object.keys(value);
  return actual.length === keys.length && keys.every(key => actual.includes(key));
}

// index.json: same public keys per person (kind/themes/relation_line come from the person file), no total/span/levels/major/top.
export function projectIndex(index, publicPeople) {
  const byAlias = new Map(publicPeople.map(person => [person.alias, person]));
  return {
    schema: index.schema,
    count: index.people.length,
    people: index.people.map(row => {
      const person = byAlias.get(row.alias);
      if (!person) throw new Error('index row without person file: ' + row.alias);
      return person;
    }),
  };
}
