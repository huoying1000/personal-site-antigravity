"""20.1b: compose the Blender bake (blender-R/B/cov .npy from tools/blender/bake_study_c_lightmap.py) into a lightmap WebP with the Chromium
baker's exact layout (R sun, G 0, B AO, constant bookcase texel, dilation, flip) and compare it texel-wise with the Chromium map (site/public/v18/study-c/lightmap-one.webp).
Usage: python tools/v18_study_c_blender_compose.py --dir DIR [--out DIR/lightmap-blender.webp] [--quality 85]"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def dilate(img, valid, iters=8):
    img = img.astype(np.float32); valid = valid.copy()
    for _ in range(iters):
        acc = np.zeros_like(img); cnt = np.zeros(valid.shape, np.float32)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0: continue
                v = np.roll(np.roll(valid, dy, 0), dx, 1); a = np.roll(np.roll(img, dy, 0), dx, 1)
                acc += a * v[..., None]; cnt += v
        fill = (~valid) & (cnt > 0)
        img[fill] = acc[fill] / cnt[fill][:, None]; valid = valid | fill
    return img


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--dir", required=True); ap.add_argument("--out", default=""); ap.add_argument("--quality", type=int, default=85)
    a = ap.parse_args(); d = Path(a.dir)
    R, B, cov = (np.load(d / f"blender-{k}.npy") for k in ("R", "B", "cov")); S = R.shape[0]
    atlas = json.loads((d / "atlas.json").read_text(encoding="utf8"))
    valid = cov > .5
    img = np.stack([np.clip(R, 0, 1) * 255, np.zeros_like(R), np.clip(B, 0, 1) * 255], -1)
    img[~valid] = 0
    img[:10, :10] = (255, 0, 204); valid[:10, :10] = True
    img = dilate(img, valid)
    img = np.flipud(img).clip(0, 255).round().astype(np.uint8)
    out = Path(a.out or d / "lightmap-blender.webp"); Image.fromarray(img).save(out, "WEBP", quality=a.quality, method=6)
    ref = np.asarray(Image.open(ROOT / "site/public/v18/study-c/lightmap-one.webp").convert("RGB")).astype(np.float32)
    mine = np.asarray(Image.open(out).convert("RGB")).astype(np.float32)
    m = np.flipud(valid)  # covered texels in file orientation
    m[:12, :12] = False
    stat = {"file": str(out), "bytes": out.stat().st_size, "chromiumBytes": (ROOT / "site/public/v18/study-c/lightmap-one.webp").stat().st_size, "coveredTexels": int(m.sum())}
    front = np.flipud(np.load(d / "blender-cos.npy") > .05) & m  # sun visibility only matters where the surface faces the sun (the runtime multiplies by N.L)
    stat["frontFacingTexels"] = int(front.sum())
    for ch, name in ((0, "R_sun"), (2, "B_ao")):
        mm = front if ch == 0 else m
        x, y = ref[..., ch][mm] / 255, mine[..., ch][mm] / 255
        stat[name] = {"meanAbsDiff": round(float(np.abs(x - y).mean()), 4), "p95AbsDiff": round(float(np.percentile(np.abs(x - y), 95)), 4),
                      "corr": round(float(np.corrcoef(x, y)[0, 1]), 4), "meanChromium": round(float(x.mean()), 4), "meanBlender": round(float(y.mean()), 4),
                      "binaryDisagree": round(float(((x > .5) != (y > .5)).mean()), 4) if ch == 0 else None,
                      "shadowedChromium": round(float((x < .5).mean()), 4) if ch == 0 else None, "shadowedBlender": round(float((y < .5).mean()), 4) if ch == 0 else None}
    (d / "compare.json").write_text(json.dumps(stat, indent=1), encoding="utf8"); print(json.dumps(stat, indent=1))


main()
