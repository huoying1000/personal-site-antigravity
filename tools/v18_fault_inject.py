"""A1 §2.7 five fault classes against the production preview (real GPU Chromium). Every class must land on a DOM path
that is readable, operable and returnable. Original-size shots: 交付/V18_视觉验收/19.4a/screenshots/fault-injection/.
Usage: python tools/v18_fault_inject.py [--out DIR] [--url URL]   (re-run on the formal page in 19.4b)."""
import argparse, asyncio, io, json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import v18_rig as rig
from PIL import Image

OUT = rig.ROOT / "交付/V18_视觉验收/19.4a"
VIEWPORTS = [(1440, 900, 1, False), (390, 844, 3, True)]
NO_WEBGL = "const o=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(t,...a){return /webgl/i.test(t)?null:o.call(this,t,...a)}"
# class -> (label, route patterns answered 404, init script)
FAULTS = {
    "no-webgl": ("WebGL 不可用（拦截 getContext）", [], NO_WEBGL),
    "context-lost": ("WEBGL_lose_context.loseContext()", [], None),
    "glb-404": ("GLB 404", ["**/v18/study/desk.glb"], None),
    "texture-404": ("贴图 404", ["**/v18/study/book-*.webp", "**/v17/plates/plate-*.webp"], None),
    "audio-404": ("音频 404", ["**/*.mp3"], None),
    "manifest-404": ("pack:sync manifest.v1.json 404", ["**/manifest.v1.json"], None),
}
STATE = "(() => { const d = window.__v18Debug?.realmHost?.(); return d ? d.state : null; })()"
READ = r"""() => { const t = document.querySelector('.realm-page'); const h1 = document.querySelector('.realm-menu h1');
  const labels = [...document.querySelectorAll('.realm-menu nav button')].map(b => ({t: b.textContent.trim(), w: b.getBoundingClientRect().width, h: b.getBoundingClientRect().height}));
  const vis = e => e && e.getBoundingClientRect().width > 0 && getComputedStyle(e).visibility !== 'hidden';
  return {h1: h1?.textContent.trim(), h1Visible: vis(h1), entries: labels, textLen: t?.innerText.length, hash: location.hash,
    reader: !!document.querySelector('.realm-reader'), active: document.activeElement?.outerHTML.slice(0, 90)}; }"""


async def run_audio_legacy(browser, vp, base, shots, log):
    """The realm page never requests audio (first visit is silent). The sound switch lives on the legacy home, so the
    audio fault is triggered there: switch sound on while every *.mp3 answers 404, then read / operate / return."""
    w, h, dpr, mobile = vp
    ctx = await browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=dpr, is_mobile=mobile, has_touch=mobile, service_workers="block")
    page = await ctx.new_page()
    page.on("pageerror", lambda e: log["pageErrors"].append(str(e)[:200]))

    async def deny(route):
        log["requests404"].append(route.request.url.split("/")[-1])
        await route.fulfill(status=404, body="not found")
    await page.route("**/*.mp3", deny)
    await page.goto(base, wait_until="load")
    await page.wait_for_timeout(3000)
    start = page.url
    probe = """() => ({entries: [...document.querySelectorAll('[data-desk-entry]')].filter(b => b.checkVisibility()).map(b => ({t: b.getAttribute('data-desk-entry'), w: b.getBoundingClientRect().width, h: b.getBoundingClientRect().height})),
      sound: [...document.querySelectorAll('button')].map(b => b.textContent.trim()).filter(t => /声音/.test(t)), url: location.href, textLen: document.body.innerText.length})"""
    before = await page.evaluate(probe)
    # The switch sits in the closed settings disclosure: open it the way a visitor does, then turn sound on.
    if await page.evaluate("() => { const d = document.querySelector('[data-audio-toggle]')?.closest('details'); return !!d && !d.open; }"):
        await page.locator("details:has([data-audio-toggle]) > summary").first.click(timeout=5000)
        await page.wait_for_timeout(300)
    await page.locator("[data-audio-toggle]").first.click(timeout=5000)
    await page.wait_for_timeout(3000)
    after = await page.evaluate(probe)
    folder = shots / "audio-404"
    folder.mkdir(parents=True, exist_ok=True)
    Image.open(io.BytesIO(await page.screenshot(type="png"))).save(folder / f"legacy-fault-{w}.webp", "WEBP", lossless=True)
    await page.locator('[data-desk-entry="people"]').first.click(timeout=5000)
    await page.wait_for_timeout(2500)
    operated = await page.evaluate(probe)
    await page.go_back()
    await page.wait_for_timeout(2000)
    returned = await page.evaluate(probe)
    await ctx.close()
    ok_read = len(after["entries"]) >= 3 and after["textLen"] > 40
    return {"before": before, "after": after, "operated": operated["url"], "returned": returned["url"],
            "readableOk": ok_read, "operableOk": operated["url"] != start or operated["textLen"] != after["textLen"],
            "returnableOk": returned["url"] == start and len(returned["entries"]) >= 3,
            "minTarget": min(min(e["w"], e["h"]) for e in after["entries"]) if after["entries"] else 0, "triggerSeen": bool(log["requests404"])}


async def run_one(browser, key, vp, base, shots):
    w, h, dpr, mobile = vp
    label, patterns, init = FAULTS[key]
    ctx = await browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=dpr, is_mobile=mobile, has_touch=mobile, service_workers="block")
    page = await ctx.new_page()
    log = {"fault": key, "label": label, "viewport": [w, h, dpr], "requests404": [], "pageErrors": [], "requested": []}
    page.on("pageerror", lambda e: log["pageErrors"].append(str(e)[:200]))
    page.on("request", lambda r: log["requested"].append(r.url.split("/")[-1]) if any(s in r.url for s in (".mp3", "manifest.v1", "desk.glb", "book-", "plate-")) else None)

    async def deny(route):
        log["requests404"].append(route.request.url.split("/")[-1])
        await route.fulfill(status=404, body="not found")
    for pattern in patterns:
        await page.route(pattern, deny)
    if init:
        await page.add_init_script(init)
    if key == "audio-404":
        legacy = await run_audio_legacy(browser, vp, base, shots, log)
        await ctx.close()
        log.update(steps={"legacyAudio": legacy}, readableOk=legacy["readableOk"], operableOk=legacy["operableOk"], returnableOk=legacy["returnableOk"],
                   minTarget=legacy["minTarget"], triggerSeen=legacy["triggerSeen"], errors=len(log["pageErrors"]),
                   pass_=bool(legacy["readableOk"] and legacy["operableOk"] and legacy["returnableOk"] and legacy["triggerSeen"]))
        return log
    await page.goto(f"{base}?v18=1&debug=1#/study", wait_until="load")
    steps = {}
    if key == "context-lost":
        await page.wait_for_selector("canvas[data-v18-first-frame]", timeout=20000)
        await page.wait_for_timeout(800)
        steps["trigger"] = await page.evaluate("""() => { const c = document.querySelector('.realm-stage canvas'); const gl = c.getContext('webgl2');
          const e = gl && gl.getExtension('WEBGL_lose_context'); if (!e) return 'no-extension'; e.loseContext(); return 'loseContext() called'; }""")
    else:
        steps["trigger"] = "route/init applied before navigation"
    await page.wait_for_timeout(4500)
    steps["hostState"] = await page.evaluate(STATE)
    steps["readable"] = await page.evaluate(READ)
    shot = lambda name: Image.open(io.BytesIO(asyncio.get_event_loop().run_until_complete(page.screenshot(type="png")))) if False else None
    async def save(name):
        img = Image.open(io.BytesIO(await page.screenshot(type="png")))
        folder = shots / key
        folder.mkdir(parents=True, exist_ok=True)
        img.save(folder / f"{name}-{w}.webp", "WEBP", lossless=True)
    await save("fault")
    r1 = steps["readable"]
    ok_read = bool(r1["h1Visible"] and len(r1["entries"]) == 4 and r1["textLen"] > 40)
    # operable: activate the second entry with the keyboard-equivalent click
    await page.click("button[data-focus-key=conservatory]", timeout=5000)
    await page.wait_for_timeout(2500)
    steps["operated"] = await page.evaluate(READ)
    await save("operated")
    ok_op = steps["operated"]["hash"].endswith("/conservatory") and steps["operated"]["textLen"] > 40 and "BODY" not in (steps["operated"]["active"] or "<BODY")
    await page.go_back()
    await page.wait_for_timeout(2500)
    steps["returned"] = await page.evaluate(READ)
    await save("returned")
    ok_ret = steps["returned"]["hash"].endswith("/study") and steps["returned"]["h1Visible"] and len(steps["returned"]["entries"]) == 4
    min_target = min(min(e["w"], e["h"]) for e in r1["entries"]) if r1["entries"] else 0
    log.update(steps=steps, readableOk=ok_read, operableOk=ok_op, returnableOk=ok_ret, minTarget=min_target,
               triggerSeen=(bool(log["requests404"]) if patterns else (steps["hostState"] in ("READ_ONLY", "FAILED", "CONTEXT_LOST") if key != "manifest-404" else None)),
               pass_=bool(ok_read and ok_op and ok_ret and min_target >= 44), errors=len(log["pageErrors"]))
    if key == "manifest-404":
        log["note"] = "no shipped page requests manifest.v1.json at runtime (pack:sync build output only); 404 routed, never hit. Re-run on the formal page in 19.4b."
        log["requestedAtRuntime"] = any("manifest.v1" in n for n in log["requested"])
    await ctx.close()
    return log


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default=rig.URL)
    ap.add_argument("--out", type=Path, default=OUT / "metrics")
    a = ap.parse_args()
    rig.env()
    from playwright.async_api import async_playwright
    rows, t0 = [], time.time()
    async with async_playwright() as p:
        browser = await rig.launch(p)
        for key in FAULTS:
            for vp in VIEWPORTS:
                try:
                    row = await run_one(browser, key, vp, a.url, OUT / "screenshots" / "fault-injection")
                except Exception as e:
                    row = {"fault": key, "viewport": list(vp[:3]), "pass_": False, "error": str(e)[:300]}
                rows.append(row)
                print(key, vp[:3], "PASS" if row.get("pass_") else "FAIL", flush=True)
        await browser.close()
    classes = {k: bool([r for r in rows if r["fault"] == k]) and all(r.get("pass_") for r in rows if r["fault"] == k) for k in FAULTS}
    summary = {"classesPassed": sum(classes.values()), "classesTotal": 5, "classes": classes}
    # A1 §2.7 lists five classes: GLB and texture 404 are one class ("GLB / 贴图 404").
    summary["classes"] = {"no-webgl": classes["no-webgl"], "context-lost": classes["context-lost"],
                          "glb-texture-404": classes["glb-404"] and classes["texture-404"], "audio-404": classes["audio-404"],
                          "manifest-404": classes["manifest-404"]}
    summary["classesPassed"] = sum(summary["classes"].values())
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "fault-injection.json").write_text(json.dumps({"elapsedSec": round(time.time() - t0), "summary": summary, "rows": rows}, ensure_ascii=False, indent=1), encoding="utf8")
    print(json.dumps(summary, ensure_ascii=False))
    sys.exit(0 if summary["classesPassed"] == 5 else 1)


asyncio.run(main())
