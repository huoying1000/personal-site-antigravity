"""Reproduce the six director views and orbit checks against a local production build."""
import argparse
from contextlib import ExitStack
import json
import math
from pathlib import Path
from types import SimpleNamespace

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

from check_v17_room_asset import physical_point
from check_v17_room_stage import OUT, ROOT, TARGETS, present
from blender.check_v17_assets import serve
from site_audit import Audit, launch


def eye(canvas):
    return list(map(float,canvas.get_attribute("data-room-eye").split(",")))


def idle(page,canvas):
    page.wait_for_function("""async () => {
        const c=document.querySelector('.room-canvas'), n=c.dataset.roomFrames;
        await new Promise(r=>setTimeout(r,160));
        return n===c.dataset.roomFrames;
    }""")
    return int(canvas.get_attribute("data-room-frames"))


def enter(audit,page):
    audit.goto(page,"spaces")
    page.locator(".room-launch,.room-stage").first.wait_for()
    if page.locator(".room-launch").is_visible():
        page.locator(".room-launch").click()
    canvas=present(page)
    canvas.scroll_into_view_if_needed()
    idle(page,canvas)
    return canvas


def angles(position):
    x,y,z=[v-t for v,t in zip(position,[0,.191,-.035])]
    r=math.hypot(x,y,z)
    return [math.degrees(math.atan2(x,z)),math.degrees(math.asin(y/r)),r/math.hypot(1.13,.874,1.775)]


def main(dist,raw,output=None):
    raw.mkdir(exist_ok=True,parents=True)
    data={}
    with ExitStack() as stack, sync_playwright() as pw:
        url=serve(stack,dist)
        audit=Audit(SimpleNamespace(url=url,baseline_url=url,out=raw))
        audit.browser,engine=launch(pw.chromium,None)
        data["browser"]=[engine,audit.browser.version]
        for width in (1440,390):
            audit.current=f"camera-{width}"
            with audit.page(width) as page:
                c=enter(audit,page)
                page.locator('.spaces-overlay select[aria-label="场景光照"]').select_option("day")
                row=data[str(width)]={"gpu":c.get_attribute("data-room-renderer"),"objects":{}}
                home=eye(c)
                if width==1440:
                    rect=c.bounding_box()
                    x,y=rect["x"]+rect["width"]*.32,rect["y"]+rect["height"]*.37
                    page.evaluate("""() => {
                      window.inputLog=[];
                      for (const type of ['pointerdown','pointermove','wheel','pointerup','pointercancel'])
                        document.addEventListener(type,e=>window.inputLog.push([type,e.target.className,e.clientX,e.clientY]),true);
                    }""")
                    page.mouse.move(x,y)
                    page.mouse.down()
                    page.mouse.move(x+302,y+295,steps=12)
                    page.mouse.wheel(0,-120)
                    page.mouse.up()
                    idle(page,c)
                    assert page.url.endswith("#spaces")
                    turned=eye(c)
                    measured=angles(turned)
                    assert -55.02<=measured[0]<=55.02 and 21.99<=measured[1]<=66.02
                    assert math.dist(home,turned)>.4 and measured[2]<.99,(rect,measured,page.evaluate("window.inputLog"))
                    page.get_by_role("button",name="拉近房间").click(click_count=1)
                    idle(page,c)
                    assert angles(eye(c))[2]<measured[2]-.04
                    c.dblclick(position={"x":12,"y":12})
                    page.wait_for_function("home=>document.querySelector('.room-canvas').dataset.roomEye===home",arg=",".join(f"{v:.4f}" for v in home))
                    idle(page,c)
                    assert math.dist(home,eye(c))<.0002,eye(c)
                    row.update(orbit=measured,resetEye=eye(c))
                if width==1440:
                    # Test real ray hits and the click/drag boundary at the same spot.
                    c.scroll_into_view_if_needed()
                    box=c.bounding_box()
                    u,v=map(float,c.get_attribute("data-room-make").split(","))
                    x,y=box["x"]+box["width"]*u,box["y"]+box["height"]*v
                    page.mouse.move(x,y)
                    assert c.get_attribute("data-hit")=="make"
                    page.mouse.down()
                    page.mouse.move(x+6,y)
                    page.mouse.up()
                    idle(page,c)
                    assert page.url.endswith("#spaces")
                    page.get_by_role("button",name="复位视角").click()
                    page.wait_for_function("v=>document.querySelector('.room-canvas').dataset.roomEye===v",arg=",".join(f"{v:.4f}" for v in home))
                    page.evaluate("""() => {
                      const c=document.querySelector('.room-canvas');
                      window.roomTrace=[];
                      const start=performance.now();
                      function frame(t) {
                        window.roomTrace.push([t-start,c.dataset.roomEye,Number(c.dataset.roomDrawer)]);
                        if(t-start<2100)requestAnimationFrame(frame);
                      }
                      requestAnimationFrame(frame);
                    }""")
                    page.mouse.move(x,y)
                    page.mouse.down()
                    page.mouse.move(x+4,y)
                    page.mouse.up()
                    page.locator('.room-stage[data-phase=reading]').wait_for()
                    assert page.url.endswith("#space=make")
                    trace=page.evaluate("window.roomTrace")
                    first=next(t for t,e,a in trace if e!=trace[0][1])
                    travel=next(t for t,e,a in trace if a>0)
                    assert travel>first,(first,travel)
                    row["physicalHit"]={"dragPx":6,"clickPx":4,"target":"make",
                        "firstEyeMs":first,"firstDrawerMs":travel,"frames":trace}
                    page.keyboard.press("Escape")
                    page.wait_for_function("document.activeElement.dataset.roomHotspot==='make'")
                else:
                    # Real CDP touch input on the canvas preserves page pan for vertical gestures.
                    c.scroll_into_view_if_needed()
                    box=c.bounding_box()
                    x,y=box["x"]+box["width"]*.55,box["y"]+box["height"]*.44
                    session=page.context.new_cdp_session(page)
                    for kind,dx in [("touchStart",0),("touchMove",22),("touchMove",65),("touchEnd",0)]:
                        points=[] if kind=="touchEnd" else [{"x":x+dx,"y":y}]
                        session.send("Input.dispatchTouchEvent",{"type":kind,"touchPoints":points})
                    session.detach()
                    idle(page,c)
                    assert math.dist(home,eye(c))>.1 and page.url.endswith("#spaces")
                    row["touchOrbitEye"]=eye(c)
                    page.get_by_role("button",name="复位视角").tap()
                    page.wait_for_function("v=>document.querySelector('.room-canvas').dataset.roomEye===v",arg=",".join(f"{v:.4f}" for v in home))
                for target in TARGETS:
                    hit=physical_point(c,target)
                    assert hit,(width,target)
                    (page.touchscreen.tap if width==390 else page.mouse.click)(hit["x"],hit["y"])
                    page.locator('.room-stage[data-phase=reading]').wait_for()
                    idle(page,c)
                    assert page.locator("[data-room-reader]").is_visible()
                    c.scroll_into_view_if_needed()
                    rect=c.bounding_box()
                    point=list(map(float,c.get_attribute("data-room-"+target).split(",")))
                    assert all(0<=v<=1 for v in point),(width,target,point)
                    assert math.dist(home,eye(c))>.5
                    c.screenshot(path=raw/f"{width}-{target}.png")
                    row["objects"][target]={"hit":hit,"eye":eye(c),"anchorUV":point,"canvas":[rect["width"],rect["height"]]}
                    page.locator(".room-caption").get_by_role("button",name="← 回到全景",exact=True).click()
                    page.wait_for_function("id=>document.activeElement.dataset.roomHotspot===id",arg=target)
                    idle(page,c)
                    assert math.dist(home,eye(c))<.0002
        audit.current="reduced"
        with audit.page(390) as page:
            page.emulate_media(reduced_motion="reduce")
            c=enter(audit,page)
            page.locator('[data-room-hotspot=make]').tap()
            page.locator('.room-stage[data-phase=reading]').wait_for()
            page.wait_for_function("Number(document.querySelector('.room-canvas').dataset.roomDrawer)>.228")
            data["reduced"]={"drawer":c.get_attribute("data-room-drawer"),"idleAtFrame":idle(page,c)}
        audit.browser.close()
        data["diagnostics"]={k:audit.report[k] for k in ("warnings","errors","pageErrors","externalRequestLog")}
        assert not any(data["diagnostics"].values()),data["diagnostics"]
    for width in (1440,390):
        grid=Image.new("RGB",(3*420,2*300),"#302820")
        draw=ImageDraw.Draw(grid)
        font=ImageFont.truetype("msyh.ttc",18)
        labels=["此刻 · 桌历","兴趣 · 幕布","思想 · 笔记本","动手 · 工作台","一起走过 · 图板","未完待续 · 小抽屉"]
        for idx,key in enumerate(TARGETS):
            image=Image.open(raw/f"{width}-{key}.png")
            image.thumbnail((418,268))
            x,y=idx%3*420,idx//3*300
            grid.paste(image,(x+(420-image.width)//2,y))
            draw.text((x+10,y+272),labels[idx],font=font,fill="#fff1d2")
        suffix="" if width==1440 else "_390"
        grid.save((output or OUT.parent)/f"14_3_six_objects_closeup_grid{suffix}.png")
    ((output or OUT)/"14.3-camera.json").write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist",type=Path,default=ROOT/"site/dist")
    parser.add_argument("--raw",type=Path,default=ROOT/"回退预览/14.3/机位原图")
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    main(args.dist,args.raw,args.output)
