"""Exercise 12.1 in Chrome with time, pointer, and versioned asset fault injections."""
import argparse
from contextlib import ExitStack
from datetime import datetime
from statistics import median
import json
import math
from pathlib import Path
import sys

from playwright.sync_api import sync_playwright

from check_v17_assets import ROOT, serve
from site_audit import launch

FRAME='.desk-frame'
CANVAS='.desk-canvas'
POINTS='e=>({camera:e.d2Inspect.info().viewMatrix, anchors:e.d2Inspect.anchors(), pointer:e.d2Inspect.pointer(), draws:e.d2Inspect.info().draws, overscan:e.d2Inspect.info().overscan})'

def wait_version(page,version):
    page.locator(f'{FRAME}[data-mode=ready][data-desk-version={version}]').wait_for()

def coordinate(page,target):
    return page.locator(CANVAS).evaluate("""(el,id)=>{
      const rect=el.getBoundingClientRect();
      const inspect=el.d2Inspect;
      const anchors=inspect.anchors();
      const [x,y]=anchors[id==='story'?'hinge':'board'].actual;
      const [w,h]=inspect.info().size;
      for (const dy of [0,-.025,-.05,-.08,.025,.05]) {
        for (const dx of [0,.02,-.02,.05,-.05]) {
          const u=x/w+dx, v=y/h+dy;
          if(inspect.pick(u,v)===id)return [rect.x+rect.width*u,rect.y+rect.height*v];
        }
      }
      throw Error('No ray target near '+id);
    }""",target)

def opened_story(page):
    page.locator('.reader-panel[data-story-id=P110] #reader-body').wait_for()

def fault_test(page,url,pattern,code,late=False):
    hits=[]
    def intercept(route):
        hits.append(route.request.url.split('/v17/')[-1])
        route.fulfill(status=code,body='not a valid scene asset')
    page.route(pattern,intercept)
    page.goto(url)
    if late:
        wait_version(page,'v17')
        page.locator('.a2-settings summary').click()
        page.get_by_role('combobox',name='场景光照').select_option('night')
    wait_version(page,'v14')
    page.locator('[data-desk-entry=story]').click()
    opened_story(page)
    assert hits
    return {'fault':pattern,'http':code,'requests':hits,'after':'v14, P110 readable'}

def run(output):
    output.mkdir(parents=True,exist_ok=True)
    result={}
    with ExitStack() as stack:
        url=serve(stack,ROOT/'site/dist')
        with sync_playwright() as p:
            browser,_=launch(p.chromium,None)
            depth={}
            for width,height in [(1440,900),(390,844)]:
                ctx=browser.new_context(viewport={'width':width,'height':height},device_scale_factor=2 if width==1440 else 3,
                         has_touch=width==390,timezone_id='Asia/Shanghai')
                page=ctx.new_page()
                page.clock.set_fixed_time(datetime.fromisoformat('2026-06-15T15:30:00+08:00'))
                page.goto(url+'?style=physical&atmosphere=off')
                wait_version(page,'v17')
                canvas=page.locator(CANVAS)
                box=canvas.bounding_box()
                before=canvas.evaluate(POINTS)
                note=page.locator('[data-desk-entry=people]').bounding_box()
                canvas.evaluate("""e=>{
                    window.drawClock=[];
                    new MutationObserver(()=>{if(e.dataset.foldFrame)window.drawClock.push(JSON.parse(e.dataset.foldFrame))})
                      .observe(e,{attributes:true,attributeFilter:['data-fold-frame']});
                }""")
                for u,v in [(.15,.43),(.85,.52)]:
                    page.mouse.move(box['x']+box['width']*u,box['y']+box['height']*v,steps=12)
                    page.wait_for_timeout(1550)
                after=canvas.evaluate(POINTS)
                observed=page.evaluate('window.drawClock')
                intervals=[b['now']-a['now'] for a,b in zip(observed,observed[1:])
                           if b['index']>a['index'] and 0<b['now']-a['now']<100]
                submissions=[frame['submitMs'] for frame in observed]
                changed_note=page.locator('[data-desk-entry=people]').bounding_box()
                page.wait_for_timeout(320)
                still=canvas.evaluate(POINTS)
                assert still['draws']==after['draws'], (before,after,still)
                displacement=math.dist(before['anchors']['board']['actual'],after['anchors']['board']['actual'])
                css_move=math.hypot(changed_note['x']-note['x'],changed_note['y']-note['y'])
                if width==1440:
                    assert before['camera']!=after['camera'] and css_move>1 and displacement>1 and 1<after['overscan']<=1.045
                else:
                    assert before['camera']==after['camera'] and css_move==0 and displacement==0
                # Editorial layout leaves the card and board exposed for the ray tests.
                page.goto(url)
                wait_version(page,'v17')
                if width==1440:
                    box=canvas.bounding_box()
                    page.mouse.move(box['x']+.89*box['width'],box['y']+.40*box['height'],steps=10)
                    page.wait_for_timeout(400)
                targets={name:coordinate(page,name) for name in ('story','people')}
                if width==390:
                    page.touchscreen.tap(*targets['story'])
                else:
                    page.mouse.click(*targets['story'])
                opened_story(page)
                page.locator('.close-reader').click()
                page.locator('.reader-overlay').wait_for(state='detached')
                assert page.locator('[data-desk-entry=story]:focus').count()==1
                depth[str(width)]={'viewBefore':before,'viewAfter':after,'idleDraws':[after['draws'],still['draws']],
                                    'boardDisplacementAssetPx':displacement,'tagDisplacementCssPx':css_move,
                                    'verifiedRaysCss':targets,'ranPhysicalStory':True,
                                    'activeFrameIntervalsMs':intervals,
                                    'activeMedianFrameMs':median(intervals) if intervals else None,
                                    'medianCpuSubmitMs':median(submissions) if submissions else None}
                depth[str(width)]['gpu']=canvas.evaluate('e=>e.d2Inspect.info().gpu')
                ctx.close()
            result['depth']=depth
            result['assets']=[]
            for pattern,code in [('**/v17/desk-v17.glb',404),('**/v17/layers-v17.json',404),
                    ('**/v17/lighting-v17.json',200),('**/v17/plates/plate-*.webp',404),('**/v17/plates/poster-*.webp',404)]:
                ctx=browser.new_context(viewport={'width':390,'height':844},has_touch=True,timezone_id='Asia/Shanghai')
                page=ctx.new_page()
                page.clock.set_fixed_time(datetime.fromisoformat('2026-06-15T15:30:00+08:00'))
                result['assets'].append(fault_test(page,url,pattern,code))
                ctx.close()
            ctx=browser.new_context(viewport={'width':390,'height':844},has_touch=True,timezone_id='Asia/Shanghai')
            page=ctx.new_page()
            page.clock.set_fixed_time(datetime.fromisoformat('2026-06-15T15:30:00+08:00'))
            result['assets'].append(fault_test(page,url,'**/v17/plates/plate-night-narrow.webp',404,late=True))
            ctx.close()
            result['clocks']=[]
            for clock in ('07:00','12:30','15:30','17:45','22:00','23:59','00:01'):
                ctx=browser.new_context(viewport={'width':390,'height':844},has_touch=True,timezone_id='Asia/Shanghai')
                page=ctx.new_page()
                page.clock.set_fixed_time(datetime.fromisoformat(f'2026-06-15T{clock}:00+08:00'))
                page.goto(url)
                wait_version(page,'v17')
                profile=page.locator(CANVAS).evaluate('e=>e.d2Inspect.info().clock')
                poster=page.locator('[data-v17-poster]').evaluate_all("els=>els.map(e=>e.dataset.v17Poster)")
                assert poster[0]==profile['first'] and poster[-1]==profile['second']
                if clock in ('23:59','00:01'):
                    assert profile['first']=='night' and profile['second']=='dawn'
                else:
                    expected={'07:00':'dawn','12:30':'noon','15:30':'afternoon','17:45':'dusk','22:00':'night'}[clock]
                    assert profile['first']==profile['second']==expected and profile['mix']==0
                result['clocks'].append({'clock':clock,'profile':profile,'poster':poster})
                ctx.close()
            result['browser']=browser.version
            browser.close()
    (output/'runtime.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print('12.1 cameras, physical ray, idle, and asset faults passed')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=ROOT/'回退预览/12.1')
    run(parser.parse_args().out)
