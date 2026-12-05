"""Rephotograph Gate C and the C-2 lighting candidate at the same camera and time."""
from pathlib import Path
from contextlib import ExitStack
from types import SimpleNamespace
import json, sys
from PIL import Image, ImageDraw, ImageFont, ImageStat
from playwright.sync_api import sync_playwright
from blender.check_v17_assets import serve
from check_v17_room_camera import enter,idle
from check_v17_gate_c import clock
from check_v17_room_stage import ROOT
from site_audit import Audit,launch

OUT=ROOT/'交付/V17_视觉验收/GateC2'
raw=ROOT/'回退预览/14.6/release/comparison'
raw.mkdir(parents=True,exist_ok=True)
edges={'predawn':'151b24','morning':'cfd5d9','noon':'d5cec1','day':'cfc4b3','dusk':'1d1410','night':'0d0907','late_night':'090706'}
boxes={'backPlaster':(.714,.271,.721,.278),'lowerWalnut':(.49,.871,.513,.882),'studioEdge':(.07,.39,.12,.50)}
samples={}
with ExitStack() as stack,sync_playwright() as pw:
    previous=serve(stack,ROOT/'回退预览/14.4/交付版')
    current=serve(stack,ROOT/'回退预览/14.6/candidate/dist')
    audit=Audit(SimpleNamespace(url=current,baseline_url=previous,out=raw))
    audit.browser,engine=launch(pw.chromium,None)
    for variant,url in [('C',previous),('C2',current)]:
        audit.args.url=url
        for width in (1440,390):
            with audit.page(width,base=url) as page:
                c=enter(audit,page)
                for period in (edges if variant=='C2' else ('day','night','late_night')):
                    clock(page,period)
                    idle(page,c)
                    f=raw/f'{variant}-{width}-{period}.png'
                    c.screenshot(path=f)
                    im=Image.open(f).convert('RGB');w,h=im.size
                    samples[f.stem]={'dimensions':[w,h],'eye':c.get_attribute('data-room-eye'),
                                     'gpu':c.get_attribute('data-room-renderer')}
                    if variant=='C2':
                        rgb=im.getpixel((int(w*.02),int(h*.15)))
                        target=tuple(bytes.fromhex(edges[period]))
                        assert max(abs(a-b) for a,b in zip(rgb,target))<=2,(period,width,rgb,target)
                        samples[f.stem].update(edgeObserved=rgb,edgeTarget=target,normalizedXY=[.02,.15])
                    if width==1440:
                        samples[f.stem]['medianRGB']={name:ImageStat.Stat(im.crop(tuple(round(v*(w if i%2==0 else h))
                            for i,v in enumerate(box)))).median for name,box in boxes.items()}
    audit.browser.close()
for width in (1440,390):
    for period in ('day','night','late_night'):
        old,new=[Image.open(raw/f'{v}-{width}-{period}.png').convert('RGB') for v in ('C','C2')]
        a,b=[samples[f'{v}-{width}-{period}'] for v in ('C','C2')]
        assert old.size==new.size and a['eye']==b['eye']
        if period=='late_night':continue
        for im in (old,new): im.thumbnail((890,550))
        w,h=old.size
        comp=Image.new('RGB',(2*w+10,h+36),'#27221d')
        comp.paste(old,(0,36));comp.paste(new,(w+10,36))
        pen=ImageDraw.Draw(comp)
        font=ImageFont.truetype('msyh.ttc',17)
        clock='15:30' if period=='day' else '21:30'
        for x,title in ((10,'Gate C'),(w+20,'Gate C-2 · 14.6')):
            pen.text((x,6),f'{title}    {clock}    {width} CSS px',fill='#f4e8d3',font=font)
        comp.save(OUT/f'14.6-compare-{width}-{period}.jpg',quality=90)
(OUT/'14.6-same-camera.json').write_text(json.dumps({'boxes':boxes,'samples':samples},ensure_ascii=False,indent=2),encoding='utf8')

if '--write-posters' in sys.argv:
    for width,limit,suffix in [(1440,1440,''),(390,900,'-small')]:
        for period in ('day','night'):
            image=Image.open(raw/f'C2-{width}-{period}.png').convert('RGB')
            image.thumbnail((limit,limit),Image.Resampling.LANCZOS)
            image.save(ROOT/f'site/public/v17/room-{period}{suffix}.webp',quality=88,method=6)
