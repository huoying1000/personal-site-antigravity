"""Verify the Gate A index at the tested CSS viewports."""
from contextlib import ExitStack
from argparse import ArgumentParser
from pathlib import Path
from io import BytesIO
import re
from PIL import Image
import json
from datetime import datetime

from playwright.sync_api import sync_playwright
from check_v17_assets import ROOT, serve
from site_audit import launch
from check_v17_atmosphere import luma


def main(dist):
    out=ROOT/'回退预览/12.4/入口'
    out.mkdir(parents=True, exist_ok=True)
    results={}
    with ExitStack() as stack, sync_playwright() as pw:
        url=serve(stack, dist)
        browser, executable=launch(pw.chromium,None)
        for width,height in [(1440,900),(390,844),(360,740)]:
            for time in ('15:30','22:00'):
                page=browser.new_page(viewport=dict(width=width,height=height), has_touch=width<500,
                                      timezone_id='Asia/Shanghai')
                page.clock.set_fixed_time(datetime.fromisoformat(f'2026-12-04T{time}:00+08:00'))
                page.goto(url)
                page.locator('.desk-frame[data-mode=ready]').wait_for()
                page.locator('canvas.desk-canvas').wait_for()
                key=f"{width}-{time.replace(':','')}"
                page.screenshot(path=out/f'{key}.png', animations='disabled')
                page.locator('.a2-settings summary').click()
                row=page.evaluate("""() => {
                  const main=document.querySelector('.redesign-desk');
                  const selectors='.desk-top-actions > button,.a2-settings summary,.desk-entries button,.desk-colophon a,.a2-settings-panel select,.sound-trigger';
                  const items=[...main.querySelectorAll(selectors)].filter(e=>e.getClientRects().length);
                  const rect=e=>{const b=e.getBoundingClientRect();return [b.x,b.y,b.width,b.height]};
                  return {overflow:document.documentElement.scrollWidth-innerWidth, canvas:rect(main.querySelector('.desk-frame')),
                    entries:[...main.querySelectorAll(".desk-entries button")].map(rect),
                    controls:items.map(e=>[e.getAttribute('aria-label')||e.textContent.trim(),rect(e)])};
                }""")
                assert row['overflow']==0, row
                assert all(w>=44 and h>=44 and x>=0 and x+w<=width+.01 for _,(x,y,w,h) in row['controls']),row
                assert all(y>=row['canvas'][1]+row['canvas'][3]-1 for x,y,w,h in row['entries']),row
                page.locator('.a2-settings summary').click()
                probes=page.locator('.a2-masthead h1,.desk-signed,.desk-top-actions > button,.a2-settings summary,.desk-entry-title,.desk-entry-meta,.desk-colophon a')
                colors=probes.evaluate_all("""items=>items.map(e=>[e.textContent.trim(),getComputedStyle(e).color])""")
                css=page.add_style_tag(content=""".a2-masthead h1,.desk-signed,.desk-top-actions > button,
                  .a2-settings summary,.desk-entry-title,main.redesign-desk .desk-entries button .desk-entry-meta,.desk-colophon a{
                    opacity:0!important;
                  }""")
                row['contrast']={}
                for i,(name,color) in enumerate(colors):
                    rgb=tuple(map(int,re.findall(r"\d+",color)[:3]))
                    picture=Image.open(BytesIO(probes.nth(i).screenshot())).convert('RGB')
                    levels=[luma(picture.getpixel((int(picture.width*x),picture.height//2))) for x in (.2,.5,.8)]
                    ink=luma(rgb)
                    ratio=min((max(ink,v)+.05)/(min(ink,v)+.05) for v in levels)
                    row['contrast'][name]=round(ratio,2)
                    assert ratio>=4.5,(key,name,ratio,rgb,levels)
                css.evaluate('e=>e.remove()')
                results[key]=row
                page.close()
        browser.close()
    (out/'touchpoints.json').write_text(json.dumps(dict(executable=executable,checks=results),ensure_ascii=False,indent=2)+'\n', encoding='utf8')


if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('--dist',type=Path,default=ROOT/'site/dist')
    main(parser.parse_args().dist.resolve())
