"""Exercise the 12.2 GPU pass in the production site and save native paired frames."""
import argparse
from contextlib import ExitStack
from datetime import datetime
from io import BytesIO
import json
from pathlib import Path
import re
from statistics import median

from PIL import Image, ImageChops, ImageStat
from playwright.sync_api import sync_playwright

from check_v17_assets import ROOT, serve
from site_audit import launch


def pixels(locator, path=None):
    return Image.open(BytesIO(locator.screenshot(path=path))).convert("RGB")


def difference(a, b):
    return round(sum(ImageStat.Stat(ImageChops.difference(a, b)).mean)/3, 3)


def luma(rgb):
    def linear(value):
        value /= 255
        return value/12.92 if value <= .04045 else ((value+.055)/1.055)**2.4
    return sum(w*linear(v) for v,w in zip(rgb,(.2126,.7152,.0722)))


def title_contrast(page):
    label=page.locator('[data-desk-entry=story] .desk-entry-title')
    label.scroll_into_view_if_needed()
    rgb=tuple(map(int,re.findall(r"\d+",label.evaluate("e=>getComputedStyle(e).color"))[:3]))
    # Hide ink without changing its metrics, then sample the actual background.
    css=page.add_style_tag(content=".desk-entry-title {color:transparent !important; text-shadow:none !important}")
    try:
        backdrop=pixels(label)
        bg=[luma(color) for color in [backdrop.getpixel((int(backdrop.width*x),backdrop.height//2)) for x in (.1,.5,.9)]]
    finally:
        css.evaluate("e=>e.remove()")
    ink=luma(rgb)
    return min((max(v,ink)+.05)/(min(v,ink)+.05) for v in bg)


def run(root, out):
    out.mkdir(parents=True,exist_ok=True)
    result={"cases":{}, "lifecycle":[]}
    with ExitStack() as stack, sync_playwright() as p:
        url=serve(stack,root)
        browser,engine=launch(p.chromium,None)
        result.update(browser=browser.version,executable=engine)
        for width,height in ((1440,900),(390,844)):
            for clock in ("15:30","22:00"):
                name=f"{width}-{clock.replace(':','')}"
                context=browser.new_context(viewport={"width":width,"height":height},
                        has_touch=width==390,timezone_id="Asia/Shanghai")
                page=context.new_page()
                page.clock.set_fixed_time(datetime.fromisoformat(f"2026-06-15T{clock}:00+08:00"))
                page.goto(url+"?atmosphere=off")
                frame=page.locator(".desk-frame[data-mode=ready][data-desk-version=v17]")
                canvas=frame.locator("canvas")
                frame.wait_for()
                page.wait_for_timeout(450)
                off=pixels(frame,out/f"{name}-off.png")
                page.goto(url)
                frame.wait_for()
                page.wait_for_timeout(450)
                on=pixels(frame,out/f"{name}-on.png")
                canvas.evaluate("""e=>{window.framesSeen=[];
                  new MutationObserver(()=>window.framesSeen.push(JSON.parse(e.dataset.foldFrame)))
                  .observe(e,{attributes:true,attributeFilter:['data-fold-frame']})}""")
                page.wait_for_timeout(1800)
                stats=page.evaluate("window.framesSeen")
                intervals=[b["now"]-a["now"] for a,b in zip(stats,stats[1:]) if b["index"]>a["index"]]
                later=pixels(frame,out/f"{name}-later.png")
                info=canvas.evaluate("c=>c.d2Inspect.info()")
                af=info["atmosphere"]
                assert af["enabled"] and af["motes"]==(42 if width==1440 else 16)
                assert af["cone"]==(clock=="22:00")
                hz=1000*len(intervals)/sum(intervals)
                assert 0<hz<=31 and difference(on,off)>0 and difference(on,later)>0
                contrast=title_contrast(page)
                assert contrast>=4.5,contrast
                result["cases"][name]=dict(atmosphere=af,gpu=info["gpu"],buffer=info["study"]["actualBuffer"],
                    dpr=info["study"]["dpr"],calls=info["lastStats"]["calls"],idleHz=hz,intervalsMs=intervals,
                    medianSubmitMs=median(x["submitMs"] for x in stats),effectMadRGB8=difference(off,on),
                    driftMadRGB8=difference(on,later),storyEntryContrast=contrast)
                if width==1440 and clock=="15:30":
                    page.locator('[data-desk-entry=story]').click()
                    page.locator('.reader-panel[data-story-id=P110] #reader-body').wait_for()
                    page.wait_for_function("""() => {
                      const c=document.querySelector('.desk-canvas');
                      return !c || JSON.parse(c.dataset.foldFrame).phase==='reading';
                    }""")
                    def draws():
                        return page.evaluate("document.querySelector('.desk-canvas')?.d2Inspect?.info().draws || 0")
                    initial=draws()
                    page.wait_for_timeout(360)
                    assert draws()==initial
                    result["readingIdleFrames"]=draws()-initial
                    page.locator('.close-reader').click()
                    page.wait_for_function("""() => JSON.parse(document.querySelector('.desk-canvas')?.dataset.foldFrame || '{}').phase==='idle'""")
                    page.evaluate("""() => {Object.defineProperty(document,'hidden',{configurable:true,value:true});
                      document.dispatchEvent(new Event('visibilitychange'))}""")
                    initial=draws()
                    page.wait_for_timeout(360)
                    assert draws()==initial
                    result["simulatedHiddenFrames"]=draws()-initial
                    page.evaluate("""() => {delete document.hidden;document.dispatchEvent(new Event('visibilitychange'))}""")
                    page.wait_for_function("n=>document.querySelector('.desk-canvas').d2Inspect.info().draws>n",arg=initial)
                    result["visibleAgain"]=True
                if clock=="22:00":
                    for turn in range(2):
                        if turn:
                            page.go_back()
                            frame.wait_for()
                        canvas.evaluate("""c=>{window.oldCanvas=c;window.oldGL=c.getContext('webgl2');
                          window.lost=false;c.addEventListener('webglcontextlost',()=>window.lost=true,{once:true});}""")
                        page.locator('[data-desk-entry=work]').click()
                        page.wait_for_function("!window.oldCanvas.isConnected && window.lost && window.oldGL.isContextLost()")
                        result["lifecycle"].append({"width":width,"cycle":turn+1,"detached":True,"contextLost":True})
                context.close()
        browser.close()
    (out/"atmosphere.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    print("PASS", [(k, round(v["idleHz"],2)) for k,v in result["cases"].items()])


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--dist",type=Path,default=ROOT/"site/dist")
    parser.add_argument("--out",type=Path,default=ROOT/"回退预览/12.2/特效")
    args=parser.parse_args()
    run(args.dist.resolve(),args.out)
