"""Capture first-screen posters, R1 comparisons and readable text from a local build."""

import argparse
import asyncio
import base64
from bisect import bisect_right
from datetime import datetime, timedelta, timezone
import io
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

from PIL import Image, ImageDraw, ImageFont
from playwright.async_api import async_playwright


PERIODS = ("late_night", "predawn", "morning", "noon", "afternoon", "dusk", "night")
VIEWPORTS = {"1440": (1440, 900), "390": (390, 844)}
FONT_ALIASES = {
    "F1-400": ("V18 Serif", "Noto Serif SC"),
    "F2-400": ("V18 Fangsong", "Zhuque Fangsong"),
    "F4-400i": ("V18 Fraunces", "Fraunces"),
    "F6-400": ("V18 Display", "Smiley Sans"),
}
TEXT = {
    "title": ".realm-menu h1",
    "colophon": ".realm-menu .realm-colophon",
    "description": ".realm-menu .realm-subtitle",
    "entry": ".realm-menu nav button",
}
METADATA = """
selectors => [...Object.entries(selectors)].flatMap(([role, selector]) =>
  [...document.querySelectorAll(selector)].map(element => {
    const range = document.createRange();
    range.selectNodeContents(element);
    const style = getComputedStyle(element);
    return {
      role, text: element.textContent.trim(), family: style.fontFamily, opacity: Number(style.opacity),
      color: style.color, rects: [...range.getClientRects()].map(rect => [rect.left, rect.top, rect.right, rect.bottom]),
      targetWidth: element.getBoundingClientRect().width, targetHeight: element.getBoundingClientRect().height
    };
  })
)
"""


def rgb(color):
    match = re.fullmatch(r"rgb\((\d+), (\d+), (\d+)\)", color)
    if match:
        return tuple(map(int, match.groups()))
    match = re.fullmatch(r"color\(srgb ([\d.]+) ([\d.]+) ([\d.]+)\)", color)
    if match:
        return tuple(round(float(value)*255) for value in match.groups())
    raise ValueError(f"Unsupported text color: {color}")


def linear(value):
    unit = value / 255
    return unit / 12.92 if unit <= .04045 else ((unit + .055) / 1.055) ** 2.4


LINEAR = [linear(value) for value in range(256)]


def luminance(pixel):
    return .2126*LINEAR[pixel[0]] + .7152*LINEAR[pixel[1]] + .0722*LINEAR[pixel[2]]


def contrast(pixel, foreground, opacity):
    composite = tuple(round(color*opacity + base*(1-opacity)) for color, base in zip(foreground, pixel))
    a, b = sorted((luminance(composite), luminance(pixel)))
    return (b + .05) / (a + .05)


def min_contrast(backdrop, details):
    foreground = rgb(details["color"])
    values = []
    for rect in details["rects"]:
        crop = backdrop.crop(tuple(round(value) for value in rect))
        values.extend(contrast(pixel, foreground, details["opacity"]) for pixel in crop.get_flattened_data())
    return min(values, default=0.0)


def decode(data):
    return Image.open(io.BytesIO(data)).convert("RGB")


def label_font():
    windows_font = Path("C:/Windows/Fonts/msyh.ttc")
    return ImageFont.truetype(str(windows_font), 16) if windows_font.is_file() else ImageFont.load_default(size=16)


def pair_image(left, right, period):
    width, height = left.size
    gutter, label = 12, 33
    output = Image.new("RGB", (2*width+gutter, height+label), "#18191c")
    draw = ImageDraw.Draw(output)
    font = label_font()
    for x, title in ((0, f"真实渲染 · {period} · {width}×{height}"), (width+gutter, "原型 R1 · 同一时段")):
        draw.text((x+12, 8), title, fill="#f5eee0", font=font)
    output.paste(left, (0, label))
    output.paste(right, (width+gutter, label))
    return output


def poster_contact(frames):
    panel_width, panel_height, gutter = 450, 294, 12
    board = Image.new("RGB", (4*panel_width+5*gutter, 4*panel_height+5*gutter), "#18191c")
    draw = ImageDraw.Draw(board)
    font = label_font()
    for index, (label, frame) in enumerate(frames):
        column, row = index % 4, index // 4
        x, y = gutter+(panel_width+gutter)*column, gutter+(panel_height+gutter)*row
        draw.text((x, y), label, fill="#f5eee0", font=font)
        thumb = frame.copy()
        thumb.thumbnail((panel_width, panel_height-24), Image.Resampling.LANCZOS)
        board.paste(thumb, (x+(panel_width-thumb.width)//2, y+24))
    return board


async def setup_prototype(context, url, prototype):
    origin = f"{urlsplit(url).scheme}://{urlsplit(url).netloc}"
    target = origin+"/__local_r1__.html"
    async def restrict(route):
        if route.request.url.startswith(target):
            await route.fulfill(path=prototype, content_type="text/html; charset=utf-8")
        elif route.request.url.startswith(origin+"/"):
            await route.continue_()
        else:
            await route.abort()
    await context.route("**/*", restrict)
    async def local_css(face, aliases):
        response = await context.request.get(origin+f"/fonts/{face}.css")
        original = await response.text()
        if not response.ok:
            raise RuntimeError(f"Local prototype font missing: {face}")
        return original.replace(aliases[0], aliases[1]).replace('url("./', f'url("{origin}/fonts/')
    font_css = "\n".join([await local_css(face, aliases) for face, aliases in FONT_ALIASES.items()])
    return target, font_css


async def prototype_frame(page, target, font_css, period, narrow):
    opened = datetime(2026, 12, 6, tzinfo=timezone.utc)
    await page.clock.install(time=opened)
    await page.clock.pause_at(opened + timedelta(seconds=1))
    await page.goto(f"{target}#p={period}&v={'portrait' if narrow else 'wide'}")
    await page.add_style_tag(content=font_css+"""
      body { padding: 0; display: block; }
      .frame, .frame.portrait { width: 100vw; height: 100vh; border-radius: 0; }
      .ctl, .note { display: none; }
    """)
    await page.evaluate("document.fonts.ready")
    await page.locator(".badge").filter(has_text="POSTER（静图）").wait_for(timeout=8000)
    return decode(await page.screenshot())


async def screenshot_posters(browser, args):
    frames, measurements = [], {}
    for name, (width, height) in VIEWPORTS.items():
        options = {"viewport": {"width": width, "height": height}, "reduced_motion": "reduce", "device_scale_factor": 1}
        context = await browser.new_context(**options)
        # Keep the production bootstrap and CSS, and hold the first-screen state before hydration.
        await context.route("**/assets/*", lambda route: route.abort() if route.request.resource_type == "script" else route.continue_())
        prototype_context = await browser.new_context(**options)
        address, proxy_fonts = await setup_prototype(prototype_context, args.url, args.prototype)
        for period in PERIODS:
            page = await context.new_page()
            await page.add_init_script(f"localStorage.setItem('v11:lighting-mode:1', {json.dumps(period)})")
            await page.goto(args.url)
            await page.locator(f'[data-v18-poster][data-decoded][src*="study-{period}-{780 if name == "390" else 1440}w.webp"]').wait_for()
            await page.add_style_tag(url="/fonts/F1-400.css")
            await page.evaluate("document.fonts.ready")
            assert await page.locator("html").get_attribute("data-period") == period
            assert await page.locator("canvas[data-v18-first-frame]").count() == 0
            screenshot = decode(await page.screenshot())
            details = await page.evaluate(METADATA, TEXT)
            await page.add_style_tag(content=".realm-titles, .realm-menu nav { visibility: hidden !important; }")
            backdrop = decode(await page.screenshot())
            for item in details:
                item["minimum"] = round(min_contrast(backdrop, item), 4)
            key = f"{name}-{period}"
            if len(details) != 7:
                raise RuntimeError(f"Expected 7 text elements in {key}, got {len(details)}")
            measurements[key] = {
                "text": details, "contrastMin": min(row["minimum"] for row in details),
                "requiredContrastMin": min(row["minimum"] for row in details if row["role"] != "colophon"),
                "touchMin": min(min(row["targetWidth"], row["targetHeight"]) for row in details if row["role"] == "entry"),
                "overflowX": await page.evaluate("document.documentElement.scrollWidth-innerWidth"),
            }
            frames.append((key, screenshot))
            if name == "1440" or period in ("afternoon", "night"):
                prototype = await prototype_context.new_page()
                reference = await prototype_frame(prototype, address, proxy_fonts, period, name == "390")
                pair_image(screenshot, reference, period).save(args.comparisons / f"{key}.webp", quality=93)
                await prototype.close()
            await page.close()
        await prototype_context.close()
        await context.close()
    poster_contact(frames).save(args.out / "first-screen-sheet.webp", quality=94)
    return measurements


async def capture_handoff(browser, args):
    logs = []
    for name, (width, height) in VIEWPORTS.items():
        context = await browser.new_context(viewport={"width": width, "height": height})
        period = "afternoon" if name == "1440" else "night"
        await context.add_init_script(f"""
          localStorage.setItem('v11:lighting-mode:1', {json.dumps(period)});
          window.posterFade = [];
          for (const type of ['transitionstart', 'transitionend']) {{
            document.addEventListener(type, event => {{
              if (event.propertyName === 'opacity' && event.target.matches('[data-v18-poster]')) {{
                window.posterFade.push({{type, at: performance.now(), duration: event.elapsedTime*1000}});
              }}
            }});
          }}
        """)
        page = await context.new_page()
        client = await context.new_cdp_session(page)
        frames = []
        async def on_frame(event):
            frames.append((event["metadata"]["timestamp"]*1000, event["data"]))
            await client.send("Page.screencastFrameAck", {"sessionId": event["sessionId"]})
        client.on("Page.screencastFrame", on_frame)
        await client.send("Page.enable")
        await client.send("Page.startScreencast", {
            "format": "jpeg", "quality": 85, "maxWidth": width, "maxHeight": height, "everyNthFrame": 1,
        })
        await page.goto(args.url+"&grade=lite")
        await page.wait_for_function("posterFade.length >= 2")
        trace = await page.evaluate("({epoch: performance.timeOrigin, events: posterFade})")
        await client.send("Page.stopScreencast")
        start, finish = trace["events"]
        if finish["type"] != "transitionend" or finish["duration"] != 400:
            raise RuntimeError(f"{name}: expected a real 400 ms Poster fade, got {trace}")
        reference = trace["epoch"]+start["at"]
        times = sorted((time-reference, frame) for time, frame in frames)
        ticks = list(range(-40, 481, 40))
        tile_width = 350 if name == "1440" else 185
        tile_height = round(tile_width*height/width)
        columns = 3 if name == "1440" else 5
        rows = (len(ticks)+columns-1)//columns
        strip = Image.new("RGB", (columns*(tile_width+12)+12, rows*(tile_height+37)+12), "#18191c")
        draw = ImageDraw.Draw(strip)
        font = label_font()
        source_times = [time for time, _ in times]
        used = []
        for i, tick in enumerate(ticks):
            timestamp, data = times[max(0, bisect_right(source_times, tick)-1)]
            tile = decode(base64.b64decode(data)).resize((tile_width, tile_height), Image.Resampling.LANCZOS)
            x, y = 12+i%columns*(tile_width+12), 12+i//columns*(tile_height+37)
            strip.paste(tile, (x, y+25))
            draw.text((x, y+1), f"{tick:+} ms", fill="#f5eee0", font=font)
            used.append({"tick": tick, "source": round(timestamp, 1)})
        strip.save(args.out/f"{name}-poster-to-3d-40ms.webp", quality=93)
        logs.append({"view": name, "period": period, "deliveredFrames": len(times), "ticks": used, **trace})
        await context.close()
    (args.out/"poster-handoff.json").write_text(json.dumps(logs, indent=2)+"\n", encoding="utf8")


def contrast_calibration():
    details = {"color": "rgb(32, 32, 32)", "opacity": .75, "rects": [[0, 0, 8, 8]]}
    good = [min_contrast(Image.new("RGB", (8, 8), (level,)*3), details) for level in (224, 225)]
    bad = min_contrast(Image.new("RGB", (8, 8), (92,)*3), details)
    stable = abs(good[1]-good[0]) <= .45
    return {"threshold": 4.5, "good": good, "bad": bad, "badVerdict": "FAIL" if bad < 4.5 else "PASS",
            "verdict": "PASS" if min(good) >= 4.5 and bad < 4.5 and stable else "FAIL"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True)
    parser.add_argument("--prototype", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--comparisons", required=True, type=Path)
    parser.add_argument("--chromium-executable", type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    args.comparisons.mkdir(parents=True, exist_ok=True)
    async def run():
        async with async_playwright() as playwright:
            options = {"executable_path": args.chromium_executable} if args.chromium_executable else {"channel": "msedge"}
            browser = await playwright.chromium.launch(**options, args=[
                "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--disable-breakpad", "--disable-crash-reporter",
            ])
            results = await screenshot_posters(browser, args)
            (args.out / "poster-contrast.json").write_text(json.dumps(results, indent=2, ensure_ascii=False)+"\n", encoding="utf8")
            (args.out / "poster-contrast-calibration.json").write_text(json.dumps(contrast_calibration(), indent=2)+"\n", encoding="utf8")
            await capture_handoff(browser, args)
            await browser.close()
            return results
    measurements = asyncio.run(run())
    print(json.dumps({key: check["contrastMin"] for key, check in measurements.items()}, ensure_ascii=False))


if __name__ == "__main__":
    main()
