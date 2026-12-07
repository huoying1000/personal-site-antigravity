from pathlib import Path
from hashlib import sha256
from urllib.request import urlopen
from urllib.parse import quote
import subprocess,json
o=Path('交付/V18_视觉验收/19.3b-探测对照')
def read(p):return json.loads(p.read_text('utf-8-sig'))
def write(k,d):(o/k).write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n','utf8')
def h(b):return sha256(b).hexdigest()
old=read(o.parent/'19.3a-r2/build.json')
p=Path('版本快照/V18_19.3a-r2_first-screen.json');s=read(p)
assert h(p.with_suffix('.zip').read_bytes())==s['sha256']
refs={k.removeprefix('site/dist/'):v for k,v in s['files'].items() if k.startswith('site/dist/')}
refs['.vite/manifest.json']=old['viteManifestSha256']
accepted=json.loads(subprocess.check_output(['git','show','5a9588f:交付/V18_视觉验收/19.3a-r2/build.json']).decode('utf8'))
assert accepted==old
results={}
for name,url,inventory,expect in [('19.3a',old['preview'],refs,old['distSha256']),('r3','http://127.0.0.1:4491/',read(o.parent/'19.3b-同协议/r3-manifest.json'),read(o.parent/'19.3b-r3/build.json')['distSha256'])]:
 actual={k:h(urlopen(url+quote(k)).read()) for k in sorted(inventory)}
 assert actual==inventory
 digest=h(''.join(f'{k}\0{v}\n' for k,v in actual.items()).encode())
 assert digest==expect
 if name=='r3':assert all(h((Path('site/dist')/k).read_bytes())==v for k,v in actual.items())
 write(name+'-manifest.json',actual);results[name]=dict(url=url,sha256=digest,files=len(actual))
results['snapshot']={'name':s['version'],'sha256':s['sha256'],'acceptanceCommit':subprocess.check_output(['git','rev-parse','5a9588f'],text=True).strip()}
write('builds.json',results);print(results)

