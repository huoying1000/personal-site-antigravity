"""Gate D Edge frames, archive controls and composited ink contrast."""
import argparse
import json
from pathlib import Path
from types import SimpleNamespace

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import expect, sync_playwright

from check_v17_pinboard import CLOCKS, EVENTS, TOP, fixed_time, settled, story_to_map
from check_v17_gate_c2 import text_contrast
from site_audit import Audit, launch, local_url

CASES = [("01-052-day","052",1440,"afternoon","overview"),("02-052-night","052",1440,"night","overview"),
         ("03-052-narrow","052",390,"night","overview"),("04-005-flight","005",1440,"night","flight"),
         ("05-005-yarn","005",1440,"night","yarn")]

def picture(audit, url, alias, width, clock, state, file, mode):
    with audit.page(width,base=url) as page:
        fixed_time(page,CLOCKS[clock])
        if mode!="V16":
            audit.goto(page,"map/person/"+alias,base=url)
        else:
            story_to_map(audit,page,url,alias)
        c=settled(page,mode!="V16")
        page.locator(".spaces-overlay").evaluate("e=>e.scrollTop=0")
        actions=page.locator("[data-tie-id]")
        if state in ("flight","folder"):
            actions.nth(1).click() if width==1440 else actions.nth(1).tap()
            expect(page.locator(".map-reader h4")).to_have_text(EVENTS[alias])
        elif state=="yarn":
            id=actions.first.get_attribute("data-tie-id")
            actions.first.hover()
            page.wait_for_function("id=>document.querySelector('.map-canvas').dataset.mapSelection===id",arg=id)
            page.wait_for_timeout(500)
        if state=="folder":
            page.locator(".map-reader").evaluate("e=>e.scrollIntoView({block:'center',behavior:'instant'})")
        elif state in ("flight","yarn"):
            c.scroll_into_view_if_needed()
        page.screenshot(path=file,scale="css",animations="disabled")
        if state!="folder":
            c.screenshot(path=file.with_stem(file.stem+"-canvas"))
        return {"eye":c.get_attribute("data-map-camera"),"angle":c.get_attribute("data-map-angle"),
                "clock":CLOCKS[clock],"viewport":page.viewport_size}

def montage(files, output, labels):
    panels=[Image.open(file).convert("RGB") for file in files]
    for im in panels: im.thumbnail((830,690),Image.Resampling.LANCZOS)
    left,right=panels
    out=Image.new("RGB",(left.width+right.width+36,max(left.height,right.height)+56),"#211811")
    draw=ImageDraw.Draw(out)
    font=ImageFont.truetype("msyh.ttc",18)
    for x,label,im in [(12,labels[0],left),(left.width+24,labels[1],right)]:
        draw.text((x,9),label,fill="#f2eadc",font=font)
        out.paste(im,(x,43))
    out.save(output)

def narrow(audit,width,alias,clock):
    with audit.page(width) as page:
        fixed_time(page,CLOCKS[clock])
        audit.goto(page,"map/person/"+alias)
        c=settled(page,True)
        page.locator(".spaces-overlay").evaluate("e=>e.scrollTop=0")
        check="""()=>[...document.querySelectorAll('html,.spaces-overlay,.relationship-map,.map-header,.map-filters,.map-list,.map-reader,.map-folder-paper')].filter(e=>e.getClientRects().length).map(e=>[e.className||e.tagName,e.scrollWidth-e.clientWidth])"""
        selectors=".spaces-head :is(.spaces-back,.spaces-search,.room-hours-trigger,.sound-trigger), .spaces-tabs button,.map-controls button,.map-filters :is(input,select),.a32-tie-keys button"
        def controls():
            rows=page.locator(selectors).evaluate_all("""nodes=>nodes.filter(e=>e.getClientRects().length).map(e=>{
              const r=e.getBoundingClientRect(), cs=getComputedStyle(e);
              return {label:e.textContent.trim()||e.getAttribute('aria-label')||e.tagName,
                w:r.width,h:r.height,overflow:e.scrollWidth-e.clientWidth,nowrap:cs.whiteSpace};})""")
            assert rows and min(min(x["w"],x["h"]) for x in rows)>=44,rows
            assert all(r["overflow"]<=1 for r in rows),rows
            return rows
        bounds=controls()
        assert max(v for _,v in page.evaluate(check))==0
        top=text_contrast(page,TOP)
        assert top and min(r["ratio"] for r in top)>=6.5,top
        controls_el=page.locator("[data-tie-id]")
        controls_el.first.tap()
        controls()
        assert max(v for _,v in page.evaluate(check))==0
        page.locator("[data-map-overview]").tap()
        controls_el.nth(1).focus()
        page.keyboard.press("Enter")
        reader=page.locator(".map-reader")
        expect(reader.locator("h4")).to_have_text(EVENTS[alias])
        expect(reader.locator("h4")).to_be_focused()
        layout=page.evaluate(check)
        assert max(v for _,v in layout)==0,layout
        reader.evaluate("e=>e.scrollIntoView({block:'center',behavior:'instant'})")
        ink=text_contrast(page,".map-folder-tab :is(strong,span),.map-reader :is(h4,h5,p,p strong,time,button)")
        assert any("2026" in r["text"] for r in ink),ink
        assert min(r["ratio"] for r in ink)>=7.5,ink
        wraps=reader.locator("h4, h5, .map-reader-basis").evaluate_all("""nodes=>nodes.map(e=>{
          const counts=new Map();
          for(const n of e.childNodes) {
            if(n.nodeType!==Node.TEXT_NODE) continue;
            const range=document.createRange();
            for(let i=0;i<n.length;i++) {
              if(!n.textContent[i].trim()) continue;
              range.setStart(n,i);
              range.setEnd(n,i+1);
              const top=range.getBoundingClientRect().top;
              counts.set(top,(counts.get(top)||0)+1);
            }
          }
          return {label:e.textContent,lineGlyphs:[...counts.values()]};
        })""")
        assert all(min(r["lineGlyphs"])>1 for r in wraps),wraps
        reader.locator("[data-map-close-reading]").focus()
        page.keyboard.press("Enter")
        expect(controls_el.nth(1)).to_be_focused()
        toggle=page.locator("[data-map-toggle]")
        toggle.tap()
        expect(page.locator(".relationship-map")).to_have_attribute("data-map-status","list")
        assert c.count()==0
        entry=page.locator("[data-tie-linked]")
        entry.tap()
        expect(reader.locator("h4")).to_have_text(EVENTS[alias])
        reader.locator("[data-map-close-reading]").tap()
        expect(entry).to_be_focused()
        return {"layout":layout,"controls":bounds,"top":top,"ink":ink,"keyboard":True,"textList":True,"wraps":wraps}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for side in ("baseline","previous","candidate"):
        p.add_argument("--"+side+"-url",required=True,type=local_url)
    p.add_argument("--out",required=True,type=Path)
    args=p.parse_args()
    raw=args.out/"raw"
    raw.mkdir(parents=True,exist_ok=True)
    audit=Audit(SimpleNamespace(url=args.candidate_url,baseline_url=args.baseline_url,out=args.out))
    report={"pairs":{},"narrow":{}}
    with sync_playwright() as engine:
        audit.browser,exe=launch(engine.chromium,None)
        report["browser"]=[exe,audit.browser.version]
        for key,alias,width,period,state in CASES:
            audit.current=key
            old,new=(raw/(key+"-"+tag+".png") for tag in ("v16","gate-d"))
            report["pairs"][key]=[
                picture(audit,args.baseline_url,alias,width,period,state,old,"V16"),
                picture(audit,args.candidate_url,alias,width,period,state,new,"Gate D")]
            if width==1440:
                old,new=(f.with_stem(f.stem+"-canvas") for f in (old,new))
            montage((old,new),args.out/(key+".png"),("V16","V17 · Gate D"))
            print(key,"PASS",flush=True)
        for width,alias in ((390,"052"),(360,"005")):
            for clock in ("afternoon","night"):
                audit.current=f"{width}-{clock}"
                report["narrow"][audit.current]=narrow(audit,width,alias,clock)
                print(audit.current,"PASS",flush=True)
        for width,clock in ((1440,"afternoon"),(390,"night")):
            old,new=(raw/(f"folder-{width}-{tag}.png") for tag in ("15.3","gate-d"))
            picture(audit,args.previous_url,"005",width,clock,"folder",old,"15.3")
            picture(audit,args.candidate_url,"005",width,clock,"folder",new,"Gate D")
            montage((old,new),args.out/(f"folder-{width}.png"),("15.3","V17 · Gate D"))
        audit.browser.close()
    for key in ("errors","warnings","pageErrors","externalRequestLog"):
        report[key]=audit.report[key]
        assert not report[key],report[key]
    (args.out/"15.4-folder.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    print("PASS",args.out)

if __name__=="__main__":
    main()
