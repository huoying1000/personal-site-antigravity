"""A1 §2.7 five fault classes against the production preview (real GPU Chromium). Every class must land on a DOM path
that is readable, operable and returnable. Original-size shots: 交付/V18_视觉验收/19.4a/screenshots/fault-injection/.
A row counts as PASS only when `triggerSeen is True` (a real boolean: a missing key, a string or any other value FAILs),
the recorded trigger evidence agrees, AND the fallback assertions held. `triggerSeen is False` is 未触发, never PASS.
不适用 exists only where a stage lists the class in NOT_APPLICABLE_BY_STAGE: 19.4a excuses manifest-404 (no runtime
consumer). Every other stage, 19.4b included, is strict: manifest-404 must be re-injected on the formal page, and an
untriggered manifest row fails the stage. --stage is required so the 19.4a exception cannot leak into another stage.
Usage: python tools/v18_fault_inject.py --stage 19.4a --out DIR [--url URL]   (DIR/metrics + DIR/screenshots/fault-injection)
       python tools/v18_fault_inject.py --stage 19.4a --resummarize FILE...   re-judge raw rows on record; rows stay,
       the summary written at run time moves to `summaryAsRun`."""
import argparse, asyncio, io, json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import v18_rig as rig
from PIL import Image

EVIDENCE = rig.ROOT / "交付/V18_视觉验收"
VIEWPORTS = [(1440, 900, 1, False), (390, 844, 3, True)]
NO_WEBGL = "const o=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(t,...a){return /webgl/i.test(t)?null:o.call(this,t,...a)}"
# class -> (label, route patterns answered 404, init script)
FAULTS = {
    "no-webgl": ("WebGL 不可用（拦截 getContext）", [], NO_WEBGL),
    "context-lost": ("WEBGL_lose_context.loseContext()", [], None),
    "glb-404": ("GLB 404", ["**/v18/study/desk.glb", "**/v18/study-c/study-c.glb", "**/v18/study-blender/study-desktop.glb"], None),
    "texture-404": ("贴图 404", ["**/v18/study/book-*.webp", "**/v17/plates/plate-*.webp", "**/v18/curated/prints/*.webp", "**/v18/curated/textures/*.webp", "**/v18/study-blender/lm-*.webp"], None),
    "audio-404": ("音频 404", ["**/*.mp3"], None),
    "manifest-404": ("pack:sync manifest.v1.json 404", ["**/manifest.v1.json"], None),
}
# Classes a stage rules out (author ruling 2026-12-07), reported N/A and kept out of the applicable total. Only 19.4a
# has an entry; a stage missing here gets no exception at all (19.4b must trigger manifest-404 on the formal page).
NOT_APPLICABLE_BY_STAGE = {"19.4a": {"manifest-404": "19.4a 无运行时消费者：manifest.v1.json 只是 pack:sync 构建产物，没有页面请求它；19.4b 正式页面必须重新注入，未触发不得通过"}}
FALLBACK_STATES = ("READ_ONLY", "FAILED", "CONTEXT_LOST")
# A1 §2.7 counts GLB and texture 404 as one class.
CLASSES = {"no-webgl": ("no-webgl",), "context-lost": ("context-lost",), "glb-texture-404": ("glb-404", "texture-404"),
           "audio-404": ("audio-404",), "manifest-404": ("manifest-404",)}


def trigger_evidence(row):
    """What shows the fault really happened. Returns (triggered, evidence text)."""
    key, steps, denied = row["fault"], row.get("steps") or {}, row.get("requests404") or []
    if key == "no-webgl":  # the page itself must report getContext('webgl*') -> null; a fallback page alone proves nothing
        blocked = steps.get("webglBlocked") is True
        hit = blocked and steps.get("hostState") in FALLBACK_STATES
        return hit, f"页面内 getContext('webgl*') 为 null：{steps.get('webglBlocked')!r}，宿主状态 {steps.get('hostState')}"
    if key == "context-lost":
        hit = steps.get("trigger") == "loseContext() called"
        return hit, f"WEBGL_lose_context: {steps.get('trigger')}"
    wanted = {"glb-404": ("desk.glb", "study-c.glb", "study-desktop.glb"), "texture-404": ("plate-", "book-", "print-rijks-", "-color-512", "-normal-512", "lm-"), "audio-404": (".mp3",),
              "manifest-404": ("manifest.v1",)}[key]
    names = [n for n in denied if any(w in n for w in wanted)]
    return bool(names), ("404 实际命中 " + ", ".join(names)) if names else "路由已挂但运行时没有请求，404 未命中"


def fallback_ok(row):
    """The degraded page is readable, operable, returnable, with ≥44 px targets, and the fault-specific fallback shows."""
    steps = row.get("steps") or {}
    base = bool(row.get("readableOk") and row.get("operableOk") and row.get("returnableOk") and (row.get("minTarget") or 0) >= 44)
    if row["fault"] == "audio-404":
        sound = ((steps.get("legacyAudio") or {}).get("after") or {}).get("sound") or []
        ok = base and any("重试" in t for t in sound)
        if row.get("formalPage"):  # 19.4b: no page for a sound that cannot load, the switch itself says so (read-copy audio.unavailable)
            toggle = (steps.get("legacyAudio") or {}).get("toggle") or {}
            ok = ok and toggle.get("title") == COPY["audio"]["unavailable"] and toggle.get("ariaDisabled") == "true"
        return ok
    return base and steps.get("hostState") in FALLBACK_STATES


def judge_row(row):
    """PASS needs triggerSeen is True (strict bool), matching evidence and the fallback assertions."""
    if row.get("error"):
        row.update(status="FAIL", triggered=None, triggerEvidence="运行出错：" + row["error"][:120])
        return row
    seen = row.get("triggerSeen", "<missing>")
    hit, evidence = trigger_evidence(row)
    if seen is not True and seen is not False:
        row.update(triggered=None, triggerEvidence=f"triggerSeen 不是布尔值（{seen!r}）；" + evidence, status="FAIL")
    elif seen is False:
        row.update(triggered=False, triggerEvidence=evidence, status="未触发")
    elif not hit:
        row.update(triggered=None, triggerEvidence="triggerSeen 为 True 但证据不符；" + evidence, status="FAIL")
    else:
        row.update(triggered=True, triggerEvidence=evidence, status="PASS" if fallback_ok(row) else "FAIL")
    return row


def summarize(rows, stage):
    not_applicable = NOT_APPLICABLE_BY_STAGE.get(stage, {})
    for row in rows:
        judge_row(row)
    status = {}
    for cls, members in CLASSES.items():
        got = [r["status"] for r in rows if r["fault"] in members]
        if not got or {r["fault"] for r in rows if r["fault"] in members} != set(members):
            status[cls] = "未测"
        elif "FAIL" in got:
            status[cls] = "FAIL"
        elif "未触发" in got:
            status[cls] = "N/A" if cls in not_applicable and all(
                r["status"] == "未触发" for r in rows if r["fault"] in members) else "未触发"
        else:
            status[cls] = "PASS"
    applicable = [c for c in CLASSES if status[c] != "N/A"]
    passed = sum(status[c] == "PASS" for c in applicable)
    na = {c: not_applicable[c] for c in CLASSES if status[c] == "N/A"}
    display = f"{passed}/{len(applicable)} 适用项通过" + "".join(f"，{c} N/A" for c in na)
    others = [f"{c} {status[c]}" for c in applicable if status[c] != "PASS"]
    if others:
        display += "；未通过：" + "、".join(others)
    return {"stage": stage, "applicablePassed": passed, "applicable": len(applicable), "classesTotal": len(CLASSES),
            "classesPassed": passed, "classStatus": status, "classes": {c: status[c] == "PASS" for c in CLASSES},
            "notApplicable": na, "notTriggered": [c for c in CLASSES if status[c] == "未触发"],
            "verdict": "PASS" if applicable and all(status[c] == "PASS" for c in applicable) else "FAIL",
            "rule": "PASS = triggerSeen is True（严格布尔）+ 触发证据一致 + 回退断言通过；未触发、缺键、非布尔都不计通过；N/A 只限 NOT_APPLICABLE_BY_STAGE 列出的阶段与类",
            "display": display}


def resummarize(paths, stage):
    for path in paths:
        doc = json.loads(path.read_text("utf8"))
        doc.setdefault("summaryAsRun", doc.get("summary"))
        doc["summary"] = summarize(doc["rows"], stage)
        path.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf8")
        print(path.name, json.dumps(doc["summary"]["classStatus"], ensure_ascii=False), doc["summary"]["verdict"])


STATE = "(() => { const d = window.__v18Debug?.realmHost?.(); return d ? d.state : null; })()"
READ = r"""() => { const t = document.querySelector('.realm-page'); const h1 = document.querySelector('.realm-menu h1');
  const labels = [...document.querySelectorAll('.realm-menu nav button')].map(b => ({t: b.textContent.trim(), w: b.getBoundingClientRect().width, h: b.getBoundingClientRect().height}));
  const vis = e => e && e.getBoundingClientRect().width > 0 && getComputedStyle(e).visibility !== 'hidden';
  return {h1: h1?.textContent.trim(), h1Visible: vis(h1), entries: labels, textLen: t?.innerText.length, hash: location.hash,
    reader: !!document.querySelector('.realm-reader'), active: document.activeElement?.outerHTML.slice(0, 90)}; }"""


# 19.4b: the formal read layer. Each fault lands on its own page (read-copy.v1.json faults.<kind>), reachable by
# keyboard/pointer, with a way on (operate) and a way back (Back returns to the route it was entered from).
COPY = json.loads((rig.ROOT / "site/src/read/read-copy.v1.json").read_text("utf8"))
# 20.1b: since 20.5-text the fault pages show the public-copy overrides, so the expected h1 comes from there when present
_OV = rig.ROOT / "site/src/read/public-copy-overrides.v1.json"
for _k, _v in (json.loads(_OV.read_text("utf8")).get("faults", {}) if _OV.is_file() else {}).items():
    COPY["faults"][_k]["line"] = _v
FORMAL_KIND = {"no-webgl": "nowebgl", "context-lost": "contextlost", "glb-404": "assets404", "texture-404": "assets404", "manifest-404": "manifest404"}
FAULT_PROBE = r"""() => { const f = document.querySelector('.v18-fault'); const h = f?.querySelector('h1'); const vis = e => !!e && e.getBoundingClientRect().width > 0 && getComputedStyle(e).visibility !== 'hidden';
  const targets = [...(f?.querySelectorAll('button, a') ?? [])].map(e => ({t: e.textContent.trim().slice(0, 14), w: e.getBoundingClientRect().width, h: e.getBoundingClientRect().height}));
  const mt = document.querySelector('#v18-mag-title');
  return {kind: f?.dataset.kind ?? null, h1: h?.textContent.trim() ?? null, h1Visible: vis(h), focus: document.activeElement?.id || document.activeElement?.tagName, targets,
    overflowX: document.documentElement.scrollWidth > innerWidth, magazine: !!document.querySelector('.v18-magazine'), magTitleVisible: vis(mt), magFocus: document.activeElement === mt,
    hash: location.hash, textLen: document.body.innerText.length, realmPage: !!document.querySelector('.realm-page'), tier: document.querySelector('.realm-reader')?.dataset.read ?? null}; }"""


async def run_formal(page, key, w, log, save):
    """Trigger-independent part of the 19.4b check: readable -> operate -> back, on the formal pages."""
    want = FORMAL_KIND[key]
    steps = log["steps"]
    steps["hostState"] = await page.evaluate(STATE)
    steps["fault"] = f1 = await page.evaluate(FAULT_PROBE)
    line = COPY["faults"][want]["line"]
    read_ok = bool(f1["kind"] == want and f1["h1"] == line and f1["h1Visible"] and f1["focus"] == "v18-fault-title" and not f1["overflowX"] and f1["targets"])
    await save("fault")
    actions = dict(COPY["faults"][want]["actions"])  # id -> label
    if want == "manifest404":  # no read action: the page offers the pieces themselves
        await page.locator(".v18-fault-pieces a").first.click(timeout=5000)
        await page.wait_for_timeout(3500)
        steps["operated"] = op = await page.evaluate(FAULT_PROBE)
        ok_op = op["hash"].startswith("#/content/") and op["textLen"] > 40
    else:
        await page.get_by_role("button", name=actions["read"], exact=True).click(timeout=5000)
        await page.wait_for_timeout(2500)
        steps["operated"] = op = await page.evaluate(FAULT_PROBE)
        ok_op = bool(op["magazine"] and op["magTitleVisible"] and op["magFocus"] and op["hash"].endswith("/magazine") and op["textLen"] > 40)
    await save("operated")
    await page.go_back()
    await page.wait_for_timeout(3500)
    steps["returned"] = rt = await page.evaluate(FAULT_PROBE)
    if want == "manifest404":  # Back from a piece lands on the room route again; the catalog check runs again and the page returns
        try:
            await page.wait_for_selector(".v18-fault", timeout=12000)
        except Exception:
            pass
        steps["returnedLater"] = await page.evaluate(FAULT_PROBE)
    await save("returned")
    if want == "manifest404":
        later = steps["returnedLater"]
        ok_ret = bool(rt["hash"].endswith("/study") and rt["textLen"] > 40 and later["kind"] == want and later["h1Visible"])
    else:
        ok_ret = bool(rt["hash"].endswith("/study") and rt["kind"] == want and rt["h1Visible"] and rt["focus"] == "v18-fault-title")
    # "Retry" is part of the pages' promise: record what it does while the fault is still injected (3D returns after a
    # context loss; a 404 that persists lands on the same page again). Evidence only, it does not change the verdict.
    retry_id = next((i for i in actions if i in ("retry3d", "retry")), None)
    if retry_id:
        await page.get_by_role("button", name=actions[retry_id], exact=True).click(timeout=5000)
        await page.wait_for_timeout(5000)
        steps["retry"] = {"action": retry_id, "hostState": await page.evaluate(STATE), "page": await page.evaluate(FAULT_PROBE)}
        await save("retry")
    min_target = min((min(t["w"], t["h"]) for t in f1["targets"]), default=0)
    return read_ok, ok_op, ok_ret, min_target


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
    toggle = await page.evaluate("() => { const t = document.querySelector('[data-audio-toggle]'); return {title: t?.getAttribute('title'), ariaDisabled: t?.getAttribute('aria-disabled')}; }")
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
    return {"before": before, "after": after, "toggle": toggle, "operated": operated["url"], "returned": returned["url"],
            "readableOk": ok_read, "operableOk": operated["url"] != start or operated["textLen"] != after["textLen"],
            "returnableOk": returned["url"] == start and len(returned["entries"]) >= 3,
            "minTarget": min(min(e["w"], e["h"]) for e in after["entries"]) if after["entries"] else 0, "triggerSeen": bool(log["requests404"])}


async def run_one(browser, key, vp, base, shots, formal=False):
    w, h, dpr, mobile = vp
    label, patterns, init = FAULTS[key]
    ctx = await browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=dpr, is_mobile=mobile, has_touch=mobile, service_workers="block")
    page = await ctx.new_page()
    log = {"fault": key, "label": label, "viewport": [w, h, dpr], "requests404": [], "pageErrors": [], "requested": []}
    page.on("pageerror", lambda e: log["pageErrors"].append(str(e)[:200]))
    page.on("request", lambda r: log["requested"].append(r.url.split("/")[-1]) if any(s in r.url for s in (".mp3", "manifest.v1", "desk.glb", "study-c.glb", "study-desktop.glb", "book-", "plate-", "print-rijks-", "lm-")) else None)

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
                   minTarget=legacy["minTarget"], triggerSeen=legacy["triggerSeen"] is True, errors=len(log["pageErrors"]), formalPage=formal)
        return judge_row(log)
    await page.goto(f"{base}?v18=1&debug=1&cover=0#/study", wait_until="load")  # 3D-study faults sit behind the cover; the cover itself: v18_cover_check.py
    steps = {}
    if key == "context-lost":
        await page.wait_for_selector("canvas[data-v18-first-frame]", timeout=20000)
        await page.wait_for_timeout(800)
        steps["trigger"] = await page.evaluate("""() => { const c = document.querySelector('.realm-stage canvas'); const gl = c.getContext('webgl2');
          const e = gl && gl.getExtension('WEBGL_lose_context'); if (!e) return 'no-extension'; e.loseContext(); return 'loseContext() called'; }""")
    else:
        steps["trigger"] = "route/init applied before navigation"
    await page.wait_for_timeout(4500)
    if key == "no-webgl":
        steps["webglBlocked"] = await page.evaluate("() => { const c = document.createElement('canvas'); return !c.getContext('webgl2') && !c.getContext('webgl'); }")
    if formal:
        log["steps"] = steps
        async def save_formal(name):
            folder = shots / key
            folder.mkdir(parents=True, exist_ok=True)
            Image.open(io.BytesIO(await page.screenshot(type="png"))).save(folder / f"{name}-{w}.webp", "WEBP", lossless=True)
        ok_read, ok_op, ok_ret, min_target = await run_formal(page, key, w, log, save_formal)
        log.update(readableOk=ok_read, operableOk=ok_op, returnableOk=ok_ret, minTarget=min_target, errors=len(log["pageErrors"]), formalPage=True)
        log["triggerSeen"] = trigger_evidence(log)[0] is True
        if key == "manifest-404":
            log["requestedAtRuntime"] = any("manifest.v1" in n for n in log["requested"])
            log["note"] = "19.4b formal page: main.jsx requests packs/manifest.v1.json after the host mounts; the 404 is answered by this run and the page lands on faults.manifest404."
        await ctx.close()
        return judge_row(log)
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
               errors=len(log["pageErrors"]))
    log["triggerSeen"] = trigger_evidence(log)[0] is True
    if key == "manifest-404":
        log["note"] = "no shipped page requests manifest.v1.json at runtime (pack:sync build output only); 404 routed, never hit. Re-run on the formal page in 19.4b."
        log["requestedAtRuntime"] = any("manifest.v1" in n for n in log["requested"])
    await ctx.close()
    return judge_row(log)


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, help="evidence stage, e.g. 19.4a; decides the only allowed N/A classes")
    ap.add_argument("--url", default=rig.URL)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--resummarize", nargs="+", type=Path, metavar="FILE")
    a = ap.parse_args()
    if a.resummarize:
        resummarize(a.resummarize, a.stage)
        return
    OUT = rig.out_root(a.out)  # C5: reports and screenshots both go below the explicit --out, never a stage folder
    a.out = OUT / "metrics"
    rig.env()
    from playwright.async_api import async_playwright
    rows, t0 = [], time.time()
    async with async_playwright() as p:
        browser = await rig.launch(p)
        for key in FAULTS:
            for vp in VIEWPORTS:
                try:
                    row = await run_one(browser, key, vp, a.url, OUT / "screenshots" / "fault-injection", formal=a.stage != "19.4a")
                except Exception as e:
                    row = judge_row({"fault": key, "viewport": list(vp[:3]), "error": str(e)[:300]})
                rows.append(row)
                print(key, vp[:3], row["status"], row["triggerEvidence"], flush=True)
        await browser.close()
    summary = summarize(rows, a.stage)
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "fault-injection.json").write_text(json.dumps({"elapsedSec": round(time.time() - t0), "summary": summary, "rows": rows}, ensure_ascii=False, indent=1), encoding="utf8")
    print(json.dumps(summary, ensure_ascii=False))
    sys.exit(0 if summary["verdict"] == "PASS" else 1)


if __name__ == "__main__":
    asyncio.run(main())
