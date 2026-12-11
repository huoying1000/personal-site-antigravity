"""Floor checks for the Blender study build, on the production preview (real GPU Chromium, fixed clock):
  overflow  no horizontal overflow (documentElement.scrollWidth <= innerWidth) on cover, room, magazine, /now, a content page, the no-WebGL paper page
  fonts     distinct font families used by visible text on the cover and in the room (Boot / Fallback aliases folded into their family), must be <= 3 per screen
  touch     every visible button / link / hotspot of the room and the magazine is >= 44 x 44 css px (room: 1440x900 and 1024x768)
Usage: V18_URL=http://127.0.0.1:4541/ python tools/v18_study_blender_floor.py --out <dir>"""
import argparse, asyncio, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import v18_rig as rig

READY = "() => window.__v18Debug?.realmHost?.().state === 'LIVE_IDLE'"
FONTS = """() => { const fams = new Map(); const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n = walker.nextNode(); n; n = walker.nextNode()) { const t = n.textContent.trim(); const e = n.parentElement; if (!t || !e || !e.checkVisibility()) continue;
    const r = e.getBoundingClientRect(); if (r.width < 1 || r.height < 1 || r.bottom < 0 || r.top > innerHeight) continue;
    const s = getComputedStyle(e); if (s.visibility === 'hidden' || +s.opacity === 0) continue;
    const f = s.fontFamily.split(',')[0].replace(/["']/g, '').trim().replace(/ (Boot|Fallback)$/, ''); fams.set(f, (fams.get(f) || 0) + t.length); }
  return Object.fromEntries(fams); }"""
TOUCH = """() => [...document.querySelectorAll('button, a[href], [role=button], input, select, summary')].filter(e => e.checkVisibility() && getComputedStyle(e).visibility !== 'hidden')
  .map(e => { const r = e.getBoundingClientRect(); return {tag: e.tagName.toLowerCase(), key: e.dataset.hot || e.dataset.focusKey || e.dataset.coverEntry || (e.textContent || '').trim().slice(0, 14), w: Math.round(r.width * 10) / 10, h: Math.round(r.height * 10) / 10, inline: getComputedStyle(e).display === 'inline'}; })
  .filter(o => o.w > 0 && o.h > 0)"""


async def page_at(browser, w, h, url, ready=False, touch=False, nowebgl=False):
    ctx = await browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=1, is_mobile=touch, has_touch=touch, service_workers="block")
    page = await ctx.new_page(); errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    await page.clock.install(time=rig.PERIOD_TIME["dusk"]); await page.clock.resume()
    if nowebgl:
        await page.add_init_script("HTMLCanvasElement.prototype.getContext = new Proxy(HTMLCanvasElement.prototype.getContext, {apply(f, el, a) { return /webgl/i.test(a[0]) ? null : Reflect.apply(f, el, a); }});")
    await page.goto(rig.URL + url, wait_until="load")
    if ready: await page.wait_for_function(READY, timeout=60000)
    await page.wait_for_timeout(2500)
    return ctx, page, errs


async def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); a = ap.parse_args(); rig.env()
    out = rig.out_root(a.out); out.mkdir(parents=True, exist_ok=True)
    res = {"overflow": {}, "fonts": {}, "touch": {}, "errors": []}
    from playwright.async_api import async_playwright
    async with async_playwright() as pw:
        browser = await rig.launch(pw)
        screens = {"cover": ("?v18=1&debug=1#/study", False, False, False), "room": ("?v18=1&debug=1&cover=0&grade=cinema#/study", True, False, False),
                   "magazine": ("?v18=1&debug=1#/magazine", False, False, False), "now": ("?v18=1&debug=1#/now", False, False, False),
                   "content": ("?v18=1&debug=1#/content/C2-THOUGHT-01", False, False, False), "nowebgl-paper": ("?v18=1&debug=1&cover=0#/study", False, False, True)}
        for name, (url, ready, touch, nogl) in screens.items():
            for (w, h) in ((1440, 900), (1024, 768), (390, 844)):
                if name == "room" and w == 390: continue  # phones never open the room: the magazine row covers 390
                ctx, page, errs = await page_at(browser, w, h, url, ready, touch=(w < 600), nowebgl=nogl)
                sw = await page.evaluate("[document.documentElement.scrollWidth, innerWidth, document.body.scrollWidth]")
                res["overflow"][f"{name}@{w}"] = {"scrollWidth": sw[0], "innerWidth": sw[1], "bodyScrollWidth": sw[2], "ok": sw[0] <= sw[1]}
                if name in ("cover", "room"):
                    res["fonts"][f"{name}@{w}"] = await page.evaluate(FONTS)
                if name in ("room", "magazine", "cover"):
                    items = await page.evaluate(TOUCH)
                    bad = [i for i in items if (i["w"] < 44 or i["h"] < 44) and not i["inline"]]
                    res["touch"][f"{name}@{w}"] = {"count": len(items), "minW": min((i["w"] for i in items if not i["inline"]), default=None), "minH": min((i["h"] for i in items if not i["inline"]), default=None),
                                                   "below44": bad, "inlineLinks": [i for i in items if i["inline"]][:6]}
                res["errors"] += errs
                await ctx.close()
        await browser.close()
    (out / "floor.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf8")
    print(json.dumps({"overflow": {k: v["ok"] for k, v in res["overflow"].items()}, "fonts": {k: len(v) for k, v in res["fonts"].items()}, "fontNames": res["fonts"],
                      "touch": {k: (v["count"], v["minW"], v["minH"], len(v["below44"])) for k, v in res["touch"].items()}, "errors": res["errors"][:5]}, ensure_ascii=False, indent=1))
    for k, v in res["touch"].items():
        if v["below44"]: print("BELOW44", k, v["below44"][:8])

if __name__ == "__main__":
    asyncio.run(main())
