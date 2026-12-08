"""20.1a study-c first-screen contrast (P-9/R7 protocol of v18_first_screen_matrix.py, reused unchanged: worst 5 % of the pixels
behind each text box, by ink polarity), extended to the title and colophon and pointed at study-c.glb.

The modelled study is lit as a fixed afternoon (scene.json), so only the Poster and the text palette follow the clock.
Rows with state "3d" measure real canvas pixels + the CSS scrim; rows with state "poster" hold study-c.glb and measure the period Poster.
Usage: V18_URL=http://127.0.0.1:4411/ python tools/v18_study_c_contrast.py --out <dir> [--periods a,b] [--sizes 360x780@3,390x844@3,1440x900@1]
"""
import argparse, asyncio, io, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import v18_rig as rig
import v18_first_screen_matrix as fm
from PIL import Image

MEASURE = fm.MEASURE.replace("const sub = document.querySelector('.realm-subtitle'); add('subtitle', sub);",
    "add('title', document.querySelector('.realm-menu h1')); add('colophon', document.querySelector('.realm-colophon'));"
    " const sub = document.querySelector('.realm-subtitle'); add('subtitle', sub);")
assert MEASURE != fm.MEASURE

_parse = fm.parse


def parse(css):
    # Chromium serialises color-mix() results as color(srgb r g b / a) with 0..1 channels.
    if css.startswith("color(srgb"):
        v = [float(x) for x in css[css.index("srgb") + 4:-1].replace("/", " ").split()]
        return [c * 255 for c in v[:3]], (v[3] if len(v) > 3 else 1.0)
    return _parse(css)


fm.parse = parse


async def one(browser, period, w, h, dpr, state, shots):
    ctx = await browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=dpr, is_mobile=w < 600, has_touch=w < 600, service_workers="block")
    page = await ctx.new_page()
    await page.clock.install(time=rig.PERIOD_TIME[period])
    await page.clock.resume()
    gate = asyncio.Event()

    async def hold(route):
        if state == "poster":
            await gate.wait()
        await route.continue_()
    await page.route("**/v18/study-c/study-c.glb", hold)
    await page.goto(f"{rig.URL}?v18=1&debug=1&grade=cinema#/study", wait_until="load")
    if state == "poster":
        await page.wait_for_selector(".realm-poster[data-decoded]", state="attached", timeout=15000)
        await page.wait_for_timeout(400)
    else:
        await page.wait_for_selector("canvas[data-v18-first-frame] + .realm-poster[data-revealed]", state="attached", timeout=25000)
        await page.wait_for_timeout(700)
    data = await page.evaluate(MEASURE)
    real = await page.screenshot(type="png")
    await page.evaluate(fm.TEXT_OFF)
    await page.wait_for_timeout(300)
    bg = Image.open(io.BytesIO(await page.screenshot(type="png")))
    scale = bg.size[0] / w
    out = {}
    for item in data["items"]:
        r = fm.worst(bg, scale, item)
        out[item["name"].split(":")[0]] = None if r is None else round(r["ratio"], 2)
    entries = [v for k, v in out.items() if k.startswith("entry") and v is not None]
    out["entryMin"] = min(entries) if entries else None
    out["targets"] = [round(i["box"][2]) for i in data["items"] if i["name"].startswith("entry")], [round(i["box"][3]) for i in data["items"] if i["name"].startswith("entry")]
    if shots:
        shots.mkdir(parents=True, exist_ok=True)
        Image.open(io.BytesIO(real)).convert("RGB").save(shots / f"{period}-{state}-{w}.webp", "WEBP", quality=88)
    gate.set()
    await ctx.close()
    return {"period": period, "w": w, "h": h, "dpr": dpr, "state": state, "ratios": out, "realCanvas": (data["canvas"] or {}).get("first")}


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--periods", default=",".join(fm.ORDER))
    ap.add_argument("--sizes", default="360x780@3,390x844@3,1440x900@1")
    ap.add_argument("--states", default="poster,3d")
    ap.add_argument("--shots", action="store_true")
    a = ap.parse_args()
    out = rig.out_root(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rig.env()
    from playwright.async_api import async_playwright
    rows = []
    async with async_playwright() as p:
        browser = await rig.launch(p)
        for size in a.sizes.split(","):
            w, h, d = size.replace("@", "x").split("x")
            for period in a.periods.split(","):
                for state in a.states.split(","):
                    try:
                        row = await one(browser, period, int(w), int(h), float(d), state, out / "shots" if a.shots else None)
                    except Exception as e:
                        row = {"period": period, "w": int(w), "state": state, "error": str(e)[:300]}
                    rows.append(row)
                    r = row.get("ratios", {})
                    print(w, period, state, {k: r.get(k) for k in ("title", "colophon", "subtitle", "entryMin")} if r else row.get("error"), flush=True)
        await browser.close()
    (out / "study-c-contrast.json").write_text(json.dumps({"url": rig.URL, "rows": rows}, ensure_ascii=False, indent=1), encoding="utf8")


if __name__ == "__main__":
    asyncio.run(main())
