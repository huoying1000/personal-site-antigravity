"""Recapture the Gate E triptychs against three local production builds."""
import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

from check_v17_gate_c2 import fixed_time
from site_audit import launch, local_url

ROOT = Path(__file__).resolve().parents[1]
GROUPS = [
    ("01_home_day", "", ".desk-frame[data-mode=ready]", "15:30", 1440),
    ("02_home_night", "", ".desk-frame[data-mode=ready]", "22:00", 1440),
    ("03_home_mobile", "", ".desk-frame[data-mode=ready]", "15:30", 390),
    ("04_reader_day", "story=P110", ".reader-panel #reader-body", "15:30", 1440),
    ("04_reader_night", "story=P110", ".reader-panel #reader-body", "22:00", 1440),
    ("05_room", "spaces", ".room-stage[data-status=ready] canvas", "15:30", 1440),
    ("06_map", "story=P110", "[data-map-status=ready] .map-canvas", "15:30", 1440),
    ("07_scatter", "fragments", ".fragments-panel", "15:30", 1440),
    ("08_atlas", "fragments", ".atlas-panel", "15:30", 1440),
]


def capture(browser, url, generation, spec, raw):
    key, fragment, selector, clock, width = spec
    height = 844 if width == 390 else 900
    context = browser.new_context(viewport={"width": width, "height": height},
                                  device_scale_factor=2, has_touch=width == 390,
                                  timezone_id="Asia/Shanghai", locale="zh-CN")
    try:
        page = context.new_page()
        fixed_time(page, clock)
        page.goto(url.rstrip("/") + "/#" + fragment, wait_until="domcontentloaded")
        page.mouse.move(1, 1)
        if key == "05_room":
            page.locator(".room-stage, .room-launch").first.wait_for()
            if page.locator(".room-launch").is_visible():
                page.locator(".room-launch").click()
        if key == "06_map":
            page.locator(".story-map-link").click()
        node = page.locator(selector).first
        node.wait_for(timeout=60000)
        page.mouse.move(1, 1)
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(1800)
        if key.startswith(("05", "06", "07", "08")):
            node.scroll_into_view_if_needed()
        frame = raw / f"{key}_{generation}.png"
        page.screenshot(path=str(frame), timeout=60000)
        bounds = node.bounding_box()
        return dict(file=frame.relative_to(ROOT).as_posix(), sha256=hashlib.sha256(frame.read_bytes()).hexdigest(),
                    url=page.url, viewport=[width, height], dpr=2, clock=clock, selector=selector,
                    bounds=bounds, selection=page.locator("[data-map-selection]").evaluate_all("es=>es.map(e=>e.dataset.mapSelection)"))
    finally:
        context.close()


def row(key, records):
    font = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 27)
    images = []
    for version, data in records.items():
        im = Image.open(ROOT / data["file"]).convert("RGB")
        if key.startswith(("07", "08")):
            b = data["bounds"]
            im = im.crop((max(0, round(b["x"]*2)), max(0, round(b["y"]*2)),
                          min(im.width, round((b["x"]+b["width"])*2)),
                          min(im.height, round((b["y"]+b["height"])*2))))
        scale = 0.50
        im = im.resize((round(im.width*scale), round(im.height*scale)), Image.Resampling.LANCZOS)
        images.append((version, im))
    width = max(im.width for _, im in images)
    height = max(im.height for _, im in images)
    out = Image.new("RGB", (3*width+16, height+64), "#2c241f")
    draw = ImageDraw.Draw(out)
    for i, (label, im) in enumerate(images):
        x = i*(width+8)
        draw.text((x+12, 12), f"{label}   /   {records[label]['clock']}", font=font, fill="#f4e8d5")
        out.paste(im, (x+(width-im.width)//2, 60))
    return out


def main():
    parser = argparse.ArgumentParser()
    for version, port in [("v15", 4389), ("v16", 4348), ("v17", 4388)]:
        parser.add_argument("--"+version, type=local_url, default=f"http://127.0.0.1:{port}/")
    parser.add_argument("--browser", default="C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe")
    parser.add_argument("--out", type=Path, help="Fresh evidence directory inside the repository")
    args = parser.parse_args()
    dest = (ROOT / args.out).resolve() if args.out else ROOT / "交付/V17_终审总检"
    raw = dest / "raw" if args.out else ROOT / "回退预览/17.3/final/raw"
    if not dest.is_relative_to(ROOT) or (dest / "frames.json").exists():
        parser.error("Choose a fresh folder inside the repository with --out.")
    raw.mkdir(parents=True, exist_ok=True)
    dest.mkdir(parents=True, exist_ok=True)
    records = {}
    with sync_playwright() as pw:
        browser, _ = launch(pw.chromium, args.browser)
        for spec in GROUPS:
            key = spec[0]
            records[key] = {}
            for version in ("V15", "V16", "V17"):
                result = capture(browser, getattr(args, version.lower()), version, spec, raw)
                records[key][version] = result
                print(key, version, flush=True)
            sheet = row(key, records[key])
            if key == "04_reader_day":
                day = sheet
                continue
            if key == "04_reader_night":
                both = Image.new("RGB", (day.width, day.height+sheet.height))
                both.paste(day, (0, 0))
                both.paste(sheet, (0, day.height))
                key, sheet = "04_reader", both
            sheet.save(dest / (key+".jpg"), quality=94, subsampling=0)
        records = {"browser": browser.version, "frames": records}
        browser.close()
    (dest / "frames.json").write_text(json.dumps(records, ensure_ascii=False, indent=2)+"\n", encoding="utf8")


if __name__ == "__main__":
    main()
