"""Shared Playwright helpers for the 19.4a acceptance tools (real GPU, loopback preview, fixed clock)."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
URL = os.environ.get("V18_URL", "http://127.0.0.1:4285/")
# period -> a fixed local time well inside the period (gallery-periods.js anchors)
PERIOD_TIME = {"late_night": "2026-12-07T02:30:00", "predawn": "2026-12-07T06:00:00",
               "morning": "2026-12-07T09:00:00", "noon": "2026-12-07T13:00:00",
               "afternoon": "2026-12-07T15:40:00", "dusk": "2026-12-07T19:00:00",
               "night": "2026-12-07T21:40:00"}
PERIOD_LABEL = {"late_night": "深夜", "predawn": "黎明前", "morning": "清晨", "noon": "正午",
                "afternoon": "午后", "dusk": "黄昏", "night": "夜晚"}


EVIDENCE = ROOT / "交付/V18_视觉验收"
SEALED_MARKERS = ("evidence-manifest.json", "收据.md")


def out_root(arg):
    """C5: the destination of a capture run, always passed explicitly. Refuses a missing value and any path inside an
    already sealed stage folder (one holding evidence-manifest.json or 收据.md), so a rerun cannot overwrite history.
    Reports and screenshots both hang off the returned root (metrics/, screenshots/)."""
    if not arg:
        raise SystemExit("--out is required: pass the destination folder explicitly (no stage folder is assumed)")
    root = Path(arg).resolve()
    try:
        stage = EVIDENCE.resolve() / root.relative_to(EVIDENCE.resolve()).parts[0]
    except (ValueError, IndexError):
        return root
    sealed = [m for m in SEALED_MARKERS if (stage / m).is_file()]
    if sealed:
        raise SystemExit(f"--out {root} is inside the sealed stage folder {stage.name} ({', '.join(sealed)} present); pick a new destination")
    return root


def env():
    os.environ["PLAYWRIGHT_BROWSERS_PATH"] = "D:/CodexSiteHandoff/website-cache/playwright"
    for key in ("TMP", "TEMP", "TMPDIR"):
        os.environ[key] = "D:/CodexSiteHandoff/website-cache/tmp"


async def launch(playwright, engine="chromium"):
    """Real GPU (no swiftshader). Returns the browser."""
    kind = getattr(playwright, engine)
    flags = ["--disable-breakpad", "--disable-crash-reporter"] if engine == "chromium" else []
    return await kind.launch(args=flags, **({"channel": "chromium"} if engine == "chromium" else {}))


async def renderer_info(page):
    return await page.evaluate("""() => { const c = document.createElement('canvas');
      const gl = c.getContext('webgl2') || c.getContext('webgl'); if (!gl) return null;
      const e = gl.getExtension('WEBGL_debug_renderer_info');
      return e ? gl.getParameter(e.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER); }""")


async def open_study(browser, period, width, height, dpr=1, grade="lite", reduced=False, mobile=None, path="?v18=1"):
    context = await browser.new_context(
        viewport={"width": width, "height": height}, device_scale_factor=dpr,
        is_mobile=(width < 600) if mobile is None else mobile, has_touch=(width < 600) if mobile is None else mobile,
        reduced_motion="reduce" if reduced else "no-preference", service_workers="block")
    page = await context.new_page()
    await page.clock.install(time=PERIOD_TIME[period])
    await page.clock.resume()
    sep = "&" if "?" in path else "?"
    await page.goto(f"{URL}{path}{sep}grade={grade}#/study" if grade else f"{URL}{path}#/study", wait_until="load")
    return context, page
