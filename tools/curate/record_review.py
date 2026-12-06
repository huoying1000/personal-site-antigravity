"""Validate selected maps, preserve the two-angle and wall evidence, and report the print gate."""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from fetch_museum import REGISTRY, ROOT, digest, write
from process_prints import EVIDENCE, prepare_wall
from process_textures import SCRATCH, prepare

LABELS = {"paper-cotton":"棉浆纸", "paper-laid":"直纹纸", "linen":"亚麻布", "kraft":"牛皮纸"}


def read(path):
    return json.loads(path.read_bytes())


def document(p,d):
    write(p,(json.dumps(d,ensure_ascii=False,indent=2)+"\n").encode())


def artifact(path):
    with Image.open(path) as im:
        size=list(im.size)
    return dict(path=path.relative_to(ROOT).as_posix(),sha256=digest(path.read_bytes()),dimensions=size)


def visual_evidence():
    renders=SCRATCH/"renders"
    EVIDENCE.mkdir(parents=True,exist_ok=True)
    wall=EVIDENCE/"wall-review.webp"
    with Image.open(renders/"wall.png") as frame:
        frame.save(wall,"WEBP",quality=92,method=6)
    sheet=Image.new("RGB",(2400,1730),"#eee8dc")
    title=ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",58)
    label=ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",31)
    draw=ImageDraw.Draw(sheet)
    draw.text((65,35),"纸与布 · 掠射光实测",font=title,fill="#382a20")
    for col,(slot,name) in enumerate(LABELS.items()):
        x=65+col*570
        draw.text((x,145),name,font=label,fill="#46372a")
        for row,angle in enumerate((15,45)):
            y=210+row*740
            with Image.open(renders/f"{slot}-{angle}.png") as frame:
                # Keep each material in the same frame and at the same scale.
                sheet.paste(frame.resize((545,386),Image.Resampling.LANCZOS),(x,y))
                region=frame.crop((185,140,470,335))
                sheet.paste(region.resize((545,270),Image.Resampling.LANCZOS),(x,y+390))
            draw.text((x,y+680),f"{angle}° · 纤维局部",font=label,fill="#46372a")
    proof=EVIDENCE/"material-review.webp"
    sheet.save(proof,"WEBP",quality=91,method=6)
    return artifact(wall),artifact(proof)


def main():
    ledger=read(REGISTRY)
    mats=read(SCRATCH/"textures.json")
    if len(mats)==18:
        mats+=read(SCRATCH/"linen.json")
    prints=read(SCRATCH/"prints.json")
    expected={(slot,role,res) for slot in LABELS for role in ("color","normal","rough") for res in (512,1024)}
    assert len(mats)==24 and {(r["slot"],r["map"],r["dimensions"][0]) for r in mats}==expected
    assert len(prints)==16 and all(row["crop"] is None for row in prints)
    keep = []
    for row in mats:
        maximum=160_000 if row["dimensions"][0]==1024 else 50_000
        if row["bytes"]>maximum or max(row["seamRatios"])>1.5:
            raise ValueError(row["path"])
        pick=ledger["textureSelection"][row["slot"]]
        row.update(license=dict(kind="CC0-1.0",url=pick["url"]),sourceTechnique=pick["sourceTechnique"])
        keep.append(row)
    print_pass=all(row["accepted"] for row in prints)
    if print_pass:
        for row in prints:
            row["license"]=next(p["license"] for p in ledger["prints"] if p["id"]==row["id"])
        keep.extend(prints)
    legacy=sum(p.stat().st_size for p in (ROOT/"site/public/v18/aigc").rglob("*") if p.is_file())
    candidate_total=sum(row["bytes"] for row in keep)+legacy
    if candidate_total>3_500_000:
        raise ValueError(f"Production v18 art would exceed 3.5 MB: {candidate_total}")
    for row in keep:
        path=Path(row["path"])
        data=(SCRATCH/"encoded"/path.name).read_bytes()
        if digest(data)!=row["sha256"] or len(data)!=row["bytes"]:
            raise ValueError(f"Processed file has changed: {path}")
        write(ROOT/path,data)
    ledger["outputs"]=keep
    document(REGISTRY,ledger)
    wall,material=visual_evidence()
    lossless=SCRATCH/"uncompressed-delta.json"
    receipt=dict(method="Mean CIELAB Delta E 1976, resized back to each original size; no crop",
                 printGate="PASS" if print_pass else "FAIL",measuredPrints=prints,
                 resizeOnlyDelta=read(lossless) if lossless.is_file() else None,
                 materialOutputs=mats,siteBytes=candidate_total,siteLimit=3_500_000,
                 wallReview=wall,materialReview=material,
                 artworkReleaseCount=8 if print_pass else 0)
    document(EVIDENCE/"selected-review.json",receipt)
    print(receipt["printGate"],candidate_total)


def prepare_inputs():
    ledger=read(REGISTRY)
    for name,rows in (("textures",prepare(ledger["textureSelection"])),
                      ("prints",prepare_wall(ledger))):
        for row in rows:
            write(SCRATCH/"encoded"/Path(row["path"]).name,row.pop("content"))
        document(SCRATCH/(name+".json"),rows)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--prepare",action="store_true",help="Fetch and encode before the Blender evidence render")
    if cli.parse_args().prepare:
        prepare_inputs()
    else:
        main()
