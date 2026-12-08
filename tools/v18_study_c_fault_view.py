"""20.1a: what the visitor still sees when 3D cannot run (no WebGL, study-c.glb 404, context lost): Poster painted, DOM entries focusable
(>= 44 px), readable text, screenshot not blank. Complements v18_fault_inject.py (which asserts the host state and the fault page text).
Usage: V18_URL=http://127.0.0.1:4411/ python tools/v18_study_c_fault_view.py --out <dir>"""
import argparse, asyncio, io, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import v18_rig as rig
from v18_fault_inject import FAULTS
from PIL import Image, ImageStat

PROBE = r"""() => { const vis = e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(e).visibility !== 'hidden'; };
  const p = document.querySelector('.realm-poster'); const f = document.querySelector('.v18-fault');
  return {poster: p && {decoded: p.hasAttribute('data-decoded'), revealed: p.hasAttribute('data-revealed'), opacity: +getComputedStyle(p).opacity, src: p.currentSrc.split('/').pop()},
    fault: !!f, faultText: f?.innerText.slice(0, 40), textLen: document.body.innerText.length,
    entries: [...document.querySelectorAll('.realm-menu nav button, .v18-fault button, .v18-fault a')].filter(vis).map(b => { const r = b.getBoundingClientRect(); return [b.textContent.trim().slice(0, 6), Math.round(r.width), Math.round(r.height)]; }),
    h1: document.querySelector('.realm-menu h1, .v18-fault h1')?.textContent.trim().slice(0, 12)}; }"""


async def run(browser, key, w, h, dpr, out):
    _, patterns, init = FAULTS[key]
    ctx = await browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=dpr, is_mobile=w < 600, has_touch=w < 600, service_workers="block")
    page = await ctx.new_page()

    async def deny(route):
        await route.fulfill(status=404, body="not found")
    for pattern in patterns:
        await page.route(pattern, deny)
    if init:
        await page.add_init_script(init)
    await page.goto(f"{rig.URL}?v18=1&debug=1&grade=cinema#/study", wait_until="load")
    if key == "context-lost":
        await page.wait_for_selector("canvas[data-v18-first-frame]", timeout=25000)
        await page.wait_for_timeout(800)
        await page.evaluate("() => document.querySelector('.realm-stage canvas').getContext('webgl2').getExtension('WEBGL_lose_context').loseContext()")
    await page.wait_for_selector(".v18-fault, .realm-poster[data-decoded]", timeout=25000)
    await page.wait_for_timeout(2500)
    d = await page.evaluate(PROBE)
    shot = Image.open(io.BytesIO(await page.screenshot(type="png"))).convert("RGB")
    d["pixelStd"] = round(sum(ImageStat.Stat(shot).stddev) / 3, 1)
    shot.save(out / f"{key}-{w}.webp", "WEBP", quality=80)
    await ctx.close()
    seen_poster = bool(d["poster"] and d["poster"]["decoded"] and d["poster"]["opacity"] > .9)
    d.update(fault_key=key, w=w, posterShown=seen_poster, ok=(seen_poster or d["fault"]) and d["textLen"] > 40 and len(d["entries"]) >= 1 and d["pixelStd"] > 8
             and all(min(e[1], e[2]) >= 43.5 for e in d["entries"]))
    return d


async def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", type=Path, required=True); a = ap.parse_args()
    out = rig.out_root(a.out); out.mkdir(parents=True, exist_ok=True); rig.env()
    from playwright.async_api import async_playwright
    rows = []
    async with async_playwright() as p:
        browser = await rig.launch(p)
        for key in ("no-webgl", "glb-404", "context-lost"):
            for w, h, dpr in ((1440, 900, 1), (390, 844, 3), (360, 780, 3)):
                rows.append(await run(browser, key, w, h, dpr, out))
                r = rows[-1]; print(key, w, "ok" if r["ok"] else "FAIL", {k: r[k] for k in ("posterShown", "fault", "textLen", "entries", "pixelStd")}, flush=True)
        await browser.close()
    (out / "study-c-fault-view.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf8")


if __name__ == "__main__":
    asyncio.run(main())
