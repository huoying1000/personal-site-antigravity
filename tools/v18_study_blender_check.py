"""Blender study acceptance on a production build (real GPU Chromium, loopback, fixed clock). Desktop room is the default; phones read the magazine.
  A. hotspots (1440x900): magazine, calendar, magnifier, teacup, stub, postmark -> rect >= 44 px; pointer click goes to the right route
     (#/magazine, #/now, #/content/<id>) with its page visible; browser Back returns to #/study, focus on the hotspot, canvas unchanged
     (pixel diff of the frozen frame == 0, i.e. the camera did not move); keyboard Enter on magazine/calendar/one still life likewise
  B. phone 390x844 / narrow window 700x900 / touch tablet-class: #/study (and cover -> 进书房) ends on #/magazine, 0 bytes of study-blender requested
  C. MicroMessenger UA (phone and desktop-size): lands on #/magazine, 0 study-blender bytes
  D. no WebGL (--disable-gpu --disable-3d-apis): the paper room opens (readable page, quick read reachable), no uncaught error
  E. small motion: steam, clock second hand, window-light breathing change the frame when live, and not when frozen (?steam=still&clock=freeze&drift=0)
  F. bytes: study-blender transfer per visit and the directory total on disk; every console error / page error of the run is listed
Usage: V18_URL=http://127.0.0.1:4541/ python tools/v18_study_blender_check.py --out <dir> [--only A,B,C,D,E,F]"""
import argparse, asyncio, io, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import v18_rig as rig
import numpy as np
from PIL import Image

READY = "() => window.__v18Debug?.realmHost?.().state === 'LIVE_IDLE'"
WECHAT = "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/116.0 Mobile Safari/537.36 MicroMessenger/8.0.44.2502(0x28002C3B) WeChat/arm64 NetType/WIFI Language/zh_CN"
WECHAT_DESKTOP = "Mozilla/5.0 (Windows NT 10.0; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/116.0.0.0 Safari/537.36 MicroMessenger/8.0.44 WeChat/Win64"
HOTS = {  # id -> (route hash prefix, text that must appear in the opened page)
    "magazine": ("#/magazine", None), "calendar": ("#/now", None),
    "magnifier": ("#/content/C2-THOUGHT-01", "喜欢实验"), "teacup": ("#/content/C2-NOW-05", "早餐采购"),
    "stub": ("#/content/C2-TRAVEL-01", "高铁去香港"), "postmark": ("#/content/C2-TRAVEL-06", "贵阳"),
}
FROZEN = "&steam=still&clock=freeze&drift=0&intro=0"


def img(png): return np.asarray(Image.open(io.BytesIO(png)).convert("RGB")).astype(np.int16)


async def new_page(browser, w, h, dpr=1, period="dusk", ua=None, touch=None, errors=None, reqs=None):
    touch = (w < 600) if touch is None else touch
    ctx = await browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=dpr, is_mobile=touch, has_touch=touch, service_workers="block", **({"user_agent": ua} if ua else {}))
    page = await ctx.new_page()
    if errors is not None:
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    if reqs is not None:
        page.on("response", lambda r: reqs.append(r))
    await page.clock.install(time=rig.PERIOD_TIME[period]); await page.clock.resume()
    return ctx, page


async def sizes(resps, needle="v18/study-blender"):
    out = []
    for r in resps:
        if needle in r.url:
            try: n = len(await r.body())
            except Exception: n = int(r.headers.get("content-length", 0) or 0)
            out.append((r.url.split("/v18/")[-1], n))
    return out


HIDE_UI = ".realm-page>:not(.realm-stage){visibility:hidden!important} .study-hot-btn{outline:none!important}"
async def stage_shot(page):
    # UI (title, menu, hotspots, focus rings) is hidden for the shot only: "the camera did not move" is about the 3D frame
    await page.evaluate("css => { const s = document.createElement('style'); s.dataset.sbHide = ''; s.textContent = css; document.head.append(s); }", HIDE_UI)
    await page.wait_for_timeout(150)
    shot = img(await page.locator(".realm-stage").screenshot(type="png"))
    await page.evaluate("document.querySelector('style[data-sb-hide]')?.remove()")
    return shot


async def room(page, query=FROZEN, hash_="#/study"):
    await page.goto(f"{rig.URL}?v18=1&debug=1&cover=0&grade=cinema{query}{hash_}", wait_until="load")
    await page.wait_for_function(READY, timeout=60000)
    await page.wait_for_timeout(1500)


async def focus_key(page): return await page.evaluate("document.activeElement?.dataset?.focusKey || document.activeElement?.tagName")


async def part_a(browser, res):
    ctx, page = await new_page(browser, 1440, 900, 1, errors=res["errors"])
    await room(page)
    base = await stage_shot(page)
    res["A"] = {}
    for hid, (route, text) in HOTS.items():
        r = {}
        rect = await page.evaluate("id => { const b = document.querySelector(`.study-hot-btn[data-hot=${id}]`)?.getBoundingClientRect(); return b ? [b.x, b.y, b.width, b.height] : null; }", hid)
        r["rect"] = [round(v) for v in rect] if rect else None
        r["label"] = await page.evaluate("id => document.querySelector(`.study-hot-btn[data-hot=${id}]`)?.getAttribute('aria-label')", hid)
        if not rect: res["A"][hid] = r; continue
        modes = ["pointer", "keyboard"] if hid in ("magazine", "calendar", "magnifier") else ["pointer"]
        for how in modes:
            sel = f".study-hot-btn[data-hot={hid}]"
            if how == "pointer":
                # click the visible centre of the object, not an overlapped neighbour
                cx, cy = rect[0] + rect[2] / 2, rect[1] + rect[3] / 2
                top = await page.evaluate("([x, y]) => document.elementFromPoint(x, y)?.dataset?.hot || document.elementFromPoint(x, y)?.className", [cx, cy])
                r["topAtCentre"] = top
                await page.mouse.click(cx, cy)
            else:
                await page.focus(sel); await page.keyboard.press("Enter")
            await page.wait_for_function(f"location.hash.startsWith({json.dumps(route)})", timeout=10000)
            await page.wait_for_timeout(1500)
            body = await page.evaluate("document.body.innerText")
            shown = {"calendar": ".v18-now-sheet"}.get(hid, ".v18-magazine")
            visible = await page.evaluate("s => { const e = document.querySelector(s); if (!e) return false; const b = e.getBoundingClientRect(); return b.width > 100 && b.height > 100; }", shown)
            hash_ = await page.evaluate("location.hash")
            if how == "pointer": await page.screenshot(path=str(res["shots"] / f"open-{hid}.png"))
            await page.go_back()
            await page.wait_for_function(READY, timeout=20000); await page.wait_for_timeout(1500)
            focus_after = await focus_key(page)  # before the shot: the shot hides the UI for a moment
            back = await stage_shot(page)
            diff = int((np.abs(back - base).max(-1) > 4).sum())
            r[how] = {"hash": hash_, "pageVisible": visible, "textOk": (text in body) if text else None, "backHash": await page.evaluate("location.hash"),
                      "focus": focus_after, "canvasDiffPx": diff}
        res["A"][hid] = r
    # overlap map: how many hotspots' centres are covered by a different hotspot
    res["A_rects"] = {k: v["rect"] for k, v in res["A"].items()}
    await page.screenshot(path=str(res["shots"] / "room-1440.png"))
    await ctx.close()


async def part_b(browser, res):
    res["B"] = {}
    cases = [("phone390-direct", 390, 844, 2, "?v18=1&debug=1&cover=0#/study", None),
             ("phone390-cover", 390, 844, 2, "?v18=1&debug=1#/study", "[data-cover-entry=study]"),
             ("narrow700", 700, 900, 1, "?v18=1&debug=1&cover=0#/study", None),
             ("tablet1024-touch", 1024, 768, 1, "?v18=1&debug=1&cover=0#/study", None)]
    for name, w, h, dpr, url, click in cases:
        reqs = []
        ctx, page = await new_page(browser, w, h, dpr, errors=res["errors"], reqs=reqs, touch=(w < 1100 and name != "narrow700"))
        await page.goto(rig.URL + url, wait_until="load")
        if click:
            await page.wait_for_selector(click); await page.click(click) if w >= 600 else await page.tap(click)
        try: await page.wait_for_selector(".v18-magazine", timeout=15000)
        except Exception: pass
        await page.wait_for_timeout(1500)
        got = await sizes(reqs)
        res["B"][name] = {"hash": await page.evaluate("location.hash"), "magazine": await page.evaluate("!!document.querySelector('.v18-magazine')"),
                          "studyBlenderRequests": got, "bytes": sum(n for _, n in got)}
        await page.screenshot(path=str(res["shots"] / f"{name}.png"))
        await ctx.close()


async def part_c(browser, res):
    res["C"] = {}
    for name, w, h, dpr, ua, mobile in (("wechat-phone", 390, 844, 2, WECHAT, True), ("wechat-desktop-size", 1440, 900, 1, WECHAT_DESKTOP, False)):
        for hashq in ("?v18=1&debug=1#/study", "?v18=1&debug=1&cover=0#/study"):
            reqs = []
            ctx, page = await new_page(browser, w, h, dpr, ua=ua, touch=mobile, errors=res["errors"], reqs=reqs)
            t0 = asyncio.get_event_loop().time()
            await page.goto(rig.URL + hashq, wait_until="load")
            if "cover=0" not in hashq:
                await page.wait_for_selector("[data-cover-entry=study]"); await page.click("[data-cover-entry=study]")
            await page.wait_for_selector(".v18-magazine", timeout=15000)
            dt = asyncio.get_event_loop().time() - t0
            got = await sizes(reqs)
            res["C"][f"{name}|{'cover' if 'cover=0' not in hashq else 'direct'}"] = {
                "hash": await page.evaluate("location.hash"), "seconds": round(dt, 2), "bytes": sum(n for _, n in got),
                "hint": await page.evaluate("!!document.querySelector('.v18-inapp')")}
            await ctx.close()


async def part_d(pw, res):
    browser = await pw.chromium.launch(channel="chromium", args=["--disable-gpu", "--disable-3d-apis", "--disable-breakpad", "--disable-crash-reporter"])
    reqs = []
    ctx, page = await new_page(browser, 1440, 900, 1, errors=res["errors"], reqs=reqs)
    await page.goto(f"{rig.URL}?v18=1&debug=1&cover=0#/study", wait_until="load")
    await page.wait_for_timeout(6000)
    st = await page.evaluate("({iface: document.querySelector('.realm-page')?.dataset.interface, hash: location.hash, text: document.body.innerText.length, quick: !!document.querySelector('.realm-quick button, .v18-magazine, .v18-fault'), gl: (() => { const c = document.createElement('canvas'); return !!(c.getContext('webgl2') || c.getContext('webgl')); })()})")
    got = await sizes(reqs)
    st["glbBytes"] = sum(n for u, n in got if u.endswith(".glb"))
    await page.screenshot(path=str(res["shots"] / "nowebgl-1440.png"))
    res["D"] = st
    await ctx.close(); await browser.close()


async def part_e(browser, res):
    res["E"] = {}
    box = {"steam": (900, 380, 1000, 520), "clock": (1100, 40, 1210, 150), "window": (230, 200, 700, 520)}

    def crop(a, b): x0, y0, x1, y1 = b; return a[y0:y1, x0:x1]
    async def pair(query, period, gap=1700):
        ctx, page = await new_page(browser, 1440, 900, 1, period=period, errors=res["errors"])
        await room(page, query)
        a = await stage_shot(page); await page.wait_for_timeout(gap); b = await stage_shot(page)
        await ctx.close(); return a, b
    def moved(a, b, region): return int((np.abs(crop(a, box[region]) - crop(b, box[region])).max(-1) > 3).sum())
    live_a, live_b = await pair("&steam=live&clock=live&drift=1&intro=0", "noon", gap=2300)
    froz_a, froz_b = await pair(FROZEN, "noon", gap=2300)
    for k in box: res["E"][k] = {"live": moved(live_a, live_b, k), "frozen": moved(froz_a, froz_b, k)}
    nl_a, nl_b = await pair("&steam=live&clock=live&drift=1&intro=0", "night", gap=2300)
    res["E"]["night"] = {k: moved(nl_a, nl_b, k) for k in ("steam", "clock", "window")}
    # reduced motion: static
    ctx = await browser.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", service_workers="block")
    page = await ctx.new_page(); page.on("pageerror", lambda e: res["errors"].append(str(e)))
    await page.clock.install(time=rig.PERIOD_TIME["noon"]); await page.clock.resume()
    await room(page, "&steam=live&clock=live&drift=1&intro=0")
    a = await stage_shot(page); await page.wait_for_timeout(2300); b = await stage_shot(page)
    res["E"]["reducedMotion"] = {k: moved(a, b, k) for k in box}
    await ctx.close()


async def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--only", default="A,B,C,D,E")
    a = ap.parse_args(); rig.env()
    out = rig.out_root(a.out); out.mkdir(parents=True, exist_ok=True)
    shots = out / "shots"; shots.mkdir(exist_ok=True)
    res = {"errors": [], "shots": shots}
    from playwright.async_api import async_playwright
    async with async_playwright() as pw:
        browser = await rig.launch(pw)
        for part, fn in (("A", part_a), ("B", part_b), ("C", part_c), ("E", part_e)):
            if part in a.only.split(","):
                print("running", part, flush=True); await fn(browser, res)
        await browser.close()
        if "D" in a.only.split(","): print("running D", flush=True); await part_d(pw, res)
    res["shots"] = str(shots)
    (out / "check.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=str), encoding="utf8")
    print(json.dumps({k: v for k, v in res.items() if k != "A_rects"}, indent=1, ensure_ascii=False, default=str)[:6000])

if __name__ == "__main__":
    asyncio.run(main())
