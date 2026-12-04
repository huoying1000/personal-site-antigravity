"""Encode the original Cycles renders and fingerprint each derivative."""
import hashlib
import json
import sys
from pathlib import Path
from PIL import Image

ROOT=Path(__file__).resolve().parents[2]
CACHE=Path(__file__).resolve().parent/'cache'
OUT=ROOT/'site/public/v17/plates'
QA=ROOT/'交付/V17_视觉验收'

def pack(control):
    folder=CACHE/('gallery-control' if control else 'gallery-seven')
    periods=('afternoon','night') if control else ('predawn','morning','noon','afternoon','dusk','night','late_night')
    rows=[]
    for fit,size in [('wide',(2480,1334)),('narrow',(1086,960))]:
        for period in periods:
            for layer in ('plate','poster'):
                name=f'{layer}-{period}-{fit}'
                source=folder/(name+'.png')
                target=OUT/(name+'.webp')
                with Image.open(source) as im:
                    assert im.size==size
                    for q in (85,82,79,76,73,70,67):
                        im.convert('RGB').save(target,'WEBP',quality=q,method=5)
                        if target.stat().st_size<=140000 or layer=='plate':break
                assert layer=='plate' or target.stat().st_size<=140000
                rows.append(dict(name=target.name,size=size,quality=q,bytes=target.stat().st_size,
                      masterSha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                      sha256=hashlib.sha256(target.read_bytes()).hexdigest()))
    report=QA/('12.5' if control else '12.6')
    report.mkdir(parents=True,exist_ok=True)
    (report/'media.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':pack('--control' in sys.argv)
