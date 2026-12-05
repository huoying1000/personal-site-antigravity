"""Compare two loopback production builds. Stage 11.1 calibrates on V16."""
import argparse
from datetime import datetime
from functools import partial
from hashlib import sha1
from io import BytesIO
import json
from pathlib import Path
import re
from statistics import fmean, pvariance
import subprocess

from PIL import Image, ImageChops, ImageDraw, ImageStat
from playwright.sync_api import sync_playwright

from site_audit import Audit, launch, local_url
from site_audit_routes import FAULTS, ROUTES, layout
from site_audit_visual import VIEWPORTS

ROOT = Path(__file__).resolve().parents[1]
CLOCKS = dict(dawn="05:30", noon="12:00", afternoon="15:30", dusk="17:45", night="22:00")
SCENES = {
    "home": ("", ".desk-frame canvas", ".desk-frame[data-mode=ready] canvas"),
    "room": ("spaces", ".room-canvas", '.room-stage[data-status="ready"] canvas'),
    "map": ("story=P110", ".map-canvas", '[data-map-status="ready"] .map-canvas'),
    "reader": ("story=P110", ".reader-panel", ".reader-panel[data-story-id=P110] #reader-body"),
}
PROTECTED = {"content.json", "content-pieces.json", "public-content.json", "a31-public-ties.json"}
READER_MASK = ".reader-panel *, .reader-panel {color:transparent!important;text-shadow:none!important;caret-color:transparent!important}"
GATE_SCENES = {"11": {"home"}, "12": {"home"}, "13": {"reader"},
               "14": {"room"}, "15": {"map"}, "16": {"home", "room", "map", "reader"}}


def band(value):
    if value < .12:
        return "FAIL_TOO_TIMID"
    if value < .18:
        return "WARN_TOO_CONSERVATIVE"
    return "PASS"


def percentiles(image):
    hist = image.convert("L").histogram()
    thresholds = [image.width * image.height * p for p in (.10, .50, .95)]
    values = []
    cumulative = 0
    for value, count in enumerate(hist):
        cumulative += count
        while thresholds and cumulative >= thresholds[0]:
            values.append(value)
            thresholds.pop(0)
    return dict(zip(("p10", "p50", "p95"), values))


def structure_delta(left, right):
    width = min(320, left.width)
    height = max(8, round(width * left.height / left.width))
    images = [im.convert("L").resize((width, height), Image.Resampling.BOX) for im in (left, right)]
    scores = []
    for y in range(0, height, 8):
        for x in range(0, width, 8):
            box = (x, y, min(width, x + 8), min(height, y + 8))
            a, b = [im.crop(box).tobytes() for im in images]
            u, v = fmean(a), fmean(b)
            cov = fmean((j - u) * (k - v) for j, k in zip(a, b))
            c1, c2 = (2.55 ** 2, 7.65 ** 2)
            scores.append((2*u*v + c1)*(2*cov + c2) /
                          ((u*u + v*v + c1)*(pvariance(a, u) + pvariance(b, v) + c2)))
    return 1 - max(0, fmean(scores))


def delta(left, right):
    if left.size != right.size:
        raise ValueError("Comparison requires the same native pixel dimensions")
    mad = fmean(ImageStat.Stat(ImageChops.difference(left, right)).mean) / 255
    ha, hb = [im.convert("L").histogram() for im in (left, right)]
    running = 0
    emd = 0
    for a, b in zip(ha, hb):
        running += a - b
        emd += abs(running)
    return {"rgbMad": mad, "luminanceEmd": emd / (255 * left.width * left.height),
            "oneMinusSsim": structure_delta(left, right) if mad else 0}


def relative_box(image, x0, y0, x1, y1):
    return (round(x0*image.width), round(y0*image.height), round(x1*image.width), round(y1*image.height))


def contrast(image):
    paper = percentiles(image.crop(relative_box(image, .49, .48, .82, .68)))
    edge = percentiles(image.crop(relative_box(image, .015, .26, .15, .88)))
    scene = percentiles(image)
    return {"paperP95": paper["p95"], "edgeP10": edge["p10"], "scene": scene,
            "ratio": paper["p95"] / max(edge["p10"], 8)}


def native_frame(page, path, viewport, style=None):
    options = {"animations": "disabled", "scale": "device", "timeout": 60000}
    if path:
        options["path"] = str(path)
    if style:
        options["style"] = style
    with Image.open(BytesIO(page.screenshot(**options))) as data:
        frame = data.convert("RGB")
    if frame.size != viewport:
        raise ValueError(f"Unexpected frame size {frame.size}")
    return frame


def capture(audit, url, scene, clock, width, path):
    height, dpr = VIEWPORTS[width]
    fragment, roi_selector, ready = SCENES[scene]
    init = "localStorage.setItem('v11:lighting-mode:1','auto')"
    with audit.page(width, base=url, init=init) as page:
        with_timezone = page.context.new_cdp_session(page)
        with_timezone.send("Emulation.setTimezoneOverride", {"timezoneId": "Asia/Shanghai"})
        page.clock.set_fixed_time(datetime.fromisoformat(f"2026-06-15T{CLOCKS[clock]}:00+08:00"))
        audio = []
        page.on("request", lambda req: audio.append(req.url) if req.resource_type == "media"
                or re.search(r"\.(?:wav|mp3|ogg|flac)(?:[?#]|$)", req.url, re.I) else None)
        audit.goto(page, fragment, base=url)
        if scene == "room" and page.locator(".room-launch").is_visible():
            page.locator(".room-launch").click()
        if scene == "map":
            page.locator(".story-map-link").click()
        node = page.locator(ready).first
        node.wait_for(state="visible", timeout=60000)
        if scene == "home":
            page.wait_for_function("""() => {
              const frame = document.querySelector('.desk-frame');
              const canvas = frame?.querySelector('canvas');
              return canvas?.width > 0 && +getComputedStyle(canvas).opacity >= .999 &&
                (!frame.querySelector('picture') || getComputedStyle(frame.querySelector('picture')).visibility === 'hidden'
                  || +getComputedStyle(frame.querySelector('picture')).opacity === 0);
            }""", timeout=60000)
            page.locator(f'.desk-frame[data-poster-minute="{int(CLOCKS[clock][:2])*60+int(CLOCKS[clock][3:])}"]').wait_for()
        page.evaluate("document.fonts.ready")
        roi = page.locator(roi_selector).first
        roi.scroll_into_view_if_needed()
        details = roi.evaluate("""el => {
          const canvas = el instanceof HTMLCanvasElement ? el : el.querySelector('canvas');
          const metrics = canvas ? {...canvas.parentElement.dataset,...canvas.dataset} : {};
          return {cssWidth:el.getBoundingClientRect().width,cssHeight:el.getBoundingClientRect().height,
            canvas:canvas ? [canvas.width,canvas.height] : null,
            stats:Object.fromEntries(Object.entries(metrics).filter(([key]) =>
              /calls|triangles|geometries|textures/i.test(key))),
            readyMs:performance.now(),overflowX:Math.max(0,document.documentElement.scrollWidth-innerWidth),
            clock:String(new Date().getHours()).padStart(2,'0')+':'+String(new Date().getMinutes()).padStart(2,'0')};
        }""")
        details.update(heightVh=details["cssHeight"] / height * 100, firstVisitAudioRequests=len(audio))
        if details["clock"] != CLOCKS[clock] or details["overflowX"]:
            raise ValueError(f"Clock or horizontal overflow mismatch: {details}")
        box = roi.bounding_box()
        bounds = (max(0, round(box["x"]*dpr)), max(0, round(box["y"]*dpr)),
                  min(width*dpr,round((box["x"]+box["width"])*dpr)),
                  min(height*dpr,round((box["y"]+box["height"])*dpr)))
        size = (width*dpr,height*dpr)
        raw = native_frame(page, path, size)
        metric = native_frame(page, None, size, READER_MASK) if scene == "reader" else raw
        return raw, metric, bounds, details


def montage(left, right, path, label):
    left.thumbnail((900, 900))
    right.thumbnail((900, 900))
    result = Image.new("RGB", (left.width + right.width, max(left.height, right.height) + 55), "#261d18")
    result.paste(left,(0,55))
    result.paste(right,(left.width,55))
    draw = ImageDraw.Draw(result)
    draw.text((12,8), "V16 baseline", fill="white")
    draw.text((left.width + 12,8), "Candidate", fill="white")
    draw.text((12,30), label, fill="#ecdba5")
    result.save(path)


def verify_public():
    def protected(path):
        return path.startswith("site/") and (Path(path).name in PROTECTED
                or path.startswith("site/public/people/") and path.endswith(".json"))

    tree = subprocess.check_output(["git","ls-tree","-rz","origin/main","--","site"],cwd=ROOT)
    expected = {}
    for row in tree.decode("utf8").split("\0"):
        if row:
            meta, path = row.split("\t",1)
            if protected(path):
                expected[path] = meta.split()[2]
    paths = set(path.relative_to(ROOT).as_posix() for path in (ROOT/"site"/"src").rglob("*.json")
                if protected(path.relative_to(ROOT).as_posix()))
    paths.update(path.relative_to(ROOT).as_posix() for path in (ROOT/"site"/"public").rglob("*.json")
                 if protected(path.relative_to(ROOT).as_posix()))
    different = set(expected) ^ paths
    for name in expected.keys() & paths:
        data = (ROOT/name).read_bytes()
        if sha1(f"blob {len(data)}\0".encode("ascii") + data).hexdigest() != expected[name]:
            different.add(name)
    people = sum(name.startswith("site/public/people/") for name in expected)
    return {"people":people,"protected":len(expected),"different":sorted(different),
            "pass":people == 156 and not different and PROTECTED <= {Path(p).name for p in expected}}


def pointer(audit, url, out, reduced):
    with audit.page(1440, base=url, reduced=reduced,
                    init="localStorage.setItem('v11:lighting-mode:1','day')") as page:
        audit.goto(page, base=url)
        home = page.locator(".desk-frame[data-mode=poster]") if reduced else page.locator(".desk-frame[data-mode=ready]")
        home.wait_for(timeout=60000)
        if reduced:
            page.locator("[data-v17-poster]").evaluate_all("""async images => {
                await Promise.all(images.map(image => image.decode()));
                await new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)));
            }""")
        box = home.bounding_box()
        values = []
        clock = page.locator(".desk-frame")
        for x,y in ((.20,.25),(.20,.25),(.80,.75)):
            page.mouse.move(box["x"]+x*box["width"],box["y"]+y*box["height"],steps=18)
            page.wait_for_timeout(700)
            values.append(clock.screenshot(scale="device",animations="disabled"))
        tag = "reduced" if reduced else "motion"
        frames = [Image.open(BytesIO(data)).convert("RGB") for data in values]
        frames[0].save(out/f"parallax_{tag}_before.png")
        frames[1].save(out/f"parallax_{tag}_stationary.png")
        frames[2].save(out/f"parallax_{tag}_after.png")
        base = fmean(ImageStat.Stat(ImageChops.difference(frames[0],frames[1])).mean) / 255
        motion = fmean(ImageStat.Stat(ImageChops.difference(frames[1],frames[2])).mean) / 255
        montage(frames[1], frames[2], out/f"parallax_{tag}_comparison.png",
                f"RGB MAD {motion:.6f}; idle noise {base:.6f}")
        return {"idleMad":base,"pointerMad":motion,"parallaxDelta":max(0,motion-base)}


def route_checks(audit, results):
    for key, check in [*ROUTES.items(), *FAULTS.items(), *(
            (f"layout-{w}",partial(layout,width=w)) for w in VIEWPORTS)]:
        audit.current = key
        detail = {}
        try:
            check(audit, detail)
            results[key] = {"status":"PASS","detail":detail}
        except Exception as exc:
            results[key] = {"status":"FAIL","error":str(exc)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage",required=True)
    for side in ("baseline","candidate"):
        parser.add_argument(f"--{side}-url",required=True,type=local_url)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--routes",action="store_true")
    parser.add_argument("--check-parallax",action="store_true")
    parser.add_argument("--strict-delta",action="store_true")
    parser.add_argument("--build-log",type=Path)
    parser.add_argument("--chromium-executable",type=Path)
    args = parser.parse_args()
    args.url = args.candidate_url
    args.out.mkdir(parents=True,exist_ok=True)
    audit = Audit(args)
    report = audit.report
    report.update(stage=args.stage,calibration=args.stage=="11.1" and not args.strict_delta,
                  captures={}, routes={}, visualThresholds={"V01":.25 if args.stage in {"14.4","15.4","15.7"} else .18,"V02":4.5,"V03":{"room":65,"map":62}})
    cases = [("home",width,clock) for width in VIEWPORTS for clock in CLOCKS]
    cases += [(scene,1440,clock) for scene in ("room","map","reader") for clock in ("afternoon","night")]
    issues = []
    with sync_playwright() as p:
        audit.browser, engine = launch(p.chromium,args.chromium_executable)
        report.update(browser=audit.browser.version,chromium=Path(engine).name)
        try:
            for scene,width,clock in cases:
                label = f"{scene}_{width}_{clock}"
                audit.current = label
                try:
                    a, am, ab, at = capture(audit,args.baseline_url,scene,clock,width,args.out/f"{label}_v16.png")
                    b, bm, bb, bt = capture(audit,args.candidate_url,scene,clock,width,args.out/f"{label}_candidate.png")
                    roi = tuple(min(i,j) if n<2 else max(i,j) for n,(i,j) in enumerate(zip(ab,bb)))
                    x,y = am.crop(roi),bm.crop(roi)
                    whole, region = delta(a,b),delta(x,y)
                    row = {"full":whole,"main":region,"roiDevicePx":roi,"baseline":at,"candidate":bt,
                           "V01":band(region["oneMinusSsim"]),"V02":{"baseline":contrast(x),"candidate":contrast(y)}}
                    report["captures"][label] = row
                    montage(a,b,args.out/f"compare_{label}.png",
                            f"{label} | 1-SSIM {region['oneMinusSsim']:.2%} | contrast {row['V02']['candidate']['ratio']:.2f}:1")
                    print(label,row["V01"],flush=True)
                    if bt["firstVisitAudioRequests"] or at["firstVisitAudioRequests"]:
                        issues.append(label+" autoplay")
                except Exception as exc:
                    print(label, "ERROR", str(exc).splitlines()[0], flush=True)
                    issues.append(label+" "+str(exc))
            if args.check_parallax:
                try:
                    audit.current = "parallax"
                    report["V05"] = {tag:pointer(audit,args.candidate_url,args.out,value)
                                     for tag,value in (("active",False),("reduced",True))}
                except Exception as exc:
                    issues.append("parallax "+str(exc))
            if args.routes:
                route_checks(audit,report["routes"])
        finally:
            audit.browser.close()

    report["V07"] = verify_public()
    assets = ROOT/"site"/"dist"/"assets"
    js = list(assets.glob("*.js"))
    config = (ROOT/"site"/"vite.config.js").read_text(encoding="utf8")
    warnings = None if not args.build_log else len(re.findall(r"larger than\s+500\s*kB|chunk.{0,80}>\s*500\s*kB",
                  args.build_log.read_text(encoding="utf-8-sig"),re.I))
    report["V07"].update(maxJsBytes=max((item.stat().st_size for item in js),default=None),
                         buildWarnings=warnings,relativeBase=bool(re.search(r"""\bbase:\s*['"]\./['"]""",config)))
    if not report["V07"]["pass"] or not report["V07"]["relativeBase"] or not js or warnings or report["V07"]["maxJsBytes"]>500000:
        issues.append("V07")
    issues.extend(k for k in ("errors","warnings","pageErrors","externalRequestLog") if report[k])
    issues.extend(key for key,item in report["routes"].items() if item["status"]!="PASS")
    gate_scenes = GATE_SCENES.get(args.stage.split(".")[0], set(SCENES))
    report["strictGateScenes"] = sorted(gate_scenes)
    for name,item in report["captures"].items():
        scene,width,clock = name.split("_")
        if args.strict_delta and scene in gate_scenes and width=="1440" and clock in {"afternoon","night"}:
            if item["main"]["oneMinusSsim"]<report["visualThresholds"]["V01"]:
                issues.append(name+" V01")
            if (scene=="home" or (scene,args.stage) in {("room","14.4"),("map","15.4")}) and clock=="night" and item["V02"]["candidate"]["ratio"]<report["visualThresholds"]["V02"]:
                issues.append(name+" V02")
            if scene in {"room","map"} and item["candidate"]["heightVh"]<report["visualThresholds"]["V03"][scene]:
                issues.append(name+" V03")
    if args.strict_delta and args.check_parallax and "V05" in report:
        if report["V05"]["active"]["parallaxDelta"]<=0 or report["V05"]["reduced"]["pointerMad"]!=0:
            issues.append("V05")

    report.update(issues=issues,verdict="FIX" if issues else "PASS")
    (args.out/"v17_audit_report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    lines = [f"# V17 {args.stage}，{report['verdict']}", "",
             f"Chrome {report['browser']}，{len(report['captures'])}/{len(cases)} 组原图，{len(report['routes'])} 项路线与故障检查。",
             "", "11.1 的 V16 自对比是量尺校准。后续使用 --strict-delta 按阈值作判定。",
             "", "| 画面 | 主画面 1−SSIM | 暗亮比 | 判定 |", "|---|---:|---:|---|"]
    for label,item in report["captures"].items():
        lines.append(f"| {label} | {item['main']['oneMinusSsim']:.2%} | {item['V02']['candidate']['ratio']:.2f}:1 | {item['V01']} |")
    lines += ["", *("- "+issue for issue in issues)]
    (args.out/"v17_audit_summary.md").write_text("\n".join(lines)+"\n",encoding="utf8")
    print(report["verdict"],flush=True)
    return bool(issues)


if __name__ == "__main__":
    raise SystemExit(main())
