"""Exercise the production stage at real browser sizes (no test override of the GLB)."""
from contextlib import ExitStack
from pathlib import Path
from types import SimpleNamespace
import argparse
import json

from playwright.sync_api import sync_playwright

from blender.check_v17_assets import serve
from site_audit import Audit, launch

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "交付/V17_视觉验收/GateC"
TARGETS = ("now", "interest", "thought", "make", "together", "unfinished")


def select_room_light(page, period):
    """Use the gallery strip or the original native picker on frozen builds."""
    hours = page.locator(".room-hours")
    if hours.count():
        trigger = hours.locator(".room-hours-trigger")
        if trigger.is_visible() and trigger.get_attribute("aria-expanded") == "false":
            trigger.click()
        option_id = "afternoon" if period == "day" else period
        option = hours.locator(f'[data-light-option="{option_id}"]')
        option.click()
    else:
        page.locator('.spaces-overlay select[aria-label="场景光照"]').select_option(period)


def present(page):
    page.locator(".room-stage").wait_for()
    canvas = page.locator(".room-stage[data-status=ready] canvas")
    canvas.wait_for()
    page.wait_for_function("Number(document.querySelector('.room-canvas')?.dataset.roomFrames)>0")
    return canvas


def measure(page, canvas):
    return canvas.evaluate("""c => {
      const tabs=[...document.querySelectorAll('[data-room-hotspot]')];
      const dims=tabs.map(b=>({x:b.offsetLeft,y:b.offsetTop,w:b.offsetWidth,h:b.offsetHeight,
                             overflow:b.scrollWidth-b.clientWidth}));
      const root=document.querySelector('.spaces-overlay');
      return {width:c.clientWidth,height:c.clientHeight,viewport:innerHeight,dims,
        overflow:Math.max(root.scrollWidth-root.clientWidth,document.documentElement.scrollWidth-innerWidth),
        gpu:c.dataset.roomRenderer,asset:c.dataset.roomAsset};
    }""")


def run(dist):
    OUT.mkdir(exist_ok=True,parents=True)
    result = {}
    with ExitStack() as stack, sync_playwright() as p:
        url = serve(stack, dist)
        audit = Audit(SimpleNamespace(url=url,baseline_url=url,out=OUT))
        audit.browser, engine = launch(p.chromium,None)
        result["browser"] = {"engine":engine, "version":audit.browser.version}
        for width in (1440,390,360):
            audit.current = "stage"+str(width)
            with audit.page(width) as page:
                audit.goto(page,"spaces")
                page.locator(".room-stage,.room-launch").first.wait_for()
                if page.locator(".room-launch").is_visible():
                    page.locator(".room-launch").click()
                canvas = present(page)
                canvas.scroll_into_view_if_needed()
                geometry = measure(page,canvas)
                assert geometry["asset"]=="v17" and geometry["overflow"]<=0,geometry
                assert len(geometry["dims"])==6 and all(x["w"]>=44 and x["h"]>=44 and x["overflow"]<=0
                                                          for x in geometry["dims"]),geometry
                if width==1440:
                    assert .68<=geometry["height"]/geometry["viewport"]<=.74
                else:
                    assert len({x["y"] for x in geometry["dims"]})==2
                row = result[str(width)] = {"geometry":geometry,"routes":[]}
                if width!=360:
                    select_room_light(page, "day")
                    page.screenshot(path=OUT/f"14.2-{width}-afternoon.jpg",quality=87)
                for target in TARGETS:
                    btn = page.locator(f'[data-room-hotspot="{target}"]')
                    if width < 500:
                        btn.tap()
                    else:
                        btn.click()
                    page.locator('.room-stage[data-phase=reading]').wait_for()
                    heading = page.locator('[data-room-reader]')
                    heading.wait_for()
                    drawer = page.locator("#room-paper-drawer")
                    toggle = page.get_by_role("button",name="收起文案")
                    if target=="make":
                        if width==1440:
                            assert canvas.bounding_box()["x"]+canvas.bounding_box()["width"] <= drawer.bounding_box()["x"]+1
                        select_room_light(page, "night")
                        page.locator(".spaces-shell").evaluate("async e=>{await Promise.all(e.getAnimations().map(a=>a.finished.catch(()=>{})))}")
                        if width!=360:
                            page.screenshot(path=OUT/f"14.2-{width}-night-drawer.jpg",quality=87)
                        toggle.click()
                        assert not drawer.is_visible()
                        page.get_by_role("button",name="显示文案").click()
                        assert drawer.is_visible()
                    page.locator(".room-caption button",has_text="回到全景").click()
                    page.locator('.room-stage[data-phase=overview]').wait_for()
                    page.wait_for_function("id=>document.activeElement.dataset.roomHotspot===id",arg=target)
                    row["routes"].append(target)
                if width==1440:
                    css=[]
                    for period in ("predawn","morning","noon","day","dusk","night","late_night"):
                        select_room_light(page, period)
                        css.append(page.locator("html").get_attribute("data-period"))
                    assert len(set(css))==7
                    row["periods"]=css
        audit.current="new-asset-unavailable"
        with audit.page() as page:
            page.route("**/v17/room-v17.glb",lambda route:route.abort("failed"))
            audit.goto(page,"spaces")
            assert present(page).get_attribute("data-room-asset")=="c2"
            result["glbFallback"]="c2 rendered"
        audit.current="graphics-unavailable"
        with audit.page(390, fault="webgl", init="""const original=HTMLCanvasElement.prototype.getContext;
          HTMLCanvasElement.prototype.getContext=function(type,...args) {
            return type.includes('webgl') ? null : original.call(this,type,...args);
          };""") as page:
            audit.goto(page,"spaces")
            page.locator(".room-launch").click()
            portrait=page.locator(".room-portrait")
            portrait.wait_for()
            frame=portrait.evaluate("""async e => {
              const url=getComputedStyle(e).backgroundImage.slice(5,-2);
              const r=await fetch(url);
              return [r.status,(await r.blob()).size];
            }""")
            assert frame[0]==200 and frame[1]>1000,frame
            page.locator('[data-room-hotspot=make]').tap()
            page.locator('[data-room-reader]').wait_for()
            page.screenshot(path=OUT/"14.2-390-fallback.jpg",quality=85)
            result["webglFallback"]={"httpAndBytes":frame,"reading":True}
        audit.browser.close()
        result["diagnostics"] = {key:audit.report[key] for key in ("errors","warnings","pageErrors","externalRequestLog")}
        assert not result["diagnostics"]["pageErrors"] and not result["diagnostics"]["externalRequestLog"]
    (OUT/"14.2-stage.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n","utf8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist",type=Path,default=ROOT/"site/dist")
    run(parser.parse_args().dist)
