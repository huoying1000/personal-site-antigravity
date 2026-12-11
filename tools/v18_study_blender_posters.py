"""Seven desktop Posters from the Blender study (one per period, 1440x900), replacing the old 14 (7 periods x 1440w/780w).
Frames are captured from the real 3D scene on the production build (same camera, window light frozen, steam still, clock frozen), the
lamp rim is knee-rolled like the old pipeline (no channel >= 250 in the decoded WebP: the Poster gate), then encoded with a quality search.
Usage: V18_URL=http://127.0.0.1:4541/ python tools/v18_study_blender_posters.py --frames <dir> [--sheet <file.webp>] [--limit 90000] [--no-capture]
Writes site/public/v18/poster/study-<period>-1440w.webp and posters.v1.json (1440w only). The OG share image is not touched."""
import argparse, asyncio, io, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import v18_rig as rig
import v18_study_blender_shots as shots
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

PERIODS = ["late_night", "predawn", "morning", "noon", "afternoon", "dusk", "night"]
POSTER_LIMIT = 140_000  # single-file gate of v18_poster_build.py
MEAN_LIMIT = 60_000


async def capture(frames):
    rig.env(); frames.mkdir(parents=True, exist_ok=True)
    from playwright.async_api import async_playwright
    async with async_playwright() as pw:
        browser = await rig.launch(pw)
        for p in PERIODS:
            r = await shots.shot(browser, p, 1440, 900, 1, frames, "", False, name=f"study-{p}-1440w.png"); print(r)
        await browser.close()


def knee(frames):
    """Roll the top of the range off (205..255 -> 205..232) and soften the glowing rim by 0.8 px, on the Poster copy only."""
    lut = [x if x <= 205 else round(205 + (x - 205) * 27 / 50) for x in range(256)]
    out = frames / "poster-src"; out.mkdir(exist_ok=True)
    for f in frames.glob("study-*-1440w.png"):
        g = Image.open(f).convert("RGB").point(lut * 3); a = np.array(g)
        m = Image.fromarray(((a.max(2) >= 200) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.5))
        m = np.array(m)[..., None] / 255.0
        blur = np.array(g.filter(ImageFilter.GaussianBlur(.8)))
        Image.fromarray((a * (1 - m) + blur * m).astype(np.uint8)).save(out / f.name)
    return out


def encode(frame, limit):
    for quality in range(90, 29, -2):
        data = io.BytesIO(); frame.save(data, "WEBP", quality=quality, method=6)
        if data.tell() <= limit and max(hi for _, hi in Image.open(io.BytesIO(data.getvalue())).convert("RGB").getextrema()) < 250:
            return data.getvalue(), quality
    raise ValueError(f"cannot meet {limit} bytes")


def build(src, public, limit):
    poster = public / "v18/poster"; manifest = {"schema": "v18/posters@1", "fallback": "afternoon", "study": {}, "placeholder": False}
    report = {}
    for p in PERIODS:
        frame = Image.open(src / f"study-{p}-1440w.png").convert("RGB")
        assert frame.size == (1440, 900), frame.size
        data, q = encode(frame, limit)
        url = f"v18/poster/study-{p}-1440w.webp"; (public / url).write_bytes(data)
        manifest["study"][p] = {"1440w": {"src": url, "width": 1440, "height": 900, "bytes": len(data)}}
        report[p] = {"bytes": len(data), "quality": q}
    (poster / "posters.v1.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf8")
    sizes = [v["bytes"] for v in report.values()]
    report["_summary"] = {"count": 7, "total": sum(sizes), "mean": round(sum(sizes) / 7), "max": max(sizes), "meanLimit": MEAN_LIMIT, "singleLimit": POSTER_LIMIT}
    print(json.dumps(report, indent=1)); return report


def sheet(public, out):
    man = json.loads((public / "v18/poster/posters.v1.json").read_text(encoding="utf8"))
    cw, ch, pad = 480, 300, 6
    img = Image.new("RGB", (pad + 4 * (cw + pad), pad + 2 * (ch + pad)), (24, 22, 20)); d = ImageDraw.Draw(img)
    for i, p in enumerate(PERIODS):
        im = Image.open(public / man["study"][p]["1440w"]["src"]).convert("RGB").resize((cw, ch), Image.Resampling.LANCZOS)
        x, y = pad + (i % 4) * (cw + pad), pad + (i // 4) * (ch + pad)
        img.paste(im, (x, y)); d.text((x + 6, y + 4), f"{p} {man['study'][p]['1440w']['bytes'] // 1000} kB", fill=(255, 255, 255))
    img.save(out, "WEBP", quality=84)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", required=True, type=Path); ap.add_argument("--sheet", type=Path); ap.add_argument("--limit", type=int, default=90_000)
    ap.add_argument("--no-capture", action="store_true")
    ap.add_argument("--public", type=Path, default=Path(__file__).resolve().parents[1] / "site/public")
    a = ap.parse_args()
    if not a.no_capture: asyncio.run(capture(a.frames))
    build(knee(a.frames), a.public, a.limit)
    if a.sheet: sheet(a.public, a.sheet)
