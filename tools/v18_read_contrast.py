"""Check all seven periods on a production preview, keeping evidence in an explicit new folder (or none with --console-only)."""
import argparse
import asyncio
import io
import json
from pathlib import Path

from PIL import Image

import v18_rig as rig
from v18_first_screen_matrix import worst

PERIODS = ("late_night", "predawn", "morning", "noon", "afternoon", "dusk", "night")
AA = 4.5
TEXT = """el => {
  const items = [];
  const walk = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
  for (let node; (node = walk.nextNode()); ) {
    if (!node.textContent.trim()) continue;
    const parent = node.parentElement;
    const style = getComputedStyle(parent);
    if (style.visibility !== 'visible') continue;
    const range = document.createRange();
    range.selectNodeContents(node);
    const rects = [...range.getClientRects()].filter(r => r.width > 1 && r.height > 1);
    if (!rects.length) continue;
    let alpha = 1;
    for (let p = parent; p; p = p.parentElement) alpha *= Number(getComputedStyle(p).opacity);
    items.push({name: node.textContent.trim(), color: style.color, alpha,
      rects: rects.map(r => [r.x, r.y, r.width, r.height])});
  }
  return items;
}"""


async def measure(page, scope, selector):
    target = page.locator(selector)
    if selector != ".v18-modes":
        await target.evaluate("el => el.scrollIntoView({block: 'center', behavior: 'instant'})")
    items = await target.evaluate(TEXT)
    hide = await page.add_style_tag(content=f"{scope}, {scope} * {{ color: transparent !important; text-shadow: none !important; }}")
    try:
        background = Image.open(io.BytesIO(await page.screenshot(scale="css")))
        values = [(item["name"], worst(background, 1, item)) for item in items]
        ratios = [result["ratio"] for _, result in values if result]
        return {
            "samples": len(ratios),
            "min": min(ratios, default=None),
            "low": [{"text": text, "ratio": round(result["ratio"], 3)}
                    for text, result in values if result and result["ratio"] < AA],
            "pass": bool(ratios) and len(ratios) == len(items) and min(ratios) >= AA,
        }
    finally:
        await hide.evaluate("el => el.remove()")


async def check_period(browser, url, period, out=None):
    ctx = await browser.new_context(viewport={"width": 390, "height": 844},
                                    is_mobile=True, has_touch=True, service_workers="block")
    try:
        page = await ctx.new_page()
        await page.clock.set_fixed_time(rig.PERIOD_TIME[period])
        await page.goto(f"{url}?v18=1&grade=read#/magazine")
        await page.locator("#v18-mag-title").wait_for()
        await page.evaluate("document.fonts.ready")
        await page.wait_for_function("(period) => document.documentElement.dataset.period === period", arg=period)
        await page.locator(".v18-slot img").evaluate("img => img.decode()")
        if out:
            await page.screenshot(path=out / f"magazine-{period}-390.png")
        groups = {}
        for name, selector in (
            ("magazineTitle", ".v18-mast"),
            ("magazineBody", ".v18-feature"),
            ("magazineCard", ".v18-body .v18-group:first-child .v18-card:first-child a"),
            ("magazineDirectory", ".v18-toc"),
            ("magazineNavigation", ".v18-room-nav"),
            ("magazineButtons", ".v18-page-actions"),
        ):
            groups[name] = await measure(page, ".v18-magazine", selector)
        await page.locator(".v18-body").evaluate("el => el.scrollIntoView()")
        await page.wait_for_function("""() => {
          const bar = document.querySelector('.v18-modes');
          return getComputedStyle(bar).position === 'sticky' && Math.abs(bar.getBoundingClientRect().top) < 1;
        }""")
        groups["magazineSticky"] = await measure(page, ".v18-magazine", ".v18-modes")

        await page.goto(f"{url}?v18=1&grade=read#/study")
        await page.locator('.realm-page[data-interface="READ_2D"] .realm-menu nav button').first.wait_for()
        await page.wait_for_selector(".realm-poster[data-decoded]", state="attached")
        await page.evaluate("document.fonts.ready")
        groups["readStudyNavigation"] = await measure(page, ".realm-menu nav", ".realm-menu nav")

        await page.route("**/packs/manifest.v1.json", lambda route: route.fulfill(status=404))
        await page.goto(f"{url}?v18=1&grade=lite#/study")
        await page.locator('.v18-fault[data-kind="manifest404"]').wait_for()
        await page.evaluate("document.fonts.ready")
        if out:
            await page.screenshot(path=out / f"fault-{period}-390.png")
        for name, selector in (
            ("faultTitle", "#v18-fault-title"),
            ("faultLinks", ".v18-fault-pieces"),
            ("faultButtons", ".v18-fault-actions"),
        ):
            groups[name] = await measure(page, ".v18-fault", selector)

        # 20.1-pre: the unbuilt-room placeholder and the content page opened from the magazine (C13 skin).
        await page.unroute("**/packs/manifest.v1.json")
        await page.goto(f"{url}?v18=1&grade=read#/archive")
        await page.locator(".v18-placeholder h1").wait_for()
        await page.evaluate("document.fonts.ready")
        await page.wait_for_function("(period) => document.documentElement.dataset.period === period", arg=period)
        if out:
            await page.screenshot(path=out / f"placeholder-{period}-390.png")
        for name, selector in (
            ("placeholderNote", ".v18-placeholder .v18-kicker"),
            ("placeholderTitle", "#v18-room-title"),
            ("placeholderLine", ".v18-placeholder-line"),
            ("placeholderButtons", ".v18-placeholder .v18-fault-actions"),
        ):
            groups[name] = await measure(page, ".v18-placeholder", selector)
        await page.goto(f"{url}?v18=1&grade=read#/magazine")
        await page.locator("#v18-mag-title").wait_for()
        await page.locator(".v18-card a").first.click()
        await page.locator(".content-page[data-from-magazine] .content-reading h1").wait_for()
        await page.evaluate("document.fonts.ready")
        await page.wait_for_function("(period) => document.documentElement.dataset.period === period", arg=period)
        # The page fades in and its title holds a focus ring: measure the settled paper, not the transition or the ring.
        await page.evaluate("Promise.all(document.getAnimations().map(a => a.finished.catch(() => {})))")
        await page.evaluate("document.activeElement?.blur()")
        if out:
            await page.screenshot(path=out / f"content-{period}-390.png")
        for name, selector in (
            ("contentTop", ".content-reading-top"),
            ("contentTitle", ".content-reading h1"),
            ("contentLead", ".content-lead"),
        ):
            groups[name] = await measure(page, ".content-page", selector)
        return {"period": period, "groups": groups, "pass": all(group["pass"] for group in groups.values())}
    finally:
        await ctx.close()


async def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True)
    parser.add_argument("--out", type=Path, help="new evidence directory")
    parser.add_argument("--console-only", action="store_true",
                        help="print results only: no screenshots, no JSON, nothing written")
    args = parser.parse_args(argv)
    if args.console_only == bool(args.out):
        parser.error("pass exactly one of --out (evidence) or --console-only")
    if args.out:
        args.out = rig.out_root(args.out)
        args.out.mkdir(parents=True, exist_ok=False)
    rig.env()
    from playwright.async_api import async_playwright

    rows = []
    async with async_playwright() as playwright:
        browser = await rig.launch(playwright)
        for period in PERIODS:
            row = await check_period(browser, args.url.rstrip("/") + "/", period, args.out)
            rows.append(row)
            low = [name for name, group in row["groups"].items() if not group["pass"]]
            print(period, "FAIL " + ", ".join(low) if low else "PASS", flush=True)
            for name in (row["groups"] if args.console_only else low):
                group = row["groups"][name]
                detail = "; ".join(f'{x["text"][:20]!r} {x["ratio"]}' for x in group["low"][:3]) or f'samples={group["samples"]} min={group["min"]}'
                print(f"  {name}: {'PASS' if group['pass'] else 'FAIL'} min={group['min']} {detail if not group['pass'] else ''}", flush=True)
        await browser.close()
    if args.out:
        (args.out / "read-contrast.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if all(row["pass"] for row in rows) else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
