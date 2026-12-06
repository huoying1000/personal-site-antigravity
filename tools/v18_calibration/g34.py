"""Production G3/G4 acceptance with callback counts independent of the scheduler."""
import asyncio
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = Path(__file__).with_name("g34_fixtures.mjs")
OUT = ROOT / "交付/V18_视觉验收/19.2"
LIVE = "(realm)=>window.__v18Debug?.realmHost().state==='LIVE_IDLE'&&window.__v18Debug.realmHost().realm===realm"


async def measure(browser, base):
    OUT.mkdir(parents=True,exist_ok=True)
    errors=[]
    async def open_page(grade,realm="study",size=(390,844),dpr=1):
        page=await browser.new_page(viewport=dict(width=size[0],height=size[1]),device_scale_factor=dpr)
        page.on("pageerror",lambda err: errors.append(str(err)))
        await page.add_init_script(path=FIXTURE)
        await page.goto(base.rstrip("/")+"/?v18=1&debug=1"+("&grade="+grade if grade else "")+"#/"+realm)
        if grade=="read":
            await page.locator("#realm-reader-title").wait_for()
        elif grade:
            await page.wait_for_function(LIVE,arg=realm,timeout=45000,polling=100)
        else:
            await page.wait_for_function("()=>['LIVE_IDLE','READ_ONLY'].includes(window.__v18Debug?.realmHost().state)",polling=100)
        return page

    # Use browser timers for both endpoints; Playwright's own rAF polling would count as site work.
    count="""ms=>new Promise(resolve=>{const start=performance.now();setTimeout(()=>resolve(__g34.callbacksBetween(start,start+ms)),ms)})"""
    async def idle(batch,bad=False):
        readings={}
        pages=[]
        try:
            for realm in (["study"] if bad else ["study","archive","conservatory"]):
                page=await open_page("light",realm,(390,844))
                pages.append((realm,page))
                await page.evaluate("()=>{window.stopAmbient=__v18Debug.activity('ambient');window.dispatchEvent(new Event('pointermove'))}")
                if bad: await page.evaluate("__g34.leakAmbient()")
            await asyncio.sleep(20.5)
            async def read(realm,page):
                idle_count=await page.evaluate(count,10000)
                if bad: return dict(idle=idle_count)
                await page.evaluate("__g34.visibility(true)")
                hidden=await page.evaluate(count,1350)
                await page.evaluate("__g34.visibility(false)")
                await page.locator(".realm-stage").evaluate("s=>s.style.transform='translateY(-200vh)'")
                await page.wait_for_timeout(350)
                offscreen=await page.evaluate(count,1350)
                await page.locator(".realm-stage").evaluate("s=>s.style.transform=''")
                await page.locator('[data-focus-key="magazine"]').evaluate("a=>a.click()")
                await page.locator("#realm-reader-title").wait_for()
                await page.wait_for_timeout(350)
                covered=await page.evaluate(count,1350)
                return dict(idle=idle_count,hidden=hidden,offscreen=offscreen,covered=covered)
            results=await asyncio.gather(*(read(r,p) for r,p in pages))
            readings=dict(zip((r for r,_ in pages),results))
            return readings
        finally:
            for _,page in pages:await page.context.close()

    good=[await idle(i) for i in range(2)]
    bad=await idle(2,True)
    g3=all(r["idle"]<=10 and not any(r[k] for k in ("hidden","offscreen","covered"))
           for group in good for r in group.values()) and bad["study"]["idle"]>10
    g3=g3 and all(abs(good[0][r]["idle"]-good[1][r]["idle"])<=1 for r in good[0])

    async def workload(ms):
        page=await open_page("cinema",size=(390,844))
        try:
            await page.wait_for_timeout(350)
            cdp=await page.context.new_cdp_session(page)
            await cdp.send("Emulation.setCPUThrottlingRate",{"rate":6})
            await page.evaluate("ms=>{__g34.work(ms);window.stopWork=__v18Debug.activity('media')}",ms)
            await page.wait_for_function("()=>__v18Debug.realmHost().windows.length>=2 || __v18Debug.realmHost().tier!=='cinema'",polling=100,timeout=120000)
            await page.evaluate("()=>{window.stopWork();__g34.work(0)}")
            return await page.evaluate("""()=>{const h=__v18Debug.realmHost();return {
              grade:h.tier,p95:h.windows,injectedFrames:__g34.workFrames,realm:h.realm,
              generation:h.generation,contexts:__g34.contexts,gpu:__g34.gpu}}""")
        finally:await page.context.close()

    loads=[await workload(ms) for ms in (0,0,30)]
    g4=all(r["grade"]=="cinema" and len(r["p95"])>=2 for r in loads[:2])
    g4=g4 and loads[2]["grade"]=="light" and len(loads[2]["p95"])==2 and min(loads[2]["p95"])>22
    profiles={}
    for grade in ("read","cinema","light","lite",None):
        page=await open_page(grade,size=(1440,900),dpr=2)
        profiles[grade or "auto"]=await page.evaluate("""()=>({...__v18Debug.graphics(),contexts:__g34.contexts,
          probe:__v18Debug.realmHost().probe,policy:__v18Debug.realmHost().policy,
          pending:sessionStorage.getItem('v18:gpu-init-pending')})""")
        await page.context.close()
    for w,h in ((1440,900),(390,844),(360,780)):
        page=await open_page("light",size=(w,h))
        await page.screenshot(path=OUT/f"quality-{w}.png")
        await page.get_by_role("radio",name="纸本").check()
        await page.wait_for_function("()=>__v18Debug.realmHost().state==='READ_ONLY' && document.activeElement.id==='realm-reader-title'",polling=100)
        read_contexts=await page.evaluate("__g34.contexts")
        await page.get_by_role("radio",name="轻盈").check()
        await page.wait_for_function(LIVE,arg="study",polling=100)
        profiles[f"manual-{w}"]=await page.evaluate("()=>({contexts:__g34.contexts,saved:localStorage.getItem('v18:tier:1'),tier:__v18Debug.realmHost().tier,overflow:document.documentElement.scrollWidth-innerWidth})")
        profiles[f"manual-{w}"]["readContexts"]=read_contexts
        await page.context.close()
    for grade in ("read","cinema","light","lite"):
        p=profiles[grade]
        g4=g4 and p["probe"]["grade"]==grade and p["probe"]["elapsedMs"]<=200 and p["contexts"]==int(grade!="read")
        if grade!="read":
            g4=g4 and p["buffer"][0]*p["buffer"][1]<=p["policy"]["pixels"] and p["shadow"]==p["policy"]["shadow"] and not p["pending"]
    g4=g4 and profiles["auto"]["probe"]["elapsedMs"]<=200 and all(
        v["readContexts"]==0 and v["contexts"]==1 and v["saved"]=="light" and v["tier"]=="light" and not v["overflow"]
        for k,v in profiles.items() if k.startswith("manual-"))
    return {"stage":"19.2","browser":browser.version,"g3Good":good,"g3Bad":bad,"workloads":loads,
            "profiles":profiles,"errors":errors,"calibration":{
                "G3":{"verdict":"PASS" if g3 else "FAIL","badVerdict":"FAIL" if bad["study"]["idle"]>10 else "PASS"},
                "G4":{"verdict":"PASS" if g4 and not errors else "FAIL","badVerdict":"FAIL" if loads[2]["grade"]=="light" else "PASS"}}}
