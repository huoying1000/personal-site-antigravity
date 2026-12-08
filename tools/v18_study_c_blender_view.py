"""20.1b: does the Blender-baked lightmap hold the chosen picture? Same build, same camera, three maps per period at 1440x900:
rt = real shadow map (reference), chromium = the shipped lightmap-one.webp, blender = a Blender WebP served in its place (route swap, nothing shipped).
Reports mean absolute 8-bit difference (all channels, whole stage) of each map against rt, and of blender against chromium; saves a side-by-side.
Usage: V18_URL=... python tools/v18_study_c_blender_view.py --maps NAME=PATH [NAME=PATH ...] --out DIR [--periods noon,dusk,night]"""
import argparse, asyncio, io, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from PIL import Image
import v18_rig as rig
HIDE = "document.head.insertAdjacentHTML('beforeend','<style>.realm-page>:not(.realm-stage){visibility:hidden!important}</style>')"


async def shot(browser, mode, period, swap):
    ctx = await browser.new_context(viewport={"width": 1440, "height": 900}, service_workers="block"); page = await ctx.new_page()
    if swap:
        async def serve(route): await route.fulfill(body=Path(swap).read_bytes(), content_type="image/webp")
        await page.route("**/lightmap-one.webp", serve)
    await page.clock.install(time=rig.PERIOD_TIME[period]); await page.clock.resume()
    await page.goto(f"{rig.URL}?v18=1&debug=1&grade=cinema&lm={mode}&lp={period}&drift=0&steam=still&clock=freeze#/study", wait_until="load")
    await page.wait_for_selector("canvas[data-v18-first-frame] + .realm-poster[data-revealed]", state="attached", timeout=30000)
    await page.wait_for_timeout(900); await page.evaluate(HIDE); await page.wait_for_timeout(200)
    img = Image.open(io.BytesIO(await page.locator(".realm-stage").screenshot(type="png"))).convert("RGB"); await ctx.close(); return img


async def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--maps", nargs="+", required=True); ap.add_argument("--out", required=True); ap.add_argument("--periods", default="noon,dusk,night")
    a = ap.parse_args(); rig.env(); out = rig.out_root(a.out); out.mkdir(parents=True, exist_ok=True)
    from playwright.async_api import async_playwright
    res = {}
    mad = lambda x, y: round(float(np.abs(np.asarray(x, np.int16) - np.asarray(y, np.int16)).mean()), 3)
    async with async_playwright() as pw:
        browser = await rig.launch(pw)
        for p in a.periods.split(","):
            rt = await shot(browser, "rt", p, None); ch = await shot(browser, "one", p, None)
            row = {"chromiumVsRt": mad(ch, rt)}; tiles = [rt, ch]
            for spec in a.maps:
                name, path = spec.split("=", 1); im = await shot(browser, "one", p, path)
                row[name] = {"vsRt": mad(im, rt), "vsChromium": mad(im, ch)}; tiles.append(im)
            res[p] = row; print(p, row)
            w, h = rt.size; sheet = Image.new("RGB", (w // 2 * len(tiles), h // 2))
            for i, t in enumerate(tiles): sheet.paste(t.resize((w // 2, h // 2)), (i * w // 2, 0))
            sheet.save(out / f"blender-view-{p}.png")
        await browser.close()
    (out / "blender-view.json").write_text(json.dumps(res, indent=1), encoding="utf8")

asyncio.run(main())
