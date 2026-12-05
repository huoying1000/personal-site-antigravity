"""Reproduce 15.2 production Edge picks, shadow isolation and resident resource counts."""
import argparse
from io import BytesIO
import json
from pathlib import Path
from types import SimpleNamespace

from PIL import Image, ImageChops, ImageDraw, ImageFont
from playwright.sync_api import expect, sync_playwright

from check_v17_pinboard import CLOCKS, fixed_time, route_input, settled, texture_resources
from site_audit import Audit, launch, local_url
from v17_visual_audit import contrast


def board(audit, page, alias, clock, **query):
    fixed_time(page, CLOCKS[clock])
    audit.goto(page, "map/person/" + alias, **query)
    canvas = settled(page, True)
    page.wait_for_function("alias=>document.querySelector('.map-canvas').dataset.tieBoard==='人物'+alias", arg=alias)
    page.locator(".spaces-overlay").evaluate("e=>e.scrollTop=0")
    return canvas


def metric(canvas, field):
    return json.loads(canvas.get_attribute("data-map-" + field))


def hover_checks(page, canvas, reduced, out):
    controls = page.locator("[data-tie-id]")
    targets = metric(canvas, "targets")
    rows = []
    # Browser frame observer records rendered positions through the complete gesture.
    page.evaluate("""() => {
      window.yarnFrames=[];
      new MutationObserver(() => {
        const d=document.querySelector('.map-canvas').dataset;
        window.yarnFrames.push([+d.mapFrameAt,JSON.parse(d.mapYarnState)]);
      }).observe(document.querySelector('.map-canvas'),{attributes:true,attributeFilter:['data-map-yarn-state']});
    }""")
    for i, (edge, (x, y)) in enumerate(targets.items()):
        for source in ("canvas", "html"):
            page.mouse.move(1, 1)
            page.wait_for_function("!document.querySelector('[data-tie-id][aria-current=true]')")
            page.evaluate("window.yarnFrames=[]")
            if source == "canvas":
                canvas.scroll_into_view_if_needed()
                box = canvas.bounding_box()
                page.mouse.move(box["x"] + x*box["width"], box["y"] + y*box["height"])
            else:
                controls.nth(i).hover()
            page.wait_for_function("""edge=>{
              const d=document.querySelector('.map-canvas').dataset;
              return document.querySelector('[data-tie-id][aria-current=true]')?.dataset.tieId===edge &&
                JSON.parse(d.mapYarnState).find(row=>row[0]===edge)?.[1]===.42;
            }""", arg=edge)
            if i>0:
                assert page.locator("[data-tie-linked]").get_attribute("data-tie-highlighted")=="true"
            page.wait_for_timeout(550)
            state=metric(canvas, "yarn-state")
            assert all(abs(opacity-(1 if name==edge else .32))<1e-6 and offset==0
                       for name, _, opacity, offset in state), state
            offsets=[(t,next(row[3] for row in items if row[0]==edge))
                     for t,items in page.evaluate("window.yarnFrames")]
            peak=max(abs(v) for _,v in offsets)
            assert (peak==0 if reduced else 0<peak<=.003), offsets
            if not reduced and source=="canvas" and i==0:
                canvas.screenshot(path=out/"hover.png")
            rows.append(dict(edge=edge,source=source,peakMm=round(peak*1000,3),
                             final=state,frames=offsets))
    # The event row itself and keyboard focus reach the same yarn as its legend key.
    event=page.locator("[data-tie-linked]")
    event.hover()
    event_id=controls.nth(1).get_attribute("data-tie-id")
    page.wait_for_function("id=>document.querySelector('.map-canvas').dataset.mapSelection===id",arg=event_id)
    page.mouse.move(1,1)
    controls.last.focus()
    expect(controls.last).to_have_attribute("aria-current", "true")
    return rows


def switches(audit):
    with audit.page() as page:
        canvas=board(audit,page,"052","night")
        canvas.evaluate("c=>window.originalMapCanvas=c")
        rows=[]
        # Switch by the supported hash on the same document and same live renderer.
        for alias in ["052","005","001","002","003","004","006","007","008","009","052","005","052"]:
            page.evaluate("id=>location.hash='map/person/'+id",arg=alias)
            page.wait_for_function("""id=>{
              const c=document.querySelector('.map-canvas');
              return c===window.originalMapCanvas && c.dataset.mapPbr==='v13-pbr' &&
                document.querySelector('.map-header h4')?.textContent==='人物'+id &&
                document.querySelector('[data-map-item]') &&
                (['052','005'].includes(id)?c.dataset.tieBoard==='人物'+id:!c.dataset.tieBoard) &&
                JSON.parse(c.dataset.mapConstruction).cards.length>0;
            }""",arg=alias)
            # Data and the render invalidation may settle in different frames.
            page.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
            row=canvas.evaluate("""c=>({geometry:+c.dataset.mapGpuGeometries,textures:+c.dataset.mapGpuTextures,
                       cards:JSON.parse(c.dataset.mapConstruction).cards.length,
                       yarns:JSON.parse(c.dataset.mapConstruction).yarns.length})""")
            rows.append(dict(alias=alias,**row))
        groups={}
        for r in rows:
            group=(r["cards"],r["yarns"])
            groups.setdefault(group,set()).add((r["geometry"],r["textures"]))
        assert all(len(values)==1 for values in groups.values()),rows
        return rows


def make_plates(out):
    font=ImageFont.truetype("msyh.ttc",20)
    def pair(name,items):
        panels=[]
        for filename,label,crop in items:
            im=Image.open(out/filename).convert("RGB")
            if crop:
                w,h=im.size
                im=im.crop((round(.23*w),round(.27*h),round(.51*w),round(.61*h)))
            im.thumbnail((900,425),Image.Resampling.LANCZOS)
            panels.append((im,label))
        margin=16
        plate=Image.new("RGB",(sum(im.width for im,_ in panels)+3*margin,
                                max(im.height for im,_ in panels)+64),"#241b15")
        draw=ImageDraw.Draw(plate)
        x=margin
        for im,label in panels:
            draw.text((x,10),label,font=font,fill="#f2eadc")
            plate.paste(im,(x,49))
            x+=im.width+margin
        plate.save(out/("15_2_catenary_ties_"+name+".png"))
    for alias in ("052","005"):
        pair(alias,[(alias+"-1440-"+clock+".png","人物"+alias+"  ·  "+CLOCKS[clock],False)
                    for clock in ("afternoon","night")])
    pair("hover",[("005-1440-night.png","人物005  ·  静置",True),
                  ("hover.png","人物005  ·  指针悬停朱砂线",True)])
    pair("narrow",[("052-390-night.png","人物052  ·  390 × 844",False),
                   ("005-360-night.png","人物005  ·  360 × 740",False)])


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--candidate-url",type=local_url,required=True)
    ap.add_argument("--out",type=Path,required=True)
    args=ap.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    audit=Audit(SimpleNamespace(url=args.candidate_url,baseline_url=None,out=args.out))
    results={"boards":{},"hover":{}}
    with sync_playwright() as pw:
        audit.browser,engine=launch(pw.chromium,None)
        results["edge"]=[engine,audit.browser.version]
        for alias,width,clock in [(a,1440,c) for a in ("052","005") for c in ("afternoon","night")]+[
                    ("052",390,"dusk"),("052",390,"night"),("005",360,"night")]:
            key=f"{alias}-{width}-{clock}"
            with audit.page(width) as page:
                c=board(audit,page,alias,clock)
                data=metric(c,"construction")["yarns"]
                palette=["9e3b33","c8b89d","3d6356"] if "roughness" in data[0] else ["9e3528","a8875a","496250"]
                assert [r["color"] for r in data]==palette
                if "roughness" in data[0]:
                    assert all(r["roughness"]==128 for r in data)
                for r in data:
                    assert r["type"]=="TubeGeometry" and r["knots"]==2 and r["shadow"]
                    assert (r["tubularSegments"],r["radialSegments"],r["albedo"],r["bump"])==(20,7,128,128)
                    assert abs(r["drop"]-min(.055,.014+.085*r["span"]))<1e-6
                shot=c.screenshot(path=args.out/(key+".png"))
                page.screenshot(path=args.out/(key+"-full.png"))
                lit=Image.open(BytesIO(shot)).convert("RGB")
                result={"yarns":data,"contrast":contrast(lit),"targets":metric(c,"targets")}
                if width==1440 and clock=="night":
                    assert result["contrast"]["ratio"]>=4.5
                if width==1440 and alias=="052":
                    c=board(audit,page,alias,clock,e3proof="shadow-off")
                    off=Image.open(BytesIO(c.screenshot(path=args.out/(key+"-shadow-off.png")))).convert("RGB")
                    diff=ImageChops.difference(lit,off)
                    histogram=diff.convert("L").histogram()
                    assert sum(histogram[3:])>40
                    result["yarnShadowChangedPixelsAtLeast3"]=sum(histogram[3:])
                results["boards"][key]=result
        for reduced in (False,True):
            with audit.page(reduced=reduced) as page:
                canvas=board(audit,page,"005","night")
                results["hover"]["reduced" if reduced else "normal"]=hover_checks(page,canvas,reduced,args.out)
        results["switches"]=switches(audit)
        results["release"]=texture_resources(audit,args.candidate_url)
        results["narrowRoutes"]=route_input(audit,args.candidate_url)
        audit.browser.close()
    for name in ("errors","warnings","pageErrors","externalRequestLog"):
        results[name]=audit.report[name]
        assert not results[name],results[name]
    (args.out/"15.2-yarn.json").write_text(json.dumps(results,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    make_plates(args.out)
    print("PASS",args.out)

if __name__=="__main__":
    main()
