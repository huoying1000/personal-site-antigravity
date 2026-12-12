// Usage: node scripts/public-people-english-fixture.mjs <fixture-root-outside-repo> [<out.json>]
// Real `vite build` runs in an isolated synthetic fixture that loads the real publicPeople() hook. Synthetic text only.
import { mkdirSync, mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { spawnSync } from 'node:child_process';
import { pathToFileURL, fileURLToPath } from 'node:url';
import { AUTHOR_APPROVED } from './public-people/exempt.mjs';

const parent = resolve(process.argv[2] ?? '');
const out = process.argv[3] ? resolve(process.argv[3]) : null;
if (!process.argv[2]) { console.error('usage: public-people-english-fixture.mjs <fixture-root> [out.json]'); process.exit(2); }
const site = fileURLToPath(new URL('..', import.meta.url));
const vite = join(site, 'node_modules', 'vite', 'bin', 'vite.js');
const plugin = pathToFileURL(join(site, 'scripts', 'public-people', 'vite-plugin.mjs')).href;

const LETTERS = 'qzvxjkwplmnrtb';                                                            // 14-letter synthetic token
const WORDS = 'tango uniform lima echo victor sierra oscar romeo hotel delta quebec whiskey'; // 12 synthetic words
const HAN = '虚构夹具里的事情经过说明文字内容';                                                  // synthetic Han sentence
const person = {
  alias: '人物001', display: '人物1', label: '日常交流', kind: '个人', intro: '虚构简介', total: 1, span: '2020-01 至 2021-02', levels: {}, themes: [{ name: '甲类', n: 1 }], major_count: 0,
  events: [{ date: '2020-01-02', rank: 1, level: 'S', major: true, title: '虚构标题', before: '虚构之前', what: `${HAN} ${LETTERS} ${WORDS}`, outcome: '虚构结果', themes: ['甲类'] }],
};

const SENTENCE = AUTHOR_APPROVED.find(rule => rule.id === 'C2-INTEREST-02').text;   // approved author sentence (exempt.mjs)
const second = { ...person, alias: '人物002', display: '人物2', span: '2026-10',
  events: [{ ...person.events[0], what: `虚构的第二位人物说 ${SENTENCE} 还有 presentation 这个词` }] };
mkdirSync(parent, { recursive: true });
const root = mkdtempSync(join(parent, 'english-'));
mkdirSync(join(root, 'public', 'people'), { recursive: true });
writeFileSync(join(root, 'index.html'), '<!doctype html><title>fixture</title><p>fixture</p>\n');
writeFileSync(join(root, 'public', 'people', '人物001.json'), JSON.stringify(person));
writeFileSync(join(root, 'public', 'people', '人物002.json'), JSON.stringify(second));
writeFileSync(join(root, 'public', 'people', 'index.json'), JSON.stringify({ schema: 's', count: 2, people: [{ alias: '人物001' }, { alias: '人物002' }] }));

const { maxHits } = JSON.parse(readFileSync(join(site, 'scripts', 'public-people', 'accepted-baseline.json'), 'utf8'));
const thresholdPlant = Array.from({ length: maxHits }, () => LETTERS.slice(0, 12)).join(' 0 ');
const w = WORDS.split(' ');
const cases = [
  ['baseline: no planted fragment', null, 0],
  ['plant 12 letters (rule A)', LETTERS.slice(0, 12), 1],
  ['removed again', null, 0],
  ['plant 11 letters (boundary)', LETTERS.slice(0, 11), 0],
  ['plant 12 words (rule B)', WORDS, 1],
  ['removed again', null, 0],
  ['plant 11 words (boundary)', w.slice(0, 11).join(' '), 0],
  ['plant Han 6-char fragment (old rule)', HAN.slice(2, 8), 1],
  ['removed again', null, 0],
  ['plant digits only and single Han (kept as before)', '20200102 里', 0],
  ['approved author sentence at its anchored position (author ruling)', `{"id":"C2-INTEREST-02","summary":"${SENTENCE}"}`, 0],
  ['same sentence without the author-content anchor', SENTENCE, 1],
  ['same sentence in a person-event style context', `{"id":"event:x","summary":"${SENTENCE}"}`, 1],
  ['year-month string only (author ruling)', '发布于 2026-10 的页面', 0],
  ['year-month with Han context stays blocked (full span range)', '2020-01 至 2021-02', 1],
  ['role="presentation" (author ruling)', '<div role="presentation"></div>', 0],
  ['longer word absent from the private text (no window, no hit)', 'resentationsx', 0],
  ['same production total with unaccepted identities fails', thresholdPlant, 1, maxHits],
  ['same production total with a new Han window fails', Array(maxHits).fill(HAN.slice(2, 8)).join(' 000000 '), 1, maxHits],
  ['production ceiling rejects one extra hit', thresholdPlant + ' 0 ' + LETTERS.slice(0, 12), 1, maxHits],
];
const results = [];
for (const [name, plant, expect, limit = 0] of cases) {
  writeFileSync(join(root, 'vite.config.mjs'), `import { publicPeople } from ${JSON.stringify(plugin)};\nexport default { base: './', logLevel: 'warn', build: { outDir: 'dist-${results.length}' }, plugins: [publicPeople({ maxHits: ${limit} })] };\n`);
  const file = join(root, 'public', 'planted.txt');
  writeFileSync(file, plant === null ? '' : `前后 ${plant} 前后\n`);
  const run = spawnSync(process.execPath, [vite, 'build'], { cwd: root, encoding: 'utf8' });
  const line = `${run.stdout}${run.stderr}`.split(/\r?\n/).find(l => l.includes('[public-people]')) ?? '';
  const summary = line.replace(/^.*\[public-people\]/, '[public-people]').replace(/\s*\|\s*private fragments found.*$/, '').trim();
  const pass = run.status === expect && (expect === 0 || (
    line.includes('private fragments found in public output') && /added=[1-9]\d*/.test(line)
  ));
  results.push({ case: name, expectExit: expect, exit: run.status, pass, summary });
  console.log(`${pass ? 'PASS' : 'FAIL'} exit=${run.status} (expected ${expect}) ${name} :: ${summary}`);
}
const ok = results.every(r => r.pass);
if (out) { mkdirSync(resolve(out, '..'), { recursive: true }); writeFileSync(out, JSON.stringify({ check: 'english-fixture-build', root: 'D:/ isolated fixture (synthetic)', results, allPass: ok }, null, 2) + '\n'); }
process.exit(ok ? 0 : 1);
