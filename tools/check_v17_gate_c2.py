"""Record Gate C-2 gallery frames, pixel measurements and Edge interactions."""
import argparse
from contextlib import ExitStack
from datetime import datetime
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace
import json
import re

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

from blender.check_v17_assets import serve
from check_v17_gate_c import clock, open_target, back, resource_cycles
from check_v17_room_camera import enter, idle
from check_v17_room_stage import ROOT, measure, select_room_light
from site_audit import Audit, launch, local_url
from v17_visual_audit import contrast

PERIODS = {
    "predawn": ("黎明", "05:15", "151b24"), "morning": ("清晨", "07:30", "cfd5d9"),
    "noon": ("正午", "12:00", "d5cec1"), "day": ("下午", "15:30", "cfc4b3"),
    "dusk": ("黄昏", "18:15", "1d1410"), "night": ("晚上", "21:30", "0d0907"),
    "late_night": ("凌晨", "01:30", "090706"),
}
DARK = ("predawn", "dusk", "night", "late_night")
CASES = [
    ("01_1440_afternoon", 1440, "day", None),
    ("02_1440_night", 1440, "night", None),
    ("03_1440_drawer_night", 1440, "night", "make"),
    ("04_1440_board_night", 1440, "night", "together"),
    ("05_390_night", 390, "night", None),
]
OUT = ROOT / "交付/V17_视觉验收/GateC2"
RAW = OUT / "14.7-raw"

HEADER = """.spaces-head :is(.spaces-back,.spaces-home,.spaces-search,.sound-trigger,
    .room-hours-trigger,.room-hours-label,[data-light-option]), .room-hotspots button,
    .room-tools button"""
POPUP = ".room-hours :is(.room-hours-trigger,[data-light-option])"
FOLIO = """.room-paper-drawer :is(.spaces-space-head p,.space-card-title,.space-card-body,
    .space-card-meta,.space-card-tag,.thought-body,.now-anon p,.map-launch,.relation-stats span,
    .first-visit-card p,.first-visit-card strong)"""


def fixed_time(page, time):
    cdp = page.context.new_cdp_session(page)
    cdp.send("Emulation.setTimezoneOverride", {"timezoneId": "Asia/Shanghai"})
    cdp.detach()
    page.clock.set_fixed_time(datetime.fromisoformat(f"2026-06-15T{time}:00+08:00"))


def top(page):
    page.mouse.move(2, 2)
    page.locator(".spaces-overlay").evaluate("e=>e.scrollTop=0")
    page.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")


def frame(page, path):
    page.evaluate("document.fonts.ready")
    page.screenshot(path=path, scale="device", animations="disabled", timeout=60000)


def state(page, canvas):
    keys = ["roomEye", "roomFocus", "roomDrawer", "roomCloth", "boardAngle", "calendarAngle",
            "notebookAngle", "smallDrawer", "lightTime", "roomRenderer"]
    return {
        **canvas.evaluate("(c,keys)=>Object.fromEntries(keys.map(k=>[k,c.dataset[k]??null]))", keys),
        "canvasCss": canvas.bounding_box(),
        "canvasBuffer": canvas.evaluate("c=>[c.width,c.height]"),
        "viewportCss": page.viewport_size,
        "dpr": page.evaluate("devicePixelRatio"),
    }


def font(size):
    return ImageFont.truetype("msyh.ttc", size)


def pair(case, title, out):
    images = []
    for variant in ("C", "C2"):
        with Image.open(RAW / f"{case}-{variant}.png") as source:
            image = source.convert("RGB")
        image.thumbnail((920, 920))
        images.append(image)
    w, h = images[0].size
    canvas = Image.new("RGB", (2 * w + 10, h + 36), "#28211b")
    draw = ImageDraw.Draw(canvas)
    for i, (label, image) in enumerate(zip(("Gate C · 14.4", "Gate C-2 · 14.7"), images)):
        x = i * (w + 10)
        canvas.paste(image, (x, 36))
        draw.text((x + 9, 7), f"{label}    {title}", font=font(16), fill="#f2eadc")
    canvas.save(out / f"{case}.jpg", quality=92, subsampling=0)


def compare_frames(audit, previous, out):
    results = {}
    for name, width, period, target in CASES:
        results[name] = {}
        for variant, base in (("C", previous), ("C2", audit.args.url)):
            audit.current = f"{name}-{variant}"
            with audit.page(width, base=base) as page:
                fixed_time(page, PERIODS[period][1])
                canvas = enter(audit, page, base=base)
                clock(page, period)
                if target:
                    open_target(page, target)
                    idle(page, canvas)
                top(page)
                results[name][variant] = state(page, canvas)
                frame(page, RAW / f"{name}-{variant}.png")
        old, new = (results[name][variant] for variant in ("C", "C2"))
        for key in ("roomEye", "roomFocus", "roomDrawer", "roomCloth", "boardAngle", "lightTime",
                    "canvasBuffer", "viewportCss", "dpr"):
            assert old[key] == new[key], (name, key, old[key], new[key])
        pair(name, f"{width} × {new['viewportCss']['height']}  ·  {PERIODS[period][1]}", out)
        print(name, "same pose", flush=True)
    return results


def seven_clocks(audit, out):
    data, tiles = {}, []
    for width in (1440, 390):
        audit.current = f"seven-clocks-{width}"
        with audit.page(width) as page:
            fixed_time(page, "15:30")
            canvas = enter(audit, page)
            for period, (label, time, edge) in PERIODS.items():
                clock(page, period)
                idle(page, canvas)
                top(page)
                row = state(page, canvas)
                image = Image.open(BytesIO(canvas.screenshot(scale="device"))).convert("RGB")
                w, h = image.size
                xy = int(w * .02), int(h * .15)
                actual = image.getpixel(xy)
                expected = tuple(bytes.fromhex(edge))
                assert max(abs(a - b) for a, b in zip(actual, expected)) <= 2, (width, period, actual)
                beam, dust = canvas.evaluate("c=>[+c.dataset.beam,+c.dataset.dust]")
                row.update(edgePixel=xy, edgeRGB=actual, edgeExpectedRGB=expected, beam=beam, dust=dust)
                row["pictureContrast"] = contrast(image)
                if width == 1440:
                    image.save(RAW / f"clock-{period}.png")
                    image.thumbnail((480, 240))
                    tiles.append((time, label, image))
                    if period in ("night", "late_night"):
                        assert row["pictureContrast"]["ratio"] >= 5.5, row
                data[f"{width}-{period}"] = row
            fixed_time(page, "18:05")
            clock(page, "auto")
            idle(page, canvas)
            light = json.loads(canvas.get_attribute("data-light-applied"))
            assert (light["from"], light["to"]) == ("afternoon", "dusk") and abs(light["weight"] - .5) < .001
            data[f"{width}-auto"] = light
    grid = Image.new("RGB", (2000, 589), "#28211b")
    draw = ImageDraw.Draw(grid)
    for i, (time, label, image) in enumerate(tiles):
        x, y = (i % 4) * 498 + 10, (i // 4) * 290 + 9
        grid.paste(image, (x, y + 26))
        draw.text((x, y), f"{label}  {time}", font=font(19), fill="#f2eadc")
    grid.save(out / "00_room_seven_clocks.png")
    return data


def luma(rgb):
    parts = [v / 255 for v in rgb]
    linear = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in parts]
    return sum(v * w for v, w in zip(linear, (.2126, .7152, .0722)))


def ratio(fg, bg):
    low, high = sorted((luma(fg), luma(bg)))
    return (high + .05) / (low + .05)


def text_contrast(page, selectors):
    # Preserve render, clipping and effects. Mask only the foreground of sampled glyph runs.
    rows = page.locator(selectors).evaluate_all("""els => els.flatMap((el,i) => {
      const nodes = [...el.childNodes].filter(n => n.nodeType === Node.TEXT_NODE && n.textContent.trim());
      const scroller = el.closest('.room-paper-drawer');
      const clip = scroller?.getBoundingClientRect();
      const color = getComputedStyle(el).color;
      const rects = nodes.flatMap(n => {
        const range = document.createRange();
        range.selectNodeContents(n);
        return [...range.getClientRects()].map(r => [Math.max(0,r.left,clip?.left??0),
          Math.max(0,r.top,clip?.top??0), Math.min(innerWidth,r.right,clip?.right??innerWidth),
          Math.min(innerHeight,r.bottom,clip?.bottom??innerHeight)]);
      }).filter(([x,y,right,bottom]) => right-x >= 5 && bottom-y >= 5);
      if (!rects.length) return [];
      el.dataset.gateContrast = i;
      return [{text:nodes.map(n=>n.textContent.trim()).join(' '), color, rects}];
    })""")
    try:
        masked = page.screenshot(scale="css", animations="disabled", style="""
          [data-gate-contrast] { -webkit-text-fill-color: transparent !important; text-shadow: none !important; }
        """)
    finally:
        page.locator("[data-gate-contrast]").evaluate_all("els=>els.forEach(e=>delete e.dataset.gateContrast)")
    frame = Image.open(BytesIO(masked)).convert("RGB")
    for row in rows:
        foreground = tuple(map(int, re.findall(r"\d+", row["color"])[:3]))
        points = [
            (round(x + (right - x) * u), round(y + (bottom - y) * v))
            for x, y, right, bottom in row["rects"]
            for u in (.15, .3, .5, .7, .85) for v in (.2, .5, .8)
        ]
        row["foreground"] = foreground
        row["ratio"], row["worstPointCss"], row["compositedBackground"] = min(
            (ratio(foreground, frame.getpixel(xy)), xy, frame.getpixel(xy)) for xy in points)
    return rows


def layout_and_picker(audit):
    data = {}
    for width in (1440, 390, 360):
        audit.current = f"ui-{width}"
        with audit.page(width) as page:
            fixed_time(page, "15:30")
            c = enter(audit, page)
            day = measure(page, c)
            assert day["overflow"] == 0 and day["asset"] == "v17"
            assert len({tab["y"] for tab in day["dims"]}) == (1 if width == 1440 else 2)
            if width == 1440:
                assert 70 <= day["height"] / day["viewport"] * 100 <= 74
            row = data[str(width)] = {"layout": day, "headerText": {}, "openHeaderText": {}, "folioText": {}}
            for period in PERIODS:
                clock(page, period)
                top(page)
                metrics = text_contrast(page, HEADER)
                assert any(item["text"] == "光照" for item in metrics), metrics
                assert metrics and min(sample["ratio"] for sample in metrics) >= 6.5, (width, period, metrics)
                row["headerText"][period] = metrics
            clock(page, "night")
            top(page)
            picker = page.locator(".room-hours")
            trigger = picker.locator(".room-hours-trigger")
            if trigger.is_visible():
                # Navigate from the preceding visible control using the physical keyboard.
                page.locator(".spaces-search").focus()
                page.keyboard.press("Tab")
                assert trigger.evaluate("e=>e===document.activeElement && e.matches(':focus-visible')")
                bounds, outline = trigger.evaluate("""e=>{
                  const r=e.getBoundingClientRect();
                  return [[r.left,r.top,r.width,r.height],getComputedStyle(e).outlineColor];
                }""")
                x, y, w, _ = bounds
                screen = Image.open(BytesIO(page.screenshot(scale="css"))).convert("RGB")
                ring = screen.getpixel((int(x+w/2), int(y)+1))
                ground = screen.getpixel((int(x+w/2), int(y)+5))
                expected_ring = tuple(map(int,re.findall(r"\d+",outline)))
                assert max(abs(a-b) for a,b in zip(ring,expected_ring)) <= 4 and ratio(ring,ground) >= 3
                row["pickerFocus"] = {"cssXY":[int(x+w/2),int(y)+1], "ring":ring, "background":ground,
                                      "ratio":ratio(ring,ground)}
                page.keyboard.press("Enter")
                assert picker.locator('[data-light-option=night]').evaluate("e=>e===document.activeElement")
                page.keyboard.press("ArrowRight")
                assert page.locator("html").get_attribute("data-period") == "late_night"
                page.keyboard.press("Home")
                assert picker.locator('[data-light-option=auto]').get_attribute("aria-checked") == "true"
                assert page.locator("html").get_attribute("data-period") == "afternoon"
                page.keyboard.press("End")
                assert picker.locator('[data-light-option=late_night]').get_attribute("aria-checked") == "true"
                row["popupText"] = text_contrast(page, POPUP)
                assert min(item["ratio"] for item in row["popupText"]) >= 6.5
                frame(page, RAW / f"{width}-keyboard-clock.png")
                page.keyboard.press("Escape")
                assert trigger.get_attribute("aria-expanded") == "false" and trigger.evaluate("e=>e===document.activeElement")
                trigger.tap()
                picker.locator('[data-light-option=night]').tap()
                assert trigger.get_attribute("aria-expanded") == "false"
                assert page.evaluate("localStorage.getItem('v11:lighting-mode:1')") == "night"
                c = enter(audit, page)
                assert picker.locator('[data-light-option=night]').get_attribute("aria-checked") == "true"
            else:
                active = picker.locator('[data-light-option=night]')
                picker.locator('[data-light-option=afternoon]').click()
                assert page.evaluate("localStorage.getItem('v11:lighting-mode:1')") == "day"
                c = enter(audit, page)
                assert picker.locator('[data-light-option=afternoon]').get_attribute("aria-checked") == "true"
                clock(page, "night")
                active.focus()
                page.keyboard.press("ArrowRight")
                assert picker.locator('[data-light-option=late_night]').evaluate("e=>e===document.activeElement")
            if trigger.is_visible():
                trigger.click()
            dimensions = page.locator(HEADER).evaluate_all("""els => els.filter(e=>e.matches('button') && e.getClientRects().length)
              .map(e=>[e.textContent.trim(),e.getBoundingClientRect().width,e.getBoundingClientRect().height])""")
            assert all(w >= 44 and h >= 44 for _, w, h in dimensions), dimensions
            row["targetsCssPx"] = dimensions
            if trigger.is_visible():
                page.keyboard.press("Escape")
            for period in DARK:
                clock(page, period)
                open_target(page, "make")
                idle(page, c)
                drawer = page.locator(".room-paper-drawer")
                top(page)
                row["openHeaderText"][period] = text_contrast(page, HEADER)
                assert any(sample["text"] == "回书桌" for sample in row["openHeaderText"][period])
                assert min(sample["ratio"] for sample in row["openHeaderText"][period]) >= 6.5
                if width == 1440:
                    assert c.bounding_box()["x"] + c.bounding_box()["width"] <= drawer.bounding_box()["x"] + 1
                else:
                    drawer.scroll_into_view_if_needed()
                row["folioText"][period] = text_contrast(page, FOLIO)
                assert row["folioText"][period] and min(r["ratio"] for r in row["folioText"][period]) >= 7.5, row["folioText"][period]
                assert measure(page, c)["overflow"] == 0
                if period == "night":
                    frame(page, RAW / f"{width}-folio.png")
                    if width == 1440:
                        drawer.evaluate("e=>e.scrollTop=170")
                        before = drawer.evaluate("e=>e.scrollTop")
                    toggle = page.locator('button[aria-controls="room-paper-drawer"]')
                    toggle.click()
                    assert not drawer.is_visible() and toggle.get_attribute("aria-expanded") == "false"
                    page.get_by_role("button", name="显示文案", exact=True).click()
                    assert drawer.is_visible()
                    if width == 1440:
                        assert drawer.evaluate("e=>e.scrollTop") == before
                        row["foldRestoreScroll"] = before
                back(page, "make")
            clock(page, "night")
            open_target(page, "together")
            idle(page, c)
            note = page.locator(".room-paper-drawer .first-visit-card")
            note.scroll_into_view_if_needed()
            row["boardFolioText"] = text_contrast(page, FOLIO)
            assert any("时间线" in sample["text"] for sample in row["boardFolioText"])
            assert min(sample["ratio"] for sample in row["boardFolioText"]) >= 7.5
            assert measure(page, c)["overflow"] == 0
            back(page, "together")
            row["noHorizontalOverflow"] = True
            print(width, "layout, text contrast, input", flush=True)
    return data


def fallbacks(audit):
    result = {}
    audit.current = "reduced"
    with audit.page(390, reduced=True) as page:
        c = enter(audit, page)
        clock(page, "day")
        result["reduced"] = c.evaluate("c=>[c.dataset.beam,c.dataset.dust]")
        assert result["reduced"] == ["0", "0"]
    audit.current = "room-fallback"
    no_webgl = """const get=HTMLCanvasElement.prototype.getContext;
      HTMLCanvasElement.prototype.getContext=function(type,...args) {
        return type.includes('webgl') ? null : get.call(this,type,...args);
      };"""
    with audit.page(390, fault="webgl", init=no_webgl) as page:
        audit.goto(page, "spaces")
        page.locator(".room-launch").click()
        portrait = page.locator(".room-portrait")
        portrait.wait_for()
        for period in ("day", "night"):
            select_room_light(page, period)
            expected = f"/room-{period}-small.webp"
            page.wait_for_function("""suffix=>getComputedStyle(document.querySelector('.room-portrait'))
                .backgroundImage.includes(suffix)""", arg=expected)
            actual = portrait.evaluate("""async e=>{
              const url=getComputedStyle(e).backgroundImage.slice(5,-2);
              const response=await fetch(url);
              return [response.status,(await response.blob()).size];
            }""")
            assert actual[0] == 200 and actual[1] > 1000, actual
            result[expected] = actual
        page.locator('[data-room-hotspot=make]').tap()
        page.locator('[data-room-reader]').wait_for()
        frame(page, RAW / "390-webgl-fallback.png")
    return result


def continuity(audit):
    data = {}
    for reduced in (False, True):
        audit.current = f"continuity-reduced-{reduced}"
        with audit.page(1440, reduced=reduced) as page:
            audit.goto(page, "fragments")
            card = page.locator('.fragment[data-story-id=P105]')
            card.wait_for()
            read_transform = "e=>getComputedStyle(e).transform"
            page.wait_for_function("""async () => {
                const card=document.querySelector('.fragment[data-story-id=P105]');
                const style=()=>getComputedStyle(card).transform;
                const start=style();
                await new Promise(r=>setTimeout(r,140));
                return style()===start;
            }""")
            before = card.evaluate(read_transform)
            card.hover()
            if not reduced:
                page.wait_for_function("""before=>getComputedStyle(
                    document.querySelector('.fragment[data-story-id=P105]')).transform!==before""",arg=before)
            after = card.evaluate("e=>{const m=new DOMMatrix(getComputedStyle(e).transform);return {value:m.toString(), is2D:m.is2D}}")
            assert (after["value"] == "matrix(1, 0, 0, 1, 0, 0)" and before == "none") if reduced else before != after["value"]
            row = data["reduced" if reduced else "regular"] = {"fragment": {"before": before, "hover": after}}
            audit.goto(page, "story=P110")
            page.locator(".reader-desk img").first.evaluate("async img=>{await img.decode();}")
            row["readerGeometry"] = page.locator(".reader-panel").evaluate("""e=>({
                shadow:getComputedStyle(e).boxShadow,
                layers: e.querySelectorAll('.reader-paper-corner,.reader-ribbon').length,
                deskImages:document.querySelectorAll('.reader-desk img').length
            })""")
            page.locator(".story-map-link").click()
            c = page.locator('[data-map-status=ready] .map-canvas')
            c.wait_for()
            page.wait_for_function("Number(document.querySelector('.map-canvas')?.dataset.mapFrames)>0")
            page.locator("[data-map-toggle]").click()
            item = page.locator('[data-map-item][aria-current=true]')
            assert item.is_visible() and "活动计分网页与规则确认" in item.inner_text()
            assert page.locator(".relationship-map").get_attribute("data-map-status") == "list"
            row["textMap"] = item.inner_text()
            page.locator("[data-map-toggle]").click()
            c.wait_for()
            page.wait_for_function("Number(document.querySelector('.map-canvas')?.dataset.mapFrames)>0")
            page.evaluate("""() => {
              const c=document.querySelector('.map-canvas');
              window.gateMapFrames=[];
              const start=performance.now();
              function sample(t) {
                window.gateMapFrames.push([c.dataset.mapCamera,c.dataset.mapMoving,c.dataset.mapAngle]);
                if (t-start<2200) requestAnimationFrame(sample);
              }
              requestAnimationFrame(sample);
            }""")
            item.click()
            page.locator('.relationship-map[data-map-stage=reading]').wait_for()
            frames = page.evaluate("window.gateMapFrames")
            row["mapMovement"] = {"start": frames[0], "end": frames[-1],
                                   "movingFrames": sum(v[1] == "true" for v in frames),
                                   "distinctEyePositions": len({v[0] for v in frames})}
            assert row["mapMovement"]["movingFrames"] == 0 if reduced else row["mapMovement"]["movingFrames"] > 0
    geometry = ROOT / "site/src/scene/a32-tie-board.mjs"
    source = geometry.read_text(encoding="utf8")
    data["mapGeometry"] = {"source": geometry.relative_to(ROOT).as_posix(),
                           "curvedSolidBands": "solidBand(curve" in source,
                           "tubeGeometry": "TubeGeometry" in source}
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist", type=Path, default=ROOT / "site/dist")
    parser.add_argument("--candidate-url", type=local_url)
    parser.add_argument("--part", choices=("all", "frames", "checks", "continuity"), default="all")
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args()
    global RAW
    RAW = args.out / "14.7-raw"
    RAW.mkdir(exist_ok=True, parents=True)
    with ExitStack() as stack, sync_playwright() as pw:
        url = args.candidate_url or serve(stack, args.dist)
        old = serve(stack, ROOT / "回退预览/14.4/交付版")
        audit = Audit(SimpleNamespace(url=url, baseline_url=old, out=args.out))
        audit.browser, engine = launch(pw.chromium, None)
        report = {"browser": [engine, audit.browser.version]}
        try:
            if args.part in ("all", "frames"):
                report["sameCamera"] = compare_frames(audit, old, args.out)
                report["clocks"] = seven_clocks(audit, args.out)
            if args.part in ("all", "checks"):
                report["UI"] = layout_and_picker(audit)
                audit.current = "resources"
                report["resources"] = resource_cycles(audit, exercise_day=True)
                report["fallbacks"] = fallbacks(audit)
            if args.part in ("all", "continuity"):
                report["continuity"] = continuity(audit)
        finally:
            audit.browser.close()
        report["diagnostics"] = {k: audit.report[k] for k in
                                 ("warnings", "errors", "pageErrors", "externalRequestLog", "expectedFaultDiagnostics")}
        (args.out / f"14.7-{args.part}.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
        assert not any(report["diagnostics"][k] for k in ("warnings", "errors", "pageErrors", "externalRequestLog"))


if __name__ == "__main__":
    main()
