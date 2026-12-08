"""C4: poster->3D hand-off timing (160 ms poster exit, 240 ms 3D entry, mutually exclusive, text fixed; reduced motion cuts)
and keyboard path: Tab reaches the entry, Enter opens it, Back restores focus. Keyframes saved at original size.
Usage: python tools/v18_c4_focus.py --out DIR"""
import argparse, asyncio, io, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import v18_rig as rig
from PIL import Image

OUT = None  # set from --out in main(); never a stage folder
CASES = [(1440, 900, 1), (390, 844, 3)]
PERIODS = ["dusk", "afternoon"]
SAMPLER = """() => new Promise(done => { const rows = []; const t0 = performance.now(); const poster = document.querySelector('.realm-poster');
  const canvas = document.querySelector('.realm-stage canvas'); const h1 = document.querySelector('.realm-menu h1'); const nav = document.querySelector('.realm-menu nav');
  const y = h1.getBoundingClientRect().y, ny = nav.getBoundingClientRect().y;
  const f = () => { const t = performance.now() - t0; rows.push({t, poster: +getComputedStyle(poster).opacity, canvas: +getComputedStyle(canvas).opacity,
      h1Moved: h1.getBoundingClientRect().y - y, navMoved: nav.getBoundingClientRect().y - ny});
    if (t < 700) requestAnimationFrame(f); else done(rows); }; requestAnimationFrame(f); })"""


async def save(page, folder, name, w):
    folder.mkdir(parents=True, exist_ok=True)
    Image.open(io.BytesIO(await page.screenshot(type="png"))).save(folder / f"{name}-{w}.webp", "WEBP", quality=92, method=6)  # original size; q92 keeps the evidence set small in git


async def case(browser, period, w, h, dpr, reduced, shots):
    ctx = await browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=dpr, is_mobile=w < 600, has_touch=w < 600,
                                    reduced_motion="reduce" if reduced else "no-preference", service_workers="block")
    page = await ctx.new_page()
    await page.clock.install(time=rig.PERIOD_TIME[period])
    await page.clock.resume()
    gate = asyncio.Event()

    async def hold(route):
        await gate.wait()
        await route.continue_()
    await page.route("**/v18/study/desk.glb", hold)
    await page.goto(f"{rig.URL}?v18=1&debug=1&grade=lite#/study", wait_until="load")
    await page.wait_for_selector(".realm-poster[data-decoded]")
    sampler = asyncio.ensure_future(page.evaluate("() => new Promise(r => { window.__go = () => r(); })")) if False else None
    folder = shots / f"h{h}" / period / f"dpr{dpr}" / ("reduced" if reduced else "normal")
    await save(page, folder, "c4-poster", w)
    # start sampling right before releasing the model; the sampler waits for the first-frame attribute
    await page.evaluate("""() => { window.__rows = new Promise(done => { const rows = []; const poster = document.querySelector('.realm-poster');
      const canvas = document.querySelector('.realm-stage canvas'); const h1 = document.querySelector('.realm-menu h1'); const nav = document.querySelector('.realm-menu nav');
      const y = h1.getBoundingClientRect().y, ny = nav.getBoundingClientRect().y; let t0 = null;
      const f = () => { if (t0 === null && canvas.hasAttribute('data-v18-first-frame')) t0 = performance.now();
        if (t0 !== null) rows.push({t: performance.now() - t0, poster: +getComputedStyle(poster).opacity, canvas: +getComputedStyle(canvas).opacity,
          h1Moved: h1.getBoundingClientRect().y - y, navMoved: nav.getBoundingClientRect().y - ny});
        if (t0 === null || performance.now() - t0 < 700) requestAnimationFrame(f); else done(rows); };
      requestAnimationFrame(f); }); }""")
    gate.set()
    rows = await page.evaluate("window.__rows")
    poster_gone = next((r["t"] for r in rows if r["poster"] <= 0.01), None)
    canvas_full = next((r["t"] for r in rows if r["canvas"] >= 0.99), None)
    both_mid = [r["t"] for r in rows if 0.05 < r["poster"] < 0.95 and 0.05 < r["canvas"] < 0.95]
    out = {"period": period, "viewport": [w, h, dpr], "reduced": reduced, "posterGoneMs": poster_gone, "canvasFullMs": canvas_full,
           "overlapFrames": len(both_mid), "maxTextMovePx": max(max(abs(r["h1Moved"]), abs(r["navMoved"])) for r in rows) if rows else None, "frames": len(rows)}
    await save(page, folder, "c4-3d", w)
    # keyboard: Tab to the first entry
    await page.evaluate("document.activeElement?.blur()")
    seen = []
    for _ in range(12):
        await page.keyboard.press("Tab")
        info = await page.evaluate("document.activeElement?.getAttribute('data-focus-key') || document.activeElement?.tagName")
        seen.append(info)
        if info == "study":
            break
    out["tabOrder"] = seen
    out["entryReachable"] = "study" in seen
    await save(page, folder, "c4-keyboard-focus-entry", w)
    await page.keyboard.press("Tab")  # to the second entry (conservatory)
    out["secondFocus"] = await page.evaluate("document.activeElement?.getAttribute('data-focus-key')")
    await page.keyboard.press("Enter")
    await page.wait_for_function("location.hash.endsWith('/conservatory')", timeout=8000)
    # 20.1b: the conservatory is an unbuilt room, so Enter opens the visible placeholder page (host state HIDDEN behind it, focus on its h1);
    # the old wait for LIVE_IDLE/READ_ONLY could never be true there. Wait for that page instead; every later assertion is unchanged.
    await page.wait_for_function("(() => { const p = document.querySelector('.v18-placeholder'); return !!p && p.getClientRects().length > 0 && getComputedStyle(p).visibility !== 'hidden'; })()", timeout=30000)
    await page.wait_for_timeout(800)
    await save(page, folder, "c4-paper-switch-conservatory", w)
    out["afterEnter"] = await page.evaluate("({placeholderVisible: !!document.querySelector('.v18-placeholder')?.getClientRects().length, hash: location.hash, realm: window.__v18Debug.realmHost().realm, focus: document.activeElement?.getAttribute('data-focus-key') || document.activeElement?.tagName})")
    await page.go_back()
    await page.wait_for_function("location.hash.endsWith('/study')", timeout=8000)
    await page.wait_for_timeout(1500)
    out["afterBack"] = await page.evaluate("({hash: location.hash, realm: window.__v18Debug.realmHost().realm, focus: document.activeElement?.getAttribute('data-focus-key') || document.activeElement?.tagName, h1: document.querySelector('.realm-menu h1')?.textContent})")
    await save(page, folder, "c4-return-focus-study", w)
    await ctx.close()
    normal = not reduced
    out["pass"] = bool(out["entryReachable"] and out["afterEnter"]["hash"].endswith("/conservatory") and out["afterEnter"]["placeholderVisible"]
                       and out["afterBack"]["hash"].endswith("/study") and out["afterBack"]["focus"] not in (None, "BODY")
                       and out["maxTextMovePx"] == 0
                       and ((normal and out["overlapFrames"] <= 1) or (not normal and out["posterGoneMs"] is not None and out["posterGoneMs"] <= 17)))
    return out


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True, help="destination folder (c4-focus.json in metrics/, shots in screenshots/)")
    a = ap.parse_args()
    global OUT
    OUT = a.out = rig.out_root(a.out)
    rig.env()
    from playwright.async_api import async_playwright
    rows = []
    async with async_playwright() as p:
        browser = await rig.launch(p)
        for period in PERIODS:
            for w, h, dpr in CASES:
                for reduced in (False, True):
                    try:
                        row = await case(browser, period, w, h, dpr, reduced, OUT / "screenshots")
                    except Exception as e:
                        row = {"period": period, "viewport": [w, h, dpr], "reduced": reduced, "pass": False, "error": str(e)[:300]}
                    rows.append(row)
                    print(period, w, "reduced" if reduced else "normal", "PASS" if row["pass"] else "FAIL", {k: row.get(k) for k in ("posterGoneMs", "canvasFullMs", "overlapFrames", "afterBack", "error")}, flush=True)
        await browser.close()
    (a.out / "metrics").mkdir(parents=True, exist_ok=True)
    (a.out / "metrics/c4-focus.json").write_text(json.dumps({"rows": rows}, ensure_ascii=False, indent=1), encoding="utf8")
    sys.exit(0 if all(r["pass"] for r in rows) else 1)


asyncio.run(main())
