"""19.4b realnet-checklist items that a script can measure on the production build (loopback preview of site/dist):
  1  magazine image budget (1440 and 390: summed encodedBodySize of image requests <= 1.0 MB)
  8-10  the four fault pages at 390 and 360: no horizontal overflow, controls >= 44 px, text contrast AA on the warm paper
  11 slow network (CDP Fast 3G) on #/magazine: text first, images later, never a blank page
Items 2-7 are in v18_read_metrics.py / v18_fault_inject.py; 8-10 for the magazine itself are in v18_read_metrics.py.
Writes metrics/realnet.json. Usage: python tools/v18_realnet_19_4b.py --stage 19.4b [--url http://127.0.0.1:4391/]"""
import argparse, asyncio, json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import v18_rig as rig
from v18_fault_inject import FAULTS

FAULT_KEYS = {"nowebgl": "no-webgl", "contextlost": "context-lost", "assets404": "glb-404", "manifest404": "manifest-404"}
FAULT_PAGE = r"""() => {
  const lum = c => { const [r, g, b] = c.map(v => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }); return .2126 * r + .7152 * g + .0722 * b; };
  const nums = s => s.match(/[\d.]+/g).map(Number);
  const bgOf = el => { for (let e = el; e; e = e.parentElement) { const cs = getComputedStyle(e); const m = nums(cs.backgroundColor); const opaque = m.length < 4 || m[3] > .5; /* the cotton texture is painted over an opaque warm-paper colour: measure against that colour */ if (cs.backgroundImage !== 'none' && !opaque) return { image: true }; if (opaque) return { rgb: m.slice(0, 3) }; } return { rgb: [255, 255, 255] }; };
  const f = document.querySelector('.v18-fault'); if (!f) return null; const out = { kind: f.dataset.kind, low: [], small: [], images: [] };
  const walker = document.createTreeWalker(f, NodeFilter.SHOW_TEXT);
  for (let n; (n = walker.nextNode());) {
    if (!n.textContent.trim()) continue; const el = n.parentElement; const cs = getComputedStyle(el); const bg = bgOf(el);
    if (bg.image) { out.images.push(n.textContent.trim().slice(0, 16)); continue; }
    const size = parseFloat(cs.fontSize), large = size >= 24 || (size >= 18.66 && Number(cs.fontWeight) >= 700);
    const x = lum(nums(cs.color).slice(0, 3)), y = lum(bg.rgb), r = (Math.max(x, y) + .05) / (Math.min(x, y) + .05);
    if (r < (large ? 3 : 4.5)) out.low.push({ t: n.textContent.trim().slice(0, 14), r: +r.toFixed(2), size });
  }
  for (const e of f.querySelectorAll('a, button')) { const r = e.getBoundingClientRect(); if (r.width && Math.min(r.width, r.height) < 43.5) out.small.push({ t: e.textContent.trim().slice(0, 12), w: Math.round(r.width), h: Math.round(r.height) }); }
  out.controls = f.querySelectorAll('a, button').length;
  out.overflowX = document.documentElement.scrollWidth - innerWidth;
  out.paper = getComputedStyle(f).backgroundColor;
  return out; }"""


async def fault_page(browser, base, kind, w):
    key = FAULT_KEYS[kind]
    _, patterns, init = FAULTS[key]
    ctx = await browser.new_context(viewport={"width": w, "height": 844}, device_scale_factor=3, is_mobile=True, has_touch=True, service_workers="block")
    page = await ctx.new_page()

    async def deny(route):
        await route.fulfill(status=404, body="not found")
    for pattern in patterns:
        await page.route(pattern, deny)
    if init:
        await page.add_init_script(init)
    await page.goto(f"{base}?v18=1&debug=1#/study", wait_until="load")
    if key == "context-lost":
        await page.wait_for_selector("canvas[data-v18-first-frame]", timeout=20000)
        await page.wait_for_timeout(800)
        await page.evaluate("() => document.querySelector('.realm-stage canvas').getContext('webgl2').getExtension('WEBGL_lose_context').loseContext()")
    await page.wait_for_selector(".v18-fault", timeout=20000)
    await page.wait_for_timeout(1500)
    row = await page.evaluate(FAULT_PAGE)
    await ctx.close()
    return {"width": w, **(row or {"kind": None})}


async def image_budget(browser, base, w, h, dpr, mobile):
    ctx = await browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=dpr, is_mobile=mobile, has_touch=mobile, service_workers="block")
    page = await ctx.new_page()
    cdp = await ctx.new_cdp_session(page)
    await cdp.send("Network.enable")
    sizes, kinds = {}, {}
    cdp.on("Network.responseReceived", lambda e: kinds.__setitem__(e["requestId"], (e["response"]["url"], e["type"])))
    cdp.on("Network.loadingFinished", lambda e: sizes.__setitem__(e["requestId"], e["encodedDataLength"]))
    await page.goto(f"{base}?v18=1#/magazine", wait_until="load")
    await page.wait_for_selector("#v18-mag-title", timeout=20000)
    await page.wait_for_timeout(3500)
    imgs = [(u.split("/")[-1], sizes.get(i, 0)) for i, (u, t) in kinds.items() if t == "Image" or u.split("?")[0].lower().endswith((".webp", ".jpg", ".png", ".svg"))]
    await ctx.close()
    return {"width": w, "imageBytes": sum(b for _, b in imgs), "files": sorted(imgs, key=lambda x: -x[1])[:6]}


async def slow_network(browser, base):
    ctx = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=3, is_mobile=True, has_touch=True, service_workers="block")
    page = await ctx.new_page()
    cdp = await ctx.new_cdp_session(page)
    await cdp.send("Network.enable")
    # DevTools "Fast 3G": 1.6 Mbit/s down (200 KB/s), 750 Kbit/s up, 562.5 ms latency
    await cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": 563, "downloadThroughput": 204800, "uploadThroughput": 96000})
    t0 = time.time()
    seen = {}
    await page.goto(f"{base}?v18=1#/magazine", wait_until="commit")
    deadline = t0 + 90
    while time.time() < deadline:
        state = await page.evaluate("""() => { const m = document.querySelector('.v18-magazine'); const img = m?.querySelector('img'); const text = (m?.innerText || document.body?.innerText || '').trim().length;
          return { text, magazine: !!m, imgDone: !!img && img.complete && img.naturalWidth > 0 }; }""")
        t = round(time.time() - t0, 1)
        if state["text"] > 0 and "firstText" not in seen:
            seen["firstText"] = t
        if state["magazine"] and "magazine" not in seen:
            seen["magazine"] = t
        if state["imgDone"] and "firstImage" not in seen:
            seen["firstImage"] = t
        if "firstImage" in seen:
            break
        await page.wait_for_timeout(250)
    await ctx.close()
    return seen


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True)
    ap.add_argument("--url", default="http://127.0.0.1:4391/")
    a = ap.parse_args()
    out = rig.ROOT / "交付/V18_视觉验收" / a.stage / "metrics"
    rig.env()
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        browser = await rig.launch(p)
        budget = [await image_budget(browser, a.url, 1440, 900, 1, False), await image_budget(browser, a.url, 390, 844, 3, True)]
        faults = [await fault_page(browser, a.url, kind, w) for kind in FAULT_KEYS for w in (390, 360)]
        slow = await slow_network(browser, a.url)
        await browser.close()
    checks = {f"1:imageBudget<=1.0MB@{b['width']}": b["imageBytes"] <= 1_000_000 for b in budget}
    for f in faults:
        tag = f"{f.get('kind')}@{f['width']}"
        checks[f"8:noOverflowX {tag}"] = f.get("overflowX") == 0
        checks[f"9:touch>=44 {tag}"] = f.get("small") == [] and f.get("controls", 0) > 0
        checks[f"10:contrastAA {tag}"] = f.get("low") == [] and f.get("images") == []
    checks["11:textBeforeImage"] = "firstText" in slow and "firstImage" in slow and slow["firstText"] <= slow["firstImage"]
    ok = all(checks.values())
    (out / "realnet.json").write_text(json.dumps({"verdict": "PASS" if ok else "FAIL", "checks": checks, "imageBudget": budget, "faultPages": faults, "fast3g": slow,
                                                   "note": "Items 2-7 are in read-mode.json and fault-injection.json. Fast 3G = CDP emulateNetworkConditions 200 KB/s, 563 ms."}, ensure_ascii=False, indent=1), encoding="utf8")
    print("REALNET", "PASS" if ok else "FAIL", json.dumps({k: v for k, v in checks.items() if not v}, ensure_ascii=False), json.dumps(slow))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    asyncio.run(main())
