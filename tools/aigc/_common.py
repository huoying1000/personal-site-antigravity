"""Shared deterministic asset I/O. All manifest paths are repository relative."""
import argparse
import hashlib
import io
import json
import subprocess
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
PUBLIC = Path("site/public/v18/aigc")
EVIDENCE = Path("交付/V18_视觉验收/18.4")
MANIFEST = Path("tools/aigc/seeds.json")
PAPER = ("#efe8dc", "#e4dacf", "#d9cbb4")
INK = ("#1f1a17", "#382b24")
ACCENT = ("#a4553a", "#c89b4a", "#7d8a6a", "#3b4a63")


def rng(seed):
    return np.random.Generator(np.random.PCG64(seed))


def parser():
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, default=ROOT, help="Separate output root for verification")
    return p


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def webp(image, size, start, floor, limit):
    resized = image if image.size == size else image.resize(size, 1)
    for quality in range(start, floor - 1, -1):
        buf = io.BytesIO()
        resized.save(buf, "WEBP", quality=quality, method=6)
        if buf.tell() <= limit:
            return buf.getvalue(), quality
    raise ValueError(f"{size} exceeds {limit} bytes at quality {floor}")


def record(root, script, key, seed, params, paths):
    relative = Path(script).resolve().relative_to(ROOT).as_posix()
    blob = subprocess.check_output(["git", "hash-object", relative], cwd=ROOT, text=True).strip()
    outputs = []
    for path in paths:
        data = (root / path).read_bytes()
        outputs.append(dict(path=path.as_posix(), sha256=hashlib.sha256(data).hexdigest(), bytes=len(data)))
    return dict(id=key, script=relative, scriptBlob=blob, seed=seed, params=params,
                outputs=outputs, license="procedural-original")


def register(root, records):
    path = root / MANIFEST
    old = json.loads(path.read_bytes()) if path.is_file() else []
    scripts = {r["script"] for r in records}
    merged = sorted([r for r in old if r["script"] not in scripts] + records, key=lambda r: r["id"])
    save(path, (json.dumps(merged, ensure_ascii=False, indent=2) + "\n").encode())


def svg(box):
    return ET.Element("svg", xmlns="http://www.w3.org/2000/svg", viewBox=box,
                      fill="none", stroke="currentColor")


def element(parent, tag, **attrs):
    formatted = {k.replace("_", "-"): f"{v:.2f}" if isinstance(v, (float, int)) else v
                 for k, v in attrs.items()}
    return ET.SubElement(parent, tag, dict(sorted(formatted.items())))


def slot(parent, name, x, y, width, height):
    element(parent, "rect", data_slot=name, stroke="none", fill="none", x=x, y=y, width=width, height=height)


def write_svg(root, script, directory, name, index, seed, drawing, params):
    path = PUBLIC / directory / f"{name}-{index:02}.svg"
    save(root / path, ET.tostring(drawing, encoding="utf-8"))
    return record(root, script, f"aigc-{name}-{index:02}-{seed}", seed, params, [path])
