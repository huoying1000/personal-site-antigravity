// Local loopback capture of the real study realm frame (20.1a). No network beyond 127.0.0.1.
// node scripts/capture-study-c.mjs <url> <outDir> [w×h@dpr ...]
// e.g. node scripts/capture-study-c.mjs "http://127.0.0.1:4391/?grade=cinema&debug=1" D:/out 1440x900@1 390x844@3 360x780@3
import {spawn} from 'node:child_process';
import {mkdir, writeFile, rm} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join} from 'node:path';

const [url, outDir, ...sizes] = process.argv.slice(2);
const browser = process.env.EDGE ?? 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const profile = join(process.env.CAPTURE_PROFILE ?? tmpdir(), 'study-c-capture-' + process.pid);
await mkdir(outDir, {recursive: true});
const port = 9300 + (process.pid % 500);
const proc = spawn(browser, ['--headless=new', `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`,
  '--no-first-run', '--ignore-gpu-blocklist', '--enable-gpu-rasterization', '--mute-audio', 'about:blank'], {stdio: 'ignore'});
const sleep = ms => new Promise(r => setTimeout(r, ms));
let target;
for (let i = 0; i < 50 && !target; i++) {
  await sleep(200);
  try { target = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(t => t.type === 'page'); } catch {}
}
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise(r => ws.addEventListener('open', r, {once: true}));
let id = 0; const pending = new Map(); const logs = [];
ws.addEventListener('message', e => {
  const m = JSON.parse(e.data);
  if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
  if (m.method === 'Runtime.consoleAPICalled' && /error|warn/.test(m.params.type)) logs.push(m.params.args.map(a => a.value ?? a.description).join(' '));
  if (m.method === 'Runtime.exceptionThrown') logs.push('EXC ' + m.params.exceptionDetails.exception?.description);
});
const send = (method, params = {}) => new Promise(r => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({id: i, method, params})); });
await send('Runtime.enable'); await send('Page.enable');
const results = [];
for (const size of sizes.length ? sizes : ['1440x900@1']) {
  const [, w, h, d] = size.match(/(\d+)x(\d+)@?([\d.]*)/);
  const mobile = +w < 700;
  await send('Emulation.setDeviceMetricsOverride', {width: +w, height: +h, deviceScaleFactor: +(d || 1), mobile});
  await send('Emulation.setTouchEmulationEnabled', {enabled: mobile});
  const t0 = Date.now();
  await send('Page.navigate', {url});
  let state = '', info = {};
  for (let i = 0; i < 120; i++) {
    await sleep(500);
    const r = await send('Runtime.evaluate', {returnByValue: true, expression:
      `(()=>{const h=window.__v18Debug?.realmHost?.();return h?{state:h.state,tier:h.tier,realm:h.active?.id??h.realm,gen:h.generation}:null})()`});
    info = r.result?.result?.value ?? {}; state = info.state ?? '';
    if (/LIVE|READ_ONLY|FAILED/.test(state)) break;
  }
  await sleep(1500);
  if (process.env.HIDE_UI) await send('Runtime.evaluate', {expression:
    process.env.HIDE_UI === 'text' ? `document.head.insertAdjacentHTML('beforeend','<style>.realm-titles,.realm-menu nav,.realm-page>:not(.realm-stage):not(.realm-menu){visibility:hidden!important}</style>')` : `document.head.insertAdjacentHTML('beforeend','<style>.realm-page>:not(.realm-stage){visibility:hidden!important}</style>')`});
  await sleep(200);
  const perf = await send('Runtime.evaluate', {returnByValue: true, expression:
    `performance.getEntriesByType('resource').filter(e=>${process.env.RES_ALL?'true':'false'}||/study-c|curated|plates|poster/.test(e.name)).map(e=>[e.name.replace(location.origin,''),e.transferSize,e.encodedBodySize,Math.round(e.responseEnd)])`});
  const shot = await send('Page.captureScreenshot', {format: 'png'});
  const file = join(outDir, `study-c-${w}x${h}.png`);
  await writeFile(file, Buffer.from(shot.result.data, 'base64'));
  results.push({size, file, state, info, ms: Date.now() - t0, resources: perf.result?.result?.value});
}
console.log(JSON.stringify({results, logs: logs.slice(0, 20)}, null, 1));
ws.close(); proc.kill();
await sleep(500); await rm(profile, {recursive: true, force: true}).catch(() => {});
