// Claude Stop hook：改过 site/ 才检查；没过就不让收工（exit 2，原因写 stderr）。
// 只跑快的两项：保护守卫 + 本目录下不依赖 D 盘的 node --test。完整 build / test:realms 仍由 Codex 在 D 盘跑。
import { execFileSync, spawnSync } from 'node:child_process';
import { readdirSync, statSync } from 'node:fs';
import { join } from 'node:path';

const root = execFileSync('git', ['rev-parse', '--show-toplevel'], { encoding: 'utf8' }).trim();
const changed = execFileSync('git', ['status', '--porcelain', '--', 'site'], { cwd: root, encoding: 'utf8' }).trim();
if (!changed) process.exit(0);

const site = join(root, 'site');
const tests = [];
(function walk(dir) {
  for (const name of readdirSync(dir)) {
    if (name === 'node_modules' || name === 'dist') continue;
    const path = join(dir, name);
    if (statSync(path).isDirectory()) walk(path);
    else if (name.endsWith('.test.mjs')) tests.push(path);
  }
})(join(site, 'src'));

const run = (label, cmd, args) => {
  const r = spawnSync(cmd, args, { cwd: site, encoding: 'utf8' });
  if (r.status !== 0) {
    console.error(`[stop-check] ${label} 未通过，先修再收工：\n` + (r.stdout + r.stderr).split('\n').slice(-25).join('\n'));
    process.exit(2);
  }
};
run('protected-guard', 'node', ['scripts/protected-guard.mjs']);
if (tests.length) run('node --test', 'node', ['--test', ...tests]);
console.error('[stop-check] 守卫与测试通过');
