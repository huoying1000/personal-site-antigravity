// Usage: node scripts/public-people-evidence.mjs <dist> <out.json>
// Writes counts and verdicts only (no private text, no lexicon).
import { cpSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync, mkdirSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { PUBLIC_KEYS, sameKeys } from './public-people/whitelist.mjs';
import { lineProblems } from './public-people/relation-line.mjs';
import { checkRelations } from './public-people/relations.mjs';
import { buildLexicon, loadPrivatePeople, scanDist, stream } from './public-people/scan.mjs';

const [dist, out] = process.argv.slice(2).map(p => resolve(p));
const peopleSrc = new URL('../public/people', import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1');
const read = path => JSON.parse(readFileSync(path, 'utf8'));
const peopleDir = join(dist, 'people');
const personFiles = readdirSync(peopleDir).filter(n => /^人物\d+\.json$/u.test(n));
const people = personFiles.map(n => read(join(peopleDir, n)));
const index = read(join(peopleDir, 'index.json'));
const graph = read(join(peopleDir, 'circles.json'));

const privatePeople = loadPrivatePeople(peopleSrc);
const lexicon = buildLexicon(privatePeople);

const lines = people.map(p => lineProblems(p.relation_line));
const peopleOnly = mkdtempSync(join(tmpdir(), 'pp-ev-'));
cpSync(peopleDir, join(peopleOnly, 'people'), { recursive: true });
const clean = scanDist(lexicon, peopleOnly);

// counter-example: plant one private fragment (taken at run time, never printed) into a temp copy
const sample = privatePeople[0].events.find(e => stream(e.what).length >= 12);
const fragment = stream(sample.what).slice(0, 8).join('');
const planted = join(peopleOnly, 'people', personFiles[0]);
const doc = read(planted);
doc.relation_line = doc.relation_line + fragment;
writeFileSync(planted, JSON.stringify(doc));
const dirty = scanDist(lexicon, peopleOnly);
rmSync(peopleOnly, { recursive: true, force: true });

const whole = scanDist(lexicon, dist);
const rel = checkRelations(graph, people);
const circleDegree = new Map();
for (const e of graph.edges.filter(e => e.kind === 'circle')) for (const id of [e.from, e.to]) circleDegree.set(id, (circleDegree.get(id) ?? 0) + 1);
const evidence = {
  check: 'public-people-evidence',
  keys: { required: PUBLIC_KEYS, personFiles: personFiles.length, allExact: people.every(p => sameKeys(p)), indexRows: index.people.length,
    indexAllExact: index.people.every(p => sameKeys(p)), indexTopLevel: Object.keys(index),
    themesAllStringArrays: people.every(p => Array.isArray(p.themes) && p.themes.every(t => typeof t === 'string')) },
  relationLine: { total: lines.length, compliant: lines.filter(l => !l.length).length, maxChars: Math.max(...people.map(p => [...p.relation_line].length)),
    distinct: new Set(people.map(p => p.relation_line)).size },
  lexicon: { fragments: lexicon.size, window: 6, source: 'derived at build time from events.title/before/what/outcome, intro, span' },
  scanPeopleArtifacts: { files: clean.scanned, hits: clean.totalHits },
  counterExample: { plantedFragmentChars: [...fragment].length, hits: dirty.totalHits, files: dirty.files.map(f => f.file), verdict: dirty.totalHits > 0 ? 'FAIL as required' : 'NOT CAUGHT' },
  scanWholeDist: { files: whole.scanned, totalHits: whole.totalHits, filesWithHits: whole.files.map(f => ({ file: f.file, hits: f.hits })) },
  relations: { ...graph.counts, rings: graph.rings, selfCheckProblems: rel.problems.length, authorEdges: rel.authorEdges,
    peopleWithNoCircle: people.length - circleDegree.size },
};
mkdirSync(dirname(out), { recursive: true });
writeFileSync(out, JSON.stringify(evidence, null, 2) + '\n');
console.log(JSON.stringify({ keys: evidence.keys.allExact && evidence.keys.indexAllExact, lines: evidence.relationLine, clean: clean.totalHits, counter: dirty.totalHits, whole: whole.totalHits, relations: evidence.relations.circle, noCircle: evidence.relations.peopleWithNoCircle }));
