import hashlib,io,json,sys
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import quote
from PIL import Image, ImageChops
out=Path(__file__).resolve().parent;prior=out.parent/'19.3b-审美返工-B4'
def read(file):return json.loads(file.read_text('utf-8-sig'))
def dump(path,x):path.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n','utf8')
def h(b):return hashlib.sha256(b).hexdigest()
site=Path('site/dist');url='http://127.0.0.1:4495/'
local={p.relative_to(site).as_posix():h(p.read_bytes()) for p in site.rglob('*') if p.is_file()}
expected=read(prior/'dist-manifest.json')
assert local==expected and all(h(urlopen(url+quote(k)).read())==v for k,v in local.items())
stamp=h(''.join(f'{k}\0{v}\n' for k,v in sorted(local.items())).encode())
assert stamp=='47a8676ced8fbae7f71a84878239cf9b0395a8e7613ad58c827be2dcbe0e475e'
enc=read(prior/'encoding.json'); rows={}
for p in (site/'v18/poster').glob('*.webp'):
    assert p.read_bytes()==(Path('site/public/v18/poster')/p.name).read_bytes()
    im=Image.open(p).convert('RGB');r,g,b=im.split();mx=ImageChops.lighter(ImageChops.lighter(r,g),b)
    rows[p.stem]=dict(sha256=h(p.read_bytes()),bytes=p.stat().st_size,peak=mx.getextrema()[1],atLeast250=sum(mx.histogram()[250:]))
for r in enc['four']: assert rows[r['name']]==r['final'] and r['pngCeiling']==236
for name,old in enc['ten'].items():assert rows[name]['sha256']==old['before']==old['after']
assert all(r['atLeast250']==0 for r in rows.values()) and len(rows)==14
assert h((site/'share/og-1200x630.webp').read_bytes())==enc['shareSHA256']
dump(out/'verified.json',dict(files=len(local),sha256=stamp,url=url,webp=rows,shareSHA256=enc['shareSHA256'],fourInputPeaks=[r['pngCeiling'] for r in enc['four']],tenIdentical=True))

