"""Turn Cycles masters into budgeted sRGB plates and projected grayscale masks."""
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

root=Path(__file__).resolve().parents[2]
cache=root/'tools/blender/cache/reader-desk'
assets=root/'site/public/v17/reader-plates'
assets.mkdir(parents=True,exist_ok=True)
qa=root/'交付/V17_视觉验收/GateB2'
periods=json.loads((qa/'reader-rig.json').read_text(encoding='utf8'))['profiles']
records={}
def save(image,name,limit):
    path=assets/(name+'.webp')
    for quality in range(92,39,-3):
        image.save(path,quality=quality,method=6)
        if path.stat().st_size <= limit: break
    else: raise ValueError(name)
    records[name]=dict(bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),quality=quality,size=image.size)
for name in periods:
    with Image.open(cache/(name+'.png')) as img:
        save(img,name,180000)
        save(img.crop((0,0,1600,738)).resize((780,360),Image.Resampling.LANCZOS),name+'-rim',90000)
coords=json.loads((cache/'mask-anchors.json').read_text())
size=(800,500)
for name in ('leaf_shadow','steam','lamp_glow'):
    mask=Image.new('L',size)
    pen=ImageDraw.Draw(mask)
    if name=='leaf_shadow':
        for poly in coords['leaves']:
            pen.polygon([(int(x*800)-5,int(y*500)+7) for x,y in poly],fill=215)
        blur=2.4
    else:
        x,y=coords['cup' if name=='steam' else 'lamp']
        x,y=x*800,y*500
        if name=='steam':
            pen.ellipse((x-8,y-23,x+8,y+4),fill=210)
            blur=4
        else:
            pen.polygon([(x-6,y),(x+18,y-6),(x+215,y+115),(x+97,y+170)],fill=215)
            blur=28
    save(mask.filter(ImageFilter.GaussianBlur(blur)),name+'_mask',35000)
(qa/'reader-plates.json').write_text(json.dumps(records,indent=2)+'\n',encoding='utf8')
