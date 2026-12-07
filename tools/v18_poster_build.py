"""Encode approved Blender PNG frames as first-screen WebP and a share preview."""

import argparse
import io
import json
from pathlib import Path

from PIL import Image, ImageOps


PERIODS = ("late_night", "predawn", "morning", "noon", "afternoon", "dusk", "night")
WIDTHS = (1440, 780)


def encode(frame, limit):
    for quality in range(88, 19, -4):
        data = io.BytesIO()
        frame.save(data, "WEBP", quality=quality, method=6)
        if data.tell() <= limit:
            return data.getvalue()
    raise ValueError(f"{frame.width}×{frame.height} cannot meet the {limit:,}-byte limit")


def build(source, public, placeholder):
    periods = ("afternoon",) if placeholder else PERIODS
    assets, manifest = {}, {"schema": "v18/posters@1", "fallback": "afternoon", "study": {}}
    for period in periods:
        manifest["study"][period] = {}
        for width in WIDTHS:
            key = f"{width}w"
            stem = f"study-{period}-{key}"
            with Image.open(source / f"{stem}.png") as original:
                frame = ImageOps.exif_transpose(original).convert("RGB")
            height = round(frame.height * width / frame.width)
            data = encode(frame.resize((width, height), Image.Resampling.LANCZOS), 60_000)
            url = f"v18/poster/{stem}.webp"
            assets[url] = data
            manifest["study"][period][key] = {"src": url, "width": width, "height": height, "bytes": len(data)}
            if period == "afternoon" and width == 1440:
                share = ImageOps.fit(frame, (1200, 630), Image.Resampling.LANCZOS)
                assets["share/og-1200x630.webp"] = encode(share, 150_000)

    sizes = [len(data) for name, data in assets.items() if name.startswith("v18/poster/")]
    if max(sizes) > 140_000 or sum(sizes) > min(60_000 * len(sizes), 2_500_000):
        raise ValueError("Poster size budget exceeded")
    manifest["placeholder"] = placeholder
    assets["v18/poster/posters.v1.json"] = (json.dumps(manifest, indent=2) + "\n").encode()
    for name, data in assets.items():
        path = public / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    print(json.dumps({"posters": len(sizes), "bytes": sum(sizes), "maxBytes": max(sizes),
                      "shareBytes": len(assets["share/og-1200x630.webp"])}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Directory containing study-<period>-<1440w|780w>.png frames")
    parser.add_argument("--public", type=Path, default=Path(__file__).resolve().parents[1] / "site/public")
    parser.add_argument("--placeholder", action="store_true", help="Use the two afternoon crops for all seven periods")
    args = parser.parse_args()
    build(args.source, args.public, args.placeholder)
