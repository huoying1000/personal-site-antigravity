"""Run from repository root using the preceding review's unmodified Blender PNGs."""
from pathlib import Path
from hashlib import sha256
from io import BytesIO
import json, os, sys
from PIL import Image, ImageChops
root=Path.cwd()
sys.path.insert(0, str(root/'tools'))
from v18_poster_build import encode
out=Path(__file__).resolve().parent
previous=out.parent/'19.3b-审美返工'
directory=root/'site/public/v18/poster'
source=Path(os.environ['TMP'])/'19.3b-art-r1/render-1'
names=['study-morning-780w','study-noon-1440w','study-noon-780w','study-afternoon-1440w']
def h(data):return sha256(data).hexdigest()
def save(path,obj):path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n','utf8')
def stats(data):
    with Image.open(BytesIO(data)) as im:
        bands=im.convert('RGB').split()
        mx=ImageChops.lighter(ImageChops.lighter(bands[0],bands[1]),bands[2])
        return dict(bytes=len(data),sha256=h(data),peak=mx.getextrema()[1],atLeast250=sum(mx.histogram()[250:]))
expected=json.loads((previous/'candidate-changes.json').read_text('utf8'))['files']
assert all(h((root/k).read_bytes())==v for k,v in expected.items())
before={p.stem:stats(p.read_bytes()) for p in directory.glob('*.webp')}
old=json.loads((previous/'asset-pixels.json').read_text('utf8'))
assert all(before[Path(r['path']).stem]['sha256']==r['sha256'] for r in old)
manifestPath=directory/'posters.v1.json';manifest=json.loads(manifestPath.read_text('utf8'))
share=root/'site/public/share/og-1200x630.webp'
shareBefore=h(share.read_bytes())
edits={};results=[]
for name in names:
    path=directory/(name+'.webp')
    with Image.open(source/(name+'.png')) as src:
        im=src.convert('RGB')
    peak=max(v for _,v in im.getextrema())
    # Apply a continuous highlight shoulder only above 210. The identical
    # scalar channel curve preserves neutral highlights and leaves all shadows intact.
    ceiling=min(236,peak)
    table=[v if v<=210 else round(210+(v-210)*(ceiling-210)/(peak-210)) for v in range(256)]
    adjusted=im.point([min(255,v) for v in table]*3)
    payload=encode(adjusted,60000)
    final=stats(payload)
    assert final['atLeast250']==0 and final['bytes']<=60000,(name,final)
    edits[path]=payload
    _,period,width=name.split('-')
    manifest['study'][period][width]['bytes']=len(payload)
    results.append(dict(name=name,original=before[name],final=final,pngPeak=peak,knee=210,pngCeiling=ceiling))
# All four independent encodes must pass before updating assets or byte accounting.
for p,data in edits.items():p.write_bytes(data)
save(manifestPath,manifest)
after={p.stem:stats(p.read_bytes()) for p in directory.glob('*.webp')}
others={k:dict(before=v['sha256'],after=after[k]['sha256']) for k,v in before.items() if k not in names}
assert len(others)==10 and all(r['before']==r['after'] for r in others.values())
assert all(not v['atLeast250'] for v in after.values())
assert h(share.read_bytes())==shareBefore
allowed={p.relative_to(root).as_posix() for p in [*edits,manifestPath]}
assert all(h((root/k).read_bytes())==v for k,v in expected.items() if k not in allowed)
save(out/'encoding.json',dict(four=results,ten=others,shareSHA256=shareBefore,allowedPaths=sorted(allowed),allPriorCandidateChangesChecked=True,bytes=sum(v['bytes'] for v in after.values())))
print(json.dumps(results,ensure_ascii=False))

