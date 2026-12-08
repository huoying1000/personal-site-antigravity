"""19.4a B: 780x844 same-condition comparison of lite and light (the comparison tier), with the `floor` mesh attribution.
`before` is the old render re-created by making the floor visible again (debug scene accessor); `after` is the shipped build.
Writes metrics/b780.json and original-size shots under screenshots/b780/."""
import argparse, asyncio, io, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import v18_rig as rig
import numpy as np
from PIL import Image

OUT = None  # set from --out in main(); never a stage folder


async def render(browser, period, grade, floor_visible):
    ctx, page = await rig.open_study(browser, period, 780, 844, 1, grade=grade, path="?v18=1&debug=1")
    await page.wait_for_selector("canvas[data-v18-first-frame]", state="attached")
    await page.wait_for_timeout(2500)
    await page.evaluate("v => { const s = __v18Debug.scene(); s.traverse(o => { if (o.isMesh && o.name === 'floor') o.visible = v; }); __v18Debug.activity('b-probe'); }", floor_visible)
    await page.wait_for_timeout(900)
    info = await page.evaluate("""() => { const c = document.querySelector('.realm-stage canvas'); const g = __v18Debug.graphics ? __v18Debug.graphics() : {};
      return {css: [c.clientWidth, c.clientHeight], buffer: [c.width, c.height], mp: c.width * c.height / 1e6, scale: c.width / c.clientWidth, tier: __v18Debug.realmHost().tier}; }""")
    shot = await page.screenshot(type="png")
    gpu = await rig.renderer_info(page)
    await ctx.close()
    return info, shot, gpu


async def main():
    global OUT
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    OUT = rig.out_root(ap.parse_args().out)
    rig.env()
    from playwright.async_api import async_playwright
    rows = []
    folder = OUT / "screenshots/b780"
    folder.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as p:
        browser = await rig.launch(p)
        for period in ("afternoon", "dusk"):
            for grade in ("lite", "light"):
                for label, visible in (("before", True), ("after", False)):
                    info, shot, gpu = await render(browser, period, grade, visible)
                    img = Image.open(io.BytesIO(shot)).convert("RGB")
                    img.save(folder / f"study-3d-{label}-{grade}-{period}-780.webp", "WEBP", lossless=True)
                    a = np.asarray(img).astype(int)
                    wedge = [int(v) for v in a[760, 40]]
                    paper = [int(v) for v in a[100, 400]]
                    dist = int(np.abs(np.array(wedge) - np.array(paper)).max())
                    rows.append({"period": period, "grade": grade, "label": label, "floorVisible": visible, "wedgePx_x40_y760": wedge, "paperPx_x400_y100": paper,
                                 "wedgeVsPaperMaxChannelDelta": dist, "canvas": info, "gpu": gpu})
                    print(period, grade, label, wedge, paper, info["buffer"], flush=True)
        await browser.close()
    verdict = all(r["wedgeVsPaperMaxChannelDelta"] <= 12 for r in rows if r["label"] == "after") and all(r["wedgeVsPaperMaxChannelDelta"] > 30 for r in rows if r["label"] == "before" and r["grade"] == "lite")
    out = {"cause": "floor MeshStandardMaterial slab behind the opaque plate; visible only outside the photographed frame (frame narrower than viewport)",
           "liteSpecific": False, "rows": rows, "verdict": "PASS" if verdict else "FAIL"}
    (OUT / "metrics").mkdir(parents=True, exist_ok=True)
    (OUT / "metrics/b780.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf8")
    print(out["verdict"])


asyncio.run(main())
