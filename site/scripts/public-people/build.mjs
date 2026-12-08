import { mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { projectPerson, projectIndex, sameKeys } from './whitelist.mjs';
import { buildRelations, checkRelations } from './relations.mjs';
import { buildLexicon, loadPrivatePeople, scanDist } from './scan.mjs';

const json = value => JSON.stringify(value) + '\n';

// Writes the public person files, index.json and the relation graph into <dist>/people.
export function writePublicPeople(srcPeopleDir, distDir) {
  const out = join(distDir, 'people');
  mkdirSync(out, { recursive: true });
  const files = readdirSync(srcPeopleDir).filter(name => /^人物\d+\.json$/u.test(name)).sort();
  const publicPeople = [];
  for (const name of files) {
    const person = projectPerson(JSON.parse(readFileSync(join(srcPeopleDir, name), 'utf8')));
    publicPeople.push(person);
    writeFileSync(join(out, name), json(person));
  }
  const index = JSON.parse(readFileSync(join(srcPeopleDir, 'index.json'), 'utf8'));
  writeFileSync(join(out, 'index.json'), json(projectIndex(index, publicPeople)));
  const graph = buildRelations(publicPeople);
  const check = checkRelations(graph, publicPeople);
  if (check.problems.length) throw new Error('relation graph self-check failed: ' + check.problems.slice(0, 3).join('; '));
  writeFileSync(join(out, 'circles.json'), json(graph));
  return { people: publicPeople.length, keysOk: publicPeople.every(person => sameKeys(person)), relations: graph.counts };
}

export function filterAndScan(srcPeopleDir, distDir) {
  const written = writePublicPeople(srcPeopleDir, distDir);
  const scan = scanDist(buildLexicon(loadPrivatePeople(srcPeopleDir)), distDir);
  return { written, scan };
}
