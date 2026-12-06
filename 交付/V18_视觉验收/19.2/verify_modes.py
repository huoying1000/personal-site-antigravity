"""Capture the public control and verify startup preference order on a local production build."""
import io
import json
from pathlib import Path
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = "http://127.0.0.1:4285/?v18=1&debug=1"
READY = "()=>['LIVE_IDLE','READ_ONLY'].includes(window.__v18Debug?.realmHost().state)"
PERIODS = ("predawn","morning","noon","afternoon","dusk","night","late_night")


def run(browser):
    results={}
    for name,saved,pending,previous,webgl,expected in (
        ("stored-read","read",False,None,True,"read"),
        ("crash-guard","cinema",True,None,True,"lite"),
        ("legacy-low",None,False,"low",True,"light"),
        ("no-webgl","cinema",False,None,False,"read"),
        ("session-cap","cinema",False,None,True,"lite"),
    ):
        page=browser.new_page(viewport=dict(width=390,height=844))
        page.add_init_script(path=ROOT/"tools/v18_calibration/g34_fixtures.mjs")
        config=json.dumps([saved,pending,previous,webgl,name=="session-cap"])
        page.add_init_script("const [saved,pending,prev,gl,cap]="+config+";"+"""
          if(saved)localStorage.setItem('v18:tier:1',saved);
          if(pending)sessionStorage.setItem('v18:gpu-init-pending','1');
          if(prev)localStorage.setItem('v12:desk-quality:1',prev);
          if(cap)sessionStorage.setItem('v18:runtime-cap','lite');
          if(!gl){const get=HTMLCanvasElement.prototype.getContext;
            HTMLCanvasElement.prototype.getContext=function(type,...args){return type==='webgl2'?null:get.call(this,type,...args)}}
        """)
        page.goto(BASE+"#/archive")
        page.wait_for_function(READY,polling=100)
        row=page.evaluate("""()=>{const h=__v18Debug.realmHost();return {tier:h.tier,state:h.state,contexts:__g34.contexts,
          pending:sessionStorage.getItem('v18:gpu-init-pending'),probe:h.probe.elapsedMs,render:__v18Debug.resources().render}}""")
        assert row["tier"]==expected and row["contexts"]==int(expected!="read"),(name,row)
        if expected!="read":assert not row["pending"],row
        results[name]=row
        page.context.close()
    controls={}
    def shot(w,h,period,grade="light"):
        page=browser.new_page(viewport=dict(width=w,height=h),device_scale_factor=1)
        page.add_init_script(f"localStorage.setItem('v11:lighting-mode:1','{period}')")
        page.goto(BASE+"&grade="+grade)
        page.wait_for_function(READY,polling=100)
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(250)
        if w in (1440,390,360):
            control=page.locator(".realm-quality")
            data=control.evaluate("""el=>({
                labels:[...el.querySelectorAll('label')].map(l=>({text:l.innerText,
                  w:l.getBoundingClientRect().width,h:l.getBoundingClientRect().height})),
                underline:getComputedStyle(el.querySelector(':checked+span')).borderBottomWidth,
                accent:getComputedStyle(el.querySelector(':checked+span')).borderBottomColor,
                font:getComputedStyle(el).fontFamily,overflow:document.documentElement.scrollWidth-innerWidth
            })""")
            assert all(min(l["w"],l["h"])>=44 for l in data["labels"]) and data["underline"]=="2px" and data["overflow"]==0,data
            controls[f"{w}-{period}"]=data
        result=Image.open(io.BytesIO(page.screenshot())).convert("RGB")
        page.context.close()
        return result

    for w,h in ((1440,900),(390,844),(360,780)):
        for period in (("afternoon","night") if w!=360 else ("night",)):
            shot(w,h,period).save(HERE/f"{w}-{period}.webp",quality=85)
    sheet=Image.new("RGB",(7*205,155),"white")
    for i,period in enumerate(PERIODS):
        frame=shot(840,560,period)
        frame.thumbnail((205,132))
        sheet.paste(frame,(i*205,0))
        ImageDraw.Draw(sheet).text((i*205+4,134),period,fill="black")
    sheet.save(HERE/"seven-periods.webp",quality=86)
    (HERE/"quality-ui.json").write_text(json.dumps(controls,ensure_ascii=False,indent=2),encoding="utf-8")
    (HERE/"startup-modes.json").write_text(json.dumps(results,indent=2),encoding="utf-8")

if __name__=="__main__":
    with sync_playwright() as p:
        browser=p.chromium.launch(channel="msedge",args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"])
        run(browser)
        browser.close()
