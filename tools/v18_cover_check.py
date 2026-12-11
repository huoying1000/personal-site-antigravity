"""First-screen sprint: floor checks for the "lamp over the star chart" cover (the pure-DOM first screen of ?v18=1#/study).

  net       Fast 4G phone 390/360 (9 Mbps, 170 ms, CPU 4x, dpr 3) and desktop 1440 (dpr 1): cold context, cache off.
            Reads first paint of the cover title, print decoded, entry focusable, and every request's transferSize until
            the network is quiet for 1 s (the cover never requests the 3D study). Gates: <= 3000 ms; <= 850,000 / 1,150,000 B.
  contrast  7 periods x 360/390/1440: worst 5 % of background pixels behind each text box (text made transparent), >= 4.5.
  touch     every cover control >= 44 x 44 px at 360/390/1440.
  fallback  no WebGL (getContext -> null), WeChat UA, reduced motion: cover readable, entries work, never blank;
            entering the study / quick read from each reaches a real endpoint (3D, paper study, or the magazine).
  quiet     first visit: no AudioContext, no playing <audio>; idle rAF/s == 0 two seconds after load with no pointer.

Usage: V18_URL=http://127.0.0.1:4421/ python tools/v18_cover_check.py --out DIR [--only net,contrast,...] [--samples 3]"""
import argparse, asyncio, io, json, sys
from pathlib import Path
from statistics import median
sys.path.insert(0, str(Path(__file__).resolve().parent))
import v18_rig as rig
from PIL import Image

PERIODS = ["late_night", "predawn", "morning", "noon", "afternoon", "dusk", "night"]
NET = {"FAST4G-390": (9, 170, 4, 390, 844, 3, 850_000), "FAST4G-360": (9, 170, 4, 360, 780, 3, 850_000),
       "DESKTOP-FAST4G": (9, 170, 1, 1440, 900, 1, 1_150_000)}
PAGE = "?v18=1&debug=1#/study"
TIMING = r"""() => { window.__cov = {}; const t = () => { const h = document.querySelector('.realm-cover h1'), img = document.querySelector('.cover-print img'),
  b = document.querySelector('[data-cover-entry=study]');
  if (!__cov.titleMs && h && h.getBoundingClientRect().height && document.fonts.check('16px "V18 Display Boot"')) __cov.titleMs = performance.now();
  if (!__cov.printMs && img && img.complete && img.naturalWidth) __cov.printMs = performance.now();
  if (!__cov.entryMs && b && b.checkVisibility()) { b.focus(); if (document.activeElement === b) { __cov.entryMs = performance.now(); b.blur(); } }
  if (!(__cov.titleMs && __cov.printMs && __cov.entryMs)) requestAnimationFrame(t); };
  addEventListener('DOMContentLoaded', () => requestAnimationFrame(t)); }"""
TEXTS = r"""() => { const out = []; const rects = el => { const r = document.createRange(); r.selectNodeContents(el);
    return [...r.getClientRects()].filter(q => q.width > 1 && q.height > 1).map(q => [q.x, q.y, q.width, q.height]); };
  const add = (name, el) => { if (!el || !el.checkVisibility()) return; out.push({name, color: getComputedStyle(el).color, rects: rects(el)}); };
  const c = document.querySelector('.realm-cover');
  add('sig', c.querySelector('.cover-sig')); add('title', c.querySelector('h1')); add('colophon', c.querySelector('.cover-colophon'));
  add('lede', c.querySelector('.cover-lede')); add('credit', c.querySelector('.cover-credit')); add('hint', c.querySelector('.cover-hint'));
  c.querySelectorAll('button').forEach(b => add('button:' + b.dataset.coverEntry, b));
  c.querySelectorAll('.cover-frags li').forEach((li, i) => { add('frag' + i + ':label', li.querySelector('b'));
    const r = document.createRange(); r.setStartAfter(li.querySelector('b')); r.setEndAfter(li.lastChild);
    out.push({name: 'frag' + i, color: getComputedStyle(li).color, rects: [...r.getClientRects()].filter(q => q.width > 1).map(q => [q.x, q.y, q.width, q.height]), opacity: +getComputedStyle(li).opacity}); });
  return out; }"""


def lum(c):
    c = [v / 255 for v in c[:3]]
    c = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def ratio(a, b):
    a, b = sorted((lum(a), lum(b)), reverse=True)
    return (a + 0.05) / (b + 0.05)


def parse(color):
    v = color[color.index("(") + 1:color.index(")")].replace("/", " ").replace(",", " ").split()
    return tuple(round(float(x)) for x in v[:3]), (float(v[3]) if len(v) > 3 else 1.0)


async def context(browser, w, h, dpr, **kw):
    return await browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=dpr, is_mobile=w < 600, has_touch=w < 600,
                                     service_workers="block", **kw)


async def net(browser, samples):
    res = {}
    for name, (mbps, lat, cpu, w, h, dpr, gate) in NET.items():
        rows = []
        for _ in range(samples):
            ctx = await context(browser, w, h, dpr)
            page = await ctx.new_page()
            cdp = await ctx.new_cdp_session(page)
            await cdp.send("Network.enable"); await cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})
            await cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": lat, "downloadThroughput": mbps * 1e6 / 8, "uploadThroughput": 1.5e6 / 8})
            await cdp.send("Emulation.setCPUThrottlingRate", {"rate": cpu})
            await page.add_init_script(f"({TIMING})()")
            await page.goto(rig.URL + PAGE, wait_until="commit")
            await page.wait_for_function("() => __cov.titleMs && __cov.printMs && __cov.entryMs", timeout=30000)
            await page.wait_for_load_state("networkidle"); await page.wait_for_timeout(1000)
            r = await page.evaluate("""() => ({...__cov, cover: document.documentElement.hasAttribute('data-v18-cover'),
              res: performance.getEntriesByType('resource').map(e => ({n: e.name.replace(location.origin, ''), t: e.transferSize})),
              nav: performance.getEntriesByType('navigation')[0].transferSize})""")
            r["wire"] = r["nav"] + sum(x["t"] for x in r["res"])
            r["has3d"] = [x["n"] for x in r["res"] if any(k in x["n"] for k in (".glb", "vendor-three", "lightmap", "/poster/"))]
            rows.append(r)
            await ctx.close()
        stat = lambda k: {"median": round(median(r[k] for r in rows)), "max": round(max(r[k] for r in rows))}
        p = {"titleMs": stat("titleMs"), "printMs": stat("printMs"), "entryMs": stat("entryMs"), "wireBytes": [r["wire"] for r in rows],
             "requests": len(rows[-1]["res"]) + 1, "threeDRequests": rows[-1]["has3d"], "cover": all(r["cover"] for r in rows), "gateBytes": gate,
             "resources": sorted(rows[-1]["res"], key=lambda x: -x["t"])}
        p["pass"] = p["cover"] and not p["threeDRequests"] and max(p["wireBytes"]) <= gate and p["titleMs"]["max"] <= 3000 and p["printMs"]["max"] <= 3000 and p["entryMs"]["max"] <= 3000
        res[name] = p
        print(name, {k: p[k] for k in ("titleMs", "printMs", "entryMs", "wireBytes", "requests", "threeDRequests", "pass")}, flush=True)
    return res


async def settle(page):
    await page.wait_for_function("() => document.fonts.status === 'loaded' && document.querySelector('.cover-print img').complete")
    await page.wait_for_timeout(2600)  # entrance animations end at ~2 s


async def contrast(browser, out):
    rows = []
    for period in PERIODS:
        for w, h in ((360, 780), (390, 844), (1440, 900)):
            ctx = await context(browser, w, h, 1)
            page = await ctx.new_page()
            await page.clock.install(time=rig.PERIOD_TIME[period])
            await page.goto(rig.URL + PAGE, wait_until="load")
            await settle(page)
            texts = await page.evaluate(TEXTS)
            await page.add_style_tag(content=".realm-cover, .realm-cover * { color: transparent !important; caret-color: transparent; }")
            await page.wait_for_timeout(100)
            bg = Image.open(io.BytesIO(await page.screenshot())).convert("RGB")
            if period in ("dusk", "noon"):
                bg.save(out / f"bg-{period}-{w}.png")
            ratios = {}
            for t in texts:
                fg, alpha = parse(t["color"])
                alpha *= t.get("opacity", 1)
                vals = []
                for x, y, rw, rh in t["rects"]:
                    crop = bg.crop((int(x), int(y), int(x + rw), int(y + rh)))
                    for px in crop.getdata():
                        eff = tuple(fg[i] * alpha + px[i] * (1 - alpha) for i in range(3))
                        vals.append(ratio(eff, px))
                if vals:
                    vals.sort(); ratios[t["name"]] = round(vals[int(len(vals) * 0.05)], 2)
            worst = min(ratios.items(), key=lambda kv: kv[1])
            rows.append({"period": period, "w": w, "ratios": ratios, "worst": worst, "pass": worst[1] >= 4.5})
            print(period, w, "worst", worst, flush=True)
            await ctx.close()
    return rows


async def touch(browser):
    res = {}
    for w, h in ((360, 780), (390, 844), (1440, 900)):
        ctx = await context(browser, w, h, 1)
        page = await ctx.new_page()
        await page.goto(rig.URL + PAGE, wait_until="load")
        await settle(page)
        sizes = await page.evaluate("() => [...document.querySelectorAll('.realm-cover button')].map(b => { const r = b.getBoundingClientRect(); return [b.dataset.coverEntry, Math.round(r.width), Math.round(r.height), r.right <= innerWidth && r.bottom <= innerHeight]; })")
        res[w] = {"buttons": sizes, "min": min(min(s[1], s[2]) for s in sizes), "inView": all(s[3] for s in sizes)}
        res[w]["pass"] = res[w]["min"] >= 44 and res[w]["inView"]
        await ctx.close()
    print("touch", res, flush=True)
    return res


NO_WEBGL = """HTMLCanvasElement.prototype.getContext = new Proxy(HTMLCanvasElement.prototype.getContext, {apply(f, el, args) {
  return /webgl/i.test(args[0]) ? null : Reflect.apply(f, el, args); }});"""
WECHAT = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 "
          "MicroMessenger/8.0.50(0x1800322b) NetType/4G Language/zh_CN")
ENDPOINT = """() => ({hash: location.hash, cover: document.documentElement.hasAttribute('data-v18-cover'), iface: document.querySelector('.realm-page').dataset.interface,
  host: window.__v18Debug?.realmHost?.().state ?? null, magazine: !!document.querySelector('.v18-magazine'), fault: document.querySelector('[data-fault]')?.dataset.fault ?? null,
  text: document.body.innerText.trim().length, focus: document.activeElement?.tagName + (document.activeElement?.dataset?.focusKey ? ':' + document.activeElement.dataset.focusKey : ''),
  visibleEntries: [...document.querySelectorAll('.realm-menu button, .v18-magazine a, .v18-magazine button')].filter(b => b.checkVisibility()).length})"""


async def fallback(browser, out):
    rows = []
    cases = [("no-webgl", dict(), NO_WEBGL), ("wechat", dict(user_agent=WECHAT), None), ("reduced-motion", dict(reduced_motion="reduce"), None)]
    for name, kw, init in cases:
        for w, h, dpr in ((390, 844, 3), (1440, 900, 1)):
            for entry in ("study", "magazine"):
                ctx = await context(browser, w, h, dpr, **kw)
                page = await ctx.new_page(); errors = []
                page.on("pageerror", lambda e: errors.append(str(e)[:160]))
                if init:
                    await page.add_init_script(init)
                await page.goto(rig.URL + PAGE, wait_until="load")
                await settle(page)
                cover = await page.evaluate("() => ({on: document.documentElement.hasAttribute('data-v18-cover'), text: document.querySelector('.realm-cover').innerText.trim().length})")
                if entry == "study" and w == 390:
                    Image.open(io.BytesIO(await page.screenshot())).convert("RGB").save(out / f"{name}-{w}-cover.webp", quality=85)
                await page.locator(f'[data-cover-entry="{entry}"]').click()
                await page.wait_for_timeout(7000)
                end = await page.evaluate(ENDPOINT)
                if w == 390:
                    Image.open(io.BytesIO(await page.screenshot())).convert("RGB").save(out / f"{name}-{w}-{entry}.webp", quality=85)
                # Blender study (desktop only): a phone-width window, touch device or the WeChat browser asking for the study reads the magazine instead.
                magazine_for_study = entry == "study" and (w < 600 or name == "wechat") and end["magazine"]
                reached = (end["magazine"] if entry == "magazine" else magazine_for_study or (end["host"] in ("LIVE_IDLE", "READ_ONLY") and end["visibleEntries"] >= 4))
                ok = cover["on"] and cover["text"] > 40 and not end["cover"] and end["text"] > 40 and reached and not errors
                rows.append({"case": name, "w": w, "entry": entry, "cover": cover, "end": end, "errors": errors, "pass": ok})
                print(name, w, entry, ok, end, errors, flush=True)
                await ctx.close()
    return rows


async def quiet(browser):
    ctx = await context(browser, 390, 844, 3)
    page = await ctx.new_page()
    await page.add_init_script("""window.__ac = 0; const A = window.AudioContext; if (A) window.AudioContext = class extends A { constructor(...a) { super(...a); window.__ac++; } };
      window.__raf = 0; const r = window.requestAnimationFrame; window.requestAnimationFrame = f => r(t => { window.__raf++; f(t); });""")
    await page.goto(rig.URL + PAGE, wait_until="load")
    await settle(page)
    a = await page.evaluate("window.__raf"); await page.wait_for_timeout(1000); b = await page.evaluate("window.__raf")
    res = await page.evaluate("() => ({audioContexts: window.__ac, playing: [...document.querySelectorAll('audio,video')].filter(m => !m.paused && !m.muted).length})")
    res["idleRafPerSecond"] = b - a
    res["pass"] = res["audioContexts"] == 0 and res["playing"] == 0 and res["idleRafPerSecond"] == 0
    print("quiet", res, flush=True)
    await ctx.close()
    return res


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True); ap.add_argument("--only", default="net,contrast,touch,fallback,quiet"); ap.add_argument("--samples", type=int, default=3)
    a = ap.parse_args()
    out = rig.out_root(a.out); out.mkdir(parents=True, exist_ok=True)
    rig.env()
    from playwright.async_api import async_playwright
    res = {"url": rig.URL}
    async with async_playwright() as p:
        browser = await rig.launch(p)
        only = a.only.split(",")
        if "net" in only: res["net"] = await net(browser, a.samples)
        if "contrast" in only: res["contrast"] = await contrast(browser, out)
        if "touch" in only: res["touch"] = await touch(browser)
        if "fallback" in only: res["fallback"] = await fallback(browser, out)
        if "quiet" in only: res["quiet"] = await quiet(browser)
        await browser.close()
    verdicts = {"net": lambda v: all(p["pass"] for p in v.values()), "contrast": lambda v: all(r["pass"] for r in v),
                "touch": lambda v: all(r["pass"] for r in v.values()), "fallback": lambda v: all(r["pass"] for r in v), "quiet": lambda v: v["pass"]}
    res["summary"] = {k: verdicts[k](res[k]) for k in verdicts if k in res}
    prior = out / "cover-check.json"
    if prior.is_file():
        old = json.loads(prior.read_text(encoding="utf8")); old.update(res); old["summary"] = {**old.get("summary", {}), **res["summary"]}; res = old
    prior.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf8")
    print("summary", res["summary"])
    sys.exit(0 if all(res["summary"].values()) else 1)


if __name__ == "__main__":
    asyncio.run(main())
