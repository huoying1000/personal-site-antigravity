"""Verify the paper, ribbon and lamp in the 12.3 production browser."""
import argparse
from contextlib import ExitStack
from datetime import datetime
import json
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw
from playwright.sync_api import sync_playwright

from check_v17_assets import ROOT, serve
from site_audit import launch


def check(out):
    out.mkdir(exist_ok=True, parents=True)
    cases = {}
    with ExitStack() as stack, sync_playwright() as pw:
        url = serve(stack, ROOT / 'site/dist')
        browser, engine = launch(pw.chromium, None)
        for width, height in ((1440, 900), (390, 844)):
            page = browser.new_page(viewport={'width':width,'height':height}, has_touch=width==390,
                                    timezone_id='Asia/Shanghai', device_scale_factor=2)
            page.clock.set_fixed_time(datetime.fromisoformat('2026-06-15T15:30:00+08:00'))
            audio = []
            page.on('request', lambda request: audio.append(request.url)
                    if request.resource_type=='media' or '/audio/' in request.url else None)
            page.goto(url + '?atmosphere=off')
            frame = page.locator('.desk-frame[data-mode=ready][data-desk-version=v17]')
            canvas = frame.locator('canvas')
            frame.wait_for()
            fold = 'document.querySelector(".desk-canvas")?.d2Inspect?.info().paperMotion.degrees'
            entry = page.locator('[data-desk-entry=story]')
            frame.screenshot(path=out/f'{width}-rest.png')
            base = canvas.evaluate('c=>c.d2Inspect.info().paperMotion')
            for _ in range(30):
                page.keyboard.press('Tab')
                if entry.evaluate('e=>e===document.activeElement'):
                    break
            assert entry.evaluate("e=>e.matches(':focus-visible')")
            page.wait_for_function(f'{fold} === 11')
            keyboard = canvas.evaluate('c=>c.d2Inspect.info().paperMotion')
            assert all(a > b+4 for a,b in zip(keyboard['layers'],base['layers'])), (base,keyboard)
            frame.screenshot(path=out/f'{width}-keyboard.png')
            page.keyboard.press('Tab')
            page.wait_for_function(f'{fold} === 0')
            coords = canvas.evaluate("""c=>{
              const r=c.getBoundingClientRect(), i=c.d2Inspect;
              const hits={story:[], lamp:[]};
              for(let y=1;y<25;y++)for(let x=1;x<34;x++){
                const u=x/34,v=y/25, id=i.pick(u,v,true);
                if(id in hits)hits[id].push([r.x+r.width*u,r.y+r.height*v]);
              }
              return Object.fromEntries(Object.entries(hits).map(([k,v])=>[k,v[Math.floor(v.length/2)]]));
            }""")
            if width==1440:
                page.mouse.move(*coords['story'])
                page.wait_for_function(f'{fold} === 11')
                frame.screenshot(path=out/'1440-mouse.png')
                page.mouse.click(*coords['story'])
                page.wait_for_function("""() => {
                  const pose=JSON.parse(document.querySelector('.desk-canvas').dataset.foldFrame);
                  return pose.phase==='opening' && pose.angle>=11;
                }""")
                handoff_start=canvas.evaluate('c=>JSON.parse(c.dataset.foldFrame).angle')
                page.keyboard.press('Escape')
                page.mouse.move(5,5)
                page.wait_for_function(f'{fold} === 0')
                page.mouse.move(*coords['lamp'])
                page.wait_for_function("document.querySelector('canvas.desk-canvas').d2Inspect.info().paperMotion.lamp.weight>.18")
                lamp_hover = canvas.evaluate('c=>c.d2Inspect.info().paperMotion.lamp')
                page.mouse.move(5,5)
                page.wait_for_function("document.querySelector('canvas.desk-canvas').d2Inspect.info().paperMotion.lamp.weight===0")
            else:
                lamp_hover = handoff_start = None
            canvas.evaluate("""c=>{window.poses=[];
              new MutationObserver(()=>window.poses.push({...JSON.parse(c.dataset.foldFrame),
                ...c.d2Inspect.info().paperMotion})).observe(c,{attributes:true,attributeFilter:['data-fold-frame']});
            }""")
            if width==390:
                entry.tap()
            else:
                entry.click()
            page.wait_for_function(f'{fold} > 2')
            page.keyboard.press('Escape')
            page.wait_for_function(f'{fold} === 0')
            assert page.locator('#reader-body').count()==0
            if width==390:
                entry.tap()
            else:
                entry.click()
            page.locator('.reader-panel[data-story-id=P110] #reader-body').wait_for()
            page.locator('.close-reader').click()
            page.wait_for_function(f'{fold} === 0')
            assert entry.evaluate('e=>e===document.activeElement')
            if width==1440:
                box=frame.bounding_box()
                page.mouse.move(box['x']+.15*box['width'],box['y']+.45*box['height'])
                page.mouse.move(box['x']+.7*box['width'],box['y']+.45*box['height'],steps=6)
                page.wait_for_timeout(240)
            ribbon_samples=page.evaluate('window.poses.map(p=>p.ribbon)')
            assert all(abs(value)<=1.8 for value in ribbon_samples)
            if width==1440:
                assert max(map(abs,ribbon_samples))>.15, ribbon_samples
            page.mouse.move(5,5)
            page.locator('.a2-settings summary').click()
            canvas.evaluate('() => window.poses.length=0')
            light = page.get_by_role('combobox',name='场景光照')
            light.select_option('night')
            page.wait_for_function("document.querySelector('canvas.desk-canvas').d2Inspect.info().paperMotion.lamp.weight===1")
            poses = page.evaluate('window.poses')
            warmup = [dict(now=p['now'],**p['lamp']) for p in poses if p['lamp']['moving'] and p['lamp']['weight']<=1]
            start = next(i for i in range(len(warmup)-1,-1,-1) if warmup[i]['weight']==0)
            warmup = warmup[start:]
            assert len(warmup)>=4 and max(p['weight'] for p in warmup)<1, (warmup, poses[-12:])
            assert warmup[-1]['progress'] >= .85, warmup
            assert warmup[1]['warm'] > warmup[1]['weight']
            assert not audio,audio
            cases[str(width)]=dict(base=base,keyboard=keyboard,rays=coords,lampHover=lamp_hover,openingFromPreview=handoff_start,
                warmup=warmup,ribbonSamples=ribbon_samples,firstVisitAudioRequests=audio,mouseHover=width==1440,
                storyEscapeAndReturn=True,gpu=canvas.evaluate('c=>c.d2Inspect.info().gpu'))
            page.close()
        page = browser.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce')
        page.goto(url)
        page.locator('.desk-frame[data-mode=poster]').wait_for()
        assert page.locator('.desk-canvas').count()==0
        page.locator('[data-desk-entry=story]').focus()
        page.keyboard.press('Enter')
        page.locator('#reader-body').wait_for()
        cases['reduced']={'canvas':False,'keyboardReader':True}
        cases['browser']={'version':browser.version,'executable':engine}
        browser.close()
    for width in (1440,390):
        with Image.open(out/f'{width}-rest.png') as a, Image.open(out/f'{width}-keyboard.png') as b:
            a,b=a.convert('RGB'),b.convert('RGB')
            delta=ImageChops.difference(a,b)
            changed=sum(n for v,n in delta.convert('L').getcolors(256) if v>=8)
            cases[str(width)]['changedPixelsAt8Luma']=changed
            assert changed>100
            if width==1440:
                a.thumbnail((865,466))
                b.thumbnail(a.size)
                panel=Image.new('RGB',(a.width,a.height*2+54),'#211914')
                ink=ImageDraw.Draw(panel)
                ink.text((12,8),'REST',fill='white')
                panel.paste(a,(0,24))
                ink.text((12,a.height+33),'KEYBOARD FOCUS / 11 DEG',fill='white')
                panel.paste(b,(0,a.height+54))
                panel.save(out/'12_3_hover_popup_compare.png')
    (out/'paper-motion.json').write_text(json.dumps(cases,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print('PASS',[(key,cases[key]['changedPixelsAt8Luma']) for key in ('1440','390')])


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=ROOT/'回退预览/12.3/纸艺')
    check(parser.parse_args().out)
