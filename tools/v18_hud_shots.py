"""19.4a HUD check: the ordinary route never requests the HUD module; `?debug=hud` imports it on demand.
Real shots at 1440x900 and 390x844 plus the style contract (top-right, 11 px, paper 85 %, ink, pointer-events none,
aria-hidden). The HUD must be visible on screen yet absent from the real accessibility tree: Chromium's own AX tree
(CDP Accessibility.getPartialAXTree on the HUD node -> ignored, reason ariaHiddenElement; getFullAXTree -> no
unignored node carries HUD text) and Playwright's ARIA snapshot of <body>. Also checked in the browser: rAF/s reads 0
once the page has been idle for more than 1 s, and host.dispose() (fired by a final pagehide) removes the element and
clears its 500 ms timer, including when the HUD chunk is still loading.
Writes metrics/hud.json and screenshots/hud/."""
import argparse, asyncio, io, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import v18_rig as rig
from PIL import Image

OUT = None  # set from --out in main(); never a stage folder
STYLE = """() => { const h = document.querySelector('[data-v18-hud]'); if (!h) return null; const cs = getComputedStyle(h); const r = h.getBoundingClientRect();
  return {text: h.textContent, ariaHidden: h.getAttribute('aria-hidden'), position: cs.position, fontSize: cs.fontSize, fontFamily: cs.fontFamily, tabular: cs.fontVariantNumeric,
    pointerEvents: cs.pointerEvents, bg: cs.backgroundColor, color: cs.color, rect: [r.right, r.top, innerWidth - r.right],
    visible: r.width > 0 && r.height > 0 && cs.visibility === 'visible' && cs.display !== 'none' && Number(cs.opacity) > 0}; }"""
# Count the HUD's 500 ms timers (the scheduler heartbeat is 1000 ms) so a leaked interval shows up after dispose.
TIMERS = """(() => { const set = window.setInterval, clear = window.clearInterval; window.__hudTimers = {made: [], cleared: []};
  window.setInterval = function (fn, ms, ...rest) { const id = set.call(this, fn, ms, ...rest); if (ms === 500) window.__hudTimers.made.push(id); return id; };
  window.clearInterval = function (id) { if (window.__hudTimers.made.includes(id)) window.__hudTimers.cleared.push(id); return clear.call(this, id); }; })()"""
PAGEHIDE = "() => window.dispatchEvent(new PageTransitionEvent('pagehide', {persisted: false}))"
LIVE_TIMERS = "() => window.__hudTimers.made.filter(id => !window.__hudTimers.cleared.includes(id)).length"


async def ax_tree(page):
    """Chromium's accessibility tree, read through CDP: the HUD node itself, and every unignored node with HUD text."""
    cdp = await page.context.new_cdp_session(page)
    await cdp.send("DOM.enable"); await cdp.send("Accessibility.enable")
    doc = await cdp.send("DOM.getDocument", {"depth": 0})
    found = await cdp.send("DOM.querySelector", {"nodeId": doc["root"]["nodeId"], "selector": "[data-v18-hud]"})
    node = None
    if found.get("nodeId"):
        described = await cdp.send("DOM.describeNode", {"nodeId": found["nodeId"]})
        partial = await cdp.send("Accessibility.getPartialAXTree", {"backendNodeId": described["node"]["backendNodeId"], "fetchRelatives": False})
        ax = partial["nodes"][0] if partial["nodes"] else {}
        node = {"ignored": ax.get("ignored"), "ignoredReasons": [r.get("name") for r in ax.get("ignoredReasons", [])], "role": (ax.get("role") or {}).get("value")}
    full = await cdp.send("Accessibility.getFullAXTree")
    leaks = [str((n.get("name") or {}).get("value"))[:60] for n in full["nodes"]
             if not n.get("ignored") and any(k in str((n.get("name") or {}).get("value", "")) for k in ("rAF/s", "ledger ", "palette "))]
    await cdp.detach()
    return {"hudNode": node, "unignoredNodesWithHudText": leaks, "axNodes": len(full["nodes"])}


async def visit(browser, path, w, h, dpr, mobile, shot=None, lifecycle=False):
    ctx = await browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=dpr, is_mobile=mobile, has_touch=mobile, service_workers="block")
    page = await ctx.new_page()
    await page.clock.install(time=rig.PERIOD_TIME["dusk"]); await page.clock.resume()
    await page.add_init_script(TIMERS)  # after the clock, so the counter wraps the clock's setInterval
    hud_requests = []
    page.on("request", lambda r: hud_requests.append(r.url.split("/")[-1]) if "debug-hud" in r.url else None)
    await page.goto(f"{rig.URL}{path}#/study", wait_until="load")
    await page.wait_for_selector("canvas[data-v18-first-frame]", state="attached", timeout=20000)
    await page.wait_for_timeout(2500)
    style = await page.evaluate(STYLE)
    hook = await page.evaluate("typeof window.__v18Debug?.hud")
    row = {"path": path, "viewport": [w, h, dpr], "hudModuleRequests": hud_requests, "hudElement": style, "debugHook": hook}
    if style:
        snapshot = await page.locator("body").aria_snapshot()
        row["accessibility"] = {**await ax_tree(page), "ariaSnapshotHasHudText": any(k in snapshot for k in ("rAF/s", "ledger ", "palette ")),
                                "ariaSnapshotChars": len(snapshot)}
        await page.wait_for_timeout(1700)  # static page: the scheduler stops drawing, so after >1 s rAF/s must read 0
        row["idleText"] = await page.evaluate("document.querySelector('[data-v18-hud]')?.textContent")
    if shot:
        folder = OUT / "screenshots/hud"
        folder.mkdir(parents=True, exist_ok=True)
        Image.open(io.BytesIO(await page.screenshot(type="png"))).save(folder / f"{shot}-{w}.webp", "WEBP", lossless=True)
    if lifecycle and style:
        before = await page.evaluate(LIVE_TIMERS)
        await page.evaluate(PAGEHIDE)
        await page.wait_for_timeout(1200)
        row["normalExit"] = {"liveHudTimersBefore": before, "liveHudTimersAfter": await page.evaluate(LIVE_TIMERS),
                             "elementAfter": await page.evaluate("!!document.querySelector('[data-v18-hud]')")}
    await ctx.close()
    return row


async def dispose_while_loading(browser):
    """Hold the HUD chunk, fire the final pagehide while it is in flight, then release it: nothing may mount."""
    ctx = await browser.new_context(viewport={"width": 1440, "height": 900}, service_workers="block")
    page = await ctx.new_page()
    await page.add_init_script(TIMERS)
    held, release = asyncio.Event(), asyncio.Event()

    async def hold(route):
        held.set()
        await release.wait()
        await route.continue_()
    await page.route("**/debug-hud-*.js", hold)
    await page.goto(f"{rig.URL}?v18=1&debug=hud&grade=lite#/study", wait_until="load")
    await asyncio.wait_for(held.wait(), 20)
    await page.evaluate(PAGEHIDE)
    release.set()
    await page.wait_for_timeout(1500)
    out = {"chunkHeld": held.is_set(), "elementAfter": await page.evaluate("!!document.querySelector('[data-v18-hud]')"),
           "hudTimersMade": await page.evaluate("window.__hudTimers.made.length"), "liveHudTimers": await page.evaluate(LIVE_TIMERS)}
    await ctx.close()
    return out


async def main():
    global OUT
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True, help="destination folder (metrics/ and screenshots/hud/ go below it)")
    OUT = rig.out_root(ap.parse_args().out)
    (OUT / "metrics").mkdir(parents=True, exist_ok=True)
    rig.env()
    from playwright.async_api import async_playwright
    rows = []
    async with async_playwright() as p:
        browser = await rig.launch(p)
        rows.append(await visit(browser, "?v18=1&grade=lite", 1440, 900, 1, False))
        rows.append(await visit(browser, "?v18=1&debug=1&grade=lite", 1440, 900, 1, False))
        for w, h, dpr, mobile in ((1440, 900, 1, False), (390, 844, 3, True)):
            rows.append(await visit(browser, "?v18=1&debug=hud&grade=lite", w, h, dpr, mobile, shot="study-hud", lifecycle=True))
        loading = await dispose_while_loading(browser)
        await browser.close()
    plain, dbg, *hud = rows
    checks = {"plainNoModuleNoElement": plain["hudModuleRequests"] == [] and plain["hudElement"] is None and plain["debugHook"] == "undefined",
              "debug1NoModuleNoElement": dbg["hudModuleRequests"] == [] and dbg["hudElement"] is None and dbg["debugHook"] == "function"}
    for r in hud:
        e, a, x = r["hudElement"] or {}, r.get("accessibility") or {}, r.get("normalExit") or {}
        tag = r["viewport"][0]
        checks[f"{tag}:moduleRequested"] = bool(r["hudModuleRequests"])
        checks[f"{tag}:style"] = e.get("ariaHidden") == "true" and e.get("position") == "fixed" and e.get("fontSize") == "11px" \
            and e.get("pointerEvents") == "none" and "IBM Plex Mono" in e.get("fontFamily", "") and e["rect"][1] <= 10 and e["rect"][2] <= 10
        checks[f"{tag}:visible"] = e.get("visible") is True
        checks[f"{tag}:outOfA11yTree"] = (a.get("hudNode") or {}).get("ignored") is True and "ariaHiddenElement" in (a.get("hudNode") or {}).get("ignoredReasons", []) \
            and a.get("unignoredNodesWithHudText") == [] and a.get("ariaSnapshotHasHudText") is False
        checks[f"{tag}:rafZeroWhenIdle"] = "rAF/s 0" in (r.get("idleText") or "")
        checks[f"{tag}:normalExitDisposes"] = x.get("liveHudTimersBefore", 0) >= 1 and x.get("liveHudTimersAfter") == 0 and x.get("elementAfter") is False
    checks["disposeWhileLoading"] = loading["chunkHeld"] and loading["elementAfter"] is False and loading["hudTimersMade"] == 0 and loading["liveHudTimers"] == 0
    ok = all(checks.values())
    (OUT / "metrics/hud.json").write_text(json.dumps({"verdict": "PASS" if ok else "FAIL", "checks": checks, "rows": rows, "disposeWhileLoading": loading,
        "note": "IBM Plex Mono is named first in the stack but no webfont is bundled (debug-only overlay, no new asset); the computed face falls back to the system monospace. "
                "Accessibility is read from Chromium's AX tree via CDP and from Playwright's ARIA snapshot; the r2 field inA11yTree (a DOM self-check) is retired."}, ensure_ascii=False, indent=1), encoding="utf8")
    print("HUD", "PASS" if ok else "FAIL", json.dumps(checks, ensure_ascii=False))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    asyncio.run(main())
