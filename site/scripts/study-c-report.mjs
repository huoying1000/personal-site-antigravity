// 20.1a summary table from measured artefacts. node scripts/study-c-report.mjs <evidenceDir>
import {readFileSync, statSync, existsSync} from 'node:fs';
import {gzipSync} from 'node:zlib';
const ev = process.argv[2] ?? 'D:/CodexSiteHandoff/evidence/v18-20.1a';
const pub = new URL('../public/', import.meta.url), dist = new URL('../dist', import.meta.url).pathname.replace(/^\/(\w:)/, '$1');
const size = p => statSync(new URL(p, pub)).size;
const glb = size('v18/study-c/study-c.glb');
const ext = ['prints/print-rijks-rpp1953185-1200.webp', 'prints/print-rijks-rpp19133589-1200.webp', 'prints/print-rijks-rpp1953185-600.webp',
  'prints/print-rijks-rpp19133589-600.webp', ...['paper-cotton-color', 'paper-cotton-normal', 'paper-laid-color', 'paper-laid-normal', 'kraft-color', 'linen-color', 'linen-normal'].map(n => `textures/${n}-512.webp`)]
  .reduce((t, p) => t + size('v18/curated/' + p), 0);
function firstScreen(file) {
  const r = JSON.parse(readFileSync(file, 'utf8'));
  return Object.fromEntries(r.results.map(x => [x.size, {state: x.state, ms: x.ms, bytes: x.resources.reduce((t, [n, , b]) => {
    const p = dist + decodeURI(n.split('?')[0]);
    return t + (/\.(js|css|json|html|svg)$/.test(p) && existsSync(p) ? gzipSync(readFileSync(p), {level: 9}).length : b);
  }, 0)}]));
}
const now = firstScreen(`${ev}/dist/resources.json`), v17 = firstScreen(`${ev}/dist-v17/resources.json`);
const fault = JSON.parse(readFileSync(`${ev}/fault/metrics/fault-injection.json`, 'utf8')).summary;
const kb = b => (b / 1024).toFixed(0) + ' KB', mb = b => (b / 1048576).toFixed(3) + ' MB';
const rows = [
  ['GLB + 色图（含外链 curated 两档）', mb(glb + ext), '≤ 2.7 MB', glb + ext <= 2.7 * 1048576 ? '实测过' : '实测未过'],
  ['study-c.glb（未压缩，嵌 6 张程序色图）', kb(glb), '—', '实测'],
  ['首屏子包 桌面 1440（dist，JS 计 gzip）', mb(now['1440x900@1'].bytes) + `（V17 起点 ${mb(v17['1440x900@1'].bytes)}）`, '≤ 1.15 MB', now['1440x900@1'].bytes <= 1.15 * 1048576 ? '实测过' : '实测未过'],
  ['首屏子包 手机 390（dist，JS 计 gzip）', mb(now['390x844@3'].bytes) + `（V17 起点 ${mb(v17['390x844@3'].bytes)}）`, '≤ 0.85 MB', now['390x844@3'].bytes <= .85 * 1048576 ? '实测过' : '实测未过'],
  ['五类故障退路', `${fault.classesPassed}/${fault.classesTotal}`, '5/5', fault.verdict === 'PASS' ? '实测过' : '实测未过'],
  ['回环到 LIVE_IDLE（无节流）', `1440 ${now['1440x900@1'].ms} ms · 390 ${now['390x844@3'].ms} ms`, '4G 3 s 见第一屏', '待验（未节流）'],
];
console.log('| 项 | 实测 | 门槛 | 结论 |\n|---|---|---|---|\n' + rows.map(r => '| ' + r.join(' | ') + ' |').join('\n'));
