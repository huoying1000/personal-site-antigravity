"""Sample the real desk turn under a controlled RAF clock, then exercise native history."""
import argparse
import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
from site_audit import launch, local_url

ENTRY = '[data-desk-entry=story]'
READ = '.reader-overlay:not([inert]) .reader-copy'
STATE = """() => {
  const c=document.querySelector('.desk-canvas'), r=document.querySelector('.reader-overlay:not([inert])');
  const {turn,gpu}=c.d2Inspect.info();
  return {...JSON.parse(c.dataset.foldFrame), ...turn, gpu,
    handoff:JSON.parse(c.dataset.foldHandoff || 'null'), reader:!!r,
    focus:{tag:document.activeElement.tagName, classes:document.activeElement.className,
      entry:document.activeElement.dataset.deskEntry || null, id:document.activeElement.id}, hash:location.hash, opacity:r && +getComputedStyle(r).opacity,
    sheet:r && getComputedStyle(r.querySelector('.reader-copy')).backgroundColor};
}"""


def replay(browser, url, out, width, hour):
    h=900 if width==1440 else 844
    context=browser.new_context(viewport={'width':width,'height':h}, has_touch=width==390)
    try:
        page=context.new_page()
        page.add_init_script(f"localStorage.setItem('v11:lighting-mode:1','{hour}')")
        start=datetime(2026,6,15,12,tzinfo=timezone.utc)
        page.clock.install(time=start)
        page.goto(url)
        page.wait_for_function("document.querySelector('.desk-canvas')?.d2Inspect")
        page.evaluate("document.fonts.ready")
        page.clock.pause_at(start+timedelta(minutes=1))
        page.clock.run_for(160)
        base=page.evaluate(STATE)
        # The clock stays stopped during screenshot encoding.
        page.locator(ENTRY).focus()
        page.keyboard.press('Enter')
        samples=[]
        elapsed=0
        for percentage, mark in [(20,112),(55,308),(85,476),(100,576)]:
            page.clock.run_for(mark-elapsed)
            elapsed=mark
            row=page.evaluate(STATE)
            row.update(percent=percentage, sampleMs=mark)
            assert row['reader']==(percentage>=85),row
            assert row['bowM']>0 if percentage<100 else row['bowM']==0,row
            path=out/f'{width}-{hour}-{percentage}.png'
            page.screenshot(path=path)
            row['frame']=path.name
            samples.append(row)
        end=samples[-1]
        assert 0 < samples[2]['opacity'] < 1 and end['opacity']==1
        assert abs(base['fov']-end['fov']-3)<.001
        assert abs(math.dist(end['eye'],end['aim'])/math.dist(base['eye'],end['aim'])-.72)<.001
        assert .70<=end['handoff']['t']<=.74,end['handoff']
        page.keyboard.press('Escape')
        page.clock.run_for(650)
        home=page.evaluate(STATE)
        assert home['phase']=='idle' and home['turn']==0 and home['bowM']==0,home
        # Check focus separately with the native compositor, clock and history.
        return dict(base=base,samples=samples,returned=home)
    finally:
        context.close()


def interrupt(browser,url):
    page=browser.new_page()
    try:
        page.goto(url)
        page.wait_for_function("document.querySelector('.desk-canvas')?.d2Inspect")
        page.locator(ENTRY).focus()
        page.keyboard.press('Enter')
        page.keyboard.press('Enter')
        page.wait_for_function("JSON.parse(document.querySelector('.desk-canvas').dataset.foldFrame).angle>1")
        page.keyboard.press('Escape')
        page.wait_for_function("JSON.parse(document.querySelector('.desk-canvas').dataset.foldFrame).phase==='idle'")
        assert not page.locator(READ).count() and page.locator(ENTRY).evaluate('b=>b===document.activeElement')
        cancelled=page.evaluate(STATE)
        # Native RAF timestamps, independent of virtual-clock frame sampling.
        page.evaluate("""() => {
          const c=document.querySelector('.desk-canvas');
          window.nativeTrace=[];
          new MutationObserver(()=>{
            const f=JSON.parse(c.dataset.foldFrame);
            const item={phase:f.phase,now:f.now,angle:f.angle,bowM:c.d2Inspect.info().turn.bowM};
            if(nativeTrace.length<300) nativeTrace.push(item);
          }).observe(c,{attributes:true,attributeFilter:['data-fold-frame']});
        }""")
        page.locator(ENTRY).click()
        page.locator(READ).wait_for()
        page.wait_for_function("JSON.parse(document.querySelector('.desk-canvas').dataset.foldFrame).phase==='reading'")
        nativeHandoff=page.evaluate(STATE)['handoff']
        page.keyboard.press('Escape')
        page.wait_for_function("document.activeElement.matches('[data-desk-entry=story]')")
        page.wait_for_function("JSON.parse(document.querySelector('.desk-canvas').dataset.foldFrame).phase==='idle'")
        trace=page.evaluate("nativeTrace")
        for phase in ['opening','reading','returning','idle']:
            assert any(f['phase']==phase for f in trace),phase
        page.locator('.desk-resume-btn').click()
        page.locator(READ).wait_for()
        page.go_back()
        page.wait_for_function("document.activeElement.matches('.desk-resume-btn')")
        page.go_forward()
        page.locator(READ).wait_for()
        page.keyboard.press('Escape')
        page.wait_for_function("document.activeElement.matches('.desk-resume-btn')")
        return dict(earlyEsc=cancelled,nativeTrace=trace,handoff=nativeHandoff, forwardResumeEscFocus='.desk-resume-btn')
    finally:
        page.close()


def handoff_interruptions(browser,url):
    page=browser.new_page()
    try:
        page.goto(url)
        page.wait_for_function("document.querySelector('.desk-canvas')?.d2Inspect")
        results={}
        # Press Esc from the first native frame in which the reader exists.
        page.locator(ENTRY).click()
        page.wait_for_function("document.querySelector('.reader-overlay:not([inert]) .reader-copy') !== null")
        before=page.evaluate(STATE)
        page.keyboard.press('Escape')
        page.wait_for_function("document.activeElement.matches('[data-desk-entry=story]')")
        page.wait_for_function("JSON.parse(document.querySelector('.desk-canvas').dataset.foldFrame).phase==='idle'")
        results['afterCommitEsc']=dict(before=before,returned=page.evaluate(STATE))
        # A same-document back traversal can also arrive before commit.
        page.evaluate("history.pushState(null,'','#cover')")
        page.locator(ENTRY).click()
        page.wait_for_function("JSON.parse(document.querySelector('.desk-canvas').dataset.foldFrame).phase==='opening'")
        page.go_back()
        page.wait_for_timeout(650)
        after=page.evaluate(STATE)
        assert after['phase']=='idle' and not after['hash'] and not after['reader'],after
        results['beforeCommitPopstate']=after
        return results
    finally:
        page.close()


def paper_hours(browser,url):
    page=browser.new_page(reduced_motion='reduce')
    try:
        results={}
        for hour in ['predawn','morning','noon','afternoon','dusk','night','late_night']:
            if not results: page.goto(url)
            page.evaluate("hour=>localStorage.setItem('v11:lighting-mode:1',hour)",hour)
            page.goto(url)
            page.reload()
            page.locator(ENTRY).click()
            page.locator(READ).wait_for()
            row=page.evaluate("""() => ({period:document.documentElement.dataset.period,
              sheet:getComputedStyle(document.querySelector('.reader-copy')).backgroundColor,
              canvas:!!document.querySelector('.desk-canvas'),hash:location.hash})""")
            assert row['period']==hour and not row['canvas'] and row['hash']=='#story=P110',row
            page.keyboard.press('Escape')
            page.wait_for_function("document.activeElement.matches('[data-desk-entry=story]')")
            results[hour]=row
        return results
    finally:
        page.close()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url',type=local_url)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    out=args.out
    out.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as playwright:
        browser,exe=launch(playwright.chromium,None)
        results=dict(browser=browser.version,exe=exe,sequences={})
        for width,hour in [(1440,'afternoon'),(390,'night')]:
            results['sequences'][str(width)]=replay(browser,args.url,out,width,hour)
        results['history']=interrupt(browser,args.url)
        results['interruptions']=handoff_interruptions(browser,args.url)
        results['reducedHours']=paper_hours(browser,args.url)
        browser.close()
    (out/'turn.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf8')
    montage=Image.new('RGB',(1320,536),'#29251e')
    pen=ImageDraw.Draw(montage)
    for i,width in enumerate([1440,390]):
        for j,sample in enumerate(results['sequences'][str(width)]['samples']):
            with Image.open(out/sample['frame']) as shot:
                shot.thumbnail((328,229))
                montage.paste(shot,(330*j+(330-shot.width)//2,268*i))
            pen.text((330*j+8,268*i+235),f"{width}px   {sample['percent']}%   FOV {sample['fov']:.1f}   bow {1000*sample['bowM']:.1f} mm",fill='#eee3cb')
    montage.save(out/'13_1_flip_sequence.png')
    print('PASS',out)

if __name__=='__main__':
    main()
