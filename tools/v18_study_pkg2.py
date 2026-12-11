"""Study package 2 acceptance on the production build (real-GPU Chromium, loopback, fixed clock, desktop only):
  A. first-visit push-in: natural path through the cover (webdriver masked), skip button, revisit, reduced motion
  B. lamp switch in all seven periods: pointer + keyboard, visible change (light measured round the lamp), not saved on reload
  C. still lifes: magazine, calendar and four objects open their routes, back returns focus to the hotspot used
  D. touch-target floor on the study first screen (44 px; the three author-exempt 36x41 controls are only reported)
Usage: V18_URL=http://127.0.0.1:4291/ python tools/v18_study_pkg2.py --out <dir>"""
import argparse, asyncio, io, json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import v18_rig as rig
import numpy as np
from PIL import Image

READY = "() => window.__v18Debug?.realmHost?.().state === 'LIVE_IDLE'"
MASK = "Object.defineProperty(navigator, 'webdriver', {get: () => false});"
FREEZE = "&steam=still&clock=freeze&drift=0"
PERIODS = ["late_night", "predawn", "morning", "noon", "afternoon", "dusk", "night"]
W, H = 1440, 900


def img(png): return np.asarray(Image.open(io.BytesIO(png)).convert("RGB")).astype(np.float32)
def lum(a): return float((a[..., 0] * .2126 + a[..., 1] * .7152 + a[..., 2] * .0722).mean())


async def new_page(browser, period, reduced=False, mask=False, errors=None, ctx=None):
    if ctx is None:
        ctx = await browser.new_context(viewport={"width": W, "height": H}, service_workers="block",
                                        reduced_motion="reduce" if reduced else "no-preference")
    page = await ctx.new_page()
    if errors is not None:
        page.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))
        page.on("console", lambda m: errors.append(f"console.{m.type}: {m.text}") if m.type in ("error", "warning") else None)
    if mask: await page.add_init_script(MASK)
    await page.clock.install(time=rig.PERIOD_TIME[period]); await page.clock.resume()
    return ctx, page


async def live(page, query="", hash_="#/study"):
    await page.goto(f"{rig.URL}?v18=1&debug=1&cover=0{query}{hash_}", wait_until="load")
    await page.wait_for_function(READY, timeout=40000)
    await page.wait_for_timeout(1000)


async def rect(page, sel):
    return await page.evaluate("s => { const e = document.querySelector(s); if (!e) return null; const b = e.getBoundingClientRect(); return [b.x, b.y, b.width, b.height]; }", sel)


async def focused(page):
    return await page.evaluate("document.activeElement?.dataset?.focusKey || document.activeElement?.dataset?.hot || document.activeElement?.tagName")


FLOOR = """() => [...document.querySelectorAll('a, button, [role=button], input, select, summary')].filter(e => {
            const s = getComputedStyle(e), b = e.getBoundingClientRect(); return b.width > 0 && b.height > 0 && s.visibility !== 'hidden' && s.display !== 'none'; })
          .map(e => { const b = e.getBoundingClientRect(); return {el: e.tagName.toLowerCase() + (e.dataset.hot ? '[hot=' + e.dataset.hot + ']' : e.dataset.coverEntry ? '[cover]' : '') + '.' + (e.className || '').toString().split(' ')[0],
            text: (e.getAttribute('aria-label') || e.textContent || '').trim().slice(0, 14), w: Math.round(b.width * 10) / 10, h: Math.round(b.height * 10) / 10, kind: e.type || '', label: e.closest('label') ? (e.closest('label').textContent || '').trim().slice(0, 6) + ' ' + Math.round(e.closest('label').getBoundingClientRect().width) + 'x' + Math.round(e.closest('label').getBoundingClientRect().height) : ''}; })"""

STATES = """() => new Promise(done => { const page = document.querySelector('.realm-page'); const rows = []; let t0 = null;
  const f = t => { const s = page.dataset.intro || ''; if (s === 'running' && t0 === null) t0 = t; rows.push([Math.round(t), s]);
    if (s === 'done' || s === 'skipped' || t > 12000) done({rows, t0, t1: t}); else requestAnimationFrame(f); }; requestAnimationFrame(f); })"""


async def run(out):
    from playwright.async_api import async_playwright
    res = {"intro": {}, "lamp": {}, "stills": {}, "floor": {}, "floorByRoute": {}, "errors": [], "renderer": None}
    shots = out / "shots"; shots.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as pw:
        browser = await rig.launch(pw)
        # ---------- A. intro ----------
        ctx, page = await new_page(browser, "dusk", mask=True, errors=res["errors"])
        await page.goto(f"{rig.URL}?v18=1&debug=1#/study", wait_until="load")
        res["intro"]["coverFirst"] = await page.evaluate("document.documentElement.hasAttribute('data-v18-cover')")
        await page.wait_for_timeout(1800); await page.click("[data-cover-entry=study]")
        r = await page.evaluate(STATES)
        states = []
        for _, s in r["rows"]:
            if not states or states[-1] != s: states.append(s)
        res["intro"]["natural"] = {"states": states, "runningMs": round(r["t1"] - r["t0"]) if r["t0"] else None}
        res["renderer"] = await rig.renderer_info(page)
        res["intro"]["keySet"] = await page.evaluate("localStorage.getItem('v18:intro:blender:1')")
        await page.close()
        # revisit: same browser profile, new page, natural path again
        ctx2, page = await new_page(browser, "dusk", mask=True, errors=res["errors"], ctx=ctx)
        await page.goto(f"{rig.URL}?v18=1&debug=1#/study", wait_until="load")
        await page.wait_for_timeout(1800); await page.click("[data-cover-entry=study]"); await page.wait_for_function(READY, timeout=40000); await page.wait_for_timeout(5200)
        res["intro"]["revisit"] = {"dataIntro": await page.evaluate("document.querySelector('.realm-page').dataset.intro || ''"),
                                   "skipButton": await page.evaluate("!!document.querySelector('.study-skip')")}
        await ctx.close()
        # reduced motion: fresh profile, natural path
        ctx, page = await new_page(browser, "dusk", reduced=True, mask=True, errors=res["errors"])
        await page.goto(f"{rig.URL}?v18=1&debug=1#/study", wait_until="load")
        await page.wait_for_timeout(1800); await page.click("[data-cover-entry=study]"); await page.wait_for_function(READY, timeout=40000); await page.wait_for_timeout(5200)
        res["intro"]["reduced"] = {"dataIntro": await page.evaluate("document.querySelector('.realm-page').dataset.intro || ''"),
                                   "skipButton": await page.evaluate("!!document.querySelector('.study-skip')")}
        await ctx.close()
        # skip button: ?intro=1 (the automation switch), sampled frames
        ctx, page = await new_page(browser, "dusk", errors=res["errors"])
        await page.goto(f"{rig.URL}?v18=1&debug=1&cover=0&intro=1{FREEZE}#/study", wait_until="load")
        await page.wait_for_function("() => document.querySelector('.realm-page')?.dataset.intro === 'running'", timeout=40000)
        await page.wait_for_timeout(300)
        start = await page.screenshot(); Image.open(io.BytesIO(start)).save(shots / "intro-0-start.png")
        res["intro"]["skipRect"] = await rect(page, ".study-skip")
        t0 = time.time(); await page.click(".study-skip")
        await page.wait_for_function("() => document.querySelector('.realm-page').dataset.intro === 'skipped'", timeout=2000)
        res["intro"]["skipMs"] = round((time.time() - t0) * 1000); await page.wait_for_timeout(500)
        skipped = await page.screenshot(); Image.open(io.BytesIO(skipped)).save(shots / "intro-2-skipped.png")
        res["intro"]["skipButtonGone"] = not await page.evaluate("!!document.querySelector('.study-skip')")
        await ctx.close()
        ctx, page = await new_page(browser, "dusk", errors=res["errors"])
        await live(page, "&intro=0" + FREEZE)
        base = img(await page.screenshot()); Image.open(io.BytesIO(await page.screenshot())).save(shots / "intro-3-baseline.png")
        res["intro"]["skippedVsBaselineMeanAbs"] = round(float(np.abs(img(skipped) - base).mean()), 3)
        res["intro"]["startVsBaselineMeanAbs"] = round(float(np.abs(img(start) - base).mean()), 3)
        await ctx.close()
        # a mid-flight frame (its own run: a full-size GPU screenshot takes long enough to outlast the glide)
        ctx, page = await new_page(browser, "dusk", errors=res["errors"])
        await page.goto(f"{rig.URL}?v18=1&debug=1&cover=0&intro=1{FREEZE}#/study", wait_until="load")
        await page.wait_for_function("() => document.querySelector('.realm-page')?.dataset.intro === 'running'", timeout=40000)
        await page.wait_for_timeout(1300)
        Image.open(io.BytesIO(await page.screenshot())).save(shots / "intro-1-mid.png")
        await ctx.close()
        # skip by keyboard
        ctx, page = await new_page(browser, "dusk", errors=res["errors"])
        await page.goto(f"{rig.URL}?v18=1&debug=1&cover=0&intro=1#/study", wait_until="load")
        await page.wait_for_function("() => document.querySelector('.realm-page')?.dataset.intro === 'running'", timeout=40000)
        await page.keyboard.press("Tab")
        await page.wait_for_function("() => document.querySelector('.realm-page').dataset.intro === 'skipped'", timeout=2000)
        res["intro"]["keySkipped"] = True
        await ctx.close()
        # ---------- B. lamp ----------
        for period in PERIODS:
            ctx, page = await new_page(browser, period, errors=res["errors"])
            await live(page, "&intro=0" + FREEZE)
            hot = await rect(page, "[data-hot=lamp]")
            pressed0 = await page.evaluate("document.querySelector('[data-hot=lamp]').getAttribute('aria-pressed')")
            x0, y0, w0, h0 = hot
            # region: the lamp's hotspot grown to 2.6 x so the pool on the desk and wall counts
            cx, cy = x0 + w0 / 2, y0 + h0 / 2
            box = [max(0, int(cx - w0 * 1.3)), max(0, int(cy - h0 * .9)), min(W, int(cx + w0 * 1.3)), min(H, int(cy + h0 * .9))]
            def region(a): return a[box[1]:box[3], box[0]:box[2]]
            a0 = img(await page.screenshot())
            await page.mouse.click(cx, cy); await page.wait_for_timeout(900)
            a1 = img(await page.screenshot())
            pressed1 = await page.evaluate("document.querySelector('[data-hot=lamp]').getAttribute('aria-pressed')")
            data1 = await page.evaluate("document.querySelector('.realm-page').dataset.lamp")
            await page.focus("[data-hot=lamp]"); await page.keyboard.press("Enter"); await page.wait_for_timeout(900)
            a2 = img(await page.screenshot())
            pressed2 = await page.evaluate("document.querySelector('[data-hot=lamp]').getAttribute('aria-pressed')")
            data2 = await page.evaluate("document.querySelector('.realm-page').dataset.lamp")
            Image.open(io.BytesIO(await page.screenshot())).save(shots / f"lamp-{period}-back.png")
            for name, arr in (("a", a0), ("b", a1)):
                Image.fromarray(arr.astype(np.uint8)).resize((720, 450)).save(shots / f"lamp-{period}-{name}.png")
            l0, l1, l2 = lum(region(a0)), lum(region(a1)), lum(region(a2))
            res["lamp"][period] = {"defaultPressed": pressed0, "afterClick": [pressed1, data1], "afterKey": [pressed2, data2],
                                   "regionLum": [round(l0, 2), round(l1, 2), round(l2, 2)], "regionChangePct": round((l1 - l0) / l0 * 100, 1),
                                   "frameLum": [round(lum(a0), 2), round(lum(a1), 2)], "frameChangePct": round((lum(a1) - lum(a0)) / lum(a0) * 100, 1),
                                   "returnMeanAbs": round(float(np.abs(a2 - a0).mean()), 3), "hotspot": [round(v, 1) for v in hot[2:]]}
            # not saved: reload comes back to the period's default
            await page.reload(wait_until="load"); await page.wait_for_function(READY, timeout=40000); await page.wait_for_timeout(800)
            res["lamp"][period]["afterReloadPressed"] = await page.evaluate("document.querySelector('[data-hot=lamp]').getAttribute('aria-pressed')")
            res["lamp"][period]["storage"] = await page.evaluate("Object.keys(localStorage).filter(k => /lamp/i.test(k)).concat(Object.keys(sessionStorage).filter(k => /lamp/i.test(k)))")
            await ctx.close()
        # reduced motion: the switch is instant
        ctx, page = await new_page(browser, "night", reduced=True, errors=res["errors"])
        await live(page, "&intro=0" + FREEZE)
        hot = await rect(page, "[data-hot=lamp]"); b0 = img(await page.screenshot())
        await page.mouse.click(hot[0] + hot[2] / 2, hot[1] + hot[3] / 2); await page.wait_for_timeout(120)
        res["lamp"]["reduced"] = {"changedAt120ms": round(float(np.abs(img(await page.screenshot()) - b0).mean()), 3)}
        await ctx.close()
        # ---------- C. still lifes ----------
        for hot_id, route in [("magazine", "#/magazine"), ("calendar", "#/now"), ("magnifier", "#/content/C2-THOUGHT-01"),
                              ("teacup", "#/content/C2-NOW-05"), ("stub", "#/content/C2-TRAVEL-01"), ("postmark", "#/content/C2-TRAVEL-06")]:
            for how in ("pointer", "keyboard"):
                ctx, page = await new_page(browser, "dusk", errors=res["errors"])
                await live(page, "&intro=0" + FREEZE)
                sel = f"[data-hot={hot_id}]"; r = await rect(page, sel)
                if how == "pointer": await page.mouse.click(r[0] + r[2] / 2, r[1] + r[3] / 2)
                else: await page.focus(sel); await page.keyboard.press("Enter")
                await page.wait_for_function("h => location.hash.startsWith(h)", arg=route, timeout=15000)
                await page.wait_for_timeout(1200)
                where = await page.evaluate("location.hash")
                shot = f"still-{hot_id}-{how}.png"; Image.open(io.BytesIO(await page.screenshot())).resize((720, 450)).save(shots / shot)
                await page.go_back()
                await page.wait_for_function(READY, timeout=30000); await page.wait_for_timeout(900)
                res["stills"][f"{hot_id}/{how}"] = {"hash": where, "backHash": await page.evaluate("location.hash"), "focus": await focused(page),
                                                    "activeIsHotspot": await page.evaluate("document.activeElement?.dataset?.hot")}
                await ctx.close()
        # ---------- D. floor ----------
        ctx, page = await new_page(browser, "dusk", errors=res["errors"])
        await live(page, "&intro=0" + FREEZE)
        res["floor"] = await page.evaluate(FLOOR)
        Image.open(io.BytesIO(await page.screenshot())).save(shots / "floor-1440.png")
        await ctx.close()
        # the same measurement during the push-in (skip button present) and on the routes this package touches
        ctx, page = await new_page(browser, "dusk", errors=res["errors"])
        await page.goto(f"{rig.URL}?v18=1&debug=1&cover=0&intro=1{FREEZE}#/study", wait_until="load")
        await page.wait_for_function("() => document.querySelector('.realm-page')?.dataset.intro === 'running'", timeout=40000)
        res["floorByRoute"] = {"study-intro": await page.evaluate(FLOOR)}
        await ctx.close()
        for route in ("#/now", "#/magazine"):
            ctx, page = await new_page(browser, "dusk", errors=res["errors"])
            await page.goto(f"{rig.URL}?v18=1&debug=1&cover=0{route}", wait_until="load")
            await page.wait_for_selector(".v18-magazine", timeout=20000); await page.wait_for_timeout(800)
            res["floorByRoute"][route] = await page.evaluate(FLOOR)
            await ctx.close()
        await browser.close()
    return res


def judge(res):
    rows = []
    def add(name, ok, detail): rows.append({"item": name, "pass": bool(ok), "detail": detail})
    i = res["intro"]
    add("首访推近：封面离开后 armed→running→done，约 3.6 s", i["natural"]["states"][-2:] == ["running", "done"] and 3300 <= (i["natural"]["runningMs"] or 0) <= 5000,
        f"states={i['natural']['states']} ms={i['natural']['runningMs']}")
    add("首访推近：开始位置明显不同于终点（拉远）", i["startVsBaselineMeanAbs"] > 5, f"start vs final mean|Δ|={i['startVsBaselineMeanAbs']}")
    add("跳过按钮 ≥44 px 且在首屏", i["skipRect"] and min(i["skipRect"][2:]) >= 44 and 0 <= i["skipRect"][1] <= H, f"rect={i['skipRect']}")
    add("点击跳过：立即到书桌终点（<300 ms，画面与终点基线一致）", i["skipMs"] < 300 and i["skippedVsBaselineMeanAbs"] < 1.5 and i["skipButtonGone"], f"ms={i['skipMs']} skipped vs baseline={i['skippedVsBaselineMeanAbs']}")
    add("键盘按键也能跳过", i.get("keySkipped"), "Tab 键使 data-intro=skipped")
    add("回访自动跳过", i["revisit"] == {"dataIntro": "", "skipButton": False} and i["keySet"] == "1", f"revisit={i['revisit']} key={i['keySet']}")
    add("减少动效自动跳过", i["reduced"] == {"dataIntro": "", "skipButton": False}, f"reduced={i['reduced']}")
    for p, v in res["lamp"].items():
        if p == "reduced": add("减少动效：灯开关即时生效", v["changedAt120ms"] > 1.0, f"120 ms 后均差 {v['changedAt120ms']}"); continue
        d = v["defaultPressed"]
        add(f"台灯 {p}：默认{'亮' if d == 'true' else '暗'}→点击切换→键盘切回",
            v["afterClick"] == [("false" if d == "true" else "true"), ("off" if d == "true" else "on")] and v["afterKey"][0] == d and abs(v["regionChangePct"]) >= 8 and v["returnMeanAbs"] < 1.5 and v["afterReloadPressed"] == d and not v["storage"],
            f"灯区亮度 {v['regionLum']} ({v['regionChangePct']}%)，整帧 {v['frameChangePct']}%，复位均差 {v['returnMeanAbs']}，重载后 {v['afterReloadPressed']}，存档键 {v['storage']}")
    for k, v in res["stills"].items():
        hot = k.split("/")[0]
        add(f"静物 {k}：打开路由并返回原位置焦点", v["hash"].startswith({"magazine": "#/magazine", "calendar": "#/now"}.get(hot, "#/content/")) and v["backHash"].startswith("#/study") and v["activeIsHotspot"] == hot,
            f"{v['hash']} → back {v['backHash']}，焦点 {v['focus']}")
    EXEMPT = lambda f: f["el"].startswith("input") and f["w"] == 36 and f["h"] == 41   # the three desktop controls the author exempted
    small = [f for f in res["floor"] if min(f["w"], f["h"]) < 44]
    others = [f for f in small if not EXEMPT(f)]
    add("地板：书房首屏所有点按目标 ≥44 px，仅 3 个 36×41 控件（作者豁免，仅电脑端）", len(small) == 3 and not others,
        "低于 44 的：" + json.dumps(small, ensure_ascii=False))
    for route, items in res["floorByRoute"].items():
        low = [f for f in items if min(f["w"], f["h"]) < 44 and not EXEMPT(f)]
        add(f"地板：{route} 全部点按目标 ≥44 px（共 {len(items)} 个）", not low, json.dumps(low, ensure_ascii=False))
    add("控制台无 error/warning", not res["errors"], json.dumps(res["errors"][:5], ensure_ascii=False))
    return rows


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); a = ap.parse_args()
    rig.env()
    out = rig.out_root(a.out); out.mkdir(parents=True, exist_ok=True)
    res = asyncio.run(run(out))
    rows = judge(res)
    (out / "study-pkg2.json").write_text(json.dumps({"result": res, "judge": rows}, ensure_ascii=False, indent=1), encoding="utf8")
    for r in rows: print(("PASS" if r["pass"] else "FAIL"), r["item"], "|", r["detail"][:230])
    print("renderer:", res["renderer"])
    print(f"{sum(r['pass'] for r in rows)}/{len(rows)}")
    sys.exit(0 if all(r["pass"] for r in rows) else 1)
