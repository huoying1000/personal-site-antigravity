from pathlib import Path
import os,sys,hashlib,json,subprocess
repo=Path.cwd();sys.path.insert(0,str(repo/'tools'))
import version as v
name='V18_19.3b-r4_poster';base='V18_19.3b-r1_poster'
mirror=Path(os.environ['TMPDIR'])/'19.3b-probe-compare'/'snapshot-inputs'
frozen={'CONTINUE_HERE.json','交付/V18_进度看板.md','交付/V18_接力/协调者交接_01.md'}
extras={p.relative_to(repo).as_posix() for p in (repo/'交付/V18_接力').glob('19.3b_*.md')}
def head(path):return subprocess.check_output(['git','show','HEAD:'+path])
for src in v.snapshot_inputs(name):
 key=src.relative_to(repo).as_posix()
 if key in extras:continue
 dest=mirror/key;dest.parent.mkdir(parents=True,exist_ok=True)
 if key in frozen:dest.write_bytes(head(key))
 else:os.link(src,dest)
v.work=mirror
# Standard v18 archives omit build metadata .vite; include this one public manifest for exact 1007-file restore.
manifest=Path('site/dist/.vite/manifest.json');target=mirror/manifest
target.parent.mkdir(parents=True,exist_ok=True);os.link(repo/manifest,target)
source=v.snapshot_inputs
def inputs(ver):
 yield from source(ver)
 yield target
v.snapshot_inputs=inputs
v.save(name,'19.3b r3 product accepted on hardware under the approved cold Chromium protocol; D-16 once; 19.3b-r4 evidence.',base)
with v.candidate(name) as (z,names):
 ledger=json.loads((repo/'交付/V18_视觉验收/19.3b-探测对照/r3-manifest.json').read_text('utf8'))
 dist={k[len('site/dist/'):]:hashlib.sha256(z.read(k)).hexdigest() for k in names if k.startswith('site/dist/')}
 assert dist==ledger and all(z.read(k)==head(k) for k in frozen) and all(k not in names for k in extras)
 stamp=hashlib.sha256(''.join(f'{k}\0{dist[k]}\n' for k in sorted(dist)).encode()).hexdigest()
rec=v.snapshot_receipt(name)
print(json.dumps({'name':name,'sha256':rec['sha256'],'base':base,'distFiles':len(dist),'restoredDistSha256':stamp,'coordinationMembersFromHEAD':sorted(frozen),'untrackedCardsExcluded':sorted(extras)},ensure_ascii=False))

