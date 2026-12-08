"""19.4b production regression: real touch of room links, Back, and phone spread layout.
Gate 19 C1 entry: this module is the shared touch fixture (touch(), tap_route(), phone_context(), run_matrix()); C4 and C8
in v18_gate19_checks.py call into it. Direct run keeps the old behaviour:
  python tools/v18_read_touch.py --url URL --out FILE.json [--shot F] [--retry-shot F] [--engines webkit,chromium]"""

import argparse
import asyncio
import json
import sys
from pathlib import Path

from playwright.async_api import async_playwright, expect

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v18_rig as rig


ROOMS = ("study", "conservatory", "archive", "magazine")
UNBUILT = {"conservatory": "玻璃花房", "archive": "人物档案馆"}  # 20.1-pre C12: these show a placeholder page, never the magazine
SIZES = ((390, 844), (390, 664), (375, 667))


async def touch(page, locator):
    """Real touch tap. Asserts the point under the finger belongs to the target (elementFromPoint), then that the
    pointerdown the browser delivered landed inside the target and came from touch. A page that reloads on the tap
    loses the second record; the pre-tap hit test still holds then."""
    await locator.wait_for(state="visible")
    await page.evaluate("() => document.fonts.ready")
    await locator.scroll_into_view_if_needed()
    hit = await locator.evaluate("""e => {
      const r = e.getBoundingClientRect();
      return e.contains(document.elementFromPoint(r.left+r.width/2, r.top+r.height/2));
    }""")
    assert hit, "The link is obscured at its touch target"
    await locator.evaluate("""e => { window.__v18TouchHit = null;
      addEventListener('pointerdown', ev => { window.__v18TouchHit = {type: ev.pointerType, inside: e.contains(ev.target)}; }, {capture: true, once: true}); }""")
    await locator.tap()
    try:
        landed = await page.evaluate("() => window.__v18TouchHit")
    except Exception:  # the tap navigated away; nothing left to read
        landed = None
    if landed is not None:
        assert landed["inside"], "The touch landed outside the intended target"
        assert landed["type"] == "touch", f"The tap was not delivered as touch ({landed['type']})"


async def tap_route(page, locator, url, focus=None):
    """C1 four-entry contract in one call: touch hits the target, the route (full URL) is the expected one, focus lands
    where promised. `focus` is a selector that must be the active element afterwards."""
    await touch(page, locator)
    await expect(page).to_have_url(url)
    if focus:
        await expect(page.locator(focus)).to_be_focused()


def phone_context(playwright, browser, width, height):
    profile = dict(playwright.devices["iPhone 13"])
    profile.pop("default_browser_type", None)
    return browser.new_context(**{**profile, "viewport": {"width": width, "height": height}})


async def expect_study(page):
    await expect(page.locator('.realm-page[data-realm="study"] .realm-menu h1')).to_be_visible()
    await page.wait_for_function("""() => {
      const stage = document.querySelector('.realm-page[data-realm="study"] .realm-stage');
      if (!stage || document.querySelector('.realm-reader') ||
          !['READ_2D', 'OPEN_3D'].includes(stage.parentElement.dataset.interface)) return false;
      const box = stage.getBoundingClientRect();
      const exposed = [.25, .65, .85].some(y => stage.contains(
        document.elementFromPoint(box.left + box.width / 2, box.top + box.height * y)));
      const image = stage.querySelector('canvas[data-v18-first-frame], .realm-poster[data-decoded]');
      return exposed && image && Number(getComputedStyle(image).opacity) >= .99;
    }""")


async def check_cold_return(page, base, suffix, shot):
    magazine = f"{base}/?v18=1&debug=1{suffix}#/magazine"
    await page.goto(magazine)
    back = page.get_by_role("button", name="返回房间", exact=True)
    await expect(back).to_be_visible()
    assert await page.evaluate("() => !history.state?.v18Origin")
    await touch(page, back)
    await expect(page).to_have_url(f"{base}/?v18=1&debug=1{suffix}#/study")
    try:
        await expect_study(page)
    except Exception as error:
        state = await page.evaluate("""() => ({
          hash: location.hash, host: window.__v18Debug?.realmHost?.()?.state,
          tier: window.__v18Debug?.realmHost?.()?.tier, realm: window.__v18Debug?.realmHost?.()?.realm,
          interface: document.querySelector('.realm-page')?.dataset.interface,
          magazine: Boolean(document.querySelector('.v18-magazine')),
          navigation: performance.getEntriesByType('navigation')[0]?.type
        })""")
        raise AssertionError(f"Study did not render after Back: {state}") from error
    if shot:
        await page.screenshot(path=shot)
    await page.go_back()
    await expect(page).to_have_url(magazine)
    await expect(page.locator("#v18-mag-title")).to_be_visible()
    await expect(back).to_be_visible()


async def check_retry(page, base, suffix, shot=None, timeout=20000):
    magazine = f"{base}/?v18=1&debug=1{suffix}#/magazine"
    await page.goto(magazine)
    await touch(page, page.get_by_role("button", name="重试 3D", exact=True))
    await expect(page).to_have_url(f"{base}/?v18=1&debug=1&grade=lite#/study")
    outcome = await page.wait_for_function("""() => {
      const message = document.querySelector('#v18-fault-title');
      if (message?.getClientRects().length && message.textContent.trim()) return 'failure message';
      const page = document.querySelector('.realm-page[data-realm="study"][data-interface="OPEN_3D"]');
      const canvas = page?.querySelector('canvas[data-v18-first-frame]');
      return canvas?.getClientRects().length && !page.querySelector('.realm-reader') &&
        Number(getComputedStyle(canvas).opacity) >= .99 ? '3D study' : false;
    }""", timeout=timeout)
    result = await outcome.json_value()
    if shot:
        await page.screenshot(path=shot)
    await page.go_back()
    await expect(page).to_have_url(magazine)
    await expect(page.locator("#v18-mag-title")).to_be_visible()
    return result


async def check_reader_controls(page, base, suffix):
    magazine = f"{base}/?v18=1&debug=1{suffix}#/magazine"
    await page.goto(magazine)
    toc = page.locator('.v18-toc a[href^="#mag-"]')
    await expect(toc.first).to_be_visible()
    for link in await toc.all():
        target = await link.get_attribute("href")
        await touch(page, link)
        await page.wait_for_function("""target => {
          const scroller = document.querySelector('.v18-magazine');
          const group = document.querySelector(target);
          const rect = group.getBoundingClientRect();
          return scroller.scrollTop > 0 && Math.abs(rect.top - scroller.getBoundingClientRect().top) <= 24;
        }""", arg=target)
    for label, mode in (("按时间", "time"), ("散页", "scatter"), ("按栏目", "section")):
        control = page.get_by_role("button", name=label, exact=True)
        await touch(page, control)
        await expect(control).to_have_attribute("aria-pressed", "true")
        await expect(page.locator(".v18-body")).to_have_attribute("data-mode", mode)
        await expect(page.locator(".v18-body .v18-card").first).to_be_visible()
    for article in (page.locator(".v18-feature"), page.locator(".v18-picks a").first, page.locator(".v18-cards a").nth(6)):
        await article.scroll_into_view_if_needed()
        target = await article.get_attribute("href")
        scroll = await page.locator(".v18-magazine").evaluate("e => e.scrollTop")
        await touch(page, article)
        await expect(page).to_have_url(magazine.replace("#/magazine", target))
        await expect(page.locator(".content-reading .content-body p").first).to_be_visible()
        await page.go_back()
        await expect(page).to_have_url(magazine)
        await expect(page.locator("#v18-mag-title")).to_be_visible()
        await page.wait_for_function("y => Math.abs(document.querySelector('.v18-magazine').scrollTop - y) <= 30", arg=scroll)
        if scroll > 0:
            await expect(page.locator('.v18-magazine a:focus')).to_have_attribute("href", target)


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
        if room == "study":
            await expect_study(page)
            await page.go_back()
        elif room in UNBUILT and await page.locator(".v18-placeholder").count():
            await expect(page.locator("#v18-room-title")).to_have_text(UNBUILT[room])
            await expect(page.locator("#v18-room-title")).to_be_focused()
            await expect(page.locator(".v18-placeholder")).to_contain_text("还在布置")
            await expect(page.locator(".v18-magazine")).to_have_count(0)
            await page.go_back()
        elif room == "magazine" or await page.locator(".v18-magazine").count():
            await expect(page.locator(f'.v18-magazine [data-read-route="{room}"]')).to_have_attribute("aria-current", "page")
            await expect(page.locator("#v18-mag-title")).to_be_focused()
            await touch(page, page.get_by_role("button", name="返回房间", exact=True))
        else:
            await expect(page.locator(f'.realm-menu button[data-focus-key="{room}"]')).to_be_focused()
            await page.go_back()
        await expect(page).to_have_url(f"{base}/?v18=1&debug=1{suffix}#/{origin}")
        await expect(link).to_be_focused()

async def check_placeholder_exits(page, base, suffix):
    """20.1-pre C12: both unbuilt rooms reach their placeholder, and its two buttons really arrive (real touch)."""
    for room, name in UNBUILT.items():
        await page.goto(f"{base}/?v18=1&debug=1{suffix}#/study")
        await page.wait_for_function("""() => ['OPEN_3D','READ_2D'].includes(document.querySelector('.realm-page')?.dataset.interface)""")
        await touch(page, page.locator(f'.realm-menu button[data-focus-key="{room}"]'))
        await expect(page.locator("#v18-room-title")).to_have_text(name)
        await expect(page.locator(".v18-placeholder [data-placeholder-action]")).to_have_text(["回书房", "去杂志"])
        await touch(page, page.locator('[data-placeholder-action="magazine"]'))
        await expect(page).to_have_url(f"{base}/?v18=1&debug=1{suffix}#/magazine")
        await expect(page.locator(".v18-magazine")).to_be_visible()
        await expect(page.locator(".v18-placeholder")).to_have_count(0)
        await page.go_back()
        await expect(page.locator("#v18-room-title")).to_have_text(name)
        await touch(page, page.locator('[data-placeholder-action="study"]'))
        await expect(page).to_have_url(f"{base}/?v18=1&debug=1{suffix}#/study")
        await expect_study(page)


async def check_content_back(page, base, suffix):
    """20.1-pre C13: a piece opened from the magazine wears the magazine paper, and 返回内容索引 returns to the magazine."""
    await page.goto(f"{base}/?v18=1&debug=1{suffix}#/magazine")
    await page.locator("#v18-mag-title").wait_for()
    link = page.locator(".v18-card a").nth(8)  # below the fold: the real return must restore place and focus
    href = await link.get_attribute("href")
    await touch(page, link)
    await page.locator(".content-page[data-from-magazine] .content-reading h1").wait_for()
    got = await page.evaluate("""() => { const s = n => getComputedStyle(document.querySelector(n));
      return [s('.content-page').backgroundColor, s('.content-reading h1').fontFamily.split(',')[0].replace(/"/g, ''), s('.content-body p').fontFamily.split(',')[0].replace(/"/g, '')]; }""")
    assert got == ["rgb(251, 250, 246)", "V18 Display", "V18 Serif"], f"content page is not on the magazine paper: {got}"
    await touch(page, page.get_by_role("button", name="返回内容索引").first)
    await expect(page).to_have_url(f"{base}/?v18=1&debug=1{suffix}#/magazine")
    await expect(page.locator(".v18-magazine")).to_be_visible()
    await expect(page.locator(f'.v18-magazine a[href="{href}"]').first).to_be_focused()  # the magazine refocuses the first link to that piece


async def check_rotation(page, base, suffix, width, height):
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


CHECKS = ("coldReturn", "retry3d", "touch", "reader", "rotate")


async def run_matrix(url, engines=("webkit", "chromium"), grades=("", "&grade=read"), sizes=SIZES, checks=CHECKS,
                     shot=None, retry_shot=None, launch=None, on_row=print):
    """One row per engine x grade x viewport; each check stores PASS or the failure text (never raises)."""
    result = []
    async with async_playwright() as playwright:
        for engine in engines:
            browser = await (launch(playwright, engine) if launch else getattr(playwright, engine).launch())
            for suffix in grades:
                for width, height in sizes:
                    context = await phone_context(playwright, browser, width, height)
                    page = await context.new_page()
                    page.set_default_timeout(6500)
                    row = {"engine": engine, "grade": "read" if suffix else "default", "viewport": [width, height]}
                    shot_to = shot if (engine, suffix, width, height) == ("chromium", "", 390, 844) else None
                    retry_to = retry_shot if (engine, suffix, width, height) == ("chromium", "&grade=read", 390, 844) else None
                    runners = {"coldReturn": lambda: check_cold_return(page, url, suffix, shot_to),
                               "retry3d": lambda: check_retry(page, url, suffix, retry_to),
                               "touch": lambda: check_navigation(page, url, suffix),
                               "reader": lambda: check_reader_controls(page, url, suffix),
                               "rotate": lambda: check_rotation(page, url, suffix, width, height)}
                    for name in checks:
                        try:
                            outcome = await runners[name]()
                            row[name] = "PASS"
                            if outcome is not None:
                                row[name + "Outcome"] = outcome
                        except Exception as error:
                            row[name] = str(error)[:350]
                    await context.close()
                    result.append(row)
                    on_row(json.dumps(row, ensure_ascii=False), flush=True)
            await browser.close()
    return result


def all_pass(rows, checks=CHECKS):
    return bool(rows) and all(row.get(key) == "PASS" for row in rows for key in checks)


async def main(args):
    result = await run_matrix(args.url, tuple(args.engines.split(",")), shot=args.shot, retry_shot=args.retry_shot)
    rig.out_root(args.out.parent)  # C5: refuses a sealed stage folder
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + chr(10), encoding="utf-8")
    return all_pass(result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True, type=lambda url: url.rstrip("/"))
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--engines", default="webkit,chromium")
    parser.add_argument("--shot", type=Path, help="save one screenshot after the cold return renders the study")
    parser.add_argument("--retry-shot", type=Path, help="save one screenshot of the cold retry outcome")
    raise SystemExit(0 if asyncio.run(main(parser.parse_args())) else 1)
