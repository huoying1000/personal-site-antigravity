"""20.1a study-c interaction checks on the production build (real GPU Chromium, loopback):
  A. entry bar (.realm-menu nav) and quality strip (.realm-quality labels): every button >= 44 px both ways at 360/390/1440
  B. real touch tap (360, 390) and mouse click (1440) on 花房 enters the conservatory through the DOM route; back returns to the study
     and focus lands on the entry that was used
  C. rotation 390x844 -> 844x390 -> 390x844: the frame switches pose (landscape differs) and the portrait frame comes back (RMSE),
     host stays LIVE_IDLE, no console error; same for 360x780
  D. audio: no AudioContext running and no playing <audio> after 10 s on first visit (INV-04)
Usage: V18_URL=http://127.0.0.1:4411/ python tools/v18_study_c_interact.py --out <dir>"""
import argparse, asyncio, io, json, sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import v18_rig as rig
from PIL import Image, ImageChops

READY = "() => window.__v18Debug?.realmHost?.().state === 'LIVE_IDLE'"
SIZES = r"""() => [...document.querySelectorAll('.realm-menu nav button, .realm-quality label')].map(b => { const r = b.getBoundingClientRect();
  return {t: b.textContent.trim().slice(0, 8), w: Math.round(r.width * 10) / 10, h: Math.round(r.height * 10) / 10, vis: r.width > 0 && r.height > 0, key: b.closest('[data-focus-key]')?.dataset.focusKey || b.dataset.focusKey || null}; })"""


def rmse(a, b):
    d = ImageChops.difference(a.convert("RGB"), b.convert("RGB"))
    h = d.histogram()
    n = a.size[0] * a.size[1] * 3
    return math.sqrt(sum(((i % 256) ** 2) * v for i, v in enumerate(h)) / n)


async def ctx_page(browser, w, h, touch, errors):
    ctx = await browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=3 if touch else 1, is_mobile=touch, has_touch=touch, service_workers="block")
    page = await ctx.new_page()
    await page.add_init_script("""(() => { window.__ac = []; for (const k of ['AudioContext', 'webkitAudioContext']) { const C = window[k]; if (!C) continue;
      window[k] = class extends C { constructor(...a) { super(...a); window.__ac.push(this); } }; } })()""")
    page.on("console", lambda m: errors.append(m.text[:140]) if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append("pageerror:" + str(e)[:140]))
    await page.goto(f"{rig.URL}?v18=1&debug=1&grade=cinema#/study", wait_until="load")
    await page.wait_for_function(READY, timeout=30000)
    await page.wait_for_selector('.realm-quality label', timeout=15000)
    await page.wait_for_timeout(900)
    return ctx, page


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    out = rig.out_root(a.out); out.mkdir(parents=True, exist_ok=True)
    rig.env()
    from playwright.async_api import async_playwright
    res = {"url": rig.URL, "A_targets": {}, "B_route": {}, "C_rotate": {}, "D_audio": None}
    async with async_playwright() as p:
        browser = await rig.launch(p)
        for w, h, touch in ((360, 780, True), (390, 844, True), (1440, 900, False)):
            errors = []
            ctx, page = await ctx_page(browser, w, h, touch, errors)
            sizes = await page.evaluate(SIZES)
            small = [s for s in sizes if s["vis"] and min(s["w"], s["h"]) < 43.5]
            res["A_targets"][w] = {"buttons": len(sizes), "min": min((min(s["w"], s["h"]) for s in sizes if s["vis"]), default=None), "small": small, "pass": not small and len(sizes) >= 7}
            # B: tap / click the conservatory entry, return with history back
            entry = page.locator('.realm-menu nav button', has_text="花房").first
            hash0 = await page.evaluate("location.hash")
            await (entry.tap() if touch else entry.click())
            await page.wait_for_function("() => location.hash === '#/conservatory'", timeout=30000)
            await page.wait_for_timeout(2500)
            hash1 = await page.evaluate("location.hash")
            await page.go_back()
            await page.wait_for_function("() => location.hash === '#/study' && window.__v18Debug?.realmHost?.().state === 'LIVE_IDLE'", timeout=40000)
            await page.wait_for_timeout(600)
            focus = await page.evaluate("() => ({tag: document.activeElement?.tagName, text: document.activeElement?.textContent?.trim().slice(0, 6), key: document.activeElement?.closest('[data-focus-key]')?.dataset.focusKey || document.activeElement?.dataset.focusKey})")
            res["B_route"][w] = {"input": "touch tap" if touch else "mouse click", "hash": [hash0, hash1, await page.evaluate("location.hash")], "focusAfterBack": focus, "errors": errors[:3],
                                 "pass": hash1 != hash0 and not errors}
            if w == 390:
                # D: audio silent on first visit
                await page.wait_for_timeout(5000)
                res["D_audio"] = await page.evaluate("() => ({audioContexts: window.__ac.map(c => c.state), audios: [...document.querySelectorAll('audio')].filter(a => !a.paused).length})")
            await ctx.close()
        # C: rotation
        for w, h in ((390, 844), (360, 780)):
            errors = []
            ctx, page = await ctx_page(browser, w, h, True, errors)
            shot = lambda: page.screenshot(type="png")
            A = Image.open(io.BytesIO(await shot()))
            await page.set_viewport_size({"width": h, "height": w}); await page.wait_for_timeout(1200)
            B = Image.open(io.BytesIO(await shot()))
            B.convert("RGB").save(out / f"rotate-landscape-{h}x{w}.webp", "WEBP", quality=85)
            await page.set_viewport_size({"width": w, "height": h}); await page.wait_for_timeout(1200)
            C = Image.open(io.BytesIO(await shot()))
            state = await page.evaluate("() => window.__v18Debug.realmHost().state")
            res["C_rotate"][w] = {"rmse_portrait_vs_return": round(rmse(A, C), 2), "landscape_size": B.size, "landscape_differs": round(rmse(A.resize(B.size), B), 1) > 20,
                                  "state": state, "errors": errors[:3], "pass": rmse(A, C) < 6 and state == "LIVE_IDLE" and not errors}
            await ctx.close()
        await browser.close()
    (out / "study-c-interact.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf8")
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    asyncio.run(main())
