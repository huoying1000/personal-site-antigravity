"""Inspect actual viewport boxes, control contrast and keyboard operation."""
from argparse import ArgumentParser
from contextlib import ExitStack
from datetime import datetime
from pathlib import Path
import json
import re
from playwright.sync_api import sync_playwright
from check_v17_assets import ROOT, serve
from check_v17_atmosphere import luma
from check_seven_clocks import TIMES
from site_audit import launch

def main(dist,out):
    out.mkdir(parents=True,exist_ok=True)
    rows=[]
    with ExitStack() as stack,sync_playwright() as pw:
        url=serve(stack,dist)
        browser,_=launch(pw.chromium,None)
        for width,height in [(1440,900),(390,844),(360,740)]:
            for period,time in TIMES.items():
                page=browser.new_page(viewport={'width':width,'height':height},timezone_id='Asia/Shanghai',
                    has_touch=width<500,reduced_motion='reduce')
                page.clock.set_fixed_time(datetime.fromisoformat(f'2026-06-15T{time}:00+08:00'))
                page.goto(url)
                page.locator(f'[data-v17-poster="{period}"]').evaluate('e=>e.decode()')
                row=page.evaluate("""() => {
                  const box=e=>{const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]};
                  const items=[...document.querySelectorAll('.desk-entries button,.gallery-hours-options button,.desk-colophon a,.desk-top-actions > button,.a2-settings summary')];
                  return {overflow:document.documentElement.scrollWidth-innerWidth,
                    footer:box(document.querySelector('.desk-colophon')),
                    targets:items.map(box),
                    contrast:[...document.querySelectorAll('.desk-entry-title,.desk-entry-meta,.gallery-entry-number,.gallery-hours-options button,.desk-colophon a')]
                      .map(e=>[e.textContent,getComputedStyle(e).color]),
                    background:getComputedStyle(document.querySelector('.desk-home')).backgroundColor,
                    surface:getComputedStyle(document.querySelector('.desk-entries')).backgroundColor,
                    ring:getComputedStyle(document.querySelector('.desk-home')).getPropertyValue('--gallery-focus').trim()};
                }""")
                assert row['overflow']==0 and row['footer'][1]+row['footer'][3]<=height+0.5,(width,period,row)
                assert all(x>=0 and x+w<=width+.1 and w>=44 and h>=44 for x,y,w,h in row['targets']),(width,period,row['targets'])
                def rgb(value):return list(map(float,re.findall(r"[\d.]+",value)))
                background=rgb(row['background'])[:3]
                surface=rgb(row['surface'])
                backgrounds=[background]
                if len(surface)==4:backgrounds.append([surface[i]*surface[3]+channel*(1-surface[3]) for i,channel in enumerate(background)])
                def ratio(a,b):return (max(luma(a),luma(b))+.05)/(min(luma(a),luma(b))+.05)
                row['minimumContrast']=min(ratio(rgb(value)[:3],b) for _,value in row['contrast'] for b in backgrounds)
                row['focusContrast']=min(ratio(tuple(bytes.fromhex(row['ring'][1:])),b) for b in backgrounds)
                assert row['minimumContrast']>=6 and row['focusContrast']>=3,(width,period,row)
                if period in ('afternoon','night'):
                    page.screenshot(path=out/f'{width}-{period}.png')
                group=page.get_by_role('radiogroup',name='书房时段')
                start=group.get_by_role('radio',name='随时间')
                start.focus()
                start.press('End')
                last=group.get_by_role('radio',name='凌晨')
                assert last.get_attribute('aria-checked')=='true' and last.evaluate('e=>e===document.activeElement')
                last.press('ArrowRight')
                assert start.get_attribute('aria-checked')=='true' and start.evaluate('e=>e===document.activeElement')
                rows.append(dict(width=width,height=height,period=period,**row))
                page.close()
        browser.close()
    (out/'layout.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
    print(len(rows),'layout cases passed')

if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('--dist',type=Path,default=ROOT/'site/dist')
    p.add_argument('--out',type=Path,default=ROOT/'回退预览/12.7/layout')
    a=p.parse_args()
    main(a.dist.resolve(),a.out)
