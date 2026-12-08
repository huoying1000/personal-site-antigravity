"""20.1a first-screen timing and bytes on the production build, the G1 protocol of v18_perf_gate.py (cold context, cache disabled,
service workers blocked, CPU throttle, CDP network emulation, same __g1 observers) with one more observer for LIVE_IDLE.

Profiles (name: down Mbps, added latency ms, CPU x, viewport, dpr):
  FAST4G-390 / FAST4G-360  Chrome/WebPageTest "Fast 4G": 9 Mbps down, 170 ms RTT, 4x CPU slowdown, phone viewport @3x
  NET-M                    the project's own mid profile (10 Mbps, 40 ms, 4x) at 390
Reads: posterMs (Poster decoded and painted = first screen), domEntryMs (DOM entry focusable), firstFrameMs (real 3D frame, Poster gone),
LIVE_IDLE ms (side evidence), and every request's transferSize (wire bytes incl. headers) / encodedBodySize until LIVE_IDLE + 1 s.
Usage: V18_URL=http://127.0.0.1:4411/ python tools/v18_study_c_net.py --out <dir> [--samples 5]"""
import argparse, asyncio, json, sys
from pathlib import Path
from statistics import median
sys.path.insert(0, str(Path(__file__).resolve().parent))
import v18_rig as rig
import v18_perf_gate as pg

PROFILES = {"FAST4G-390": (9, 170, 4, 390, 844, 3), "FAST4G-360": (9, 170, 4, 360, 780, 3), "NET-M": pg.PROFILES["NET-M"],
            "DESKTOP-FAST4G": (9, 170, 1, 1440, 900, 1)}
IDLE = r"""() => { window.__idleMs = null; const t = () => { const h = window.__v18Debug?.realmHost?.();
  if (window.__idleMs === null && h && h.state === 'LIVE_IDLE') window.__idleMs = performance.now(); if (window.__idleMs === null) requestAnimationFrame(t); }; requestAnimationFrame(t); }"""


async def sample(browser, url, name):
    speed, latency, cpu, w, h, dpr = PROFILES[name]
    ctx = await browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=dpr, is_mobile=w < 600, has_touch=w < 600, service_workers="block")
    try:
        page = await ctx.new_page()
        client = await ctx.new_cdp_session(page)
        await client.send("Network.enable")
        await client.send("Network.setCacheDisabled", {"cacheDisabled": True})
        await client.send("Network.emulateNetworkConditions", {"offline": False, "latency": latency, "downloadThroughput": speed * 1_000_000 / 8,
                                                              "uploadThroughput": 1_500_000 / 8})
        await client.send("Emulation.setCPUThrottlingRate", {"rate": cpu})
        await page.add_init_script(f"({pg.INIT})({json.dumps(dict(v17=False, windowMs=pg.WINDOW_MS))})")
        await page.add_init_script(f"({IDLE})()")
        r = await page.goto(url + "?v18=1&debug=1#/study", wait_until="commit", timeout=30000)
        assert r is not None and r.ok
        await page.wait_for_function("() => window.__idleMs !== null && performance.now() >= 3400", timeout=60000)
        await page.wait_for_timeout(1000)
        out = await page.evaluate("""() => ({...window.__g1, idleMs: window.__idleMs, tier: window.__v18Debug.realmHost().tier,
          resources: performance.getEntriesByType('resource').map(e => ({name: e.name.replace(location.origin, ''), transferSize: e.transferSize, encodedBodySize: e.encodedBodySize, decodedBodySize: e.decodedBodySize}))})""")
        return out
    finally:
        await ctx.close()


def mb(b):
    return round(b / 1e6, 3)


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--samples", type=int, default=5)
    ap.add_argument("--profiles", default="FAST4G-390,FAST4G-360,NET-M,DESKTOP-FAST4G")
    a = ap.parse_args()
    out = rig.out_root(a.out); out.mkdir(parents=True, exist_ok=True)
    rig.env()
    from playwright.async_api import async_playwright
    res = {"url": rig.URL, "samples": a.samples, "profiles": {}}
    async with async_playwright() as p:
        browser = await rig.launch(p)
        info = await (await browser.new_page()).evaluate("() => navigator.userAgent")
        res["userAgent"] = info
        for name in a.profiles.split(","):
            rows = []
            for _ in range(a.samples):
                rows.append(await sample(browser, rig.URL, name))
            def stat(key):
                v = [r[key] for r in rows]
                return {"samples": [None if x is None else round(x) for x in v], "median": None if any(x is None for x in v) else round(median(v)), "max": None if any(x is None for x in v) else round(max(v))}
            last = rows[-1]
            wire = [sum(e["transferSize"] for e in r["resources"]) for r in rows]
            body = [sum(e["encodedBodySize"] for e in r["resources"]) for r in rows]
            res["profiles"][name] = {"posterMs": stat("posterMs"), "domEntryMs": stat("domEntryMs"), "firstFrameMs": stat("firstFrameMs"), "idleMs": stat("idleMs"),
                                     "wireBytes": wire, "encodedBodyBytes": body, "requests": len(last["resources"]), "tier": last["tier"],
                                     "resources": sorted(last["resources"], key=lambda e: -e["transferSize"])}
            print(name, {k: res["profiles"][name][k]["median"] for k in ("posterMs", "domEntryMs", "firstFrameMs", "idleMs")}, "wire MB", [mb(x) for x in wire], flush=True)
        await browser.close()
    (out / "study-c-net.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf8")


if __name__ == "__main__":
    asyncio.run(main())
