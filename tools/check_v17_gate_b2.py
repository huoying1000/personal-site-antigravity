"""Capture Gate B-2 using both frozen builds and assert the reader's three controls."""
import argparse
import json
import sys
from contextlib import ExitStack
from pathlib import Path
from statistics import median

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
from site_audit import launch
from v17_visual_audit import delta

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools/blender'))
from check_v17_assets import serve

OUT = ROOT/'回退预览/13.7/原图'
QA = ROOT/'交付/V17_视觉验收/GateB2'
PERIODS = ['predawn','morning','noon','afternoon','dusk','night','late_night']

def page_for(browser,width,period,reduced='no-preference'):
    page = browser.new_page(viewport={'width':width,'height':{1440:900,390:844,360:740}[width]},
                            has_touch=width<761, reduced_motion=reduced)
    page.add_init_script(f"localStorage.setItem('v11:lighting-mode:1','{period}')")
    return page

def draw_reader(page,url):
    page.goto(url+'#story=P110')
    page.locator('.reader-panel #reader-title').wait_for()
    page.evaluate("document.fonts.ready")
    page.wait_for_function("document.querySelector('.reader-photo img')?.naturalWidth")
    if page.locator('.reader-desk').count():
        page.locator('.reader-desk img').first.evaluate("i=>i.decode()")
    page.wait_for_function("""() => {
      const panel=document.querySelector('.reader-panel');
      return Math.abs(panel.getBoundingClientRect().width-panel.offsetWidth)<1;
    }""")
    page.wait_for_timeout(350)

def crop_add(canvas,path,x,y,bounds):
    with Image.open(path) as original:
        image=original.convert('RGB')
        image.thumbnail(bounds, Image.Resampling.LANCZOS)
        canvas.paste(image,(x+(bounds[0]-image.width)//2,y))

def contrast(bg, fg=(36,28,22)):
    def lum(rgb):
        r,g,b=[val/3294.6 if val<=10.31475 else ((val/255+.055)/1.055)**2.4 for val in rgb]
        return .2126*r+.7152*g+.0722*b
    return (lum(bg)+.05)/(lum(fg)+.05)

def clocks(browser,url):
    strip = Image.new('RGB',(1400,1152),'#28221e')
    pen = ImageDraw.Draw(strip)
    rows=[]
    for i, period in enumerate(PERIODS):
        page=page_for(browser,1440,period)
        try:
            draw_reader(page,url)
            path=OUT/f'clock-{period}.png'
            page.screenshot(path=path,animations='disabled')
            x,y=(i%2)*700,(i//2)*288
            crop_add(strip,path,x,y,(700,262))
            pen.text((x+19,y+266),period,fill='#f2e5ce')
            rect=page.locator('.reader-copy').bounding_box()
            with Image.open(path) as frame:
                # Sample blank paper bands near both page edges, clear of text.
                points=[(round(rect['x']+dx),round(rect['y']+rect['height']*ratio)) for dx in (28,rect['width']-27) for ratio in (.3,.48,.65,.83)]
                samples=[frame.getpixel(point)[:3] for point in points]
            ink=page.locator('#reader-body').evaluate("el=>getComputedStyle(el).color")
            assert ink=='rgb(36, 28, 22)',ink
            worst=min(contrast(bg) for bg in samples)
            assert worst>=7.5,(period,worst,samples)
            rows.append(dict(period=period,ink=ink,points=points,paper=samples,minContrast=worst))
        finally: page.close()
    strip.save(QA/'00_reader_seven_clocks.png')
    return rows

def micros(browser,url):
    rows=[]
    for width in [1440,390,360]:
        page=page_for(browser,width,'afternoon')
        try:
            draw_reader(page,url)
            if width!=1440:
                toggle=page.get_by_role('button',name='阅读光照')
                bounds=toggle.bounding_box()
                assert min(bounds['width'],bounds['height'])>=44,bounds
                toggle.tap()
                assert page.locator('[role=radio]:focus').inner_text()=='下午'
                page.keyboard.press('Escape')
                assert toggle.evaluate("el=>el===document.activeElement")
                toggle.tap()
            night=page.get_by_role('radio',name='晚上',exact=True)
            if width==1440: night.click()
            else: night.tap()
            page.wait_for_function("document.documentElement.dataset.period==='night'")
            anim=page.locator('.reader-desk img.gallery-poster-fade')
            anim.wait_for(state='attached')
            assert anim.evaluate("el=>getComputedStyle(el).animationDuration")=='0.48s'
            anim.wait_for(state='detached') if width==1440 else page.wait_for_timeout(510)
            assert page.locator('.reader-desk img').count()==1
            assert page.evaluate("localStorage.getItem('v11:lighting-mode:1')")=='night'

            photo=page.get_by_role('button',name='放大意象配图',exact=True)
            photo.focus()
            page.keyboard.press('Enter')
            modal=page.locator('dialog.reader-print-inspect[open]')
            modal.wait_for()
            assert page.locator('figure.reader-inspect-print').evaluate("el=>getComputedStyle(el).animationDuration")=='0.32s'
            if width==1440:
                page.wait_for_timeout(340)
                page.screenshot(path=OUT/'inspect.png')
            page.keyboard.press('Escape')
            modal.wait_for(state='detached')
            assert '#story=P110' in page.url and photo.evaluate('el=>el===document.activeElement')
            photo.click()
            modal.wait_for()
            page.mouse.click(1,1)
            modal.wait_for(state='detached')
            assert photo.evaluate('el=>el===document.activeElement')
            if width==1440:
                corner=page.locator('.reader-paper-corner')
                corner.hover()
                page.wait_for_timeout(280)
                assert corner.evaluate("el=>+getComputedStyle(el,'::before').opacity")>.97
                box=corner.bounding_box()
                page.screenshot(path=OUT/'corner.png',clip={'x':box['x']-185,'y':box['y']-109,'width':254,'height':174})
            page.evaluate("""() => {
              Object.defineProperty(document,'hidden',{configurable:true,value:true});
              document.dispatchEvent(new Event('visibilitychange'));
            }""")
            page.wait_for_function("document.querySelectorAll('.reader-life').length===0")
            assert page.locator('#reader-title').evaluate("el=>getComputedStyle(el).outlineStyle")=='none'
            assert page.evaluate('document.documentElement.scrollWidth')==width
            assert page.locator('.close-reader').bounding_box()['height']>=44
            rows.append(dict(width=width,light=True,corner=width==1440,inspect=True,stopsWhenHidden=True))
        finally: page.close()
    page=page_for(browser,1440,'night','reduce')
    try:
        draw_reader(page,url)
        assert not page.locator('.reader-life').count() and not page.locator('.reader-paper-corner').is_visible()
        page.locator('.reader-print-trigger').click()
        page.keyboard.press('Escape')
        assert page.locator('.reader-print-trigger').evaluate('el=>el===document.activeElement')
    finally: page.close()
    page=page_for(browser,390,'night')
    try:
        page.route('**/p110*', lambda route: route.abort() if route.request.resource_type=='image' else route.continue_())
        page.goto(url+'#story=P110')
        if not page.locator('.photo-fallback').count():
            page.route('**/*', lambda route: route.fulfill(status=404) if route.request.resource_type=='image' and 'reader-plates' not in route.request.url else route.continue_())
            page.reload()
        page.locator('.reader-print-mount .photo-fallback').wait_for()
        assert not page.locator('.reader-print-trigger').count()
        page.screenshot(path=OUT/'missing-art.png')
    finally: page.close()
    return rows

def comparisons(browser,base,candidate):
    rows=[]
    for tag,width,period in [('01-desktop-day',1440,'afternoon'),('02-desktop-night',1440,'night'),('03-390-night',390,'night'),('05-book',1440,'night')]:
        pair=[]
        for side,url in [('Gate B',base),('Gate B-2',candidate)]:
            page=page_for(browser,width,period)
            try:
                if tag.endswith('book'):
                    page.goto(url+'#fragments')
                    page.locator('.book-preview-trigger').first.click()
                    canvas=page.locator('[data-book-status=ready] canvas')
                    canvas.wait_for()
                    if side=='Gate B-2':
                        share=canvas.bounding_box()['width']/width
                        assert .62<=share<=.68,share
                    page.wait_for_timeout(220)
                else: draw_reader(page,url)
                path=OUT/f'{tag}-{side}.png'
                page.screenshot(path=path)
                pair.append(path)
            finally: page.close()
        with Image.open(pair[0]) as a,Image.open(pair[1]) as b:
            difference=delta(a.convert('RGB'),b.convert('RGB'))
        size=(700,438) if width==1440 else (390,844)
        picture=Image.new('RGB',(size[0]*2,size[1]+31),'#2a241d')
        pen=ImageDraw.Draw(picture)
        for i,path in enumerate(pair):
            crop_add(picture,path,i*size[0],25,size)
            pen.text((i*size[0]+10,6),['Gate B','Gate B-2'][i],fill='#f8e9ce')
        picture.save(QA/(tag+'.jpg'),quality=93)
        rows.append(dict(tag=tag,change=difference,canvasShare=share if tag.endswith('book') else None))
    picture=Image.new('RGB',(1440,560),'#2a241d')
    pen=ImageDraw.Draw(picture)
    crop_add(picture,OUT/'02-desktop-night-Gate B.png',8,31,(439,494))
    crop_add(picture,OUT/'inspect.png',455,31,(710,520))
    crop_add(picture,OUT/'corner.png',1178,31,(254,174))
    crop_add(picture,OUT/'missing-art.png',1178,210,(254,346))
    pen.text((18,8),'Gate B | Original print on the page',fill='#f8e9ce')
    pen.text((472,8),'Gate B-2 | Print inspection',fill='#f8e9ce')
    pen.text((1188,8),'Corner & missing image',fill='#f8e9ce')
    picture.save(QA/'04-print-and-corner.jpg',quality=93)
    return rows

def life_cost(browser,url,period):
    page=page_for(browser,1440,period)
    try:
        draw_reader(page,url)
        cdp=page.context.new_cdp_session(page)
        cdp.send('Performance.enable')
        samples=[]
        for active in (False,True)*3:
            page.evaluate("""on=>{for(const el of document.querySelectorAll('.reader-life')) el.style.display=on?'':'none'}""",active)
            def task():
                return next(i['value'] for i in cdp.send('Performance.getMetrics')['metrics'] if i['name']=='TaskDuration')
            start=task()
            count=page.evaluate("""() => new Promise(done=>{
                let start,frames=0;
                function frame(now){start??=now;if(++frames>1 && now-start>=850) done(frames);else requestAnimationFrame(frame)}
                requestAnimationFrame(frame)
            })""")
            samples.append(dict(enabled=active,frames=count,taskMsPerFrame=(task()-start)*1000/count))
        baseline=median(row['taskMsPerFrame'] for row in samples if not row['enabled'])
        enabled=median(row['taskMsPerFrame'] for row in samples if row['enabled'])
        assert enabled-baseline<=1.5,(enabled,baseline,samples)
        return dict(samples=samples,additionalTaskMsPerFrame=enabled-baseline)
    finally: page.close()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dist',type=Path,default=OUT.parent/'冻结')
    args=parser.parse_args()
    OUT.mkdir(parents=True,exist_ok=True)
    with ExitStack() as stack,sync_playwright() as pw:
        base=serve(stack,ROOT/'回退预览/13.4/冻结')
        url=serve(stack,args.dist.resolve())
        browser, exe=launch(pw.chromium,None)
        report=dict(browser=browser.version,exe=exe)
        report['micro']=micros(browser,url)
        print('micro PASS',flush=True)
        report['clocks']=clocks(browser,url)
        print('clocks PASS',flush=True)
        report['comparisons']=comparisons(browser,base,url)
        report['cost']={period:life_cost(browser,url,period) for period in ('predawn','afternoon','night')}
        (QA/'reader-micro.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
        print('PASS')
        browser.close()

if __name__=='__main__':
    main()
