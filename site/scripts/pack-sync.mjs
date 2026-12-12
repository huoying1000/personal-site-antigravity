import { createHash, randomUUID } from 'node:crypto';
import { lstatSync, mkdirSync, readFileSync, readdirSync, renameSync, writeFileSync } from 'node:fs';
import { basename, dirname, join, relative, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';
import { parseArgs } from 'node:util';
import Ajv2020 from 'ajv/dist/2020.js';
import { limits, planFonts, planVideos } from './pack-sync/fonts.mjs';
import { publishedAssetNotices } from './pack-sync/notices.mjs';
import { applyOutputs, planOutputs } from './pack-sync/outputs.mjs';
import { checkProtected } from './protected-guard.mjs';

const root = fileURLToPath(new URL('../../', import.meta.url));
const baseUrn = 'urn:liti-shouji:v18:';
const directories = { volumes: ['volume.json', 'volume'], artifacts: ['artifact.json', 'artifact'],
  lighttable: ['set.json', 'lighttable'], ephemera: [null, 'ephemera'], postcards: ['approved.json', 'postcards'] };
const single = { 'now.json': 'now', 'answers.json': 'answers', 'postbox.config.json': 'postbox-config',
  'captions.en.json': 'captions', 'empty-states.json': 'empty' };
const BLOCK_START = '<<< V18 BEGIN · 由 npm run pack:sync 自动生成，请勿手改 >>>';
const BLOCK_END = '<<< V18 END >>>';
const utf8 = new TextDecoder('utf-8', { fatal: true });
const pointer = key => String(key).replaceAll('~', '~0').replaceAll('/', '~1');
const hash = data => createHash('sha256').update(data).digest('hex');

class PackError extends Error {
  constructor(step, code, file, at, message, remedy) {
    super(`[pack:sync 步${step}] ${file}:${at || '/'} — ${message} → ${remedy}`);
    this.code = code;
  }
}

function display(file) {
  return relative(root, file).split(sep).join('/');
}

function json(file) {
  return JSON.parse(utf8.decode(readFileSync(file)));
}

export function validators(repoRoot = root) {
  const directory = join(repoRoot, 'tools/pack-schemas');
  const ajv = new Ajv2020({ allErrors: true, strict: false, strictSchema: true });
  const schemas = readdirSync(directory).filter(name => name.endsWith('.schema.json')).sort()
    .map(name => json(join(directory, name)));
  for (const schema of schemas) ajv.addSchema(schema);
  return new Map(schemas.map(shape => [shape.$id.slice(baseUrn.length), ajv.getSchema(shape.$id)]));
}

function scan(dir, error) {
  const files = [];
  const walk = (folder, depth) => {
    for (const name of readdirSync(folder).sort()) {
      const path = join(folder, name);
      const stat = lstatSync(path);
      if (stat.isSymbolicLink() || /\.lnk$/i.test(name)) {
        error(path, '', '不支持符号链接或快捷方式', '放入真实文件');
        continue;
      }
      if (depth === 0 && ((name === '_drafts' && stat.isDirectory()) || (name === 'README.md' && stat.isFile()))) {
        continue;
      }
      if (stat.isDirectory()) {
        if (depth === 0 && !Object.hasOwn(directories, name)) {
          error(path, '', '不认识的文件夹', '核对 README 中的目录名');
        } else {
          walk(path, depth + 1);
          if (depth === 1 && (folder === join(dir, 'volumes') || folder === join(dir, 'artifacts') ||
                              folder === join(dir, 'lighttable'))) {
            const [entry] = directories[basename(folder)];
            if (!readdirSync(path).includes(entry)) error(join(path, entry), '', '内容包缺少入口文件', '按 README 建立入口');
          }
        }
        continue;
      }
      if (!stat.isFile()) {
        error(path, '', '不是普通文件', '放入真实文件');
        continue;
      }
      const [category, id, leaf] = relative(dir, path).split(sep);
      if (depth === 0 && Object.hasOwn(single, name)) files.push({ path, key: single[name] });
      else if (depth === 1 && category === 'ephemera' && name.endsWith('.json')) {
        files.push({ path, key: 'ephemera', expectedId: basename(name, '.json') });
      } else if (depth === 1 && category === 'postcards' && name === 'approved.json') {
        files.push({ path, key: 'postcards' });
      } else if (depth === 2 && directories[category]?.[0] === leaf) {
        files.push({ path, key: directories[category][1], expectedId: id });
      } else if (depth === 0) {
        error(path, '', '不认识的文件，是不是拼错了名字？', '核对 README 中的文件名');
      }
    }
  };
  walk(dir, 0);
  return files;
}

function describe(error) {
  const messages = {
    required: '缺少必填字段', type: '字段类型不对', const: '值与固定选项不符',
    enum: '不在允许的选项中', pattern: '格式不符', minItems: '条目太少', maxItems: '条目太多',
    minLength: '文字太短', maxLength: '文字超长', additionalProperties: '不认识的字段',
    unevaluatedProperties: '不认识的字段', uniqueItems: '含重复条目',
  };
  return messages[error.keyword] ?? '字段不符合内容包规范';
}

function readEntry(entry, validate, error, verbose) {
  let bytes, source;
  try {
    bytes = readFileSync(entry.path);
    source = utf8.decode(bytes);
    entry.data = JSON.parse(source);
  } catch (err) {
    const offset = Number(/position (\d+)/.exec(err.message)?.[1] ?? source?.length ?? 0);
    const lines = (source ?? '').slice(0, offset).split('\n');
    error(entry.path, '', source === undefined ? '无法读取 UTF-8 文件' :
      `JSON 格式错误（第 ${lines.length} 行，第 ${lines.at(-1).length + 1} 列）`, '检查编码、引号和标点');
    return false;
  }
  const data = entry.data;
  if (entry.key === 'captions' || entry.key === 'empty') {
    if (!data || typeof data !== 'object' || Array.isArray(data)) {
      error(entry.path, '', '需要由键与文字组成的对象', '按 README 改写');
      return false;
    }
    for (const [key, value] of Object.entries(data)) {
      if (typeof value !== 'string' || !value.trim() ||
          (entry.key === 'empty' && ['暂无数据', '无数据', 'No data'].includes(value.trim())) ||
          (entry.key === 'captions' && (!/^[A-Za-z0-9 ,.'&:/—–-]+$/.test(value) ||
                                        (value.match(/[A-Za-z0-9]+(?:['-][A-Za-z0-9]+)*/g)?.length ?? 0) > 6))) {
        error(entry.path, '/' + pointer(key), '文字格式或长度不符', '填写自然短句；英文题注最多 6 个英文单词');
      }
    }
    return true;
  }
  const check = validate.get(entry.key);
  if (!check(data)) {
    for (const e of check.errors) {
      const key = e.params.missingProperty ?? e.params.additionalProperty ?? e.params.unevaluatedProperty;
      const at = e.instancePath + (key ? '/' + pointer(key) : '');
      error(entry.path, at, describe(e) + (verbose ? `（${e.message}）` : ''), '按对应 Schema 修正');
    }
    return false;
  }
  if (entry.expectedId && entry.expectedId !== data.id) {
    error(entry.path, '/id', '名称与 id 不一致', `使用 ${data.id} 命名目录或文件`);
  }
  return true;
}

function visit(value, fn, at = '') {
  if (!value || typeof value !== 'object') return;
  fn(value, at);
  for (const [key, child] of Object.entries(value)) visit(child, fn, at + '/' + pointer(key));
}

function media(entry, error) {
  const parent = dirname(entry.path);
  const names = new Set(readdirSync(parent));
  const locate = (name, at) => {
    const path = join(parent, name);
    if (!names.has(name) || !lstatSync(path).isFile()) {
      error(entry.path, at, `文件「${name}」不存在或大小写不一致`, '把同名文件放在内容包入口旁');
      return null;
    }
    return path;
  };
  entry.media = [];
  visit(entry.data, (value, at) => {
    if (!Object.hasOwn(value, 'file') || typeof value.file !== 'string') return;
    const source = locate(value.file, at + '/file');
    const captions = value.captions ? locate(value.captions, at + '/captions') : null;
    if (source) entry.media.push({ source, captions, value, at, isVideo: !!value.captions });
  });
}

function validateLicense(entries, repoRoot, issues) {
  const seedsPath = join(repoRoot, 'tools/aigc/seeds.json');
  let seeds = null;
  const credits = new Map();
  for (const entry of entries) {
    for (const m of entry.media ?? []) {
      const { license, file } = m.value;
      const key = `${entry.data.id ?? entry.key}/${file}`;
      let problem;
      if (entry.key === 'lighttable' && !m.isVideo &&
          !['CC0-1.0', 'CC-BY-4.0'].includes(license.kind)) {
        problem = '看片台图片须使用 CC0 或 CC BY 4.0';
      } else if (license.kind === 'procedural-original') {
        if (seeds === null) {
          const raw = readOptional(seedsPath);
          const parsed = raw.length ? JSON.parse(utf8.decode(raw)) : [];
          seeds = new Set((Array.isArray(parsed) ? parsed : Object.values(parsed).flat())
            .filter(x => x && typeof x.id === 'string').map(x => x.id));
        }
        if (!seeds.has(license.source)) problem = '制作编号未在程序化素材清单登记';
      }
      if (problem) issues.push(new PackError(3, 4, display(entry.path), m.at + '/license',
                                             problem, '补充真实来源与许可记录'));
      if (license.kind === 'CC-BY-4.0' || license.kind === 'CC0-1.0') {
        const name = license.kind === 'CC-BY-4.0'
          ? `[${license.kind}] ${key} — ${license.attribution} — ${license.url}`
          : `[${license.kind}]   ${key} — ${license.source}`;
        credits.set(license.kind + '/' + key, name.replace(/\r?\n/g, ' '));
      }
    }
  }
  return [...credits.keys()].sort().map(key => credits.get(key));
}

function validateRefs(entries, repoRoot, ids, issues) {
  const known = {
    stories: new Set(json(join(repoRoot, 'site/src/content.json')).stories.map(row => row.id)),
    people: new Set(json(join(repoRoot, 'site/public/people/index.json')).people.map(row => row.alias)),
    packs: new Set(ids),
  };
  for (const entry of entries) {
    visit(entry.data, (obj, at) => {
      for (const prop of ['refs', 'cites']) {
        if (!Object.hasOwn(obj, prop) || !obj[prop] || typeof obj[prop] !== 'object') continue;
        for (const [kind, values] of Object.entries(obj[prop])) {
          for (const [index, id] of values.entries()) {
            if (!known[kind].has(id)) issues.push(new PackError(4, 6, display(entry.path),
              `${at}/${prop}/${kind}/${index}`, `引用「${id}」不存在`, '改成已存在的公开编号'));
          }
        }
      }
    });
  }
}

function readOptional(path) {
  try { return readFileSync(path); }
  catch (error) { if (error.code === 'ENOENT') return Buffer.alloc(0); throw error; }
}

function replaceNotices(previous, credits) {
  const start = previous.indexOf(BLOCK_START);
  const end = previous.indexOf(BLOCK_END);
  if ((start === -1) !== (end === -1) || (start !== -1 && start >= end)) {
    throw new Error('V18 许可区标记损坏');
  }
  if (!credits.length && start === -1) return previous;
  const block = [BLOCK_START, ...credits, BLOCK_END].join('\n');
  return start === -1
    ? previous + (previous.endsWith('\n') ? '' : '\n') + '\n================\n\n' + block + '\n'
    : previous.slice(0, start) + block + previous.slice(end + BLOCK_END.length);
}

export function writeAtomic(path, data) {
  mkdirSync(dirname(path), { recursive: true });
  const temp = path + '.v18-' + randomUUID() + '.tmp';
  writeFileSync(temp, data, { flag: 'wx' });
  renameSync(temp, path);
}

function parse(argv) {
  return parseArgs({ args: argv, options: {
    check: { type: 'boolean' }, receipt: { type: 'string' }, verbose: { type: 'boolean' },
    'repo-root': { type: 'string' }, 'packs-dir': { type: 'string' },
    'out-dir': { type: 'string' }, corpus: { type: 'string' }, notices: { type: 'string' },
  }}).values;
}

export async function run(argv = process.argv.slice(2)) {
  const started = performance.now();
  const options = parse(argv);
  const repoRoot = options['repo-root'] ? resolve(options['repo-root']) : root;
  const packDir = resolve(options['packs-dir'] ?? join(repoRoot, 'site/content-packs'));
  const outDir = resolve(options['out-dir'] ?? join(repoRoot, 'site/public/packs'));
  const notices = resolve(options.notices ?? join(repoRoot, 'site/public/third-party-notices.txt'));
  const guard = checkProtected(repoRoot);
  if (!guard.ok) {
    for (const failure of guard.mismatches) console.error(new PackError(1, 3, failure.path, '',
      `原始字节散列变化（期望 ${failure.expected}，实际 ${failure.actual}）`, '保留原件并检查修改来源').message);
    return 3;
  }
  const validate = validators(repoRoot);
  const schemaIssues = [];
  const schemaError = (file, at, problem, fix) =>
    schemaIssues.push(new PackError(2, 2, display(file), at, problem, fix));
  const entries = scan(packDir, schemaError);
  const ids = new Set();
  for (const entry of entries) {
    if (!readEntry(entry, validate, schemaError, options.verbose)) continue;
    if (entry.data.id) {
      if (ids.has(entry.data.id)) schemaError(entry.path, '/id', '重复的内容包 id', '为每份内容使用唯一 id');
      ids.add(entry.data.id);
    }
    if (!['empty', 'captions'].includes(entry.key)) media(entry, schemaError);
  }
  const issues = [...schemaIssues];
  if (!issues.length) {
    const credits = validateLicense(entries, repoRoot, issues);
    validateRefs(entries, repoRoot, ids, issues);
    if (!issues.length) {
      const previous = readOptional(notices).toString('utf8');
      const corpusFile = resolve(options.corpus ?? join(repoRoot, 'tools/v17-public-corpus.txt.gz'));
      const err = (...args) => new PackError(...args);
      let plan, fonts, videos, next, packsBytes;
      try {
        plan = await planOutputs({ repo: repoRoot, dir: outDir, entries, check: options.check,
          guard, validate: validate.get('pack-manifest'), err, corpusFile });
        videos = planVideos(entries, outDir, options.check, err);
        fonts = await planFonts({ repo: repoRoot, entries, check: options.check, err });
        packsBytes = plan.stats.totalBytes + videos.bytes;
        if (packsBytes > limits.packs) {
          throw err(8, 5, outDir, '', '内容包超出 17 MB；视频分账 ' + JSON.stringify(videos.videoPackageBytes),
            '缩减批准媒体');
        }
        next = replaceNotices(previous, [...credits, ...fonts.notices, ...publishedAssetNotices(repoRoot)]);
        if (options.check && next !== previous) {
          throw err(10, 7, notices, '', '许可与产物不一致', '运行 npm run pack:sync');
        }
      } catch (error) {
        if (!(error instanceof PackError)) throw error;
        console.error(error.message);
        return error.code;
      }
      if (!options.check) {
        applyOutputs(outDir, plan, writeAtomic);
        applyOutputs(outDir, videos, writeAtomic);
        applyOutputs(fonts.destination, fonts, writeAtomic);
        if (next !== previous) writeAtomic(notices, next);
      }
      const config = entries.find(entry => entry.key === 'postbox-config')?.data;
      const receipt = { exit: 0, mode: options.check ? 'check' : 'write', entries: ids.size,
        schemaCount: validate.size, protectedSha: guard.total, postboxMode: config?.mode ?? null,
        authorizedOn: config?.authorizedOn ?? null, ...plan.stats, ...fonts.stats, packsBytes, videoBytes: videos.videoBytes,
        videoPackageBytes: videos.videoPackageBytes, elapsedMs: Math.round(performance.now() - started) };
      if (options.check) receipt.checkMs = receipt.elapsedMs;
      if (options.receipt) writeAtomic(resolve(options.receipt), JSON.stringify(receipt) + '\n');
      console.log(JSON.stringify(receipt));
      return 0;
    }
  }
  for (const issue of issues) console.error(issue.message);
  return Math.min(...issues.map(issue => issue.code));
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  run().then(code => { process.exitCode = code; }).catch(error => {
    console.error(error instanceof PackError ? error.message : error.stack);
    process.exitCode = error instanceof PackError ? error.code : 1;
  });
}
