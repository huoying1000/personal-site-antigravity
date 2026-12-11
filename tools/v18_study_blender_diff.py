"""Pixel diff of two period sets (same names), to show a GLB repack leaves the picture unchanged.
Usage: python tools/v18_study_blender_diff.py BASE_DIR NEW_DIR --out report.json
Regions (1440x900): "table" = desk, wainscot, floor, right bookshelf, i.e. y >= 470 minus the cup/steam box (870..1010 x 400..565);
"wall" = y < 470 minus the three intended changes (frame lift x 640..960 y 20..250, calendar x 400..500 y 150..290, clock x 1090..1220 y 40..160);
"all" = whole frame. Reported per period: mean abs diff (0..255), p99.9 abs diff, share of pixels with any channel differing by > 6."""
import argparse, json, sys
from pathlib import Path
import numpy as np
from PIL import Image

PERIODS = ["late_night", "predawn", "morning", "noon", "afternoon", "dusk", "night"]


def load(p): return np.asarray(Image.open(p).convert("RGB")).astype(np.int16)


def masks(h, w):
    table = np.zeros((h, w), bool); table[470:, :] = True; table[400:565, 870:1010] = False
    wall = np.zeros((h, w), bool); wall[:470, :] = True
    for x0, x1, y0, y1 in ((640, 960, 20, 250), (400, 500, 150, 290), (1090, 1220, 40, 160), (870, 1010, 400, 470)): wall[y0:y1, x0:x1] = False
    return {"table": table, "wall": wall, "all": np.ones((h, w), bool)}


def stat(d, m):
    v = d[m]
    return {"mean": round(float(v.mean()), 3), "p999": float(np.percentile(v, 99.9)), "share_gt6": round(float((v > 6).mean()), 5)}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("base"); ap.add_argument("new"); ap.add_argument("--out"); a = ap.parse_args()
    res = {}
    for p in PERIODS:
        b, n = load(Path(a.base) / f"{p}-1440.png"), load(Path(a.new) / f"{p}-1440.png")
        d = np.abs(b - n).max(-1); ms = masks(*d.shape)
        res[p] = {k: stat(d, m) for k, m in ms.items()}
        print(p, {k: (v["mean"], v["p999"], v["share_gt6"]) for k, v in res[p].items()})
    if a.out: Path(a.out).write_text(json.dumps(res, indent=1), encoding="utf8")


if __name__ == "__main__":
    main()
