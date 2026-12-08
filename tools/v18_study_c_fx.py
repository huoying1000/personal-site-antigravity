"""20.1b tea steam + wall clock: moves when it may, stands still when it must, and the Poster state is reproducible.
Real GPU Chromium, 1440x900. gapr=0.45 opens the right bookcase gap so the cup is on screen for the steam crop (acceptance preview only).
Cases: live (both regions change over ~2.5 s) | reduced-motion (neither) | grade=lite restricted (neither) | hidden tab (neither) |
poster switches (steam=still&clock=freeze: neither, and two fresh loads are pixel-identical).
Usage: V18_URL=... python tools/v18_study_c_fx.py --out DIR"""
import argparse, asyncio, hashlib, io, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import v18_rig as rig
from PIL import Image, ImageChops

CLOCK, STEAM = (650, 360, 780, 480), (1290, 380, 1420, 660)
HIDE = "document.head.insertAdjacentHTML('beforeend','<style>.realm-page>:not(.realm-stage){visibility:hidden!important}</style>')"


async def frame(page):
    return Image.open(io.BytesIO(await page.locator(".realm-stage").screenshot(type="png"))).convert("RGB")


def changed(a, b, box):
    d = ImageChops.difference(a.crop(box), b.crop(box)).convert("L")
    return sum(1 for v in d.getdata() if v > 6)


async def load(browser, query, reduced=False):
    ctx = await browser.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce" if reduced else "no-preference", service_workers="block")
    page = await ctx.new_page()
    await page.clock.install(time=rig.PERIOD_TIME["dusk"]); await page.clock.resume()
    await page.goto(f"{rig.URL}?v18=1&debug=1&lm=one&lp=dusk&drift=0&gapr=0.45{query}#/study", wait_until="load")
    await page.wait_for_selector("canvas[data-v18-first-frame] + .realm-poster[data-revealed]", state="attached", timeout=30000)
    await page.wait_for_timeout(900); await page.evaluate(HIDE); await page.wait_for_timeout(200)
    return ctx, page


async def pair(browser, query, reduced=False, wait=2500):
    ctx, page = await load(browser, query, reduced)
    a = await frame(page); await page.wait_for_timeout(wait); b = await frame(page)
    await ctx.close()
    return a, b


async def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); a = ap.parse_args(); rig.env()
    out = rig.out_root(a.out); out.mkdir(parents=True, exist_ok=True)
    from playwright.async_api import async_playwright
    rows = []
    async with async_playwright() as pw:
        browser = await rig.launch(pw)
        for name, query, reduced, want_move in [("live", "&grade=cinema", False, True), ("reduced-motion", "&grade=cinema", True, False),
                                                  ("restricted (grade=lite)", "&grade=lite", False, False), ("poster switches", "&grade=cinema&steam=still&clock=freeze", False, False)]:
            f0, f1 = await pair(browser, query, reduced)
            c, s = changed(f0, f1, CLOCK), changed(f0, f1, STEAM)
            ok = (c > 0 and s > 0) if want_move else (c == 0 and s == 0)
            rows.append({"case": name, "clockChangedPx": c, "steamChangedPx": s, "expect": "moves" if want_move else "still", "pass": ok}); print(rows[-1])
            if name == "live": f1.save(out / "fx-live-b.png"); f0.save(out / "fx-live-a.png")
        # hidden tab: dispatch a hidden state, no draw should happen
        ctx, page = await load(browser, "&grade=cinema")
        await page.evaluate("Object.defineProperty(document,'hidden',{configurable:true,get:()=>true})")
        a0 = await frame(page); await page.wait_for_timeout(2500); a1 = await frame(page); await ctx.close()
        rows.append({"case": "hidden tab", "clockChangedPx": changed(a0, a1, CLOCK), "steamChangedPx": changed(a0, a1, STEAM), "expect": "still"})
        rows[-1]["pass"] = rows[-1]["clockChangedPx"] == 0 and rows[-1]["steamChangedPx"] == 0; print(rows[-1])
        # reproducibility: two fresh loads with poster switches
        hashes = []
        for _ in range(2):
            ctx, page = await load(browser, "&grade=cinema&steam=still&clock=freeze"); hashes.append(hashlib.sha1((await frame(page)).tobytes()).hexdigest()); await ctx.close()
        rows.append({"case": "poster reproducible (2 loads)", "sha1": [h[:12] for h in hashes], "pass": hashes[0] == hashes[1]}); print(rows[-1])
        await browser.close()
    res = {"rows": rows, "pass": all(r["pass"] for r in rows)}
    (out / "fx.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf8"); print("PASS" if res["pass"] else "FAIL")
    sys.exit(0 if res["pass"] else 1)

asyncio.run(main())
