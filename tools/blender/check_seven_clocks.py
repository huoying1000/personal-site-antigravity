"""Measure the right-hand paper at first GPU submission and after presentation, in the same visit."""
import argparse
import base64
from contextlib import ExitStack
from datetime import datetime
import io
import json
from pathlib import Path
from urllib.parse import urlsplit
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
from check_v17_assets import ROOT, serve
from site_audit import launch

TIMES={'predawn':'05:15','morning':'07:30','noon':'12:00','afternoon':'15:30',
       'dusk':'18:15','night':'21:30','late_night':'01:30'}
# Two unprinted portions of the right page, between gutter and card and below its lip.
PATCHES={'wide':[(.414,.62,.452,.74),(.49,.782,.58,.806)],
         'narrow':[(.456,.60,.508,.697),(.56,.70,.69,.747)]}
INIT="""() => {
  let release;
  const gate=new Promise(resolve=>release=resolve);
  window.releaseDesk=release;
  window.v15A1Gate=()=>gate;
  new MutationObserver(records=>{
    if(window.firstGPU)return;
    const frame=records.find(r=>r.attributeName==='data-frame-count')?.target;
    const canvas=frame?.querySelector('.desk-canvas');
    if(!canvas)return;
    const copy=document.createElement('canvas');
    copy.width=canvas.width; copy.height=canvas.height;
    copy.getContext('2d').drawImage(canvas,0,0);
    window.firstGPU=copy.toDataURL();
  }).observe(document,{subtree:true,attributes:true,attributeFilter:['data-frame-count']});
}"""

def levels(im,patches):
    w,h=im.size
    values=[]
    for left,top,right,bottom in patches:
        rect=(round(left*w),round(top*h),round(right*w),round(bottom*h))
        arr=np.asarray(im.crop(rect).convert('RGB'),dtype=float)/255
        lin=np.where(arr<=.04045,arr/12.92,((arr+.055)/1.055)**2.4)
        values.append(dict(rgb8=(arr.mean(axis=(0,1))*255).round(2).tolist(),
            linearY=float((lin@np.array([.2126,.7152,.0722])).mean()),pixels=arr.shape[0]*arr.shape[1]))
    return values

def mean_y(samples):
    return sum(x['linearY']*x['pixels'] for x in samples)/sum(x['pixels'] for x in samples)

def manual_and_resume(browser,url):
    page=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Shanghai')
    page.clock.set_fixed_time(datetime.fromisoformat('2026-06-15T09:05:00+08:00'))
    page.goto(url)
    page.locator('.desk-frame[data-mode=ready]').wait_for()
    frame=page.locator('.desk-frame')
    details=page.locator('.a2-settings')
    details.locator('summary').click()
    picker=page.get_by_role('combobox',name='场景光照')
    observed=[]
    for period in TIMES:
        value='day' if period=='afternoon' else period
        picker.select_option(value)
        page.wait_for_function("p=>{const clock=document.querySelector('.desk-canvas').d2Inspect.info().clock; return clock.first===p && clock.second===p;}",arg=period)
        minute=int(TIMES[period][:2])*60+int(TIMES[period][3:])
        assert frame.get_attribute('data-poster-minute')==str(minute)
        observed.append([value,period,minute])
    page.reload()
    page.locator('.desk-frame[data-mode=ready][data-light=late_night]').wait_for()
    picker=page.get_by_role('combobox',name='场景光照')
    page.locator('.a2-settings summary').click()
    picker.select_option('auto')
    page.clock.set_fixed_time(datetime.fromisoformat('2026-06-16T01:30:00+08:00'))
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    page.locator('.desk-frame[data-light=late_night][data-poster-minute="90"]').wait_for()
    page.close()
    return dict(selections=observed,restoredAfterReload='late_night',autoResume='01:30 late_night')

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--quick',action='store_true')
    parser.add_argument('--dist',type=Path,default=ROOT/'site/dist')
    parser.add_argument('--out',type=Path,default=ROOT/'回退预览/12.6/clock')
    args=parser.parse_args()
    out=args.out;out.mkdir(exist_ok=True,parents=True)
    rows=[]
    with ExitStack() as stack,sync_playwright() as pw:
        url=serve(stack,args.dist.resolve());browser,_=launch(pw.chromium,None)
        for width,height,fit in [(1440,900,'wide'),(390,844,'narrow')]:
            for key,time in TIMES.items():
                if args.quick and key not in ('night','late_night'):continue
                page=browser.new_page(viewport={'width':width,'height':height},has_touch=width==390,timezone_id='Asia/Shanghai')
                requests=[]
                page.on('request',lambda r:requests.append(r.url))
                page.add_init_script('('+INIT+')()')
                page.clock.set_fixed_time(datetime.fromisoformat('2026-06-15T'+time+':00+08:00'))
                page.goto(url)
                poster=page.locator('[data-v17-poster="'+key+'"]')
                poster.evaluate('e=>e.decode()')
                frame=page.locator('.v14-stage')
                before=frame.screenshot()
                page.evaluate('window.releaseDesk()')
                page.wait_for_function('!!window.firstGPU')
                page.locator('.desk-frame[data-mode=ready]').wait_for()
                page.wait_for_timeout(450)
                after=frame.screenshot()
                gpu=base64.b64decode(page.evaluate('window.firstGPU').split(',')[1])
                selected=page.locator('.desk-canvas').evaluate('e=>e.d2Inspect.info().clock')
                media=[urlsplit(u).path for u in requests if '/v17/plates/' in u]
                assert set(m.rsplit('/',1)[1] for m in media)=={f'{layer}-{key}-{fit}.webp' for layer in ('plate','poster')},media
                assert selected['first']==selected['second']==key,selected
                values={}
                for tag,raw in [('poster',before),('first',gpu),('live',after)]:
                    im=Image.open(io.BytesIO(raw))
                    values[tag]=levels(im,PATCHES[fit])
                    (out/f'{width}-{key}-{tag}.png').write_bytes(raw)
                ref=mean_y(values['poster'])
                delta={k:round(100*(mean_y(values[k])/ref-1),3) for k in ('first','live')}
                rows.append(dict(viewport=[width,height],time=time,period=key,clock=selected,media=media,patches=PATCHES[fit],
                    samples=values,relativeLuminanceDeltaPercent=delta))
                print(width,key,delta,flush=True)
                page.close()
        controls=manual_and_resume(browser,url) if not args.quick else None
        version=browser.version;browser.close()
    issues=[(r['viewport'],r['period']) for r in rows if r['period'] in ('night','late_night')
            and any(abs(v)>=3 for v in r['relativeLuminanceDeltaPercent'].values())]
    (out/'seams.json').write_text(json.dumps(dict(browser=version,rows=rows,manual=controls,issues=issues),indent=2)+'\n',encoding='utf8',newline='\n')
    if issues:raise SystemExit(1)
if __name__=='__main__':main()
