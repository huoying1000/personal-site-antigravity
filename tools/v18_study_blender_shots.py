"""Study-blender desktop frames: one PNG per period (real GPU Chromium, fixed clock, window drift frozen, UI hidden).
Usage: V18_URL=http://127.0.0.1:4531/ python tools/v18_study_blender_shots.py --out <dir> [--periods a,b] [--sizes 1440x900@1] [--extra "&study=blender"] [--keep-ui]
Writes <dir>/<period>-<w>.png and shots.json (load ms, page errors, console errors)."""
import argparse, asyncio, json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import v18_rig as rig

READY = "() => window.__v18Debug?.realmHost?.().state === 'LIVE_IDLE'"
HIDE = "document.head.insertAdjacentHTML('beforeend','<style>.realm-page>:not(.realm-stage){visibility:hidden!important}</style>')"
ALL = "late_night,predawn,morning,noon,afternoon,dusk,night"


async def shot(browser, period, w, h, dpr, out, extra, keep_ui, name=None):
    ctx = await browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=dpr, service_workers="block")
    page = await ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    await page.clock.install(time=rig.PERIOD_TIME[period]); await page.clock.resume()
    t0 = time.time()
    await page.goto(f"{rig.URL}?v18=1&debug=1&cover=0&grade=cinema&lp={period}&drift=0&steam=still&clock=freeze&intro=0{extra}#/study", wait_until="load")
    await page.wait_for_function(READY, timeout=60000)
    ms = int((time.time() - t0) * 1000)
    await page.wait_for_timeout(1500)
    if not keep_ui: await page.evaluate(HIDE)
    await page.wait_for_timeout(250)
    f = out / (name or f"{period}-{w}.png")
    await page.locator('.realm-stage').screenshot(path=str(f), type="png")
    await ctx.close()
    return {"file": f.name, "period": period, "w": w, "ms": ms, "errors": errors[:5]}


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True); ap.add_argument("--periods", default=ALL)
    ap.add_argument("--sizes", default="1440x900@1"); ap.add_argument("--extra", default=""); ap.add_argument("--keep-ui", action="store_true")
    a = ap.parse_args(); rig.env()
    out = rig.out_root(a.out); out.mkdir(parents=True, exist_ok=True)
    from playwright.async_api import async_playwright
    res = []
    async with async_playwright() as pw:
        browser = await rig.launch(pw)
        for size in a.sizes.split(","):
            dim, dpr = size.split("@"); w, h = map(int, dim.split("x"))
            for p in a.periods.split(","):
                r = await shot(browser, p, w, h, float(dpr), out, a.extra, a.keep_ui); res.append(r); print(r)
        await browser.close()
    (out / "shots.json").write_text(json.dumps(res, indent=1), encoding="utf8")

if __name__ == "__main__":
    asyncio.run(main())
