"""Encode approved Blender PNG frames as first-screen WebP and a share preview."""

import argparse
import io
import json
from pathlib import Path

from PIL import Image, ImageOps


PERIODS = ("late_night", "predawn", "morning", "noon", "afternoon", "dusk", "night")
WIDTHS = (1440,)  # the desktop study is the only room with a Poster (phones read the magazine)
POSTER_LIMIT = 140_000
POSTER_MEAN_LIMIT = 60_000
POSTER_TOTAL_LIMIT = 2_500_000
SHARE_LIMIT = 150_000


def encode(frame, limit):
    for quality in range(88, 19, -4):
        data = io.BytesIO()
        frame.save(data, "WEBP", quality=quality, method=6)
        # 20.1b: lossy WebP overshoots bright edges, so a candidate must also stay below the 250 overexposure gate of check()
        if data.tell() <= limit and max(hi for _, hi in Image.open(io.BytesIO(data.getvalue())).convert("RGB").getextrema()) < 250:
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
                assets["share/og-1200x630.webp"] = encode(share, SHARE_LIMIT)

    sizes = [len(data) for name, data in assets.items() if name.startswith("v18/poster/")]
    if max(sizes) > POSTER_LIMIT or sum(sizes) > min(POSTER_MEAN_LIMIT * len(sizes), POSTER_TOTAL_LIMIT):
        raise ValueError("Poster size budget exceeded")
    manifest["placeholder"] = placeholder
    assets["v18/poster/posters.v1.json"] = (json.dumps(manifest, indent=2) + "\n").encode()
    for name, data in assets.items():
        path = public / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    print(json.dumps({"posters": len(sizes), "bytes": sum(sizes), "maxBytes": max(sizes),
                      "shareBytes": len(assets["share/og-1200x630.webp"])}))


def check(public):
    manifest = json.loads((public / "v18/poster/posters.v1.json").read_text(encoding="utf8"))
    if manifest.get("placeholder") or manifest["fallback"] != "afternoon" or set(manifest["study"]) != set(PERIODS):
        raise ValueError("Expected all seven approved study periods")
    posters = {}
    for period, views in manifest["study"].items():
        if set(views) != {f"{width}w" for width in WIDTHS}:
            raise ValueError(f"{period}: exactly the desktop width is required")
        for width in WIDTHS:
            item = views[f"{width}w"]
            expected = f"v18/poster/study-{period}-{width}w.webp"
            asset = public / expected
            size = asset.stat().st_size
            with Image.open(asset) as cover:
                if item["src"] != expected or size != item["bytes"] or cover.size != (width, item["height"]):
                    raise ValueError(f"{asset}: manifest does not match the published asset")
                maximum = max(upper for _, upper in cover.getextrema())
            if maximum >= 250:
                raise ValueError(f"{asset}: overexposure ({maximum})")
            posters[expected] = {"bytes": size, "maxChannel": maximum}
    sizes = [item["bytes"] for item in posters.values()]
    if max(sizes) > POSTER_LIMIT or sum(sizes) > min(POSTER_MEAN_LIMIT*len(sizes), POSTER_TOTAL_LIMIT):
        raise ValueError("Poster size budget exceeded")
    share = public / "share/og-1200x630.webp"
    with Image.open(share) as preview:
        if preview.size != (1200, 630) or share.stat().st_size > SHARE_LIMIT:
            raise ValueError("Invalid share preview dimensions or file size")
    print(json.dumps({"posters": posters, "maxBytes": max(sizes), "meanBytes": sum(sizes)/len(sizes),
                      "totalBytes": sum(sizes), "share": {"size": [1200, 630], "bytes": share.stat().st_size}}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, nargs="?", help="Directory containing study-<period>-<1440w|780w>.png frames")
    parser.add_argument("--public", type=Path, default=Path(__file__).resolve().parents[1] / "site/public")
    parser.add_argument("--placeholder", action="store_true", help="Use the two afternoon crops for all seven periods")
    parser.add_argument("--check", action="store_true", help="Validate all encoded posters and the share preview")
    args = parser.parse_args()
    if args.check:
        check(args.public)
    elif args.source:
        build(args.source, args.public, args.placeholder)
    else:
        parser.error("Provide a source directory or use --check")
