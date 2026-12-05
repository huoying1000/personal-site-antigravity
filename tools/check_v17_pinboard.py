"""15.1 production Edge evidence for both public aliases and the gallery pinboard."""
import argparse
from io import BytesIO
import json
from pathlib import Path
from types import SimpleNamespace

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import expect, sync_playwright

from check_v17_gate_c import CONTEXT_LOG
from check_v17_gate_c2 import fixed_time, luma, text_contrast
from site_audit import Audit, launch, local_url
from v17_visual_audit import contrast, delta

CLOCKS = {
    "predawn":"05:15", "morning":"07:30", "noon":"12:00", "afternoon":"15:30",
    "dusk":"18:15", "night":"21:30", "late_night":"01:30",
}
STORIES = {"052":"P110","005":"P105"}
EVENTS = {"052":"活动计分网页与规则确认", "005":"整理高校排名表并聊到拼积木"}
SHOTS = [(1440,alias,period) for alias in STORIES for period in ("afternoon","night")]
SHOTS += [(390,"052","dusk"),(390,"052","night"),(360,"005","night")]
TOP = """.spaces-head :is(.spaces-back,.spaces-search,.room-hours-trigger,
         .room-hours-label,[data-light-option],.sound-trigger),
         .spaces-aside .spaces-tabs button,.map-controls button,.map-header p"""


def settled(page, newer):
    canvas=page.locator('[data-map-status=ready] .map-canvas')
    canvas.wait_for()
    page.wait_for_function("""candidate=>{
      const c=document.querySelector('.map-canvas');
      return +c?.dataset.mapFrames>0 &&
        (!candidate || c.dataset.mapBuild==='v17-pinboard' && c.dataset.mapPbr==='v13-pbr');
    }""",arg=newer)
    page.evaluate("document.fonts.ready")
    # The PBR-ready flag precedes the demand frame that uploads its three maps.
    page.evaluate("new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))")
    return canvas


def story_to_map(audit,page,base,alias):
    audit.goto(page,"story="+STORIES[alias],base=base)
    page.locator(".story-map-link").click()


def capture(audit,base,width,alias,period,raw,candidate):
    time=CLOCKS[period]
    with audit.page(width,base=base,init="localStorage.setItem('v11:lighting-mode:1','auto')") as page:
        fixed_time(page,time)
        if candidate:
            audit.goto(page,"map/person/"+alias,base=base)
            assert page.url.endswith("#map/person/"+alias)
        else:
            story_to_map(audit,page,base,alias)
        canvas=settled(page,candidate)
        assert page.locator(".map-header h4").inner_text()=="人物"+alias
        page.locator(".spaces-overlay").evaluate("e=>e.scrollTop=0")
        info=canvas.evaluate("""c=>({
            eye:c.dataset.mapCamera,
            render:c.dataset.mapRenderer, shadow:c.dataset.lightShadowMap, clock:c.dataset.lightTime,
            body:c.dataset.tieBoard,
            canvas:[c.clientWidth,c.clientHeight,c.width,c.height],
            layout:[innerWidth,innerHeight,devicePixelRatio,
                c.closest('.spaces-overlay').scrollWidth-c.closest('.spaces-overlay').clientWidth],
            rig:JSON.parse(c.dataset.lightApplied),
            geometry:JSON.parse(c.dataset.mapConstruction||'null'),
        })""")
        assert info["clock"]==time
        if candidate:
            assert info["body"]=="人物"+alias,info
            assert info["layout"][3]==0,info
            if width==1440:
                assert info["canvas"][1]==576 and info["shadow"].endswith("2048x2048"),info
            else:
                assert info["shadow"].endswith("1024x1024"),info
            craft=info["geometry"]
            assert (craft["rails"],craft["corners"],craft["cinnabar"],craft["brass"],craft["needles"])==(4,4,2,2,4)
            assert craft["cork"]==[512,512,True,True]
            assert len(craft["cards"])==4
            for card in craft["cards"]:
                assert card["thicknessMm"]==3.5 and 4<=card["stepMm"]<=11 and abs(card["tiltDeg"])<=2.8
                assert card["texture"]==832 and card["aniso"]==8
            text=text_contrast(page,TOP)
            assert text and min(row["ratio"] for row in text)>=6.5,text
            info["UI"]=text
        page.screenshot(path=raw.with_name(raw.stem+"-full.png"),scale="device",animations="disabled")
        image=Image.open(BytesIO(canvas.screenshot(path=raw,scale="device"))).convert("RGB")
        info["sceneContrast"]=contrast(image)
        if candidate and width==1440 and period=="night": assert info["sceneContrast"]["ratio"]>=4.5,info
        return image,info


def pair(left,right,filename,label):
    for image in (left,right): image.thumbnail((700,420),Image.Resampling.LANCZOS)
    width=max(left.width,right.width)
    height=max(left.height,right.height)
    out=Image.new("RGB",(2*width+12,height+40),"#241b15")
    draw=ImageDraw.Draw(out)
    font=ImageFont.truetype("msyh.ttc",16)
    for i,(im,name) in enumerate(((left,"V16"),(right,"V17 · 15.1"))):
        x=i*(width+12)
        out.paste(im,(x+(width-im.width)//2,40+(height-im.height)//2))
        draw.text((x+9,8),name+"   "+label,fill="#f2eadc",font=font)
    out.save(filename,quality=91,subsampling=0)


def texture_resources(audit,base):
    log=CONTEXT_LOG.replace("'room-canvas'","'map-canvas'")
    with audit.page(1440,base=base,init=log) as page:
        fixed_time(page,"21:30")
        audit.goto(page,"map/person/052")
        canvas=settled(page,True)
        page.locator("[data-map-toggle]").click()
        page.locator('.relationship-map[data-map-status=list]').wait_for()
        canvas.wait_for(state="detached")
        page.wait_for_function("window.roomResources.length===1 && window.roomResources[0].lost")
        row=page.evaluate("""() => {
          const r=window.roomResources[0];
          return {lost:r.gl.isContextLost(), sceneBuffers:r.buffers.size,
             sceneTextures:[...r.textures].filter(texture=>!r.fallbackTextures.has(texture)).length,
             rendererDefaults:r.fallbackTextures.size};
        }""")
        assert row["lost"] and row["sceneBuffers"]==row["sceneTextures"]==0,row
        page.locator("[data-map-toggle]").click()
        settled(page,True)
        return row


def route_input(audit,url):
    rows={}
    for width,alias in ((390,"052"),(360,"005")):
        with audit.page(width,base=url) as page:
            fixed_time(page,"21:30")
            audit.goto(page,"map/person/"+alias)
            c=settled(page,True)
            trigger=page.locator(".room-hours-trigger")
            page.locator(".spaces-search").focus()
            page.keyboard.press("Tab")
            assert trigger.evaluate("e=>e===document.activeElement && e.matches(':focus-visible')")
            page.keyboard.press("Enter")
            choices=page.locator(".room-hours [data-light-option]")
            assert choices.count()==8
            assert min(min(opt.bounding_box()[key] for key in ("width","height")) for opt in choices.all())>=44
            page.keyboard.press("End")
            assert page.locator("html").get_attribute("data-period")=="late_night"
            page.keyboard.press("Escape")
            assert trigger.evaluate("e=>e===document.activeElement && e.getAttribute('aria-expanded')==='false'")
            toggle=page.locator("[data-map-toggle]")
            toggle.tap()
            assert not c.is_visible()
            query=page.get_by_role("searchbox",name="搜索事件")
            query.fill(EVENTS[alias])
            target=page.locator("[data-map-item]").filter(has_text=EVENTS[alias])
            assert target.count()==1
            target.tap()
            reader=page.locator(".map-reader h4")
            reader.wait_for()
            assert EVENTS[alias] in reader.inner_text()
            assert page.url.endswith("#map/person/"+alias)
            page.locator("[data-map-back]").tap()
            target.wait_for()
            expect(target).to_be_focused()
            rows[width]={"alias":alias,"filter":EVENTS[alias],"directHash":page.url.split("#")[1],
                         "textMode":True,"returnFocus":True,"keyboardHours":True}
    with audit.page(1440,base=url) as page:
        audit.goto(page,"people")
        page.locator(".map-launch").first.click()
        c=settled(page,True)
        info=json.loads(c.get_attribute("data-map-construction"))
        assert len(info["cards"])==5 and info["cinnabar"]==5,info
        rows["directory"]=info
    return rows


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--baseline-url",type=local_url,required=True)
    ap.add_argument("--candidate-url",type=local_url,required=True)
    ap.add_argument("--out",type=Path,required=True)
    args=ap.parse_args()
    raw=args.out/"raw"
    raw.mkdir(parents=True,exist_ok=True)
    audit=Audit(SimpleNamespace(url=args.candidate_url,baseline_url=args.baseline_url,out=args.out))
    report={"captures":{},"clockSamples":{}}
    with sync_playwright() as pw:
        audit.browser,engine=launch(pw.chromium,None)
        report["browser"]=[engine,audit.browser.version]
        for width,alias,period in SHOTS:
            audit.current=key=f"{alias}-{width}-{period}"
            new,b=capture(audit,args.candidate_url,width,alias,period,raw/(key+"-candidate.png"),True)
            old,a=capture(audit,args.baseline_url,width,alias,period,raw/(key+"-v16.png"),False)
            compare=old.resize(new.size,Image.Resampling.LANCZOS)
            image_delta=delta(compare,new)
            if width==1440: assert image_delta["oneMinusSsim"]>=.18,(key,image_delta)
            report["captures"][key]={"old":a,"candidate":b,"normalizedCanvasDelta":image_delta}
            pair(old,new,args.out/(f"15.1-{key}.jpg"),f"人物{alias}   {width}px   {CLOCKS[period]}")
            print(key,image_delta["oneMinusSsim"],flush=True)
        with audit.page(1440,base=args.candidate_url) as page:
            audit.goto(page,"map/person/052")
            c=settled(page,True)
            for period,time in CLOCKS.items():
                option="afternoon" if period=="afternoon" else period
                page.locator(f".room-hours [data-light-option='{option}']").click()
                page.wait_for_function("time=>document.querySelector('.map-canvas').dataset.lightTime===time",arg=time)
                image=Image.open(BytesIO(c.screenshot(scale="css"))).convert("RGB")
                y=image.height//8
                center=image.getpixel((image.width//2,y))
                edge=image.getpixel((12,y))
                assert luma(center)>luma(edge), (period,center,edge)
                image.save(raw/f"clock-{period}.png")
                report["clockSamples"][period]={"time":time,"center":center,"edge":edge,"yCssPx":y}
        audit.current="list and clock controls"
        report["input"]=route_input(audit,args.candidate_url)
        audit.current="map teardown"
        report["release"]=texture_resources(audit,args.candidate_url)
        audit.browser.close()
    report["diagnostics"]={k:audit.report[k] for k in ("errors","warnings","pageErrors","externalRequestLog")}
    (args.out/"15.1-pinboard.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    assert not any(report["diagnostics"].values()),report["diagnostics"]


if __name__=="__main__":
    main()
