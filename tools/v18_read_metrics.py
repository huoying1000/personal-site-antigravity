"""19.4b read layer on the real production page (loopback preview of site/dist): the magazine at 1440 (desktop spread),
390 and 360 (phone single page), plus the layout floors from CLAUDE.md. Writes metrics/read-mode.json and the source
shots screenshots/read-mode/*.png (real page, original size; the sheet is composed from these and the fault shots).
Checks: no horizontal overflow; every control >= 44 px; body/heading contrast >= 4.5 / 3 against the effective paper
colour (text never sits on an image here; the check lists any text whose ancestor paints an image); <= 3 font faces
actually used per screen (CDP CSS.getPlatformFontsForNode over every text node); `?grade=read` creates 0 WebGL contexts;
focus lands on the title and the scroll position + focus return after opening a piece and going Back.
Usage: python tools/v18_read_metrics.py --stage 19.4b [--url http://127.0.0.1:4391/]"""
import argparse, asyncio, io, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import v18_rig as rig
from PIL import Image

VIEWS = [("1440", 1440, 900, 1, False), ("390", 390, 844, 3, True), ("360", 360, 740, 3, True)]
PAGE = r"""() => {
  const lum = c => { const [r, g, b] = c.map(v => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }); return .2126 * r + .7152 * g + .0722 * b; };
  const parse = s => { const m = s.match(/[\d.]+/g).map(Number); return { rgb: m.slice(0, 3), a: m.length > 3 ? m[3] : 1 }; };
  const bgOf = el => { for (let e = el; e; e = e.parentElement) { const cs = getComputedStyle(e); if (cs.backgroundImage !== 'none') return { image: true }; const c = parse(cs.backgroundColor); if (c.a > .5) return { rgb: c.rgb }; } return { rgb: [255, 255, 255] }; };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
  const root = document.querySelector('.v18-magazine'); const out = { low: [], images: [], small: [], texts: 0 };
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  for (let n; (n = walker.nextNode());) {
    if (!n.textContent.trim()) continue; const el = n.parentElement; const cs = getComputedStyle(el);
    if (cs.visibility === 'hidden' || cs.display === 'none') continue; out.texts++;
    const fg = parse(cs.color); const bg = bgOf(el); if (bg.image) { out.images.push(n.textContent.trim().slice(0, 20)); continue; }
    const size = parseFloat(cs.fontSize), large = size >= 24 || (size >= 18.66 && Number(cs.fontWeight) >= 700);
    const r = ratio(fg.rgb, bg.rgb); if (r < (large ? 3 : 4.5)) out.low.push({ t: n.textContent.trim().slice(0, 16), r: +r.toFixed(2), size });
  }
  for (const e of root.querySelectorAll('a, button, [role=tab], summary, input')) {
    const r = e.getBoundingClientRect(); if (r.width === 0 || r.height === 0) continue;
    if (Math.min(r.width, r.height) < 43.5) out.small.push({ t: e.textContent.trim().slice(0, 14), w: Math.round(r.width), h: Math.round(r.height) });
  }
  out.controls = root.querySelectorAll('a, button, [role=tab]').length;
  out.overflowX = document.documentElement.scrollWidth > innerWidth || root.scrollWidth > root.clientWidth + 1;
  out.h1 = root.querySelector('h1')?.textContent.trim(); out.focus = document.activeElement?.id; out.canvases = document.querySelectorAll('canvas').length;
  return out; }"""


async def faces(page):
    """Distinct font faces the browser actually painted for the magazine's text (CDP, per text-bearing element)."""
    cdp = await page.context.new_cdp_session(page)
    await cdp.send("DOM.enable"); await cdp.send("CSS.enable")
    doc = await cdp.send("DOM.getDocument", {"depth": -1, "pierce": True})
    root = (await cdp.send("DOM.querySelector", {"nodeId": doc["root"]["nodeId"], "selector": ".v18-magazine"}))["nodeId"]
    found = await cdp.send("DOM.querySelectorAll", {"nodeId": root, "selector": "h1,h2,h3,p,li,a,button,span,time,div,figcaption"})
    seen = {}
    for node in found["nodeIds"]:
        try:
            result = await cdp.send("CSS.getPlatformFontsForNode", {"nodeId": node})
        except Exception:
            continue
        for f in result["fonts"]:
            seen[(f["familyName"], f.get("isCustomFont"))] = seen.get((f["familyName"], f.get("isCustomFont")), 0) + f["glyphCount"]
    await cdp.detach()
    return [{"family": k[0], "custom": k[1], "glyphs": v} for k, v in sorted(seen.items(), key=lambda kv: -kv[1])]


async def run_view(browser, base, tag, w, h, dpr, mobile, shots):
    ctx = await browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=dpr, is_mobile=mobile, has_touch=mobile, service_workers="block")
    page = await ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)[:160]))
    await page.goto(f"{base}?v18=1#/magazine", wait_until="load")
    await page.wait_for_selector("#v18-mag-title", timeout=20000)
    await page.wait_for_timeout(2500)
    row = {"view": tag, "page": await page.evaluate(PAGE), "faces": await faces(page), "pageErrors": errors}
    Image.open(io.BytesIO(await page.screenshot(type="png"))).save(shots / f"magazine-{tag}.png")
    mode = await page.evaluate("() => [...document.querySelectorAll('.v18-modes [role=tab], .v18-modes button')].map(b => b.textContent.trim())")
    row["modes"] = mode
    if tag == "390":
        await page.evaluate("document.querySelector('.v18-magazine').scrollTo(0, 1500)")
        await page.wait_for_timeout(400)
        Image.open(io.BytesIO(await page.screenshot(type="png"))).save(shots / "magazine-390-scrolled.png")
        # scroll + focus return: open a piece, go Back, the reader comes back to the same spot
        await page.evaluate("document.querySelector('.v18-magazine').scrollTo(0, 1500)")
        link = page.locator(".v18-magazine a[href^='#/content/']").nth(3)
        label = (await link.text_content() or "").strip()[:16]
        await link.scroll_into_view_if_needed()
        before = await page.evaluate("document.querySelector('.v18-magazine').scrollTop")
        href = await link.get_attribute("href")
        await link.click()
        await page.wait_for_timeout(2500)
        await page.go_back()
        await page.wait_for_timeout(5000)
        after = await page.evaluate("({top: document.querySelector('.v18-magazine')?.scrollTop ?? null, focusHref: document.activeElement?.getAttribute?.('href') ?? null, hash: location.hash})")
        row["returnToMagazine"] = {"opened": label, "href": href, "scrollBefore": before, **after}
    await ctx.close()
    return row


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True)
    ap.add_argument("--url", default="http://127.0.0.1:4391/")
    a = ap.parse_args()
    out = rig.ROOT / "交付/V18_视觉验收" / a.stage
    shots = out / "screenshots/read-mode"
    shots.mkdir(parents=True, exist_ok=True)
    rig.env()
    from playwright.async_api import async_playwright
    rows = []
    async with async_playwright() as p:
        browser = await rig.launch(p)
        for view in VIEWS:
            rows.append(await run_view(browser, a.url, *view, shots))
        # read grade: no WebGL context at all
        ctx = await browser.new_context(viewport={"width": 1440, "height": 900}, service_workers="block")
        page = await ctx.new_page()
        await page.add_init_script("""(() => { window.__ctx = 0; const get = HTMLCanvasElement.prototype.getContext;
          HTMLCanvasElement.prototype.getContext = function (type, ...rest) { if (/webgl/.test(type)) window.__ctx++; return get.call(this, type, ...rest); }; })()""")
        await page.goto(f"{a.url}?v18=1&grade=read#/magazine", wait_until="load")
        await page.wait_for_selector("#v18-mag-title", timeout=20000)
        await page.wait_for_timeout(3000)
        grade = {"webglContexts": await page.evaluate("window.__ctx"), "canvases": await page.evaluate("document.querySelectorAll('canvas').length")}
        await ctx.close()
        await browser.close()
    checks = {}
    for r in rows:
        pg, tag = r["page"], r["view"]
        checks[f"{tag}:noOverflowX"] = pg["overflowX"] is False
        checks[f"{tag}:touchTargets>=44"] = pg["small"] == [] and pg["controls"] > 0
        checks[f"{tag}:contrastAA"] = pg["low"] == [] and pg["texts"] > 0
        checks[f"{tag}:titleFocused"] = pg["focus"] == "v18-mag-title"
        checks[f"{tag}:fonts<=3"] = len(r["faces"]) <= 3  # every face painted, system fallbacks included
        checks[f"{tag}:noPageErrors"] = r["pageErrors"] == []
        if "returnToMagazine" in r:
            back = r["returnToMagazine"]
            checks[f"{tag}:scrollAndFocusReturn"] = back["hash"].endswith("/magazine") and back["top"] is not None and abs(back["top"] - back["scrollBefore"]) <= 40 and back["focusHref"] == back["href"]
    checks["grade=read:0 WebGL contexts"] = grade["webglContexts"] == 0
    ok = all(checks.values())
    (out / "metrics").mkdir(exist_ok=True)
    (out / "metrics/read-mode.json").write_text(json.dumps({"verdict": "PASS" if ok else "FAIL", "checks": checks, "gradeRead": grade, "rows": rows}, ensure_ascii=False, indent=1), encoding="utf8")
    print("READ-MODE", "PASS" if ok else "FAIL", json.dumps(checks, ensure_ascii=False))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    asyncio.run(main())
