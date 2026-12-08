"""20.1b study-c 3D frames per lighting mode / period / viewport (real GPU, fixed clock, UI hidden, window drift frozen).
Usage: V18_URL=http://127.0.0.1:4421/ python tools/v18_study_c_shots.py --out <dir> --modes rt,one,seven --periods noon,dusk,night --sizes 1440x900@1,390x844@2 [--ext webp]
Writes <dir>/<mode>-<period>-<w>.png and shots.json (frame ms, page errors)."""
import argparse, asyncio, json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import v18_rig as rig

HIDE = "document.head.insertAdjacentHTML('beforeend','<style>.realm-page>:not(.realm-stage){visibility:hidden!important}</style>')"


async def shot(browser, mode, period, w, h, dpr, out, extra="", name=None):
    ctx = await browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=dpr, is_mobile=w < 600, has_touch=w < 600, service_workers="block")
    page = await ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    await page.clock.install(time=rig.PERIOD_TIME[period]); await page.clock.resume()
    t0 = time.time()
    await page.goto(f"{rig.URL}?v18=1&debug=1&grade=cinema&lm={mode}&lp={period}&drift=0{"" if "steam=" in extra else "&steam=still"}{"" if "clock=" in extra else "&clock=freeze"}{extra}#/study", wait_until="load")
    await page.wait_for_selector("canvas[data-v18-first-frame] + .realm-poster[data-revealed]", state="attached", timeout=30000)
    ms = int((time.time() - t0) * 1000)
    await page.wait_for_timeout(900)
    await page.evaluate(HIDE)
    await page.wait_for_timeout(200)
    f = out / (name or f"{mode}-{period}-{w}.png")
    await page.locator('.realm-stage').screenshot(path=str(f), type="png")
    await ctx.close()
    return {"file": f.name, "mode": mode, "period": period, "w": w, "ms": ms, "errors": errors[:5]}


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True); ap.add_argument("--modes", default="rt,one,seven"); ap.add_argument("--periods", default="noon,dusk,night")
    ap.add_argument("--sizes", default="1440x900@1"); ap.add_argument("--extra", default="")
    a = ap.parse_args(); rig.env()
    out = rig.out_root(a.out); out.mkdir(parents=True, exist_ok=True)
    from playwright.async_api import async_playwright
    res = []
    async with async_playwright() as pw:
        browser = await rig.launch(pw)
        for size in a.sizes.split(","):
            dim, dpr = size.split("@"); w, h = map(int, dim.split("x"))
            for mode in a.modes.split(","):
                for p in a.periods.split(","):
                    r = await shot(browser, mode, p, w, h, float(dpr), out, a.extra); res.append(r); print(r)
        await browser.close()
    (out / "shots.json").write_text(json.dumps(res, indent=1), encoding="utf8")

if __name__ == "__main__":
    asyncio.run(main())
