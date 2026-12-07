from pathlib import Path
import hashlib,json,sys
from urllib.request import urlopen
from urllib.parse import quote
from record import save
root=Path.cwd();ev=root/'交付/V18_视觉验收/19.3b-r3';old=ev.parent/'19.3b-r2/production'
def sha(b):return hashlib.sha256(b).hexdigest()
def files(folder):
 return {p.relative_to(folder).as_posix():sha(p.read_bytes()) for p in sorted(folder.rglob('*')) if p.is_file()}
dist=files(root/'site/dist')
def sign(d):return sha(''.join(f'{k}\0{d[k]}\n' for k in sorted(d)).encode())
url=sys.argv[1]
served={k:sha(urlopen(url+quote(k)).read()) for k in dist}
assert served==dist
stage=sys.argv[2]
if stage=='baseline':
 assert sign(dist)=='5e3ee7cf4612f8b082afa1244ac979f484304baddfe9452c09f6ee10e8ba17a9'
 integrity={k:files(root/k) for k in ['交付/V18_视觉验收/19.3b-r2','交付/V18_接力/19.3b_对照/r2','交付/V18_视觉验收/19.3b-r1','交付/V18_接力/19.3b_对照/r1','交付/V18_视觉验收/19.3b','交付/V18_接力/19.3b-r1_对照']}
 save(ev/'diagnosis/baseline-evidence.json',integrity)
else:
 for k,d in json.loads((ev/'diagnosis/baseline-evidence.json').read_text('utf8')).items():assert d==files(root/k),k
expected=json.loads((old/'verified-hashes.json').read_text('utf8'))
assert all(dist[k]==v==sha((root/'site/public'/k).read_bytes()) for k,v in expected['publicAndDistAndHttp'].items())
for k,v in expected['sceneInputs'].items():assert sha((root.parent/'v18-sources/study/V18_19.3b-r1'/k).read_bytes())==v
for k,v in expected['renderPairs'].items():assert [sha((root.parent/'website-cache/tmp/19.3b-repeat'/s/k).read_bytes()) for s in ('render-1','render-2')]==v
dest=ev/'diagnosis' if stage=='baseline' else ev
save(dest/'build.json',dict(stage='19.3b-r3',round=stage,distSha256=sign(dist),verifiedLoopbackSHA256=sign(served),fileCount=len(dist),preview=url,base='./',indexSha256=dist['index.html'],sourceCommit='ca12e9dfbf9722e9c5e9e72d7c0fed442055846e',errors=0,chunkWarnings=0,perfGateSHA256=sha((root/'tools/v18_perf_gate.py').read_bytes())))
assert sha((root/'tools/v18_perf_gate.py').read_bytes())==json.loads((old/'build.json').read_text('utf8'))['perfGateSHA256']
save(dest/'verified-hashes.json',dict(published=expected['publicAndDistAndHttp'],sceneInputs=expected['sceneInputs'],renderPairs=expected['renderPairs'],prototype={p.name:sha(p.read_bytes()) for p in Path('C:/Users/lanyangyang/Desktop/V18_资料/原型/卷二').glob('R[12]*.html')}))
print(stage,sign(dist),len(dist))

