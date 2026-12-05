"""Replay V17 15.3 flights, archive search and map-context disposal in Edge."""
import argparse
import json
from pathlib import Path
from statistics import median
from types import SimpleNamespace

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import expect, sync_playwright

from check_v17_gate_c import CONTEXT_LOG
from check_v17_pinboard import EVENTS, fixed_time, settled
from check_v17_yarn import board
from site_audit import Audit, launch, local_url

ROOT=Path(__file__).resolve().parents[1]
TRACE="""() => {
  const c=document.querySelector('.map-canvas');
  window.flightFrames=[];
  new MutationObserver(() => {
    const d=c.dataset;
    window.flightFrames.push({focus:d.mapFlightTarget, moving:d.mapMoving==='true', t:+d.mapFrameAt,
      eye:d.mapCamera, at:d.mapLookAt, fov:+d.mapFov, angle:+d.mapAngle,
      cards:JSON.parse(d.mapCards), submit:+d.mapSubmitMs});
  }).observe(c,{attributes:true,attributeFilter:['data-map-frame-at']});
}"""


def after(page, fov):
    page.wait_for_function("""f=>{
      const d=document.querySelector('.map-canvas').dataset;
      return d.mapMoving==='false' && +d.mapFov===f;
    }""",arg=fov)


def take_flight(page, minimum_angle, goal):
    frames=page.evaluate("window.flightFrames").copy()
    selected=[r for r in frames if r["focus"]==goal]
    moved=[r for r in selected if r["moving"]]
    assert len(moved)>=3 and len({r["eye"] for r in moved})>=3, selected
    assert any(r["angle"]<=minimum_angle for r in selected), selected
    # Capture the end whether on a held target or the final frame before route handoff.
    end=next(r for r in selected if not r["moving"])
    assert 495<=end["t"]-moved[0]["t"]<=610,selected
    deltas=[b["t"]-a["t"] for a,b in zip(moved,moved[1:])]
    return dict(frames=selected, durationMs=round(end["t"]-moved[0]["t"],2),
                medianRafMs=round(median(deltas),2), maxRafMs=round(max(deltas),2))


def directory(audit,page):
    fixed_time(page,"15:30")
    audit.goto(page,"people")
    page.locator(".map-launch").first.click()
    c=settled(page,True)
    assert page.locator(".map-count").inner_text()=="155 位人物"
    return c


def drag(page,c):
    c.scroll_into_view_if_needed()
    box=c.bounding_box()
    before=c.get_attribute("data-map-camera")
    x=box["x"]+box["width"]*.52
    y=box["y"]+box["height"]*.36
    page.mouse.move(x,y)
    page.mouse.down()
    page.mouse.move(x+135,y+35,steps=10)
    page.mouse.up()
    page.wait_for_function("a=>document.querySelector('.map-canvas').dataset.mapCamera!==a",arg=before)
    panned=c.get_attribute("data-map-camera")
    page.locator("[data-map-overview]").click()
    page.wait_for_function("a=>document.querySelector('.map-canvas').dataset.mapCamera===a",arg=before)
    expect(page.locator(".map-header h4")).to_be_focused()
    return dict(before=before,dragged=panned,after=c.get_attribute("data-map-camera"))


def archive(audit):
    with audit.page() as page:
        c=directory(audit,page)
        query=page.get_by_role("searchbox",name="搜索人物")
        aliases=[person["alias"] for person in json.loads((ROOT/"site/public/people/index.json").read_text(encoding="utf8"))["people"]]
        assert len(set(aliases))==155
        for alias in aliases:
            query.fill(alias)
            assert page.locator("[data-map-item]").all_text_contents()[0].endswith(alias)
            assert page.locator("[data-map-item]").count()==1
        query.fill("不存在的公开档案")
        page.locator("[data-map-reset]").click()
        expect(page.locator(".map-count")).to_have_text("155 位人物")
        evidence={"aliases":len(aliases),"emptyReset":True,"departures":{}}
        for alias in ("052","005"):
            query.fill("人物"+alias)
            page.evaluate(TRACE)
            page.locator("[data-map-item]").click()
            expect(page.locator(".map-header h4")).to_have_text("人物"+alias)
            evidence["departures"][alias]=take_flight(page,-.67,"人物"+alias)
            page.locator("[data-map-back]").click()
            expect(page.locator("[data-map-item]")).to_be_focused()
        return evidence


def hold(audit,alias,width,clock,out,reduced=False):
    with audit.page(width,reduced=reduced) as page:
        c=board(audit,page,alias,clock)
        tag=f"{alias}-{width}-{clock}"
        before=c.get_attribute("data-map-camera")
        c.screenshot(path=out/(tag+"-overview.png"))
        page.evaluate(TRACE)
        controls=page.locator("[data-tie-id]")
        controls.first.click() if width==1440 else controls.first.tap()
        fov=31 if width==1440 else 38
        after(page,fov)
        c.screenshot(path=out/(tag+"-person.png"))
        if reduced:
            frames=page.evaluate("window.flightFrames")
            assert all(not frame["moving"] for frame in frames) and before!=c.get_attribute("data-map-camera")
            return dict(frames=frames,immediate=True)
        person=take_flight(page,-.67,"人物"+alias)
        page.locator("[data-map-overview]").click() if width==1440 else page.locator("[data-map-overview]").tap()
        after(page,34 if width==1440 else 43)
        assert before==c.get_attribute("data-map-camera")
        page.evaluate("window.flightFrames=[]")
        trigger=page.locator("[data-tie-linked]")
        trigger.click() if width==1440 else trigger.tap()
        reader=page.locator(".map-reader h4")
        expect(reader).to_have_text(EVENTS[alias])
        expect(reader).to_be_focused()
        c.screenshot(path=out/(tag+"-event.png"))
        key=page.locator(".map-reader").get_attribute("data-map-event")
        event=take_flight(page,-.71,key)
        assert event["frames"][-1]["cards"][3][1]==.65
        page.locator("[data-map-back]").click() if width==1440 else page.locator("[data-map-back]").tap()
        expect(trigger).to_be_focused()
        after(page,34 if width==1440 else 43)
        # Exercise the existing year filter on the same archive and restore from an empty intersection.
        year=page.locator("[data-map-focus=year]")
        year.select_option("2026")
        assert all(item.startswith("2026") for item in page.locator("[data-map-item]").all_text_contents())
        page.get_by_role("searchbox",name="搜索事件").fill("不存在的公开事件")
        page.locator("[data-map-reset]").click()
        assert year.input_value()==""
        return dict(person=person,event=event,returnFocus=True,yearFilter=True,
                    renderer=c.get_attribute("data-map-renderer"))


def canvas_activation(audit):
    results={}
    for width in (1440,390):
        with audit.page(width) as page:
            c=board(audit,page,"052","night")
            trigger=page.locator("[data-tie-id]").nth(1)
            edge=trigger.get_attribute("data-tie-id")
            c.scroll_into_view_if_needed()
            box=c.bounding_box()
            x,y=json.loads(c.get_attribute("data-map-targets"))[edge]
            if width==1440:
                page.mouse.click(box["x"]+box["width"]*x,box["y"]+box["height"]*y)
            else:
                page.touchscreen.tap(box["x"]+box["width"]*x,box["y"]+box["height"]*y)
            expect(page.locator(".map-reader h4")).to_have_text(EVENTS["052"])
            page.locator("[data-map-close-reading]").click() if width==1440 else page.locator("[data-map-close-reading]").tap()
            expect(trigger).to_be_focused()
            results[width]=dict(yarn=edge,hit=True,triggerRefocus=True,canvasTarget=[x,y])
    return results


def release(audit):
    log=CONTEXT_LOG.replace("'room-canvas'","'map-canvas'")
    with audit.page(init=log) as page:
        c=board(audit,page,"052","night")
        rows=[]
        for i in range(1,6):
            page.wait_for_function("n=>window.roomResources.length===n && window.roomResources.at(-1).buffers.size>0",arg=i)
            canvas=c.element_handle()
            count=c.evaluate("c=>[+c.dataset.mapGpuGeometries,+c.dataset.mapGpuTextures]")
            page.locator("[data-map-toggle]").click()
            canvas.wait_for_element_state("hidden")
            page.wait_for_function("n=>window.roomResources.length===n && window.roomResources.every(r=>r.lost && r.gl.isContextLost())",arg=i)
            row=page.evaluate("""() => {
              const r=window.roomResources.at(-1);
              return {lost:r.gl.isContextLost(), buffers:r.buffers.size,
                sceneTextures:[...r.textures].filter(t=>!r.fallbackTextures.has(t)).length};
            }""")
            assert row["lost"] and row["buffers"]==row["sceneTextures"]==0, row
            rows.append(dict(cycle=i,resident=count,**row))
            if i<5:
                page.locator("[data-map-toggle]").click()
                c=settled(page,True)
        assert len({tuple(r["resident"]) for r in rows})==1,rows
        return rows


def comparison(out):
    pairs=[("052-1440-afternoon-overview","人物052 · 15:30 · 全景"),
           ("052-1440-afternoon-person","人物052 · 15:30 · 人物卡抬立"),
           ("005-1440-night-overview","人物005 · 21:30 · 全景"),
           ("005-1440-night-event","人物005 · 21:30 · 事件卡抬立")]
    font=ImageFont.truetype("msyh.ttc",20)
    plate=Image.new("RGB",(1840,844),"#211711")
    draw=ImageDraw.Draw(plate)
    for i,(file,label) in enumerate(pairs):
        im=Image.open(out/(file+".png")).convert("RGB")
        im.thumbnail((900,380),Image.Resampling.LANCZOS)
        x,y=13+914*(i%2),422*(i//2)
        draw.text((x,y+9),label,font=font,fill="#f2eadc")
        plate.paste(im,(x,y+37))
    plate.save(out/"15_3_fly_to_node_compare.png")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--candidate-url",required=True,type=local_url)
    p.add_argument("--out",required=True,type=Path)
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    audit=Audit(SimpleNamespace(url=args.candidate_url,baseline_url=None,out=args.out))
    report={"shots":{}}
    with sync_playwright() as engine:
        audit.browser,exe=launch(engine.chromium,None)
        report["browser"]=[exe,audit.browser.version]
        for alias,width,clock in (("052",1440,"afternoon"),("005",1440,"night"),("052",390,"dusk"),("005",360,"night")):
            audit.current=f"{alias}-{width}-{clock}"
            report["shots"][audit.current]=hold(audit,alias,width,clock,args.out)
            print(audit.current,"PASS",flush=True)
        audit.current="reduced"
        report["reduced"]=hold(audit,"052",1440,"night",args.out,reduced=True)
        audit.current="drag"
        with audit.page() as page:
            c=board(audit,page,"052","night")
            report["drag"]=drag(page,c)
        audit.current="archive"
        report["archive"]=archive(audit)
        print("archive PASS",flush=True)
        audit.current="canvas activation"
        report["canvasActivation"]=canvas_activation(audit)
        audit.current="release"
        report["release"]=release(audit)
        audit.browser.close()
    for key in ("errors","warnings","pageErrors","externalRequestLog"):
        report[key]=audit.report[key]
        assert not report[key],report[key]
    comparison(args.out)
    (args.out/"15.3-flight.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    print("PASS",args.out)

if __name__=="__main__":
    main()
