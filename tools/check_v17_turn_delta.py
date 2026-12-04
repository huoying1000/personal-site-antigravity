"""Measure the moving desk at the same input time in three locally served builds."""
from argparse import ArgumentParser
from datetime import datetime, timedelta, timezone
from pathlib import Path
import json
from PIL import Image
from playwright.sync_api import sync_playwright
from site_audit import launch, local_url
from v17_visual_audit import delta

def sample(browser, url, out, hour):
    page=browser.new_page(viewport={'width':1440,'height':900},device_scale_factor=1)
    start=datetime(2026,6,15,12,tzinfo=timezone.utc)
    try:
        mode='day' if hour=='afternoon' else 'night'
        page.add_init_script(f"localStorage.setItem('v11:lighting-mode:1','{mode}')")
        page.clock.install(time=start)
        page.goto(url)
        page.wait_for_function("document.querySelector('.desk-canvas')?.d2Inspect")
        page.clock.pause_at(start+timedelta(minutes=1))
        page.clock.run_for(160)
        page.locator('[data-desk-entry=story]').focus()
        page.keyboard.press('Enter')
        page.clock.run_for(308)
        box=page.locator('.desk-canvas').bounding_box()
        page.screenshot(path=out)
        return [round(box['x']),round(box['y']),round(box['x']+box['width']),round(box['y']+box['height'])]
    finally:
        page.close()

def main():
    p=ArgumentParser(description=__doc__)
    for name in ('v16','gate_a2','current'): p.add_argument(name,type=local_url)
    p.add_argument('out',type=Path)
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    report={}
    with sync_playwright() as pw:
        browser,_=launch(pw.chromium,None)
        for hour in ('afternoon','night'):
            frames={}
            for key in ('v16','gate_a2','current'):
                path=args.out/f'{key}-{hour}-308.png'
                box=sample(browser,getattr(args,key),path,hour)
                with Image.open(path) as img: frames[key]=(img.convert('RGB'),box)
            row={}
            for key in ('v16','gate_a2'):
                original,rect=frames[key]
                new,other=frames['current']
                crop=[(max if i<2 else min)(a,b) for i,(a,b) in enumerate(zip(rect,other))]
                row[key]=dict(roi=crop,**delta(original.crop(crop),new.crop(crop)))
            report[hour]=row
        browser.close()
    (args.out/'motion-delta.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    print(report)
    assert all(r['v16']['oneMinusSsim']>=.18 for r in report.values())
if __name__=='__main__': main()
