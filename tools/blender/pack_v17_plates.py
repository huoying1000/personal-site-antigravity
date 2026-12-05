"""Encode native Cycles masters with Pillow; keep masters and .blend outside public assets."""
from hashlib import sha256
import json
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageStat

ROOT=Path(__file__).resolve().parents[2]
QA=ROOT/'交付/V17_视觉验收'
V17=ROOT/'site/public/v17'
OUT=V17/'plates'
SOURCE=Path(__file__).resolve().parent/'cache/light-masters'
CLOCKS=('dawn','noon','afternoon','dusk','night')
SIZES={'wide':(2480,1334),'narrow':(1086,960)}
OUT.mkdir(parents=True,exist_ok=True)

def run():
    rows=[]
    pairs={}
    overview=Image.new('RGB',(1504,1180),'#20251e')
    draw=ImageDraw.Draw(overview)
    try:
        typeface=ImageFont.truetype('georgia.ttf',26)
    except OSError:
        typeface=ImageFont.load_default(size=26)
    labels=('07:00   DAYBREAK','12:30   MIDDAY','15:30   CASEMENT','17:45   AMBER','22:00   LAMPLIGHT')
    for i,clock in enumerate(CLOCKS):
        for fit,size in SIZES.items():
            pair=[]
            for layer in ('plate','poster'):
                slug=f'{layer}-{clock}-{fit}'
                source=SOURCE/(slug+'.png')
                target=OUT/(slug+'.webp')
                with Image.open(source) as native:
                    im=native.convert('RGB')
                assert im.size==size
                im.save(target,'WEBP',quality=86,method=6)
                with Image.open(target) as f:
                    decoded=f.convert('RGB')
                err=ImageStat.Stat(ImageChops.difference(im,decoded)).mean
                rows.append(dict(file=target.name,bytes=target.stat().st_size,dimensions=size,
                    sha256=sha256(target.read_bytes()).hexdigest(),masterSHA256=sha256(source.read_bytes()).hexdigest(),
                    meanAbsoluteRGB8=err))
                pair.append(decoded)
                if layer=='poster' and fit=='wide':
                    im.thumbnail((720,330),Image.Resampling.LANCZOS)
                    x=22+(i%2)*746;y=18+(i//2)*386
                    overview.paste(im,(x,y))
                    draw.text((x,y+336),labels[i],font=typeface,fill='#e5d9bc')
            change=ImageChops.difference(*pair)
            pairs[f'{clock}-{fit}']=ImageStat.Stat(change).mean
            assert sum(pairs[f'{clock}-{fit}'])>1
    overview.save(QA/'11_4_five_clocks_overview.png',optimize=True)
    total=sum(row['bytes'] for row in rows)
    report=dict(format='RGB WebP / display sRGB / quality 86, method 6',bytes=total,files=rows,
                platePosterMeanAbsoluteRGB=pairs,source='Local Cycles renders of approved V14 geometry/P110 + authored V17 assets.')
    (QA/'11.4_媒体清单.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
    print(f'{len(rows)} files, {total} bytes')
    assert len(list(OUT.glob('*.webp')))==20 and total<2400000, 'Review media budget before delivery.'
if __name__=='__main__':run()
