"""Gate the index for commits/merges and the actual outgoing tree for a work-branch push."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess as sp
import sys
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[1]
BRANCH = 'refs/heads/codex/v18-realms'
CORE = 'V18_资料/宪法核心.md'
A1 = 'V18_资料/归档/A1.md'
VIDEO = 'site/public/v18/intro/'
MEDIA = {'.png', '.avif', '.jpg', '.jpeg', '.webp', '.gif', '.svg', '.webm', '.mp4', '.glb',
         '.gltf', '.ktx2', '.wasm', '.mp3', '.ogg', '.wav', '.m4a', '.woff2', '.ttf', '.otf', '.hdr'}
CACHE = Path(os.environ.get('V18_CACHE', ROOT.parent / 'website-cache'))
if os.name == 'nt' and CACHE.resolve().drive.lower() != 'd:':
    raise SystemExit('Set V18_CACHE to the project cache on D:')
ENV = {**os.environ, 'TMP': str(CACHE/'tmp'), 'TMPDIR': str(CACHE/'tmp'), 'TEMP': str(CACHE/'tmp'),
       'npm_config_cache': str(CACHE/'npm'), 'PYTHONDONTWRITEBYTECODE': '1', 'PYTHONUTF8': '1'}
ENV.setdefault('V18_SOURCES', str(ROOT.parent/'v18-sources'))


def require(ok, message):
    if not ok:
        raise SystemExit('[v18] ' + message)


def git(*args):
    return sp.check_output(['git', *args], cwd=ROOT, env=ENV)


def files(tree):
    items = git('ls-tree', '-r', '-z', tree).decode().split('\0')
    result = {}
    for item in filter(None, items):
        info, path = item.split('\t', 1)
        mode, _, sha = info.split()
        require(mode in ('100644', '100755'), 'unsupported entry type')
        result[path] = sha
    return result


def check_assets(paths, notices, credits):
    # pack-sync validates generated packs/fonts. Other public files need a source and license record.
    for path in paths:
        if not path.startswith('site/public/') or path.startswith(('site/public/packs/', 'site/public/fonts/')):
            continue
        if Path(path).suffix.lower() in MEDIA:
            relative = path.removeprefix('site/public/')
            records = notices.splitlines() + credits(path).splitlines()
            require(any((relative in row or Path(relative).name in row)
                        and re.search(r'https?://|procedural-original|owner-original', row)
                        and re.search(r'\[[^\]]+\]|CC0|CC-BY|Apache|MIT|OFL|procedural-original|owner-original', row)
                        for row in records), 'public asset origin or license not found in notices or adjacent CREDITS.md')


def quick(tree, base):
    entries = files(tree)
    before = files(base)
    frozen = ('tools/protected-160.blobs', 'tools/protected-160.sha256')
    require(all(entries.get(p) == before[p] for p in frozen), 'protected baseline changed')
    protected = [line.split(' ', 1) for line in git('show', base+':'+frozen[0]).decode().splitlines()
                 if line and not line.startswith('#')]
    require(len(protected) == 160 and all(entries.get(p) == sha for sha, p in protected)
            and sum(p.startswith('site/public/people/') for p in entries) == 156, 'protected inputs differ')
    require(not any(p.lower().startswith(VIDEO) and p.lower().endswith(('.webm', '.mp4', '.mov'))
                    for p in entries), 'local intro media must remain untracked')
    entry = git('show', tree+':AGENTS.md')
    require(entry == git('show', tree+':CLAUDE.md') and 0 < len(entry.splitlines()) <= 10, 'entry points disagree')
    checkpoint = json.loads(git('show', tree+':CONTINUE_HERE.json'))['currentCheckpoint']
    for path in (checkpoint['handoff'], checkpoint['brief'], checkpoint['workerPolicy']['plan']):
        require(path in entries, 'missing checkpoint target')
    changes = {p for p, sha in entries.items() if before.get(p) != sha}
    def credits(path):
        path = Path(path).with_name('CREDITS.md').as_posix()
        return git('show', tree+':'+path).decode() if path in entries else ''

    check_assets(changes, git('show', tree+':site/public/third-party-notices.txt').decode(), credits)
    docs = [tree+':'+p for p in (CORE, checkpoint['brief'], checkpoint['workerPolicy']['plan'])]
    sp.run([sys.executable, '-B', '-X', 'utf8', 'tools/v18_doc_lint.py',
            '--constitution-ref', tree+':'+A1, '--code-ref', tree, *docs], cwd=ROOT, check=True, env=ENV)
    for path in changes:
        if Path(path).name.lower().startswith('.env') or path.lower().endswith(('.pem', '.key')):
            require(False, 'sensitive file in candidate')
    print('[v18] candidate', tree[:12], '160/160, rules and entry points OK', flush=True)


def require_build(code, output, dist):
    require(code == 0, 'build failed, refusing stale or partial output')
    clean = re.sub(r'\x1b\[[0-9;]*m', '', output)
    reports = [json.loads(line) for line in clean.splitlines()
               if line.startswith('{') and '"protectedSha"' in line]
    require(any(r.get('mode') == 'check' and r.get('exit') == 0 and r.get('protectedSha')
                for r in reports), 'pack-sync check missing')
    require(not re.search(r'(?:larger than|exceed(?:s|ed)?|>)\s*500\s*k[bB]', clean, re.I),
            'chunk size warning')
    status = re.search(r'\[public-people\] 155 people, keys ok=true, .*?hits=(\d+) .*?limit=155, added=0, basis=6\b', clean)
    require(status and int(status[1]) <= 155, 'public scan missing or invalid')
    require((dist/'index.html').is_file() and (dist/'.vite/manifest.json').is_file(), 'missing app entry')
    require(not (dist/'v18/intro').exists() and 'bootStudyIntro' not in (dist/'index.html').read_text('utf8'),
            'experimental video or player in public build')
    print(status[0], flush=True)


def build(tree):
    # A new directory per invocation. Neither the working tree nor an old dist can stand in for the commit.
    tmp = CACHE/'tmp'
    tmp.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=tmp, prefix='v18-check-') as directory:
        folder = Path(directory)
        archive = folder/'candidate.tar'
        sp.run(['git', 'archive', '--format=tar', '-o', str(archive), tree, 'site', 'tools'],
               cwd=ROOT, env=ENV, check=True)
        with tarfile.open(archive) as source:
            source.extractall(folder, filter='data')
        site = folder/'site'
        dist = site/'dist'
        require(not dist.exists() and not (site/'node_modules').exists(), 'generated files in source tree')
        npm = shutil.which('npm.cmd' if os.name == 'nt' else 'npm')
        require(npm, 'npm unavailable')
        sp.run([npm, 'ci', '--offline', '--ignore-scripts', '--no-fund', '--no-audit'], cwd=site, env=ENV, check=True)
        r = sp.run([npm, 'run', 'build'], cwd=site, env=ENV, stdout=sp.PIPE, stderr=sp.STDOUT)
        log = r.stdout.decode('utf8', 'replace')
        if r.returncode:
            print(log[-1700:], file=sys.stderr)
        require_build(r.returncode, log, dist)
        # Run the existing C6/C9/C5 checks against this build on loopback only.
        import v18_gate19_checks as checks
        receipt = folder/'build.md'
        receipt.write_text('构建 SHA-256 ' + checks.dist_digest(dist)[0], 'utf8')
        pages = {'/'+p.relative_to(dist).as_posix(): p.read_bytes() for p in dist.rglob('*') if p.is_file()}
        pages['/'] = pages['/index.html']
        with checks.serve(pages) as (url, _):
            sp.run([sys.executable, '-B', '-X', 'utf8', 'tools/v18_gate19_checks.py', 'quick',
                    '--receipt', receipt, '--dist', dist, '--url', url], cwd=folder, env=ENV, check=True)


def main(mode):
    require(mode in ('commit', 'merge', 'push', 'check'), 'unknown operation')
    if mode == 'push':
        for line in sys.stdin:
            _, target, branch, base = line.split()
            if branch != BRANCH:
                continue
            require('0'*40 not in (target, base), 'branch creation/deletion requires separate handling')
            git('merge-base', '--is-ancestor', base, target)
            tree = git('rev-parse', target+'^{tree}').decode().strip()
            quick(tree, base)
            build(tree)
        return
    if mode != 'check' and git('rev-parse', '--abbrev-ref', 'HEAD').decode().strip() != BRANCH.removeprefix('refs/heads/'):
        return
    tree = git('write-tree').decode().strip()
    quick(tree, 'HEAD')
    if mode != 'commit' or sp.run(['git', 'rev-parse', '-q', '--verify', 'MERGE_HEAD'],
                                   cwd=ROOT, stdout=sp.DEVNULL).returncode == 0:
        build(tree)


if __name__ == '__main__':
    main(sys.argv[1])
