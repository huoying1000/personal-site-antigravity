"""Derive the approved CC0 surface maps and record their official source bytes."""
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
import json
import os
from pathlib import Path
from urllib.parse import urlsplit
from zipfile import ZipFile

import numpy as np
from PIL import Image, ImageFilter

from fetch_museum import REGISTRY, ROOT, digest, write
from fetch_textures import get

SCRATCH = Path(os.environ.get("V18_BLENDER_TEMP", ROOT.parent / "website-cache/tmp/blender")) / "r1a"
DEST = ROOT / "site/public/v18/curated/textures"
QUALITY = {"color":85,"normal":90,"rough":80}
LAID = {
    "kind": "procedural laid-line overlay", "seed": 1841202, "tileMm": 100,
    "laidPitchMm": 1, "chainPitchMm": 25, "laidDepthMm": .018,
    "chainDepthMm": .035, "chainWidthMm": .78, "roughnessDelta": .035,
    "channels": ["Normal", "Roughness"],
    "sourceDetailGain": .075, "normalQuantizationStep": 4, "roughnessQuantizationStep": 6,
    "edgeFeatherPx": 2,
}


def cache(url):
    host = urlsplit(url).hostname
    if urlsplit(url).scheme != "https" or host not in {
        "ambientcg.com","api.polyhaven.com","dl.polyhaven.org","dl.polyhaven.com",
        "ambientcg-downloads.s3.us-east-1.amazonaws.com","acg-download.struffelproductions.com",
    }:
        raise ValueError(f"Unofficial texture source: {url}")
    path = SCRATCH / ("texture-"+digest(url.encode())[:16])
    if not path.is_file():
        write(path,get(url))
    return path.read_bytes()


def source_maps(id):
    if id == "rough_linen":
        master = "https://api.polyhaven.com/files/rough_linen"
        data = json.loads(cache(master))
        keys = {"color":"Diffuse","normal":"nor_gl","rough":"Rough"}
        for role,key in keys.items():
            record = data[key]["2k"]
            url = next(record[typ]["url"] for typ in ("jpg","png") if typ in record)
            yield role, url, None, cache(url), False
    else:
        url = f"https://ambientcg.com/get?file={id}_2K-JPG.zip"
        with ZipFile(BytesIO(cache(url))) as pack:
            files = pack.namelist()
            for role, suffix in {"color":"Color","normal":"NormalGL","rough":"Roughness"}.items():
                member = next((p for p in files if p.endswith(f"_{suffix}.jpg")),None)
                flip = role == "normal" and member is None
                if flip:
                    member = next(p for p in files if p.endswith("_NormalDX.jpg"))
                if not member:
                    raise ValueError(f"Missing {role} in source package {id}")
                yield role,url,member,pack.read(member),flip


def measure(image):
    data = np.asarray(image,dtype=np.float32)
    ratios=[]
    for axis in (0,1):
        edge = np.abs(np.take(data,0,axis)-np.take(data,-1,axis)).mean()
        inner = np.abs(np.diff(data,axis=axis)).mean()
        ratios.append(float(edge/max(inner,1e-9)))
    return ratios


def normalize(image):
    n = np.asarray(image,dtype=np.float32)/127.5-1
    norm = np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-9)
    return Image.fromarray(np.rint(np.clip(n/norm,-1,1)*127.5+127.5).astype(np.uint8))


def periodic_edges(image, width, constant=False, axes=(0,1)):
    pixels = np.array(image,dtype=np.float32)
    for axis in axes:
        strip = pixels.swapaxes(0,axis)
        common = pixels.mean(axis=(0,1)) if constant else (strip[0]+strip[-1])/2
        for i in range(width):
            t = max(0,(i-width/3)/(width-width/3))
            strip[i] = common*(1-t)+strip[i]*t
            strip[-1-i] = common*(1-t)+strip[-1-i]*t
    return Image.fromarray(np.rint(pixels).astype(np.uint8))


def encode_tile(image,role,side,maximum):
    resized=image.resize((side,side),Image.Resampling.LANCZOS)
    for radius in (0.,.35,.55,.75,1.,1.25,1.5,2.,2.5,3.):
        prepared=resized.filter(ImageFilter.GaussianBlur(radius)) if radius else resized
        if role=="normal":
            prepared=normalize(prepared)
        for edge in (0,8,16,24,32,-24,-32,-48):
            tile=periodic_edges(prepared,abs(edge),constant=edge<0) if edge else prepared
            buf=BytesIO()
            tile.save(buf,"WEBP",quality=QUALITY[role],method=6)
            data=buf.getvalue()
            with Image.open(BytesIO(data)) as decoded:
                seam=measure(decoded)
            if len(data)<=maximum and max(seam)<=1.5:
                return data,seam,radius,edge

    raise ValueError(f"{role} {side}: no fixed-quality fit at {maximum} bytes and max ratio 1.5")



def prepare_material(item):
    slot,pick=item
    records=[]
    for role,url,member,raw,flip in source_maps(pick["id"]):
        with Image.open(BytesIO(raw)) as original:
            if 2048 not in original.size:
                raise ValueError(f"{slot} {role}: unexpected source size {original.size}")
            size=list(original.size)
            image=original.convert("L" if role=="rough" else "RGB")
        if flip:
            r,g,b=image.split()
            image=Image.merge("RGB",(r,g.point(lambda x:255-x),b))
        for side,maximum in ((1024,160_000),(512,50_000)):
            try:
                content,seam,radius,edge=encode_tile(image,role,side,maximum)
            except ValueError as error:
                raise ValueError(f"{slot}: {error}") from error
            name=f"{slot}-{role}-{side}.webp"
            if len(content)>maximum or max(seam)>1.5:
                print("Texture check",name,len(content),seam,flush=True)
            records.append(dict(path=(DEST/name).relative_to(ROOT).as_posix(), map=role,
                slot=slot,asset=pick["id"],dimensions=[side,side],bytes=len(content),sha256=digest(content),
                originalSha256=digest(raw),originalUrl=url,originalMember=member,normalFlipped=flip,
                seamRatios=seam,quality=QUALITY[role],sourceDimensions=size,prefilterRadiusPx=radius,edgeFeatherPx=edge,content=content))
    return records


def prepare(selection):
    with ThreadPoolExecutor(max_workers=4) as pool:
        return [record for group in pool.map(prepare_material,selection.items()) for record in group]


def laid_overlay(image, role, side):
    """Combine source slopes with a periodic physical height field in millimetres."""
    p = LAID
    rng = np.random.default_rng(p["seed"])
    step = p["tileMm"] / side
    x = (np.arange(side, dtype=np.float32)[None, :] + .5) * step
    y = (np.arange(side, dtype=np.float32)[:, None] + .5) * step
    tau = 2 * np.pi
    # Join in the quiet part between laid lines and between two chain lines.
    laid_phase = np.pi
    laid = (.5 + .5 * np.cos(tau * y / p["laidPitchMm"] + laid_phase)) ** 3
    chain_phase = p["chainPitchMm"]/2 + rng.uniform(-.2, .2)
    distance = (x + chain_phase + p["chainPitchMm"]/2) % p["chainPitchMm"] - p["chainPitchMm"]/2
    chain = np.exp(-.5 * (distance / p["chainWidthMm"]) ** 2)
    height = -p["laidDepthMm"] * laid - p["chainDepthMm"] * chain
    source = np.asarray(image)
    centre = np.median(source, axis=(0,1)).astype(np.float32)
    image = Image.fromarray(np.rint((source-centre)*p["sourceDetailGain"]+centre).astype(np.uint8))
    original = image.resize((side, side), Image.Resampling.LANCZOS)
    if role == "rough":
        base = periodic_edges(original.filter(ImageFilter.GaussianBlur(.85)), 16)
        rough = np.asarray(base, dtype=np.float32) + 255*p["roughnessDelta"]*(laid+.55*chain-.30)
        tile = Image.fromarray(np.rint(np.clip(rough, 0, 255)).astype(np.uint8))
        return packed_overlay(tile, p["roughnessQuantizationStep"])
    # Source slopes are left in place. Use enough prefiltering to keep the
    # 1 mm lines readable in small maps without aliasing the paper fibres.
    base = periodic_edges(original.filter(ImageFilter.GaussianBlur(1.15)), 16)
    vector = np.asarray(base, dtype=np.float32) / 127.5 - 1
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) / (2 * step)
    dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) / (2 * step)
    vector[..., 0] -= dx * vector[..., 2]
    vector[..., 1] += dy * vector[..., 2]
    vector /= np.linalg.norm(vector, axis=-1, keepdims=True).clip(1e-6)
    result = Image.fromarray(np.rint(np.clip(vector, -1, 1)*127.5+127.5).astype(np.uint8))
    return packed_overlay(periodic_edges(result, 10, axes=(1,)), p["normalQuantizationStep"])


def packed_overlay(image, step):
    joined = periodic_edges(image, LAID["edgeFeatherPx"])
    bands = np.rint(np.asarray(joined, dtype=np.float32)/step)*step
    return Image.fromarray(bands.clip(0, 255).astype(np.uint8))


def revise_paper_slots():
    ledger = json.loads(REGISTRY.read_bytes())
    selection = ledger["textureSelection"]
    kraft_from = "kraft" if selection["kraft"]["id"] == "Paper004" else "paper-laid"
    paper002 = selection["paper-laid"] if kraft_from == "kraft" else selection["kraft"]
    current = ledger["outputs"]
    rows = []
    for role, url, member, raw, flip in source_maps("Paper002"):
        with Image.open(BytesIO(raw)) as source:
            image = source.convert("L" if role == "rough" else "RGB")
        if flip:
            r, g, b = image.split()
            image = Image.merge("RGB", (r, g.point(lambda value: 255-value), b))
        for side, limit in ((1024, 160_000), (512, 50_000)):
            tile = image.resize((side, side), Image.Resampling.LANCZOS) if role == "color" else laid_overlay(image, role, side)
            payload = BytesIO()
            quality = (90 if side == 512 else QUALITY[role]) if role == "color" else 75
            tile.save(payload, "WEBP", quality=quality, method=6 if role=="color" else 5, lossless=role!="color")
            data = payload.getvalue()
            with Image.open(BytesIO(data)) as decoded:
                seam = measure(decoded)
            if max(seam) > 1.5 or len(data) > limit:
                raise ValueError(f"paper-laid {role} {side}: {len(data)} B, seam {seam}")
            path = DEST / f"paper-laid-{role}-{side}.webp"
            entry = dict(path=path.relative_to(ROOT).as_posix(), map=role, slot="paper-laid", asset="Paper002",
                         dimensions=[side,side],bytes=len(data),sha256=digest(data),
                         originalSha256=digest(raw),originalUrl=url,originalMember=member,normalFlipped=flip,
                         seamRatios=seam,quality=quality,sourceDimensions=list(image.size),
                         sourceTechnique="Approximation",
                         license={"kind":"CC0-1.0","url":"https://ambientcg.com/view?id=Paper002"})
            if role == "color":
                entry["colorTreatment"] = "Official RGB; resize and WebP encoding only"
            else:
                entry["overlay"] = LAID
                entry["webpLossless"] = True
            rows.append((entry, data))
    for source in current:
        if source.get("slot") == kraft_from:
            data = (ROOT/source["path"]).read_bytes()
            if source["asset"] != "Paper004" or digest(data) != source["sha256"]:
                raise ValueError(f"Unexpected original Paper004 map: {source['path']}")
            rows.append((dict(source, slot="kraft", path=source["path"].replace("paper-laid-", "kraft-")), data))
    selection["paper-laid"] = dict(paper002, reason="作者选定米白 Paper002，保留官方原色并加横帘纹和链线", overlay=LAID)
    selection["kraft"] = {"id":"Paper004","reason":"作者指定棕色包装纸","url":"https://ambientcg.com/view?id=Paper004",
                          "license":"CC0-1.0","sourceTechnique":"Approximation"}
    for row, data in rows:
        write(ROOT/row["path"], data)
    ledger["outputs"] = [row for row in current if row.get("slot") not in {"paper-laid", "kraft"}] + [row for row, _ in rows]
    write(REGISTRY, (json.dumps(ledger, ensure_ascii=False, indent=2)+"\n").encode())
    for row, _ in rows:
        print(row["path"],row["bytes"],row["seamRatios"],flush=True)


if __name__ == "__main__":
    revise_paper_slots()
