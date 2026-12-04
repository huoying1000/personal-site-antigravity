"""Loopback evidence for Gate B."""
import argparse
import json
import sys
from datetime import datetime
from contextlib import ExitStack
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import urljoin
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
from site_audit import Audit, launch
from site_audit_routes import shown
sys.path.insert(0,str(Path(__file__).parent/'blender'))
from check_v17_assets import serve

def prints(audit,out):
    result={}
    for width in (1440,390):
        with audit.page(width,reduced=True) as page:
            audit.goto(page,"story=P105")
            shown(page,".reader-photo-layer img").evaluate("img=>img.decode()")
            page.screenshot(path=out/f"print-{width}.png")
        with audit.page(width,reduced=True,fault="image") as page:
            image=urljoin(audit.args.url,"images/illustrations/card-P105.svg")
            page.audit_image_url=image
            page.route(image,lambda route:route.fulfill(status=404,body=""))
            audit.goto(page,"story=P105")
            shown(page,".reader-photo-layer .photo-fallback")
            assert shown(page,"#reader-body").inner_text()
            page.screenshot(path=out/f"ex-libris-{width}.png")
        with audit.page(width) as page:
            audit.goto(page,"/content")
            slot=page.locator(".slot-image[data-mount] img").first
            slot.scroll_into_view_if_needed()
            slot.evaluate("img=>img.decode()")
            result[width]={"alt":slot.get_attribute("alt"),"mount":slot.evaluate("e=>e.parentElement.dataset.mount"),
                           "overflow":page.evaluate("document.documentElement.scrollWidth-innerWidth")}
            assert result[width]['overflow']==0,result
            if width==1440:
                slot.hover()
                page.screenshot(path=out/"slot-mounted.png")
    with Image.open(out/"print-1440.png") as before,Image.open(out/"ex-libris-1440.png") as after:
        before.thumbnail((860,600))
        after.thumbnail((860,600))
        overview=Image.new('RGB',(before.width+after.width,before.height+32),'#2b2119')
        overview.paste(before,(0,32))
        overview.paste(after,(before.width,32))
        draw=ImageDraw.Draw(overview)
        draw.text((12,9),"Mounted print",fill='#fff0d2')
        draw.text((before.width+12,9),"Letterpress fallback / injected 404",fill='#fff0d2')
        overview.save(out/"13_3_slots_and_letterpress.png")
    return result


BOOK = ".book-preview-canvas"
TRIGGER = ".book-preview-trigger"
READY = '.book-preview[open] [data-book-status=ready]'
ORBIT = "JSON.parse(document.querySelector('.book-preview-canvas').dataset.bookOrbit)"

def inspect_book(audit,out):
    results={}
    init="""window.bookDisposals=0;
    const original=HTMLCanvasElement.prototype.getContext;
    HTMLCanvasElement.prototype.getContext=function(type,...options){
      const found=original.call(this,type,...options);
      if(found && type==='webgl2' && this.matches('.book-preview-canvas') && !this.dataset.watched){
        this.dataset.watched='true';
        this.addEventListener('webglcontextlost',()=>window.bookDisposals++,{once:true});
      }
      return found;
    };"""
    for width in (1440,390):
        with audit.page(width,init=init) as page:
            page.add_init_script("localStorage.setItem('v11:lighting-mode:1','night')")
            audit.goto(page,"fragments")
            button=shown(page,TRIGGER)
            counts=[]
            loops=5 if width==1440 else 1
            for i in range(loops):
                button.click()
                shown(page,READY)
                canvas=shown(page,BOOK)
                counts.append(json.loads(canvas.get_attribute("data-book-resources")))
                if i==0:
                    canvas.screenshot(path=out/f"book-night-{width}.png")
                    if width==1440:
                        canvas.focus()
                        page.keyboard.press("ArrowLeft")
                        page.wait_for_function(f"({ORBIT})[0]===-7")
                        page.get_by_role("button",name="复位视角").click()
                        page.wait_for_function(f"({ORBIT}).every(v=>v===0)")
                    r=canvas.bounding_box()
                    x,y=r['x']+r['width']*.55,r['y']+r['height']*.56
                    if width==390:
                        session=page.context.new_cdp_session(page)
                        for name,pts in (("touchStart",[{"x":x,"y":y}]),("touchMove",[{"x":x-85,"y":y+52}]),("touchEnd",[])):
                            session.send("Input.dispatchTouchEvent",{"type":name,"touchPoints":pts})
                    else:
                        page.mouse.move(x,y)
                        page.mouse.down()
                        page.mouse.move(x-85,y+52,steps=8)
                        page.mouse.up()
                    page.wait_for_function(f"({ORBIT})[0]===28 && ({ORBIT})[1]===12")
                    assert page.locator('.book-preview').get_attribute('data-book-phase')=='overview'
                    canvas.screenshot(path=out/f"book-orbit-{width}.png")
                    page.get_by_role("button",name="复位视角").click()
                    page.wait_for_function(f"({ORBIT}).every(v=>v===0)")
                    projection=canvas.evaluate("e=>[+e.dataset.bookHitX,+e.dataset.bookHitY]")
                    pos=[r["x"]+r["width"]*projection[0],r["y"]+r["height"]*projection[1]]
                    (page.touchscreen.tap if width==390 else page.mouse.click)(*pos)
                    shown(page,".book-story[data-story-id=P110] #reader-body")
                    assert float(canvas.get_attribute("data-book-angle")) >= 63
                    if width==1440: page.screenshot(path=out/'book-paper-layers.png')
                page.locator(".book-preview-close").click()
                page.locator(".book-preview").wait_for(state="detached")
                page.wait_for_function("n=>window.bookDisposals===n",arg=i+1)
                page.wait_for_function("document.activeElement.matches('.book-preview-trigger')")
            assert counts==[counts[0]]*loops,counts
            results[width]={"mounts":loops,"lostContexts":page.evaluate("bookDisposals"),"resources":counts,
                            "orbitBounds":[28,12],"reset":[0,0],"readByPhysicalHit":True}
    with audit.page(390,reduced=True,init="""const base=HTMLCanvasElement.prototype.getContext;
        HTMLCanvasElement.prototype.getContext=function(type,...args){
          return this.matches('.book-preview-canvas') && type==='webgl2' ? null : base.call(this,type,...args);
        };""") as page:
        audit.goto(page,"fragments")
        shown(page,TRIGGER).tap()
        shown(page,"[data-book-status=webgl-error]")
        shown(page,".book-preview-motion").tap()
        shown(page,".book-story #reader-body")
        page.keyboard.press("Escape")
        shown(page,".book-preview-motion")
        results["fault"]="WebGL disabled, reduced motion, accessible story and Esc back"
    with audit.page(1440,reduced=True) as page:
        audit.goto(page,"/content")
        seal=shown(page,".first-visit-card .letter-seal")
        seal.evaluate("el=>el.closest('button').focus()")
        page.locator(".first-visit-card").first.screenshot(path=out/"wax-letter.png")
        page.keyboard.press("Enter")
        page.wait_for_function("location.hash.startsWith('#/content/')")
    with audit.page(1440,init="localStorage.setItem('v11:lighting-mode:1','day')") as page:
        audit.goto(page,"fragments")
        shown(page,TRIGGER).click()
        shown(page,READY)
        shown(page,BOOK).screenshot(path=out/'book-day-1440.png')
    return results


def shoot_baseline(audit,url,out):
    with audit.page(1440,base=url,init="localStorage.setItem('v11:lighting-mode:1','night')") as page:
        timezone=page.context.new_cdp_session(page)
        timezone.send("Emulation.setTimezoneOverride",{"timezoneId":"Asia/Shanghai"})
        page.clock.set_fixed_time(datetime.fromisoformat("2026-12-05T21:30:00+08:00"))
        audit.goto(page,"fragments",base=url)
        shown(page,TRIGGER).click()
        shown(page,READY)
        shown(page,BOOK).screenshot(path=out/'book-night-v16.png')
        audit.goto(page,"/content",base=url)
        shown(page,".first-visit-card").screenshot(path=out/'wax-v16.png')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage',choices=('13.3','13.4'))
    p.add_argument('dist',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--baseline',type=Path)
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    with ExitStack() as stack, sync_playwright() as pw:
        url=serve(stack,args.dist.resolve())
        audit=Audit(SimpleNamespace(url=url,baseline_url=None,out=args.out))
        audit.browser,exe=launch(pw.chromium,None)
        audit.report.update(browser=audit.browser.version,executable=Path(exe).name)
        audit.report['prints']=prints(audit,args.out)
        if args.stage=='13.4':
            audit.report['book']=inspect_book(audit,args.out)
            if args.baseline:
                shoot_baseline(audit,serve(stack,args.baseline.resolve()),args.out)
        audit.browser.close()
    assert not any(audit.report[name] for name in ('errors','warnings','pageErrors','externalRequestLog')),audit.report
    (args.out/'targeted.json').write_text(json.dumps(audit.report,ensure_ascii=False,indent=2)+"\n",encoding='utf8')
    print('PASS')

if __name__=='__main__':
    main()
