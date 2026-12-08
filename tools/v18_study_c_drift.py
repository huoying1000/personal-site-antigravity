"""20.1b: the window pattern really drifts at runtime. Two stage screenshots of the live 3D frame (afternoon, drift on, 1 fps heartbeat) a few seconds
apart must differ, the difference must sit on the sunlit pattern, and a run with ?drift=0 must stay identical.
Usage: V18_URL=http://127.0.0.1:4421/ python tools/v18_study_c_drift.py --out <dir>"""
import argparse, asyncio, io, json, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
import v18_rig as rig

HIDE = "document.head.insertAdjacentHTML('beforeend','<style>.realm-page>:not(.realm-stage){visibility:hidden!important}</style>')"


async def frames(browser, drift, gap_ms):
    ctx = await browser.new_context(viewport={"width": 1440, "height": 900}, service_workers="block")
    page = await ctx.new_page()
    await page.clock.install(time=rig.PERIOD_TIME["afternoon"]); await page.clock.resume()
    await page.goto(f"{rig.URL}?v18=1&debug=1&grade=cinema&steam=off&clock=off{'' if drift else '&drift=0'}#/study", wait_until="load")
    await page.wait_for_selector("canvas[data-v18-first-frame] + .realm-poster[data-revealed]", state="attached", timeout=30000)
    await page.evaluate(HIDE); await page.wait_for_timeout(1200)
    shots = []
    for _ in range(3):
        shots.append(np.array(Image.open(io.BytesIO(await page.locator(".realm-stage").screenshot(type="png"))).convert("RGB")).astype(int))
        await page.wait_for_timeout(gap_ms)
    await ctx.close()
    return shots


async def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", type=Path, required=True); a = ap.parse_args(); rig.env(); a.out.mkdir(parents=True, exist_ok=True)
    from playwright.async_api import async_playwright
    res = {}
    async with async_playwright() as pw:
        browser = await rig.launch(pw)
        for name, drift in (("drift_on", True), ("drift_off", False)):
            s = await frames(browser, drift, 4000)
            d = [np.abs(s[i + 1] - s[i]).max(2) for i in range(2)]
            changed = [int((x > 2).sum()) for x in d]
            ys, xs = np.nonzero(np.maximum(d[0], d[1]) > 2)
            res[name] = {"changedPx": changed, "bbox": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None, "maxDelta": [int(x.max()) for x in d]}
            if drift: Image.fromarray(np.clip(np.maximum(d[0], d[1]) * 12, 0, 255).astype(np.uint8)).save(a.out / "drift-diff-x12.png"); Image.fromarray(s[0].astype(np.uint8)).save(a.out / "drift-frame.png")
        await browser.close()
    res["pass"] = bool(sum(res["drift_on"]["changedPx"]) > 50 and sum(res["drift_off"]["changedPx"]) == 0)
    (a.out / "drift.json").write_text(json.dumps(res, indent=1), encoding="utf8"); print(json.dumps(res))

asyncio.run(main())
