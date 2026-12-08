// Synthetic fixtures only: no private text appears in this file.
import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, mkdirSync, readFileSync, writeFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { projectPerson, projectIndex, sameKeys, PUBLIC_KEYS } from './public-people/whitelist.mjs';
import { draftRelationLine, lineProblems } from './public-people/relation-line.mjs';
import { buildRelations, checkRelations } from './public-people/relations.mjs';
import { buildLexicon, scanDist, scanText, scanDetail } from './public-people/scan.mjs';
import { writePublicPeople } from './public-people/build.mjs';
import { projectTies, tiesProblems } from './public-people/ties-projection.mjs';
import { AUTHOR_APPROVED, verifyApprovals } from './public-people/exempt.mjs';

const person = (n, label, names, extra = {}) => ({
  alias: '人物' + String(n).padStart(3, '0'), display: '人物' + n, label, kind: '个人',
  intro: '这是一段只属于测试夹具的虚构简介内容', total: 9, span: '2020-01 至 2021-02', levels: { S: 1, A: 2, B: 3, C: 3 },
  themes: names.map((name, i) => ({ name, n: 9 - i })), major_count: 2,
  events: [{ date: '2020-01-02', rank: 1, level: 'S', major: true, title: '虚构夹具事件标题甲乙丙丁', before: '虚构夹具之前发生的情况说明文字',
    what: '虚构夹具里的事情经过说明文字内容', outcome: '虚构夹具的结果说明文字内容', themes: names.slice(0, 1) }],
  ...extra,
});

test('whitelist keeps exactly the six keys and only theme names', () => {
  const out = projectPerson(person(1, '学习与协作', ['学业与课程', '课程项目', '其他']));
  assert.deepEqual(Object.keys(out), PUBLIC_KEYS);
  assert.ok(sameKeys(out));
  assert.ok(out.themes.every(name => typeof name === 'string'));
  for (const gone of ['intro', 'total', 'span', 'levels', 'major_count', 'events']) assert.ok(!(gone in out));
});

test('theme order cannot leak counts', () => {
  const a = projectPerson(person(1, '日常交流', ['乙', '甲', '丙']));
  const b = projectPerson({ ...person(1, '日常交流', ['丙', '乙', '甲']) });
  assert.deepEqual(a.themes, b.themes);
});

test('relation_line self-check: length, forbidden words, digits', () => {
  assert.deepEqual(lineProblems('并肩学习，常聊到课程项目'), []);
  assert.ok(lineProblems('一二三四五六七八九十一二三四五六七八九十一').includes('too-long'));
  assert.ok(lineProblems('聊过3次').includes('digit'));
  assert.ok(lineProblems('他们吵架了').some(p => p.startsWith('forbidden')));
  for (const names of [['社团与学生组织', '网友与社群'], ['AI 与工具'], ['其他'], []]) {
    for (const label of ['学习与协作', '日常交流', '社群交流']) {
      const line = draftRelationLine({ label, themes: names });
      assert.deepEqual(lineProblems(line), [], line);
    }
  }
});

test('relation graph: author line for all, circle only for same label with two shared themes', () => {
  const people = [
    projectPerson(person(1, '学习与协作', ['甲类', '乙类', '丙类'])),
    projectPerson(person(2, '学习与协作', ['甲类', '乙类'])),
    projectPerson(person(3, '学习与协作', ['甲类', '丁类'])),
    projectPerson(person(4, '日常交流', ['甲类', '乙类'])),
  ];
  const graph = buildRelations(people);
  assert.equal(graph.edges.filter(edge => edge.kind === 'public_exchange').length, 4);
  const circles = graph.edges.filter(edge => edge.kind === 'circle');
  assert.deepEqual(circles.map(edge => edge.id), ['circle:person:人物001>person:人物002']);
  assert.deepEqual(checkRelations(graph, people).problems, []);
  const broken = { ...graph, edges: graph.edges.filter(edge => edge.to !== 'person:人物003') };
  assert.ok(checkRelations(broken, people).problems.length);
});

test('scan fails on a planted fragment and passes on a clean tree; report carries counts only', () => {
  const source = person(1, '学习与协作', ['甲类', '乙类']);
  const root = mkdtempSync(join(tmpdir(), 'pp-'));
  try {
    const src = join(root, 'src');
    mkdirSync(src);
    writeFileSync(join(src, '人物001.json'), JSON.stringify(source));
    writeFileSync(join(src, 'index.json'), JSON.stringify({ schema: 's', count: 1, people: [{ alias: source.alias }] }));
    const dist = join(root, 'dist');
    mkdirSync(dist);
    writePublicPeople(src, dist);
    const lexicon = buildLexicon([source]);
    assert.equal(scanDist(lexicon, dist).totalHits, 0);
    writeFileSync(join(dist, 'planted.html'), '<p>前言' + source.events[0].what.slice(2, 12) + '后记</p>');
    const dirty = scanDist(lexicon, dist);
    assert.ok(dirty.totalHits > 0);
    assert.deepEqual(dirty.files.map(file => file.file), ['planted.html']);
    assert.ok(!JSON.stringify(dirty).includes(source.events[0].what.slice(2, 8)));
    // escaped and punctuated copies are caught too
    assert.ok(scanText(lexicon, '\u865a\u6784\u5939\u5177，里的事情，经过') > 0);
    for (const key of ['intro', 'total', 'span', 'levels', 'major_count', 'events']) {
      assert.ok(!(key in JSON.parse(readFileSync(join(dist, 'people', '人物001.json'), 'utf8'))));
    }
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});

test('projectIndex rejects an index row without a person file', () => {
  assert.throws(() => projectIndex({ schema: 's', people: [{ alias: '人物999' }] }, []));
});

// ---- English rules A (12 consecutive letters) and B (12 consecutive words): synthetic text only ----
const enPerson = text => ({ alias: '人物001', display: 'x', label: '日常交流', kind: '个人', intro: '', span: '', themes: [], events: [{ title: '', before: '', what: text, outcome: '' }] });
const WORDS12 = 'tango uniform lima echo victor sierra oscar romeo hotel delta quebec whiskey';
const LETTERS14 = 'qzvxjkwplmnrtb';

test('rule A: 12 consecutive letters hit, 11 do not, case/width/zero-width/entity/escape variants still hit', () => {
  const lex = buildLexicon([enPerson('备注 ' + LETTERS14 + ' 结束')]);
  const d = text => scanDetail(lex, text);
  assert.equal(d('x ' + LETTERS14.slice(0, 12) + ' y').letters, 1);
  assert.equal(d('x ' + LETTERS14.slice(0, 11) + ' y').letters, 0);
  assert.equal(d(LETTERS14).letters, 3);                                  // 14 letters hold three 12-letter windows
  assert.equal(d(LETTERS14.toUpperCase()).letters, 3);                    // case
  assert.equal(d([...LETTERS14].map(c => String.fromCharCode(c.charCodeAt(0) + 0xFEE0)).join('')).letters, 3); // full-width
  assert.equal(d(LETTERS14.slice(0, 6) + '​' + LETTERS14.slice(6, 12)).letters, 1);                      // zero-width inside
  assert.equal(d('<p>' + LETTERS14.slice(0, 5) + '&shy;' + LETTERS14.slice(5, 12) + '</p>').letters, 0);       // named entity not on the list: not decoded
  assert.equal(d(LETTERS14.slice(0, 12).replace('q', 'q́')).letters, 1);                                // combining mark
  // separators are not letters: spaces, digits, punctuation, Han and tags all break the run
  for (const sep of [' ', '-', '1', '_', '/', '中', '<b>']) assert.equal(d(LETTERS14.slice(0, 7) + sep + LETTERS14.slice(7, 14)).letters, 0, JSON.stringify(sep));
  assert.equal(d('&#113;&#122;vxjkwplmnrt').letters, 0);                    // raw text, not an html file
});

test('rule B: 12 consecutive words hit, 11 do not; separators and field joins do not count as continuous', () => {
  const lex = buildLexicon([enPerson('前文 ' + WORDS12 + ' 后文')]);
  const d = text => scanDetail(lex, text);
  const w = WORDS12.split(' ');
  assert.equal(d('a ' + WORDS12 + ' b').words, 1);
  assert.equal(d(w.slice(0, 11).join(' ')).words, 0);
  assert.equal(d(w.slice(1).join(' ')).words, 0);
  assert.equal(d(WORDS12.toUpperCase()).words, 1);                         // case
  assert.equal(d(w.join(',  ')).words, 1);                                // spacing and ordinary punctuation
  assert.equal(d(w.join('\n')).words, 1);                                  // real newline
  assert.equal(d(w.join('\n')).words, 1);                                 // literal \n in code
  assert.equal(d(w.join(' ')).words, 1);                              // no-break space
  assert.equal(d(w.join('&nbsp;')).words, 1);
  for (const sep of ['中', '3', '<br>', '_', '/', '|']) assert.equal(d(w.slice(0, 6).join(' ') + sep + w.slice(6).join(' ')).words, 0, JSON.stringify(sep));
  // two private fields are never joined
  const split = buildLexicon([{ ...enPerson(''), events: [{ what: w.slice(0, 6).join(' ') }, { what: w.slice(6).join(' ') }] }]);
  assert.equal(scanDetail(split, WORDS12).words, 0);
});

test('English rules leave the Han rule and its counts alone', () => {
  const source = person(1, '学习与协作', ['甲类']);
  const lex = buildLexicon([source]);
  const text = source.events[0].what.slice(2, 12);
  const d = scanDetail(lex, '前言' + text + '后记');
  assert.ok(d.legacy > 0 && d.letters === 0 && d.words === 0 && d.total === d.legacy);
  assert.equal(scanText(lex, '虚构夹具，里的事情，经过'), scanDetail(lex, '虚构夹具，里的事情，经过').legacy);
  assert.equal(buildLexicon([{ ...enPerson('ordinary short words only'), intro: '' }]).englishSize, 0);
});

// ---- Regression: public data pipeline carries no person span/top/counts and nothing derived from a person's events ----
test('search-index.v1.json: person rows are the container plus exactly the six public person fields', () => {
  const here = new URL('../public/', import.meta.url);
  const read = path => JSON.parse(readFileSync(new URL(path, here), 'utf8'));
  const people = read('people/index.json').people;
  const spans = new Set(people.map(p => p.span).filter(s => typeof s === 'string' && [...s].length >= 6));
  const { docs } = read('packs/search-index.v1.json');
  const persons = docs.filter(doc => doc.kind === 'person');
  assert.equal(persons.length, people.length);
  for (const doc of persons) {
    assert.deepEqual(Object.keys(doc).sort(), ['focusKey', 'id', 'kind', 'person', 'route']);   // no title/text copies of person fields
    assert.deepEqual(Object.keys(doc.person), PUBLIC_KEYS.slice().sort());
    assert.ok(sameKeys(doc.person));
    assert.ok(doc.person.themes.every(name => typeof name === 'string'));
    assert.equal(lineProblems(doc.person.relation_line).length, 0);
  }
  const text = JSON.stringify(docs.filter(doc => doc.kind !== 'person'));
  assert.equal([...spans].filter(span => text.includes(span)).length, 0);
  // the generator builds person rows from projectPerson only
  const generator = readFileSync(new URL('./pack-sync/outputs.mjs', import.meta.url), 'utf8');
  assert.ok(generator.includes('projectPerson(p)') && !/\.(span|top)\b/.test(generator.split(/\r?\n/).filter(line => line.includes("'person:'")).join('')));
});

test('ask/index.json carries no event rows and person rows stay alias/label only', () => {
  const { rows } = JSON.parse(readFileSync(new URL('../public/ask/index.json', import.meta.url), 'utf8'));
  assert.equal(rows.filter(row => row.kind === 'event').length, 0);
  assert.ok(rows.every(row => !('alias' in row) && !('rank' in row)));
  for (const row of rows.filter(row => row.kind === 'person')) assert.deepEqual(Object.keys(row), ['id', 'kind', 'title', 'tags']);
});

test('public-ties projection drops every event node and edge and keeps alias-derived person structure only', () => {
  const graph = JSON.parse(readFileSync(new URL('../src/scene/a31-public-ties.json', import.meta.url), 'utf8'));
  const out = projectTies(graph);
  assert.ok(graph.nodes.some(node => node.kind === 'event'));   // the protected source is untouched
  assert.deepEqual(tiesProblems(out), []);
  assert.ok(out.nodes.every(node => node.kind !== 'event'));
  assert.ok(out.edges.every(edge => !['person_event', 'event_story'].includes(edge.kind)));
  assert.ok(out.edges.some(edge => edge.kind === 'public_exchange'));
  assert.ok(out.nodes.filter(node => node.kind === 'person').every(node => Object.keys(node).join() === 'id,kind,label,href'));
  // a sneaked-in event is reported
  assert.ok(tiesProblems({ nodes: [{ id: 'event:x', kind: 'event' }], edges: [] }).includes('event-node'));
  assert.ok(tiesProblems({ nodes: [], edges: [{ kind: 'event_story', from: 'a', to: 'b' }] }).includes('event-edge'));
  assert.ok(tiesProblems({ nodes: [{ id: 'person:a', kind: 'person', label: 'a', href: '#', date: '2026-01-01' }], edges: [] }).length);
});

// ---- Author rulings of 2026-12-08: exact sentences, year-month strings and "presentation" (see public-people/exempt.mjs) ----
const SENTENCE = AUTHOR_APPROVED.find(rule => rule.id === 'C2-INTEREST-02').text;
const withSentence = text => buildLexicon([{ ...enPerson(''), events: [{ what: '前置的另一段私人文字不在放行范围内' + text + '后置的另一段私人文字也不在放行范围内' }] }]);

test('an approved author sentence is let through only at its anchored position', () => {
  const lex = withSentence(SENTENCE);
  const at = (text, approve = true) => scanDetail(lex, text, approve);
  assert.ok(at('x').total === 0);
  assert.equal(at(`{"id":"C2-INTEREST-02","summary":"${SENTENCE}"}`).total, 0);               // anchored: let through
  assert.ok(at(`{"id":"C2-INTEREST-02","summary":"${SENTENCE}"}`).approved > 0);
  assert.ok(at(`{"id":"C2-INTEREST-03","summary":"${SENTENCE}"}`).total > 0);                // other story's id: blocked
  assert.ok(at(`${SENTENCE}`).total > 0);                                                       // no anchor: blocked
  assert.ok(at(`{"id":"event:x","summary":"${SENTENCE}"}`).total > 0);                         // person-event context: blocked
  assert.ok(at(`C2-INTEREST-02 ${'。'.repeat(1)}${'x'.repeat(700)} ${SENTENCE}`).total > 0);  // anchor too far before
  assert.ok(at(`{"id":"C2-INTEREST-02","summary":"${SENTENCE}"}`, false).total > 0);          // people/ outputs never approve
  // one changed character inside the sentence is not the approved sentence
  assert.ok(at(`{"id":"C2-INTEREST-02","summary":"${SENTENCE.replace('电脑', '手机')}"}`).total > 0);
  // windows outside the sentence at the approved position still count
  const around = at(`{"id":"C2-INTEREST-02","summary":"前置的另一段私人文字不在放行范围内${SENTENCE}后置的另一段私人文字也不在放行范围内"}`);
  assert.ok(around.total > 0 && around.approved > 0);
  // approvals never leave the lexicon: the same windows are still found without the ruling
  assert.ok(lex.grams.size > 0 && scanDetail(lex, SENTENCE).total > 0);
});

test('every approval cites author content that really contains it; a wrong literal is reported', () => {
  const site = new URL('..', import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1').replace(/\/$/, '');
  assert.deepEqual(verifyApprovals(site, path => readFileSync(path, 'utf8')), []);
  assert.deepEqual(verifyApprovals(site, path => readFileSync(path, 'utf8').replaceAll('购物车', '购物篮')), ['C2-INTEREST-02']);
  assert.equal(AUTHOR_APPROVED.length, 7);
});

test('year-month strings and "presentation" are the only non-sentence exclusions, with exact boundaries', () => {
  const lex = buildLexicon([
    { ...enPerson(''), span: '2026-10' }, { ...enPerson(''), span: '2026-10 — 2026-12' }, { ...enPerson(''), span: '2026年10月' },
    { ...enPerson(''), span: '2026-13' }, { ...enPerson(''), span: '12026-10' }, { ...enPerson(''), span: '2026-10-29' },
  ]);
  assert.ok(!lex.spans.has('2026-10'));                          // plain YYYY-MM: excluded
  for (const kept of ['2026-10 — 2026-12', '2026年10月', '2026-13', '12026-10', '2026-10-29']) assert.ok(lex.spans.has(kept), kept);
  assert.equal(scanDetail(lex, '发布于 2026-10 的页面').legacy, 0);
  assert.ok(scanDetail(lex, '时间 2026年10月 之间').legacy > 0);      // Han context stays
  const en = buildLexicon([enPerson('a presentation b'), enPerson('presentations'), enPerson('presentationslides'), enPerson('present')]);
  assert.ok(!en.letters.has('presentation'));
  assert.ok(en.letters.has('resentations') && en.letters.has('esentationsl'));
  assert.equal(scanDetail(en, 'role="presentation"').letters, 0);
  assert.ok(scanDetail(en, 'resentations').letters > 0);
  assert.ok(scanDetail(en, 'presentationslides').letters > 0);
  assert.equal(scanDetail(en, 'present').letters, 0);          // under 12 letters never hits anyway
});
