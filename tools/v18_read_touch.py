"""19.4b production regression: real touch of room links, Back, and phone spread layout."""

import argparse
import asyncio
import json
from pathlib import Path

from playwright.async_api import async_playwright, expect


ROOMS = ("study", "conservatory", "archive", "magazine")
SIZES = ((390, 844), (390, 664), (375, 667))


async def touch(page, locator):
    await locator.wait_for(state="visible")
    await page.evaluate("() => document.fonts.ready")
    await locator.scroll_into_view_if_needed()
    hit = await locator.evaluate("""e => {
      const r = e.getBoundingClientRect();
      return e.contains(document.elementFromPoint(r.left+r.width/2, r.top+r.height/2));
    }""")
    assert hit, "The link is obscured at its touch target"
    await locator.tap()


async def check_navigation(page, base, suffix):
    for room in ROOMS:
        origin = "study" if room == "magazine" else "magazine"
        await page.goto(f"{base}/?v18=1&debug=1{suffix}#/{origin}")
        await page.wait_for_function("""() => {
            const root = document.querySelector('.realm-page');
            return ['OPEN_3D','READ_2D'].includes(root?.dataset.interface);
        }""")
        if await page.locator(".v18-magazine").count():
            link = page.locator(f'.v18-magazine [data-read-route="{room}"]')
        else:
            link = page.locator(f'.realm-menu button[data-focus-key="{room}"]')
        await touch(page, link)
        await expect(page).to_have_url(f"{base}/?v18=1&debug=1{suffix}#/{room}")
        if room == "magazine" or await page.locator(".v18-magazine").count():
            await expect(page.locator(f'.v18-magazine [data-read-route="{room}"]')).to_have_attribute("aria-current", "page")
            await expect(page.locator("#v18-mag-title")).to_be_focused()
            await touch(page, page.get_by_role("button", name="返回房间", exact=True))
        else:
            await expect(page.locator(f'.realm-menu button[data-focus-key="{room}"]')).to_be_focused()
            await page.go_back()
        await expect(page).to_have_url(f"{base}/?v18=1&debug=1{suffix}#/{origin}")
        await expect(link).to_be_focused()

    await page.goto(f"{base}/?v18=1&debug=1{suffix}#/magazine")
    await touch(page, page.get_by_role("button", name="返回房间", exact=True))
    await expect(page).to_have_url(f"{base}/?v18=1&debug=1{suffix}#/study")


async def check_rotation(page, base, suffix, width, height, shot):
    await page.goto(f"{base}/?v18=1&debug=1{suffix}#/magazine")
    spread = page.locator(".v18-spread")
    for w, h, layout in ((width, height, "contents"), (height, width, "grid"), (width, height, "contents")):
        await page.set_viewport_size({"width": w, "height": h})
        await page.evaluate("() => { dispatchEvent(new Event('resize')); dispatchEvent(new Event('orientationchange')); }")
        await expect(spread).to_have_css("display", layout)
        assert await page.evaluate("w => innerWidth === w", w)
        assert await page.evaluate("() => document.querySelector('.v18-magazine').scrollWidth <= innerWidth")
        if layout == "grid":
            left = await page.locator(".v18-page-left").bounding_box()
            right = await page.locator(".v18-page-right").bounding_box()
            assert left and right and left["x"] + left["width"] <= right["x"], "spread columns must be side by side"
            if shot:
                await page.screenshot(path=shot)


async def main(args):
    result = []
    async with async_playwright() as playwright:
        for engine in ("webkit", "chromium"):
            browser = await getattr(playwright, engine).launch()
            profile = dict(playwright.devices["iPhone 13"])
            profile.pop("default_browser_type", None)
            for suffix in ("", "&grade=read"):
                for width, height in SIZES:
                    context = await browser.new_context(**{**profile, "viewport": {"width": width, "height": height}})
                    page = await context.new_page()
                    page.set_default_timeout(6500)
                    row = {"engine": engine, "grade": "read" if suffix else "default", "viewport": [width, height]}
                    shot = args.shot if (engine, suffix, width, height) == ("webkit", "&grade=read", 390, 664) else None
                    for name, check in (
                        ("touch", check_navigation(page, args.url, suffix)),
                        ("rotate", check_rotation(page, args.url, suffix, width, height, shot)),
                    ):
                        try:
                            await check
                            row[name] = "PASS"
                        except Exception as error:
                            row[name] = str(error)[:350]
                    await context.close()
                    result.append(row)
                    print(json.dumps(row, ensure_ascii=False), flush=True)
            await browser.close()
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return all(row["touch"] == row["rotate"] == "PASS" for row in result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True, type=lambda url: url.rstrip("/"))
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--shot", type=Path)
    raise SystemExit(0 if asyncio.run(main(parser.parse_args())) else 1)
