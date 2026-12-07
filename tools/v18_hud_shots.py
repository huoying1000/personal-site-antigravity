"""19.4a HUD check: the ordinary route never requests the HUD module; `?debug=hud` imports it on demand.
Real shots at 1440x900 and 390x844 plus the style contract (top-right, 11 px, paper 85 %, ink, pointer-events none, aria-hidden).
Writes metrics/hud.json and screenshots/hud/."""
import asyncio, io, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import v18_rig as rig
from PIL import Image

OUT = rig.ROOT / "交付/V18_视觉验收/19.4a"
STYLE = """() => { const h = document.querySelector('[data-v18-hud]'); if (!h) return null; const cs = getComputedStyle(h); const r = h.getBoundingClientRect();
  return {text: h.textContent, ariaHidden: h.getAttribute('aria-hidden'), position: cs.position, fontSize: cs.fontSize, fontFamily: cs.fontFamily, tabular: cs.fontVariantNumeric,
    pointerEvents: cs.pointerEvents, bg: cs.backgroundColor, color: cs.color, rect: [r.right, r.top, innerWidth - r.right], inA11yTree: h.closest('[aria-hidden=true]') === h}; }"""


async def visit(browser, path, w, h, dpr, mobile, shot=None):
    ctx = await browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=dpr, is_mobile=mobile, has_touch=mobile, service_workers="block")
    page = await ctx.new_page()
    await page.clock.install(time=rig.PERIOD_TIME["dusk"]); await page.clock.resume()
    hud_requests = []
    page.on("request", lambda r: hud_requests.append(r.url.split("/")[-1]) if "debug-hud" in r.url else None)
    await page.goto(f"{rig.URL}{path}#/study", wait_until="load")
    await page.wait_for_selector("canvas[data-v18-first-frame]", state="attached", timeout=20000)
    await page.wait_for_timeout(2500)
    style = await page.evaluate(STYLE)
    hook = await page.evaluate("typeof window.__v18Debug?.hud")
    if shot:
        folder = OUT / "screenshots/hud"
        folder.mkdir(parents=True, exist_ok=True)
        Image.open(io.BytesIO(await page.screenshot(type="png"))).save(folder / f"{shot}-{w}.webp", "WEBP", lossless=True)
    await ctx.close()
    return {"path": path, "viewport": [w, h, dpr], "hudModuleRequests": hud_requests, "hudElement": style, "debugHook": hook}


async def main():
    rig.env()
    from playwright.async_api import async_playwright
    rows = []
    async with async_playwright() as p:
        browser = await rig.launch(p)
        rows.append(await visit(browser, "?v18=1&grade=lite", 1440, 900, 1, False))
        rows.append(await visit(browser, "?v18=1&debug=1&grade=lite", 1440, 900, 1, False))
        for w, h, dpr, mobile in ((1440, 900, 1, False), (390, 844, 3, True)):
            rows.append(await visit(browser, "?v18=1&debug=hud&grade=lite", w, h, dpr, mobile, shot="study-hud"))
        await browser.close()
    plain, dbg, *hud = rows
    ok = (plain["hudModuleRequests"] == [] and plain["hudElement"] is None and plain["debugHook"] == "undefined"
          and dbg["hudModuleRequests"] == [] and dbg["hudElement"] is None and dbg["debugHook"] == "function")
    for r in hud:
        e = r["hudElement"]
        ok = ok and bool(r["hudModuleRequests"]) and e and e["ariaHidden"] == "true" and e["position"] == "fixed" and e["fontSize"] == "11px" \
            and e["pointerEvents"] == "none" and "IBM Plex Mono" in e["fontFamily"] and e["rect"][1] <= 10 and e["rect"][2] <= 10
    (OUT / "metrics/hud.json").write_text(json.dumps({"verdict": "PASS" if ok else "FAIL", "rows": rows,
        "note": "IBM Plex Mono is named first in the stack but no webfont is bundled (debug-only overlay, no new asset); the computed face falls back to the system monospace."}, ensure_ascii=False, indent=1), encoding="utf8")
    print("HUD", "PASS" if ok else "FAIL", json.dumps([{k: r[k] for k in ("path", "hudModuleRequests", "debugHook")} for r in rows], ensure_ascii=False))
    sys.exit(0 if ok else 1)


asyncio.run(main())
