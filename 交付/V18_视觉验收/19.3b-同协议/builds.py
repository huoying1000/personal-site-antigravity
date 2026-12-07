from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen
from hashlib import sha256
import json,re
out=Path('交付/V18_视觉验收/19.3b-同协议')
def save(name,value):(out/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n','utf8')
def digest(b):return sha256(b).hexdigest()
dist=Path('site/dist')
paths={p.relative_to(dist).as_posix() for p in dist.rglob('*') if p.is_file()}
orig=out.parent/'19.3b-r2/production'
buildlog=(orig/'build-final.log').read_text('utf-8-sig')
assets=set(re.findall(r'dist/(assets/[^\s\x1b]+)',re.sub(r'\x1b\[[0-9;]*m','',buildlog)))
assert len(assets)==len([p for p in paths if p.startswith('assets/')]),len(assets)
r2={p for p in paths if not p.startswith('assets/') and not p.endswith('F1-400-reader.woff2')}|assets
r={}
for rev,port,files,source in [('r2',4490,r2,orig),('r3',4491,paths,out.parent/'19.3b-r3')]:
 expected=json.loads((source/'build.json').read_text('utf8'))['distSha256']
 url=f'http://127.0.0.1:{port}/'
 inventory={p:digest(urlopen(url+quote(p)).read()) for p in sorted(files)}
 stamp=digest(''.join(f'{p}\0{h}\n' for p,h in inventory.items()).encode())
 assert stamp==expected,(rev,stamp,expected)
 if rev=='r3':
  assert all(digest((dist/p).read_bytes())==v for p,v in inventory.items())
 save(rev+'-manifest.json',inventory)
 r[rev]={'url':url,'sha256':stamp,'files':len(files),'sameAsRetained':True}
save('builds.json',r)
print(r)

