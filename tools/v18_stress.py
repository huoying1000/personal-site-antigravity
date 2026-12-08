"""A1 §2.7 stress route on the production preview: study -> conservatory -> archive -> study = 1 round, 30 rounds.
Alternates 15:30 / 21:30 (lighting mode), portrait / landscape, 5 background-foreground cycles, 10 quick-click
interrupts, then a dwell (default 15 min). Real GPU; WebKit is a regression signal only, never iOS evidence.
Evidence boundary: application-side zero leftovers + observed trends. It does not claim driver video memory was measured.

  python tools/v18_stress.py --engine chromium [--rounds 30] [--dwell-min 15] [--only 7,12] [--tag run1]
A failing round is recorded (round, state, ledger snapshot) and the run continues; the summary lists the failed rounds.
Re-run only failed rounds with --only and a new --tag; the first run's file is never overwritten."""
import argparse, asyncio, json, statistics, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import v18_rig as rig

OUT = None  # set from --out in main(); never a stage folder
ROUTE = ["conservatory", "archive", "study"]
INIT = """(() => {
  const n = +(sessionStorage.getItem('__loads') || 0) + 1; sessionStorage.setItem('__loads', n); window.__loads = n;
  window.__lost = 0; window.__ctx = new Set();
  document.addEventListener('webglcontextlost', () => { window.__lost++; }, true);
  const o = HTMLCanvasElement.prototype.getContext;
  HTMLCanvasElement.prototype.getContext = function (t, ...a) { const c = o.call(this, t, ...a); if (c && /webgl/i.test(t)) window.__ctx.add(this); return c; };
})()"""
SNAP = """() => { const d = window.__v18Debug; const h = d.realmHost(); const r = d.resources ? d.resources() : {};
  const g = d.graphics ? d.graphics() : {};
  return {state: h.state, realm: h.realm, generation: h.generation, tier: h.tier, ledger: h.ledger, shared: h.shared,
    windows: (h.windows || []).slice(), released: (r.released || []).slice(-3), memory: r.memory || null, programs: r.programs ?? null,
    stills: document.querySelectorAll('.realm-freeze canvas').length, contexts: [...window.__ctx].filter(c => c.isConnected).length, lost: window.__lost, loads: window.__loads,
    buffer: g.buffer || null, hidden: document.hidden, reloadMarker: performance.getEntriesByType('navigation')[0]?.type, dpr: devicePixelRatio, w: innerWidth, h: innerHeight}; }"""


async def settle(page, realm, timeout=30000):
    await page.wait_for_function("([realm]) => { const h = window.__v18Debug?.realmHost?.(); return h && h.state === 'LIVE_IDLE' && h.realm === realm; }", arg=[realm], timeout=timeout)
    await page.wait_for_timeout(300)


async def go(page, realm):
    await page.click(f"button[data-focus-key={realm}]", timeout=8000)
    await settle(page, realm)


async def interrupt(page, realms):
    """Quick-click: fire several entries back to back (no waiting), the last one wins."""
    for realm in realms:
        await page.click(f"button[data-focus-key={realm}]", timeout=8000, no_wait_after=True)
        await page.wait_for_timeout(60)
    await settle(page, realms[-1])


async def background(page, context):
    other = await context.new_page()
    await other.bring_to_front()
    await page.evaluate("() => { Object.defineProperty(document, 'hidden', {configurable: true, get: () => true}); document.dispatchEvent(new Event('visibilitychange')); }")
    await page.wait_for_timeout(1200)
    await page.evaluate("() => { delete document.hidden; document.dispatchEvent(new Event('visibilitychange')); }")
    await page.bring_to_front()
    await other.close()
    await page.wait_for_timeout(600)


async def raf_intervals(page):
    return await page.evaluate("() => new Promise(done => { const t = []; let n = 0; const f = ts => { t.push(ts); if (++n < 31) requestAnimationFrame(f); else { const d = t.slice(1).map((x, i) => x - t[i]).sort((a, b) => a - b); done({median: d[15], p95: d[28], max: d[29]}); } }; requestAnimationFrame(f); })")


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--engine", default="chromium", choices=["chromium", "webkit"])
    ap.add_argument("--rounds", type=int, default=30)
    ap.add_argument("--dwell-min", type=float, default=15)
    ap.add_argument("--only", default="")
    ap.add_argument("--dwell-with-only", action="store_true", help="also dwell after an --only re-run (e.g. the failed rounds' 15 min soak)")
    ap.add_argument("--tag", default="run1")
    ap.add_argument("--url", default=rig.URL)
    ap.add_argument("--out", type=Path, required=True, help="metrics folder to write into")
    a = ap.parse_args()
    a.out = rig.out_root(a.out)
    rig.env()
    only = {int(x) for x in a.only.split(",") if x}
    from playwright.async_api import async_playwright
    t0 = time.time()
    out = {"engine": a.engine, "tag": a.tag, "rounds": [], "failed": [], "baseline": {}, "evidenceBoundary": "application-side zero leftovers + observed trends; not a video-memory measurement"}
    async with async_playwright() as p:
        browser = await rig.launch(p, a.engine)
        context = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True, service_workers="block")
        page = await context.new_page()
        await context.add_init_script(INIT)
        await page.goto(f"{a.url}?v18=1&debug=1&grade=lite#/study", wait_until="load")
        await page.evaluate("localStorage.setItem('v11:lighting-mode:1', 'afternoon')")
        await page.reload(wait_until="load")  # the one deliberate reload, before counting starts
        out["loadsAtStart"] = await page.evaluate("window.__loads")
        out["renderer"] = await rig.renderer_info(page)
        try:
            await settle(page, "study", 45000)
        except Exception as e:
            out["bootError"] = str(e)[:200]
        out["baseline"]["study"] = await page.evaluate(SNAP)
        interrupts, backgrounds = 0, 0
        for n in range(1, a.rounds + 1):
            if only and n not in only:
                continue
            row = {"round": n, "mode": "afternoon" if n % 2 else "night", "orientation": "portrait" if n % 2 else "landscape"}
            checks = {}
            try:
                await page.evaluate("mode => localStorage.setItem('v11:lighting-mode:1', mode)", row["mode"])
                await page.set_viewport_size({"width": 390, "height": 844} if n % 2 else {"width": 844, "height": 390})
                await page.wait_for_timeout(350)  # > the 150 ms resize settle rule
                quick = n % 3 == 0 and interrupts < 10
                for i, realm in enumerate(ROUTE):
                    if quick and i == 0:
                        await interrupt(page, ["conservatory", "study", "archive"]); interrupts += 1
                        row["interrupt"] = True
                    elif quick and i == 1:
                        continue
                    else:
                        await go(page, realm)
                    if n % 6 == 2 and backgrounds < 5 and i == 1:
                        await background(page, context); backgrounds += 1; row["background"] = True
                snap = await page.evaluate(SNAP)
                row["snapshot"] = snap
                row["raf"] = await raf_intervals(page)
                base = out["baseline"].setdefault(f"{snap['realm']}:{row['orientation']}", snap)
                p95s = snap["windows"][-6:]
                checks = {
                    "noContextLost": snap["lost"] == 0, "noReload": snap["loads"] == out["loadsAtStart"],
                    "oneContext": snap["contexts"] <= 1, "oneStillMax": snap["stills"] <= 1,
                    "oldRealmLedgerZero": all(not r.get("counts") or sum(r["counts"].values()) == 0 for r in snap["released"]),
                    "stillsZeroAtRest": snap["stills"] == 0,
                    "bufferLe0.5MP": snap["buffer"] is None or snap["buffer"][0] * snap["buffer"][1] <= 500000,
                    "sameRealmSameTierBaseline": snap["ledger"] == base["ledger"] and snap["memory"] == base["memory"],
                    "p95Le22ms": all(v <= 22 for v in p95s) if p95s else None,
                    "endsAtStudy": snap["realm"] == "study" and snap["state"] == "LIVE_IDLE"}
            except Exception as e:
                row["error"] = str(e)[:300]
                try:
                    row["snapshot"] = await page.evaluate(SNAP)
                except Exception:
                    pass
            row["checks"] = checks
            row["pass"] = "error" not in row and all(v is not False for v in checks.values())
            if not row["pass"]:
                out["failed"].append(n)
            out["rounds"].append(row)
            print(a.engine, "round", n, "PASS" if row["pass"] else "FAIL", [k for k, v in checks.items() if v is False], row.get("error", ""), flush=True)
            if not row["pass"]:
                try:  # reset to a known place without reloading so later rounds still run
                    await go(page, "study")
                except Exception:
                    pass
        # dwell
        dwell = []
        end = time.time() + a.dwell_min * 60
        soak = a.dwell_min > 0 and (not only or a.dwell_with_only)
        while time.time() < end and soak:
            await page.wait_for_timeout(30000)
            try:
                s = await page.evaluate(SNAP)
                dwell.append({"t": round(time.time() - t0), "state": s["state"], "lost": s["lost"], "loads": s["loads"], "ledger": s["ledger"], "memory": s["memory"], "stills": s["stills"]})
            except Exception as e:
                dwell.append({"t": round(time.time() - t0), "error": str(e)[:120]})
        out["dwell"] = {"minutes": a.dwell_min, "samples": dwell,
                        "ok": bool(dwell) and all("error" not in d and d["lost"] == 0 and d["loads"] == out["loadsAtStart"] for d in dwell) if soak else None,
                        "states": sorted({d.get("state") for d in dwell if "state" in d}),
                        "spanSec": (dwell[-1]["t"] - dwell[0]["t"]) if len(dwell) > 1 else 0}
        await browser.close()
    passed = sum(1 for r in out["rounds"] if r["pass"])
    out["summary"] = {"rounds": len(out["rounds"]), "passed": passed, "failedRounds": out["failed"], "interrupts": interrupts, "backgrounds": backgrounds,
                      "elapsedSec": round(time.time() - t0), "p95MedianOfWindows": statistics.median([w for r in out["rounds"] for w in r.get("snapshot", {}).get("windows", [])] or [0])}
    a.out.mkdir(parents=True, exist_ok=True)
    path = a.out / f"stress-{a.engine}-{a.tag}.json"
    path.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf8")
    print(json.dumps(out["summary"], ensure_ascii=False), str(path))
    sys.exit(0 if passed == len(out["rounds"]) and (out["dwell"]["ok"] in (True, None)) else 1)


asyncio.run(main())
