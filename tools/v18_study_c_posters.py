"""20.1b: capture the study's seven periods x (1440w, 780w) Posters from the real 3D frame (same build, same camera pose, window drift frozen),
encode them with tools/v18_poster_build.py (<= 60 kB each, quality searched), refresh posters.v1.json and write a 14-cell contact sheet.
Usage: V18_URL=http://127.0.0.1:4421/ python tools/v18_study_c_posters.py --frames <dir> [--sheet <file.webp>] [--no-capture]
(The OG share image is left as it was; restore it with git checkout if the builder rewrote it.)"""
import argparse, asyncio, subprocess, sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import v18_rig as rig
import v18_study_c_shots as shots
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

PERIODS = ["late_night", "predawn", "morning", "noon", "afternoon", "dusk", "night"]
# 780w: the Poster fills the 100svh stage before the quality bar mounts, so the capture viewport leaves 192 px for the bar (stage = 844 px).
VIEWS = {"1440w": (1440, 900, 1), "780w": (390, 844 + 192, 2)}


async def capture(frames):
    rig.env(); frames.mkdir(parents=True, exist_ok=True)
    from playwright.async_api import async_playwright
    async with async_playwright() as pw:
        browser = await rig.launch(pw)
        for p in PERIODS:
            for key, (w, h, dpr) in VIEWS.items():
                r = await shots.shot(browser, "one", p, w, h, dpr, frames, name=f"study-{p}-{key}.png"); print(r)
        await browser.close()


def knee(frames):
    """The lamp shade's glowing rim clips to 255 in the 3D frame, and lossy WebP rings past 250 on its edge, which the Poster gate
    (v18_poster_build --check: no channel >= 250) rejects. On the Poster copy only (the 3D frame is untouched): roll the top of the range
    off (205..255 -> 205..232) and soften the rim edge by 0.8 px (mask = pixels >= 200, grown 5 px and feathered)."""
    lut = [x if x <= 205 else round(205 + (x - 205) * 27 / 50) for x in range(256)]
    out = frames / "poster-src"; out.mkdir(exist_ok=True)
    for f in frames.glob("study-*-*w.png"):
        g = Image.open(f).convert("RGB").point(lut * 3); a = np.array(g)
        m = Image.fromarray(((a.max(2) >= 200) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.5))
        m = np.array(m)[..., None] / 255.0
        blur = np.array(g.filter(ImageFilter.GaussianBlur(.8)))
        Image.fromarray((a * (1 - m) + blur * m).astype(np.uint8)).save(out / f.name)
    return out


def sheet(public, out):
    man = json.loads((public / "v18/poster/posters.v1.json").read_text(encoding="utf8"))
    cell_w, cell_h, pad = 360, 225, 6
    W = pad + 7 * (cell_w + pad); H = pad + (cell_h + pad) + (cell_h * 1688 // 780 // 2 + pad) + 4
    top = cell_w * 1688 // 780
    img = Image.new("RGB", (W, pad * 3 + cell_h + top), (24, 22, 20)); d = ImageDraw.Draw(img)
    for i, p in enumerate(PERIODS):
        for row, key in enumerate(("1440w", "780w")):
            im = Image.open(public / man["study"][p][key]["src"]).convert("RGB")
            im = im.resize((cell_w, cell_h if row == 0 else top), Image.Resampling.LANCZOS)
            x, y = pad + i * (cell_w + pad), pad if row == 0 else pad * 2 + cell_h
            img.paste(im, (x, y)); d.text((x + 6, y + 4), f"{p} {key} {man['study'][p][key]['bytes'] // 1000} kB", fill=(255, 255, 255))
    img.save(out, "WEBP", quality=82)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", required=True, type=Path); ap.add_argument("--sheet", type=Path); ap.add_argument("--no-capture", action="store_true")
    a = ap.parse_args(); root = Path(__file__).resolve().parents[1]
    if not a.no_capture:
        asyncio.run(capture(a.frames))
    src = knee(a.frames)
    subprocess.run([sys.executable, str(root / "tools/v18_poster_build.py"), str(src)], check=True)
    subprocess.run(["git", "checkout", "--", "site/public/share/og-1200x630.webp"], cwd=root)
    if a.sheet: print(sheet(root / "site/public", a.sheet))
