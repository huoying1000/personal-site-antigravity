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

from fetch_museum import ROOT, digest, write
from fetch_textures import get

SCRATCH = Path(os.environ.get("V18_BLENDER_TEMP", ROOT.parent / "website-cache/tmp/blender")) / "r1a"
DEST = ROOT / "site/public/v18/curated/textures"
QUALITY = {"color":85,"normal":90,"rough":80}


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


def periodic_edges(image, width, constant=False):
    pixels = np.array(image,dtype=np.float32)
    for axis in (0,1):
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
