// Usage: node scripts/public-people-scan.mjs <dist> [--people site/public/people]
// Exit 1 on any hit. Output: counts and file paths only.
import { resolve } from 'node:path';
import { buildLexicon, loadPrivatePeople, scanDist } from './public-people/scan.mjs';

const args = process.argv.slice(2);
const dist = args.find(a => !a.startsWith('--'));
const peopleAt = args.indexOf('--people');
const peopleDir = resolve(peopleAt >= 0 ? args[peopleAt + 1] : new URL('../public/people', import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1'));
if (!dist) { console.error('usage: public-people-scan.mjs <dist> [--people DIR]'); process.exit(2); }
const report = scanDist(buildLexicon(loadPrivatePeople(peopleDir)), resolve(dist));
console.log(JSON.stringify({ check: 'public-people-scan', verdict: report.totalHits ? 'FAIL' : 'PASS', ...report }));
process.exit(report.totalHits ? 1 : 0);
