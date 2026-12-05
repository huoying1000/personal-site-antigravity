"""Sample the compositor at real RAF poses and exercise native cancellation/history."""
import json,sys
from pathlib import Path
from contextlib import ExitStack
from datetime import datetime,timedelta,timezone
from PIL import Image,ImageDraw
from playwright.sync_api import sync_playwright
from check_v17_page_turn import ENTRY,READ,STATE,interrupt,handoff_interruptions,paper_hours
from site_audit import launch
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools/blender'))
from check_v17_assets import serve

def sequence(browser,url,width,clock,out):
    ctx=browser.new_context(viewport={'width':width,'height':900 if width==1440 else 844},has_touch=width==390)
    try:
        page=ctx.new_page()
        page.add_init_script(f"localStorage.setItem('v11:lighting-mode:1','{clock}')")
        start=datetime(2026,12,5,12,tzinfo=timezone.utc)
        page.clock.install(time=start)
        page.goto(url)
        page.wait_for_function("document.querySelector('.desk-canvas')?.d2Inspect")
        page.evaluate('document.fonts.ready')
        page.clock.pause_at(start+timedelta(minutes=1))
        page.clock.run_for(160)
        rows=[]
        def capture():
            data=page.evaluate(STATE)
            data['image']=f'{width}-{len(rows)}.png'
            page.screenshot(path=out/data['image'])
            rows.append(data)
        capture()
        page.locator(ENTRY).focus()
        page.keyboard.press('Enter')
        # Each extraction is the closest 16ms display sample to the specified angle.
        elapsed=0
        for mark in [256,336,400,496,832]:
            page.clock.run_for(mark-elapsed)
            elapsed=mark
            capture()
        assert all(r['segments']==[28,18] for r in rows)
        assert all(abs(r['degrees']-goal)<10 for r,goal in zip(rows,[0,35,75,115,150,165])),[(r['degrees'],r['phase']) for r in rows]
        assert max(r['bowM'] for r in rows)>.04 and max(r['cornerLagM'] for r in rows)>.017
        assert max(r['shadowOpacity'] for r in rows)>.26 and rows[-1]['shadowOpacity']==0
        assert abs(rows[0]['fov']-rows[-1]['fov']-3.5)<.001
        assert rows[-1]['reader'] and rows[-1]['opacity']==1
        assert .72<=rows[-1]['handoff']['t']<.76,rows[-1]
        page.keyboard.press('Escape')
        page.clock.run_for(720)
        home=page.evaluate(STATE)
        assert home['phase']=='idle' and home['degrees']==0
        return dict(frames=rows,returned=home)
    finally:ctx.close()

def committed_back(browser,url):
    """Use the acknowledged overlap frame to issue a native same-document back."""
    page=browser.new_page(viewport={'width':390,'height':844},has_touch=True)
    try:
        page.goto(url)
        page.wait_for_function("document.querySelector('.desk-canvas')?.d2Inspect")
        page.evaluate("""() => {
          const watch=new MutationObserver(()=>{
            const reader=document.querySelector('.reader-overlay[data-desk-turn]:not([inert])');
            if(!reader) return;
            watch.disconnect();
            window.backDuringTurn=JSON.parse(document.querySelector('.desk-canvas').dataset.foldFrame);
            history.back();
          });
          watch.observe(document.body,{childList:true,subtree:true});
        }""")
        page.locator(ENTRY).tap()
        page.wait_for_function("window.backDuringTurn && !location.hash && document.activeElement.matches('[data-desk-entry=story]')")
        page.wait_for_function("JSON.parse(document.querySelector('.desk-canvas').dataset.foldFrame).phase==='idle'")
        before=page.evaluate("window.backDuringTurn")
        assert before['phase']=='opening' and 0<before['turn']<1,before
        assert not page.locator(READ).count()
        return dict(before=before,after=page.evaluate(STATE))
    finally:page.close()


def adjacent(browser,url):
    page=browser.new_page()
    try:
        page.goto(url+'#story=P110')
        page.locator('.related-stories button').first.click()
        sweep=page.locator('.reader-leaf-sweep')
        sweep.wait_for(state='attached')
        ms=sweep.evaluate("el=>el.getAnimations()[0].effect.getTiming().duration")
        assert ms==420
        page.wait_for_function("!document.querySelector('.reader-leaf-sweep')")
        assert page.locator('.reader-panel').get_attribute('data-story-id')!='P110'
        next_id=page.locator('.reader-panel').get_attribute('data-story-id')
        page.locator('.related-stories button').first.click()
        page.keyboard.press('Escape')
        page.locator(READ).wait_for(state='detached')
        return dict(durationMs=ms,nextId=next_id,escDuringSweep=True)
    finally:page.close()

def main():
    out=root/'回退预览/13.6/翻页'
    out.mkdir(parents=True,exist_ok=True)
    qa=root/'交付/V17_视觉验收/GateB2'
    with ExitStack() as stack,sync_playwright() as pw:
        url=serve(stack,root/'回退预览/13.6/冻结')
        browser,exe=launch(pw.chromium,None)
        results=dict(browser=browser.version,exe=exe,sequences={})
        for width,clock in [(1440,'afternoon'),(390,'night')]:
            results['sequences'][str(width)]=sequence(browser,url,width,clock,out)
        results['adjacent']=adjacent(browser,url)
        results['interrupt']=interrupt(browser,url)
        results['history']=handoff_interruptions(browser,url)
        results['committedBack']=committed_back(browser,url)
        results['reduced']=paper_hours(browser,url)
        browser.close()
    (qa/'turn.json').write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    sheet=Image.new('RGB',(1800,605),'#231f1c')
    pen=ImageDraw.Draw(sheet)
    for i,seq in enumerate(results['sequences'].values()):
        for j,row in enumerate(seq['frames']):
            with Image.open(out/row['image']) as frame:
                frame.thumbnail((296,250))
                sheet.paste(frame,(300*j+(300-frame.width)//2,300*i+5))
            pen.text((300*j+8,300*i+262),f"{row['degrees']:.0f} deg   |   bow {1000*row['bowM']:.1f} mm",fill='#efe7d8')
    sheet.save(qa/'01_3d_page_turn_6frames.png')
    print('PASS')
if __name__=='__main__':main()
