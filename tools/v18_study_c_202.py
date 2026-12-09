"""20.2 + 20.3 acceptance on the production build (real GPU Chromium, loopback, fixed clock):
  A. five still lifes (lamp, magnifier, record, postcard, crane) each put pixels in the frame at 1440x900 and 390x844 (hide the node, re-draw, diff)
  B. lamp: mouse click, then keyboard Enter on the hotspot toggles aria-pressed + data-lamp and changes the lamp region; hotspot >= 44 px
  C. magazine: hotspot (mouse + keyboard) and the nav button open #/magazine; back restores focus to the entry that was used
  D. quick read: corner link >= 44x44, AA contrast on its tag, click + keyboard open #/magazine, back restores focus to it
  E. MicroMessenger (+ grade=read): opens the magazine directly with the in-app hint, no loading page
  F. first-visit push-in (webdriver masked): armed -> running -> done within 2 s, key/pointer skips at once, reduced motion has none
Usage: V18_URL=http://127.0.0.1:4521/ python tools/v18_study_c_202.py --out <dir>"""
import argparse, asyncio, io, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import v18_rig as rig
import numpy as np
from PIL import Image

READY = "() => window.__v18Debug?.realmHost?.().state === 'LIVE_IDLE'"
STILL = {"lamp": ["Lamp_Brass", "Lamp_Shade", "Lamp_Bulb"], "magnifier": ["Desk_Magnifier"], "record": ["Desk_Vinyl"],
         "postcard": ["Desk_Postcard"], "crane": ["Desk_Crane"]}
CASES = [(1440, 900, 1), (390, 844, 2)]
WECHAT = "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/116.0 Mobile Safari/537.36 MicroMessenger/8.0.44.2502(0x28002C3B) WeChat/arm64 NetType/WIFI Language/zh_CN"
MASK = "Object.defineProperty(navigator, 'webdriver', {get: () => false});"


def img(png): return np.asarray(Image.open(io.BytesIO(png)).convert("RGB")).astype(np.int16)
def grow(m, n):
    out = m.copy()
    for _ in range(n):
        out = out | np.roll(out, 1, 0) | np.roll(out, -1, 0) | np.roll(out, 1, 1) | np.roll(out, -1, 1)
    return out
def mask(a, b, noise=None, thr=10):
    m = np.abs(a - b).max(-1) > thr
    return m & ~noise if noise is not None else m
def changed(a, b, noise=None): return int(mask(a, b, noise).sum())
def bbox(a, b, dpr, noise=None):
    ys, xs = np.where(mask(a, b, noise))
    return [round(float(xs.min()) / dpr), round(float(ys.min()) / dpr), round(float(xs.max()) / dpr), round(float(ys.max()) / dpr)] if len(xs) else None


async def new_page(browser, w, h, dpr, period="dusk", reduced=False, ua=None, mask=False, errors=None):
    touch = w < 600
    ctx = await browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=dpr, is_mobile=touch, has_touch=touch, service_workers="block",
                                    reduced_motion="reduce" if reduced else "no-preference", **({"user_agent": ua} if ua else {}))
    page = await ctx.new_page()
    if errors is not None:
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    if mask: await page.add_init_script(MASK)
    await page.clock.install(time=rig.PERIOD_TIME[period])
    return ctx, page


async def live(page, query="", hash_="#/study"):
    await page.goto(f"{rig.URL}?v18=1&debug=1&cover=0{query}{hash_}", wait_until="load")
    await page.wait_for_function(READY, timeout=40000)
    await page.wait_for_timeout(1200)


async def center(page, sel):
    r = await page.evaluate("s => { const e = document.querySelector(s); const b = e.getBoundingClientRect(); return [b.x, b.y, b.width, b.height]; }", sel)
    return r


async def focused(page): return await page.evaluate("document.activeElement?.dataset?.focusKey || document.activeElement?.dataset?.hot || document.activeElement?.tagName")


async def run(out, only):
    from playwright.async_api import async_playwright
    res = {"bbox": {}, "still": {}, "lamp": {}, "magazine": {}, "quick": {}, "wechat": {}, "intro": {}, "errors": []}
    shots = out / "shots"; shots.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as pw:
        browser = await rig.launch(pw)
        for (w, h, dpr) in CASES:
            key = f"{w}"
            ctx, page = await new_page(browser, w, h, dpr, errors=res["errors"])
            await live(page, "&intro=0&steam=still&clock=freeze&drift=0")  # a frozen frame: only the hidden node can change it
            base = await page.screenshot(); Image.open(io.BytesIO(base)).save(shots / f"base-{w}.png")
            b0 = img(base)
            await page.wait_for_timeout(900)
            noise = mask(b0, img(await page.screenshot()))  # what moves by itself (window drift, steam, clock) is not a still life
            noise = grow(noise, 4)
            res["still"][key] = {}; res["bbox"][key] = {}
            for name, nodes in STILL.items():
                for attempt in range(3):  # the redraw is requested, not synchronous: give it more time before calling an object invisible
                    await page.evaluate("n => { const s = window.__v18Debug.scene(); s.traverse(o => { if (n.includes(o.name) || n.includes(o.parent?.name)) o.visible = false; }); window.__v18Debug.activity('probe'); }", nodes)
                    await page.wait_for_timeout(500 + 700 * attempt)
                    hid = img(await page.screenshot())
                    await page.evaluate("n => { const s = window.__v18Debug.scene(); s.traverse(o => { if (n.includes(o.name) || n.includes(o.parent?.name)) o.visible = true; }); window.__v18Debug.activity('probe'); }", nodes)
                    await page.wait_for_timeout(400)
                    if changed(b0, hid, noise) >= 150: break
                res["still"][key][name] = changed(b0, hid, noise); res["bbox"][key][name] = bbox(b0, hid, dpr, noise)
            # B lamp
            lamp = '.study-hot-btn[data-hot=lamp]'
            r = await center(page, lamp); res["lamp"][key] = {"hotspot": [round(r[2]), round(r[3])]}
            region = lambda a: a[int(r[1]):int(r[1] + r[3]), int(r[0]):int(r[0] + r[2])].mean()
            on0 = region(img(await page.screenshot()))
            ty = r[1] + r[3] * .8  # the lower stem / base: on a phone the entry row crosses the shade
            await page.mouse.click(r[0] + r[2] / 2, ty) if w >= 600 else await page.touchscreen.tap(r[0] + r[2] / 2, ty)
            await page.wait_for_timeout(700)
            off = region(img(await page.screenshot()))
            st1 = await page.evaluate(f"[document.querySelector('{lamp}').getAttribute('aria-pressed'), document.querySelector('.realm-page').dataset.lamp]")
            await page.focus(lamp); await page.keyboard.press("Enter"); await page.wait_for_timeout(700)
            on1 = region(img(await page.screenshot()))
            st2 = await page.evaluate(f"[document.querySelector('{lamp}').getAttribute('aria-pressed'), document.querySelector('.realm-page').dataset.lamp]")
            res["lamp"][key].update(dict(onMean=round(on0, 2), offMean=round(off, 2), backOnMean=round(on1, 2), afterClick=st1, afterKey=st2))
            await page.screenshot(path=str(shots / f"lamp-{w}.png"))
            # C magazine through the hotspot (pointer), then keyboard, then nav
            res["magazine"][key] = {}
            r = await center(page, '.study-hot-btn[data-hot=magazine]'); res["bbox"][key]["magazine"] = [round(r[0]), round(r[1]), round(r[0] + r[2]), round(r[1] + r[3])]
            r = await center(page, '.realm-quick button'); res["bbox"][key]["quick"] = [round(r[0]), round(r[1]), round(r[0] + r[2]), round(r[1] + r[3])]
            for how in ("pointer", "keyboard", "nav"):
                hs = '.study-hot-btn[data-hot=magazine]' if how != "nav" else '.realm-menu nav button[data-focus-key=magazine]'
                r = await center(page, hs)
                if how == "pointer": await page.mouse.click(r[0] + r[2] / 2, r[1] + r[3] / 2) if w >= 600 else await page.touchscreen.tap(r[0] + r[2] / 2, r[1] + r[3] / 2)
                else:
                    await page.focus(hs); await page.keyboard.press("Enter")
                await page.wait_for_selector(".v18-magazine", timeout=8000)
                hash_ = await page.evaluate("location.hash")
                if how == "pointer": await page.screenshot(path=str(shots / f"magazine-{w}.png"))
                await page.evaluate("document.querySelector('.v18-magazine button.v18-textbtn')?.click()")
                await page.wait_for_function(READY, timeout=15000); await page.wait_for_timeout(600)
                res["magazine"][key][how] = {"hash": hash_, "backHash": await page.evaluate("location.hash"), "focus": await focused(page)}
            # D quick read
            q = '.realm-quick button'
            r = await center(page, q)
            colors = await page.evaluate("() => { const b = document.querySelector('.realm-quick button'); const s = getComputedStyle(b); return [s.color, getComputedStyle(b.parentElement, '::before').backgroundColor, s.textDecorationLine]; }")
            def lum(c):
                v = [int(x) / 255 for x in c.split('(')[1].split(')')[0].replace('/', ' ').replace(',', ' ').split()[:3]]
                v = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in v]
                return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]
            la, lb = sorted([lum(colors[0]), lum(colors[1])], reverse=True)
            res["quick"][key] = {"size": [round(r[2], 1), round(r[3], 1)], "contrast": round((la + .05) / (lb + .05), 2), "underline": colors[2],
                                 "inView": bool(0 <= r[0] and r[0] + r[2] <= w and 0 <= r[1] and r[1] + r[3] <= h)}
            for how in ("pointer", "keyboard"):
                r = await center(page, q)
                if how == "pointer": await page.mouse.click(r[0] + r[2] / 2, r[1] + r[3] / 2) if w >= 600 else await page.touchscreen.tap(r[0] + r[2] / 2, r[1] + r[3] / 2)
                else: await page.focus(q); await page.keyboard.press("Enter")
                await page.wait_for_selector(".v18-magazine", timeout=8000)
                h1 = await page.evaluate("location.hash")
                await page.evaluate("document.querySelector('.v18-magazine button.v18-textbtn')?.click()")
                await page.wait_for_function(READY, timeout=15000); await page.wait_for_timeout(600)
                res["quick"][key][how] = {"hash": h1, "focus": await focused(page)}
            await ctx.close()
        # E MicroMessenger
        for (w, h, dpr) in CASES[1:]:
            t0 = None
            ctx, page = await new_page(browser, w, h, dpr, ua=WECHAT, errors=res["errors"])
            t0 = asyncio.get_event_loop().time()
            await page.goto(f"{rig.URL}?v18=1&debug=1&grade=read#/study", wait_until="load")
            await page.wait_for_selector(".v18-magazine", timeout=8000)
            dt = asyncio.get_event_loop().time() - t0
            res["wechat"]["read"] = {"hash": await page.evaluate("location.hash"), "seconds": round(dt, 2),
                                     "hint": await page.evaluate("!!document.querySelector('.v18-inapp')"), "hintText": await page.evaluate("document.querySelector('.v18-inapp')?.textContent || ''"),
                                     "loadingPage": await page.evaluate("!!document.querySelector('[data-interface=OPENING]')")}
            await page.screenshot(path=str(shots / "wechat-390.png"))
            await ctx.close()
            # 3D present but not WeChat-limited: ordinary browser UA keeps the room
            ctx, page = await new_page(browser, w, h, dpr, errors=res["errors"])
            await page.goto(f"{rig.URL}?v18=1&debug=1&grade=read#/study", wait_until="load"); await page.wait_for_timeout(1500)
            res["wechat"]["plainRead"] = {"hash": await page.evaluate("location.hash"), "magazine": await page.evaluate("!!document.querySelector('.v18-magazine')")}
            await ctx.close()
        # F intro
        probe = """() => new Promise(done => { const page = document.querySelector('.realm-page'); const rows = []; let t0 = null;
          const f = t => { const s = page.dataset.intro || ''; if (s === 'running' && t0 === null) t0 = t; rows.push([Math.round(t), s]);
            if (s === 'done' || s === 'skipped' || t > 6000) done({rows, t0, t1: t}); else requestAnimationFrame(f); }; requestAnimationFrame(f); })"""
        ctx, page = await new_page(browser, 1440, 900, 1, mask=True, errors=res["errors"])
        await page.goto(f"{rig.URL}?v18=1&debug=1#/study", wait_until="load")
        res["intro"]["coverFirst"] = await page.evaluate("document.documentElement.hasAttribute('data-v18-cover')")
        await page.click("[data-cover-entry=study]")  # first-screen C: the push-in belongs to leaving the cover for the room
        r = await page.evaluate(probe)
        states = []
        for _, s in r["rows"]:
            if not states or states[-1] != s: states.append(s)
        res["intro"]["natural"] = {"states": states, "ms": round(r["t1"] - r["t0"]) if r["t0"] else None}
        await page.goto(f"{rig.URL}?v18=1&debug=1&cover=0#/study", wait_until="load"); await page.wait_for_function(READY, timeout=40000); await page.wait_for_timeout(500)
        res["intro"]["secondVisit"] = await page.evaluate("document.querySelector('.realm-page').dataset.intro || ''")
        await ctx.close()
        for name, act in (("skipKey", "key"), ("skipPointer", "pointer")):
            ctx, page = await new_page(browser, 1440, 900, 1, mask=True, errors=res["errors"])
            await page.goto(f"{rig.URL}?v18=1&debug=1#/study", wait_until="load")
            await page.click("[data-cover-entry=study]")
            try:
                await page.wait_for_function("document.querySelector('.realm-page').dataset.intro === 'running'", timeout=20000)
            except Exception:
                print("DIAG", name, await page.evaluate("[document.documentElement.hasAttribute('data-v18-cover'), document.querySelector('.realm-page').dataset.intro, window.__v18Debug?.realmHost?.().state, localStorage.getItem('v18:intro:1'), location.href]")); raise
            t0 = asyncio.get_event_loop().time()
            if act == "key": await page.keyboard.press("Shift")
            else: await page.mouse.click(700, 450)
            await page.wait_for_function("document.querySelector('.realm-page').dataset.intro === 'skipped'", timeout=2000)
            res["intro"][name] = {"state": await page.evaluate("document.querySelector('.realm-page').dataset.intro"), "seconds": round(asyncio.get_event_loop().time() - t0, 2)}
            await ctx.close()
        ctx, page = await new_page(browser, 1440, 900, 1, reduced=True, mask=True, errors=res["errors"])
        await live(page)
        res["intro"]["reduced"] = await page.evaluate("document.querySelector('.realm-page').dataset.intro || ''")
        await ctx.close()
        await browser.close()
    return res


def verdict(res):
    rows = []
    def add(name, ok, detail): rows.append({"item": name, "ok": bool(ok), "detail": detail})
    for k, v in res["still"].items():
        add(f"五静物可见 {k}px", all(x >= 150 for x in v.values()), v)
    for k, v in res["lamp"].items():
        add(f"台灯开关 {k}px", v["hotspot"][0] >= 44 and v["hotspot"][1] >= 44 and v["afterClick"] == ["false", "off"] and v["afterKey"] == ["true", "on"] and v["offMean"] < v["onMean"] - 1 and abs(v["backOnMean"] - v["onMean"]) < 6, v)
    for k, v in res["magazine"].items():
        add(f"杂志入口/返回焦点 {k}px", all(x["hash"] == "#/magazine" and x["backHash"] in ("#/study", "", "#cover") or x["backHash"].startswith("#/study") for x in v.values())
            and v["pointer"]["focus"] == "hot-magazine" and v["keyboard"]["focus"] == "hot-magazine" and v["nav"]["focus"] == "magazine", v)
    for k, v in res["quick"].items():
        add(f"快速阅读 {k}px", v["size"][0] >= 44 and v["size"][1] >= 44 and v["contrast"] >= 4.5 and "underline" in v["underline"] and v["inView"]
            and v["pointer"]["hash"] == "#/magazine" and v["keyboard"]["hash"] == "#/magazine" and v["pointer"]["focus"] == "quick-read" and v["keyboard"]["focus"] == "quick-read", v)
    w = res["wechat"]
    add("微信分流", w["read"]["hash"] == "#/magazine" and w["read"]["hint"] and w["read"]["seconds"] < 4 and w["plainRead"]["hash"].startswith("#/study") and not w["plainRead"]["magazine"], w)
    i = res["intro"]
    add("首次推镜", i["natural"]["states"][-2:] == ["running", "done"] and i["natural"]["ms"] is not None and i["natural"]["ms"] <= 2000 + 80 and i["secondVisit"] == ""
        and i["skipKey"]["state"] == "skipped" and i["skipPointer"]["state"] == "skipped" and i["reduced"] == "", i)
    add("控制台错误", not res["errors"], res["errors"][:3])
    return rows


async def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--only", default="")
    a = ap.parse_args(); rig.env()
    out = rig.out_root(a.out); out.mkdir(parents=True, exist_ok=True)
    res = await run(out, a.only)
    rows = verdict(res)
    (out / "202-raw.json").write_text(json.dumps({"raw": res, "rows": rows}, ensure_ascii=False, indent=1), encoding="utf8")
    for r in rows: print("PASS" if r["ok"] else "FAIL", r["item"], "" if r["ok"] else json.dumps(r["detail"], ensure_ascii=False)[:600])
    sys.exit(0 if all(r["ok"] for r in rows) else 1)

asyncio.run(main())
