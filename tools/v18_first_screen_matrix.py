"""19.4a first-screen matrix (C1-C5, B): real GPU Chromium, one build, poster state then real 3D state.

Poster state is held by delaying desk.glb; 3D state is read after first frame + poster reveal + 450 ms.
Contrast follows the P-9/R7 protocol: ink polarity decides the worst 5 % of pixels behind each text box.
"""
import argparse, asyncio, io, json, math, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import v18_rig as rig
from PIL import Image

OUT = rig.ROOT / "交付/V18_视觉验收/19.4a"
AXE = rig.ROOT / "site/node_modules/axe-core/axe.min.js"
ORDER = ["late_night", "predawn", "morning", "noon", "afternoon", "dusk", "night"]
PHONES = [(360, 844), (375, 844), (390, 844), (393, 844), (414, 844), (430, 844)]
MID = [(768, 844), (780, 844), (820, 844)]
DESK = [(1024, 900), (1440, 900)]
BOUNDARY = [(760, 844), (761, 844), (1023, 900)]
EXTRA_CHROMIUM = [(844, 390), (360, 640), (768, 1024), (820, 1180)]

MEASURE = r"""() => {
  const hide = document.createElement('style'); hide.id = '__bg_only';
  const rects = (el) => { const r = document.createRange(); r.selectNodeContents(el);
    return [...r.getClientRects()].filter(q => q.width > 1 && q.height > 1).map(q => [q.x, q.y, q.width, q.height]); };
  const eff = (el) => { let a = 1; for (let n = el; n && n.nodeType === 1; n = n.parentElement) a *= parseFloat(getComputedStyle(n).opacity); return a; };
  const items = [];
  const add = (name, el) => { if (!el) return; const cs = getComputedStyle(el);
    items.push({name, color: cs.color, alpha: eff(el), rects: rects(el), box: (b => [b.x, b.y, b.width, b.height])(el.getBoundingClientRect())}); };
  const sub = document.querySelector('.realm-subtitle'); add('subtitle', sub);
  document.querySelectorAll('.realm-menu nav button').forEach((b, i) => add('entry' + i + ':' + b.textContent.trim(), b));
  const probe = (sel) => { const e = document.querySelector(sel); return e ? e.getBoundingClientRect().toJSON() : null; };
  return {items, vw: innerWidth, vh: innerHeight, dpr: devicePixelRatio, nav: probe('.realm-menu nav'), sub: probe('.realm-subtitle'),
    period: document.documentElement.dataset.period, realm: document.querySelector('.realm-page')?.dataset.realm,
    poster: (p => p && {decoded: p.hasAttribute('data-decoded'), revealed: p.hasAttribute('data-revealed'), src: p.currentSrc.split('/').pop(), complete: p.complete, natural: [p.naturalWidth, p.naturalHeight], opacity: getComputedStyle(p).opacity})(document.querySelector('.realm-poster')),
    canvas: (c => c && {first: c.hasAttribute('data-v18-first-frame'), opacity: getComputedStyle(c).opacity, px: [c.width, c.height]})(document.querySelector('.realm-stage canvas')),
    focus: document.activeElement?.tagName};
}"""
TEXT_OFF = "const s=document.createElement('style');s.id='__bg_only';s.textContent='.realm-menu *{color:transparent!important;text-shadow:none!important}.realm-menu h1,.realm-colophon{visibility:hidden}';document.head.append(s)"


def lum(rgb):
    def f(c):
        c /= 255
        return c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4
    return .2126 * f(rgb[0]) + .7152 * f(rgb[1]) + .0722 * f(rgb[2])


def parse(css):
    v = [float(x) for x in css[css.index("(") + 1:-1].replace("/", " ").replace(",", " ").split()]
    return v[:3], (v[3] if len(v) > 3 else 1.0)


def contrast(l1, l2):
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + .05) / (lo + .05)


def worst(img, scale, item):
    """Worst 5 % of pixels behind the text boxes, by ink polarity; returns min contrast of those pixels."""
    rgb, a = parse(item["color"])
    a *= item["alpha"]
    pixels = []
    W, H = img.size
    for x, y, w, h in item["rects"]:
        box = (max(0, int(x * scale)), max(0, int(y * scale)), min(W, math.ceil((x + w) * scale)), min(H, math.ceil((y + h) * scale)))
        if box[2] > box[0] and box[3] > box[1]:
            pixels += list(img.crop(box).convert("RGB").get_flattened_data())
    if not pixels:
        return None
    thr = math.sqrt(1.05 * .05) - .05
    ink = lum(rgb)
    light_ink = ink > thr
    k = max(1, math.ceil(len(pixels) / 20))
    pixels.sort(key=lambda p: lum(p), reverse=light_ink)
    ratios = []
    for p in pixels[:k]:
        fg = [a * rgb[i] + (1 - a) * p[i] for i in range(3)]
        ratios.append(contrast(lum(fg), lum(p)))
    return {"ratio": min(ratios), "polarity": "light" if light_ink else "dark", "n": len(pixels), "k": k}


async def run_axe(page):
    await page.add_script_tag(content=AXE.read_text(encoding="utf8"))
    res = await page.evaluate("async () => { const r = await axe.run(document, {resultTypes:['violations','incomplete']}); return {v: r.violations.map(x=>({id:x.id,impact:x.impact,nodes:x.nodes.length})), inc: r.incomplete.map(x=>({id:x.id,nodes:x.nodes.length}))}; }")
    return res


async def one(browser, engine, period, w, h, dpr, state, shots, with_axe, release_gate):
    ctx = await browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=dpr, is_mobile=w < 600, has_touch=w < 600, service_workers="block")
    page = await ctx.new_page()
    await page.clock.install(time=rig.PERIOD_TIME[period])
    await page.clock.resume()
    gate = asyncio.Event()

    async def hold(route):
        if state == "poster":
            await gate.wait()
        await route.continue_()
    await page.route("**/v18/study/desk.glb", hold)
    seen = []
    page.on("console", lambda m: seen.append(m.type + ":" + m.text[:120]) if m.type in ("error", "warning") else None)
    page.on("pageerror", lambda e: seen.append("pageerror:" + str(e)[:120]))
    await page.goto(f"{rig.URL}?v18=1&debug=1&grade=lite#/study", wait_until="load")
    try:
        if state == "poster":
            await page.wait_for_selector(".realm-poster[data-decoded]", state="attached", timeout=15000)
            await page.wait_for_timeout(400)
        else:
            await page.wait_for_selector("canvas[data-v18-first-frame] + .realm-poster[data-revealed]", state="attached", timeout=20000)
            await page.wait_for_timeout(500)
    except Exception as e:
        diag = await page.evaluate("""() => { const h = window.__v18Debug?.realmHost?.(); const c = document.querySelector('.realm-stage canvas'); const p = document.querySelector('.realm-poster');
          return {state: h?.state, tier: h?.tier, realm: h?.realm, events: h?.events?.slice(-6).map(x => x.from + '>' + x.to + ':' + x.reason), firstFrame: c?.hasAttribute('data-v18-first-frame'),
            posterAttrs: p ? [...p.attributes].map(a => a.name) : null, hidden: document.hidden, sibling: c?.nextElementSibling?.className}; }""")
        raise RuntimeError("timeout; diag=" + json.dumps(diag, ensure_ascii=False) + "; console=" + json.dumps(seen[:4], ensure_ascii=False))
    data = await page.evaluate(MEASURE)
    real = await page.screenshot(type="png")
    await page.evaluate(TEXT_OFF)
    await page.wait_for_timeout(300)
    bg = Image.open(io.BytesIO(await page.screenshot(type="png")))
    scale = bg.size[0] / w
    for item in data["items"]:
        item["contrast"] = worst(bg, scale, item)
    data["c2"] = {"minTarget": min(i["box"][2] for i in data["items"] if i["name"].startswith("entry")) if any(i["name"].startswith("entry") for i in data["items"]) else None,
                  "minTargetH": min(i["box"][3] for i in data["items"] if i["name"].startswith("entry"))}
    data["overflow"] = any(i["box"][0] < 0 or i["box"][0] + i["box"][2] > w + .5 for i in data["items"])
    await page.evaluate("document.getElementById('__bg_only')?.remove()")
    if with_axe and state == "3d":
        data["axe"] = await run_axe(page)
    data["renderer"] = await rig.renderer_info(page) if engine == "chromium" else None
    if shots is not None:
        path = shots / f"h{h}" / period / f"dpr{dpr}" / engine
        path.mkdir(parents=True, exist_ok=True)
        Image.open(io.BytesIO(real)).save(path / f"study-{state}-{w}.webp", "WEBP", quality=92, method=6)  # original size; q92 keeps the evidence set small in git
    gate.set()
    await ctx.close()
    return data


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", default="base", choices=["base", "extra", "boundary", "webkit", "b780"])
    ap.add_argument("--periods", default=",".join(ORDER))
    ap.add_argument("--widths", default="")
    ap.add_argument("--no-shots", action="store_true")
    ap.add_argument("--out", type=Path, default=OUT / "metrics")
    a = ap.parse_args()
    rig.env()
    periods = a.periods.split(",")
    jobs = []
    if a.set == "base":
        for w, h in PHONES:
            for dpr in (2, 3):
                jobs += [(w, h, dpr)]
        jobs += [(w, h, 2) for w, h in MID] + [(w, h, 1) for w, h in DESK]
    elif a.set == "boundary":
        jobs = [(w, h, 2 if w < 1000 else 1) for w, h in BOUNDARY]
    elif a.set == "extra":
        jobs = [(w, h, d) for w, h in EXTRA_CHROMIUM[:2] for d in (2, 3)] + [(w, h, 2) for w, h in EXTRA_CHROMIUM[2:]]
        periods = [p for p in periods if p in ("dusk", "afternoon")]
    elif a.set == "webkit":
        jobs = [(390, 844, 2), (390, 844, 3), (780, 844, 2)]
        periods = [p for p in periods if p in ("dusk", "afternoon")]
    elif a.set == "b780":
        jobs = [(780, 844, 1)]
    if a.widths:
        keep = {int(x) for x in a.widths.split(",")}
        jobs = [j for j in jobs if j[0] in keep]
    from playwright.async_api import async_playwright
    a.out.mkdir(parents=True, exist_ok=True)
    rows = []
    t0 = time.time()
    async with async_playwright() as p:
        engine = "webkit" if a.set == "webkit" else "chromium"
        browser = await rig.launch(p, engine)
        for w, h, dpr in jobs:
            for period in periods:
                for state in ("poster", "3d"):
                    try:
                        d = await one(browser, engine, period, w, h, dpr, state, None if a.no_shots else OUT / "screenshots", True, None)
                        d.update(w=w, h=h, dprReq=dpr, periodReq=period, state=state, engine=engine, ok=True)
                    except Exception as e:  # keep first run, record the failure
                        d = dict(w=w, h=h, dprReq=dpr, periodReq=period, state=state, engine=engine, ok=False, error=str(e)[:900])
                    rows.append(d)
                    print(w, h, dpr, period, state, "ok" if d["ok"] else "FAIL " + d["error"][:80], flush=True)
        await browser.close()
    (a.out / f"first-screen-{a.set}.json").write_text(json.dumps({"build": "site/dist", "elapsedSec": round(time.time() - t0), "rows": rows}, ensure_ascii=False, indent=1), encoding="utf8")


asyncio.run(main())
