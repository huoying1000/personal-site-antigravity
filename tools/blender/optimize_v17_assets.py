"""Repack original baked V17 assets from a separate source directory."""
import argparse
import io
import json
import math
import struct
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

def optimize(source, target):
    assert source.resolve() != target.resolve()
    target.mkdir(parents=True, exist_ok=True)
    rows = []
    for name in ('desk-v17.glb', 'room-v17.glb'):
        data = (source / name).read_bytes()
        size = struct.unpack_from('<I', data, 12)[0]
        doc = json.loads(data[20:20 + size])
        with tempfile.TemporaryDirectory() as temp:
            args = []
            for image in doc['images']:
                if image['mimeType'] != 'image/png':
                    continue
                view = doc['bufferViews'][image['bufferView']]
                start = 28 + size + view.get('byteOffset', 0)
                original = Image.open(io.BytesIO(data[start:start + view['byteLength']]))
                texture = Path(temp) / 'texture.webp'
                original.save(texture, lossless=True, method=6, exact=True)
                assert Image.open(texture).convert('RGBA').tobytes() == original.convert('RGBA').tobytes()
                args.append(texture)
            subprocess.run(['node', Path(__file__).with_name('pack_v17_geometry.mjs'),
                            source / name, target / name, *args], check=True)
        rows.append(dict(file=name, before=len(data), after=(target / name).stat().st_size,
                         verifiedAccessors=len(doc['accessors'])))
    (target / 'plates').mkdir(exist_ok=True)
    for path in sorted((source / 'plates').glob('*.webp')):
        raw = path.read_bytes()
        image = Image.open(io.BytesIO(raw)).convert('RGB')
        candidate = io.BytesIO()
        image.save(candidate, 'WEBP', quality=82, method=6)
        new = candidate.getvalue()
        diff = ImageChops.difference(image, Image.open(io.BytesIO(new)).convert('RGB'))
        mse = sum(ImageStat.Stat(diff).sum2) / (image.width * image.height * 3)
        psnr = 10 * math.log10(255**2 / mse) if mse else 100
        use = len(new) < len(raw) and psnr >= 45
        dest = target / 'plates' / path.name
        dest.write_bytes(new if use else raw)
        rows.append(dict(file='plates/' + path.name, before=len(raw), after=dest.stat().st_size,
                         changed=use, psnrDb=round(psnr, 3) if use else None))
    return rows

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('target', type=Path)
    parser.add_argument('--report', type=Path, required=True)
    args = parser.parse_args()
    report = optimize(args.source, args.target)
    args.report.write_text(json.dumps(report, indent=2) + '\n', encoding='utf8')
