"""Measure G1 on cold loopback visits and verify that the probes reject known faults."""
import argparse
import asyncio
import json
import os
from pathlib import Path
from statistics import median
import subprocess
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit

from v18_calibration import g1_fixtures

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT.parent / "website-cache" / "tmp"
PROFILES = {
    "NET-A": (20, 20, 1, 1440, 900, 1),
    "NET-M": (10, 40, 4, 390, 844, 3),
    "NET-S": (1.6, 150, 4, 390, 844, 3),
}
KEYS = ("fcpMs", "posterMs", "domEntryMs", "firstFrameMs", "cls", "longTasks")
LIMITS = dict(zip(PROFILES, ((200, 500, 600, 1200, .02, 2),
                            (400, 900, 1100, 2500, .02, 4),
                            (900, 1500, 2000, None, .02, 4))))
WINDOW_MS = 3000
SAMPLES = 5
INIT = r"""({v17, windowMs}) => {
  const result = window.__g1 = {fcpMs:null, posterMs:null, domEntryMs:null, firstFrameMs:null,
    cls:0, longTasks:0, taskDurations:[]};
  const selectors = v17
    ? ['img[data-v17-poster], img[data-d2-poster]', '.desk-entries button', '.desk-frame[data-mode=ready] canvas']
    : ['img[data-v18-poster]', '[data-focus-key="study-objects"] button', 'canvas[data-v18-first-frame]'];
  const observe = (type, callback) => {
    new PerformanceObserver(list => list.getEntries().forEach(callback)).observe({type, buffered:true});
  };
  observe('paint', e => { if (e.name === 'first-contentful-paint') result.fcpMs = e.startTime; });
  observe('longtask', e => {
    if (e.startTime < windowMs && e.duration > 50) {
      result.longTasks++;
      result.taskDurations.push(e.duration);
    }
  });
  let start = -Infinity, last = -Infinity, sum = 0;
  observe('layout-shift', e => {
    if (e.hadRecentInput || e.startTime >= windowMs) return;
    if (e.startTime - last >= 1000 || e.startTime - start >= 5000) {
      start = e.startTime;
      sum = 0;
    }
    last = e.startTime;
    sum += e.value;
    result.cls = Math.max(result.cls, sum);
  });
  const visible = node => {
    const r = node.getBoundingClientRect();
    return r.width > 0 && r.height > 0 && r.bottom > 0 && r.right > 0 &&
      r.top < innerHeight && r.left < innerWidth &&
      node.checkVisibility({opacityProperty:true, visibilityProperty:true});
  };
  const decoding = new WeakMap();
  const tick = () => {
    const now = performance.now();
    if (result.posterMs === null) {
      for (const img of document.querySelectorAll(selectors[0])) {
        if (!visible(img) || !img.naturalWidth || decoding.get(img) === img.currentSrc) continue;
        const src = img.currentSrc;
        decoding.set(img, src);
        img.decode().then(() => requestAnimationFrame(() => requestAnimationFrame(() => {
          if (result.posterMs === null && img.isConnected && img.currentSrc === src && visible(img)) {
            result.posterMs = performance.now();
            result.posterUrl = src;
          }
        }))).catch(() => decoding.delete(img));
      }
    }
    if (result.domEntryMs === null) {
      for (const button of document.querySelectorAll(selectors[1])) {
        if (button.disabled || button.tabIndex < 0 || !visible(button)) continue;
        const r = button.getBoundingClientRect();
        if (!button.contains(document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2))) continue;
        const previous = document.activeElement;
        button.focus({preventScroll:true});
        if (document.activeElement === button) result.domEntryMs = now;
        button.blur();
        if (previous && previous !== document.body) previous.focus({preventScroll:true});
        if (result.domEntryMs !== null) break;
      }
    }
    const canvas = document.querySelector(selectors[2]);
    if (result.firstFrameMs === null && canvas && visible(canvas) &&
        Number(getComputedStyle(canvas).opacity) >= .99 &&
        ![...document.querySelectorAll(selectors[0])].some(visible)) {
      result.firstFrameMs = now;
    }
    if (now < 19000) requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}"""


def manifest_check(path):
    chunks = json.loads(path.read_text("utf-8"))
    if not chunks.get("index.html", {}).get("isEntry"):
        raise ValueError("Vite manifest lacks the index.html entry.")
    pending, visited = ["index.html"], set()
    while pending:
        key = pending.pop()
        if key in visited:
            continue
        visited.add(key)
        pending.extend(chunks[key].get("imports", []))
    offenders = sorted(key for key in visited if any(
        "vendor-three-" in chunks[key].get(field, "") for field in ("file", "name")))
    return {"staticChunks": sorted(visited), "offenders": offenders,
            "verdict": "FAIL" if offenders else "PASS"}


def build_manifest(fault):
    with TemporaryDirectory(prefix="19.0-manifest-", dir=CACHE) as output:
        subprocess.run(["node", "--input-type=module", "-e", g1_fixtures.MANIFEST_BUILD,
                        output, "bad" if fault else "good"], cwd=ROOT / "site", check=True)
        return manifest_check(Path(output) / ".vite/manifest.json")


async def sample(browser, url, profile, *, fixture=None, v17=False):
    speed, latency, cpu, width, height, dpr = PROFILES[profile]
    context = await browser.new_context(viewport={"width": width, "height": height},
                                        device_scale_factor=dpr, is_mobile=dpr == 3,
                                        has_touch=dpr == 3, service_workers="block")
    try:
        page = await context.new_page()
        client = await context.new_cdp_session(page)
        await client.send("Network.enable")
        await client.send("Network.setCacheDisabled", {"cacheDisabled": True})
        await client.send("Network.emulateNetworkConditions", {
            "offline": False, "latency": latency,
            "downloadThroughput": speed * 1_000_000 / 8, "uploadThroughput": -1,
        })
        await client.send("Emulation.setCPUThrottlingRate", {"rate": cpu})
        await page.add_init_script(f"({INIT})({json.dumps(dict(v17=v17, windowMs=WINDOW_MS))})")
        if fixture is not None:
            await g1_fixtures.install(page, fixture)
            url = url.split("#", 1)[0].rstrip("/") + "/__g1__/index.html"
        response = await page.goto(url, wait_until="commit", timeout=20_000)
        if response is None or not response.ok:
            raise ValueError(f"Navigation did not return success for {url}")
        required = [key for key, limit in zip(KEYS[:4], LIMITS[profile]) if limit is not None]
        deadline = 6000 if profile == "NET-A" else 11500
        await page.wait_for_function(
            "({required, end, deadline}) => performance.now() >= end && window.__g1 && "
            "(required.every(key => window.__g1[key] !== null) || performance.now() >= deadline)",
            arg={"required": required, "end": WINDOW_MS + 400, "deadline": deadline}, timeout=17_000)
        return await page.evaluate("""() => ({...window.__g1,
          resources: performance.getEntriesByType('resource').map(
            ({name, initiatorType, transferSize, encodedBodySize}) =>
            ({name, initiatorType, transferSize, encodedBodySize}))})""")
    finally:
        await context.close()


def summarize(rows, profile):
    report = {}
    for key, limit in zip(KEYS, LIMITS[profile]):
        values = [row[key] for row in rows]
        known = [value for value in values if value is not None]
        report[key] = {"median": median(known) if len(known) == len(values) else None,
                       "min": min(known, default=None), "max": max(known, default=None),
                       "limit": limit, "samples": values}
    return report


def timing_calibration(good, bad):
    calibrated = {}
    for key, limit in zip(KEYS, LIMITS["NET-A"]):
        medians = [run[key]["median"] for run in good]
        stable = all(x is not None and x <= limit for x in medians) and abs(medians[0] - medians[1]) <= limit * .1
        fault = bad.get(key)
        rejected = fault is None or (
            fault["median"] is not None and fault["median"] > limit and (
                fault["median"] >= g1_fixtures.POSTER_DELAY_MS if key == "posterMs"
                else all(x is not None and fault["median"] >= x + 1 for x in medians)))
        calibrated[key] = {"good": [run[key] for run in good], "bad": fault,
                           "badVerdict": ("FAIL" if rejected else "PASS") if fault else None,
                           "verdict": "PASS" if stable and rejected else "FAIL"}
    return calibrated


async def measure_g2(browser, args):
    """Compare returning to the same realm against its first completed mount."""
    fixture = ROOT / "tools/v18_calibration/g2_leak_fixture.mjs"
    url = args.url.rstrip("/") + "/?v18=1&debug=1&grade=cinema"
    ready = "(id) => window.__v18Debug?.realmHost().state==='LIVE_IDLE' && window.__v18Debug.realmHost().realm===id"
    async def batch(bad):
        page = await browser.new_page(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        try:
            await page.add_init_script(path=fixture)
            await page.goto(url)
            await page.wait_for_function(ready, arg="study")
            cdp = await page.context.new_cdp_session(page)
            document = (await cdp.send("Runtime.evaluate", {"expression":"document"}))["result"]["objectId"]
            baseline, samples, violations = {}, [], []
            async def read(realm):
                observed = await page.evaluate("""() => new Promise(resolve => requestAnimationFrame(()=>resolve({
                  ...window.__v18Debug.resources(),native:window.__g2Fixture.read()
                })))""")
                listeners = await cdp.send("DOMDebugger.getEventListeners", {"objectId": document})
                native = observed["native"]
                counts = {**observed["memory"], "nativeTextures":native["textures"], "bitmaps":native["bitmaps"],
                          "urls":native["urls"], "programs":observed["programs"], "listeners":len(listeners["listeners"])}
                first = baseline.setdefault(realm,counts)
                differences = {k:v-first[k] for k,v in counts.items() if v!=first[k]}
                old = observed["released"][-1] if observed["released"] else None
                if (differences or native["contexts"]!=1 or native["dirty"] or native["preserved"]
                        or observed["stills"] or native["zeroed"]!=len(observed["released"])
                        or (old and (old["counts"] or not old["cover"]))):
                    violations.append({"realm":realm,"differences":differences,"old":old,"native":native})
                samples.append({"realm":realm,"counts":counts,"stills":observed["stills"],
                                "native":native,"old":old,"render":observed["render"]})
            await read("study")
            for index in range(1 if bad else 10):
                for realm in ("conservatory","archive","study"):
                    if bad and realm=="study":
                        await page.evaluate("window.__g2Fixture.arm()")
                    await page.locator(f'[data-focus-key="{realm}"]').evaluate("el=>el.click()")
                    await page.wait_for_function(ready,arg=realm)
                    await read(realm)
            return {"verdict":"FAIL" if violations else "PASS","baseline":baseline,"samples":samples,
                    "violations":violations}
        finally:
            await page.context.close()
    good=[await batch(False) for _ in range(2)]
    bad=await batch(True)
    caught=any(row["differences"].get("nativeTextures")==1 and row["native"]["leaked"]==1
               for row in bad["violations"])
    passing=all(row["verdict"]=="PASS" for row in good) and caught
    return {"stage":"19.1b","browserVersion":browser.version,"good":good,"bad":bad,
            "calibration":{"G2":{"good":[len(row["violations"]) for row in good],
                                 "bad":len(bad["violations"]),"badVerdict":bad["verdict"],
                                 "verdict":"PASS" if passing else "FAIL"}}}


async def measure(args):
    from playwright.async_api import async_playwright

    async with async_playwright() as playwright:
        options = {"executable_path": args.chromium_executable} if args.chromium_executable else {}
        if not options and not Path(playwright.chromium.executable_path).is_file() and os.name == "nt":
            options["channel"] = "msedge"
        flags = ["--disable-breakpad", "--disable-crash-reporter"]
        if args.calibrate != "g3,g4":
            flags += ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
        browser = await playwright.chromium.launch(args=flags, **options)
        try:
            if args.calibrate == "g3,g4":
                from v18_calibration import g34
                return await g34.measure(browser,args.url)
            if args.calibrate == "g2":
                return await measure_g2(browser,args)

            async def batch(profile, **kwargs):
                raw = [await sample(browser, args.url, profile, **kwargs) for _ in range(SAMPLES)]
                return {"summary": summarize(raw, profile), "runs": raw}

            result = {"browserVersion": browser.version, "profiles": PROFILES,
                      "firstScreenObservationMs": WINDOW_MS, "stage": args.stage}
            if args.calibrate:
                good = [await batch("NET-A", fixture="good") for _ in range(2)]
                poster = await batch("NET-A", fixture="poster")
                long = await batch("NET-A", fixture="long")
                result["fixtures"] = {"good": good, "poster": poster, "long": long}
                result["calibration"] = timing_calibration(
                    [run["summary"] for run in good],
                    {"posterMs": poster["summary"]["posterMs"], "longTasks": long["summary"]["longTasks"]})
                clean = [build_manifest(False) for _ in range(2)]
                bad = build_manifest(True)
                result["calibration"]["manifest"] = {
                    "good": clean, "bad": bad, "badVerdict": bad["verdict"],
                    "verdict": "PASS" if all(run["verdict"] == "PASS" for run in clean)
                    and bad["verdict"] == "FAIL" else "FAIL"}
            result["v17Baseline" if args.stage == "19.0" else "g1"] = {
                profile: await batch(profile, v17=args.stage == "19.0") for profile in PROFILES}
            return result
        finally:
            await browser.close()


RIG = None  # set from --out in rig_main(); never a stage folder


def rig_main(args):
    """19.4a rig: `g5` runs the checker self-proof; `rig` folds the fault-injection, stress and G5 results
    already on disk into the 19.4a calibration table (Chromium 30/30 is the verdict, WebKit stays a separate signal)."""
    global RIG
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import v18_rig
    RIG = v18_rig.out_root(args.out)  # C5: explicit destination; metrics/ and g5/ are read and written below it
    from v18_calibration import g5_fixtures
    g5 = g5_fixtures.self_proof(RIG / "g5")
    (RIG / "g5").mkdir(parents=True, exist_ok=True)
    (RIG / "g5/g5.json").write_text(json.dumps(g5, ensure_ascii=False, indent=1), encoding="utf-8")
    if args.calibrate == "g5":
        print(json.dumps({"g5": g5["verdict"], "bad": g5["badVerdict"]}))
        return int(g5["verdict"] != "PASS")
    metrics = RIG / "metrics"
    fault = json.loads(((metrics / "fault-injection.json") if (metrics / "fault-injection.json").is_file() else (metrics / "fault-injection-run1.json")).read_text("utf-8"))
    def stress(engine, tag):
        path = metrics / f"stress-{engine}-{tag}.json"
        return json.loads(path.read_text("utf-8")) if path.is_file() else None

    first = {e: stress(e, "run1") for e in ("chromium", "webkit")}
    final = {e: stress(e, "run2") or first[e] for e in ("chromium", "webkit")}  # run2 = the shipped build; run1 stays on record
    chromium = final["chromium"]
    fault_file = "fault-injection.json" if (metrics / "fault-injection.json").is_file() else "fault-injection-run1.json"
    calibration = {
        "g5": {"verdict": g5["verdict"], "badVerdict": g5["badVerdict"], "samples": g5["samples"]},
        # Only the fault script's own judge counts (triggered + fallback held); a summary without it is not a pass.
        "faultInjection": {"verdict": fault["summary"].get("verdict")
                           if fault["summary"].get("stage") == "19.4a" and "applicable" in fault["summary"] else "FAIL",
                           "display": fault["summary"].get("display", "旧汇总，未按 triggerSeen 严格重判"),
                           "applicablePassed": fault["summary"].get("applicablePassed"), "applicable": fault["summary"].get("applicable"),
                           "classesPassed": fault["summary"].get("classesPassed"), "classesTotal": fault["summary"].get("classesTotal"),
                           "classStatus": fault["summary"].get("classStatus"), "notApplicable": fault["summary"].get("notApplicable"),
                           "notTriggered": fault["summary"].get("notTriggered"), "source": "metrics/" + fault_file},
        "stress": {"verdict": "PASS" if chromium and chromium["summary"]["passed"] == 30 and chromium["summary"]["rounds"] == 30
                   and (chromium.get("dwell") or {}).get("ok") else "FAIL",
                   "chromium": chromium and chromium["summary"],
                   "chromiumFirstRun": first["chromium"] and first["chromium"]["summary"],
                   "webkitSignalOnly": final["webkit"] and final["webkit"]["summary"],
                   "webkitFirstRun": first["webkit"] and first["webkit"]["summary"],
                   # failed rounds of the shipped-build first run, re-run with the full soak, then any round that failed there
                   "webkitFailedRoundsRerun": [{"tag": tag, **d["summary"], "dwell": {k: (d.get("dwell") or {}).get(k) for k in ("ok", "minutes", "spanSec", "states")}}
                                               for tag in ("rerun2-dwell", "rerun3-r25") for d in [stress("webkit", tag)] if d],
                   "source": "metrics/stress-*-run1.json (first) and run2.json (shipped build)"},
    }
    target = RIG / "metrics.json"
    document = json.loads(target.read_text("utf-8")) if target.is_file() else {"stage": "19.4a"}
    document["calibration"] = calibration
    target.write_text(json.dumps(document, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({key: row["verdict"] for key, row in calibration.items()}))
    return int(any(row["verdict"] != "PASS" for row in calibration.values()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", default="19.0")
    parser.add_argument("--calibrate", choices=["g1","g2","g3,g4","g5","rig"])
    parser.add_argument("--url", default="http://127.0.0.1:4285/")
    parser.add_argument("--chromium-executable")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    url = urlsplit(args.url)
    if url.scheme != "http" or url.hostname not in {"127.0.0.1", "::1", "localhost"}:
        parser.error("--url must be a loopback HTTP production preview.")
    CACHE.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", str(CACHE.parent / "playwright"))
    for key in ("TMP", "TEMP", "TMPDIR"):
        os.environ[key] = str(CACHE)
    if args.calibrate in ("g5", "rig"):
        return rig_main(args)
    result = asyncio.run(measure(args))
    if not args.out:
        parser.error("--out is required: pass the result file explicitly (no stage folder is assumed)")
    output = args.out
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    verdicts = {key: row["verdict"] for key, row in result.get("calibration", {}).items()}
    print(json.dumps({"receipt": str(output), "calibration": verdicts}))
    return int("FAIL" in verdicts.values())


if __name__ == "__main__":
    raise SystemExit(main())
