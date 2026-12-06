"""Prepare SVG masks in Edge, bake the 14 Blender stills, and pack verified WebP."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2]
PUBLIC=ROOT/"site/public/v18"
EVIDENCE=ROOT/"交付/V18_视觉验收/18.4-r1b"
REGISTRY=ROOT/"tools/curate/registry.json"
WORK=Path(os.environ.get("V18_BLENDER_TEMP",ROOT.parent/"website-cache/tmp/blender"))/"r1b-author-final"
sys.path.insert(0,str(ROOT/"tools/aigc"))
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ephemera_design import pigment, ticket
CASES=[
    *((f"exlibris-{i:02}","exlibris","bookplate",1860+i) for i in (1,2,5,6,7,8)),
    *((f"postmark-{i:02}","postmarks","postmark",1880+i) for i in range(1,5)),
    *((f"stub-{i:02}","stubs","ticket",1890+i) for i in range(1,5)),
]


def save(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(data)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def masks():
    from playwright.sync_api import sync_playwright
    from PIL import Image, ImageFilter

    with sync_playwright() as p:
        browser=p.chromium.launch(channel="msedge",args=["--disable-background-networking"])
        page=browser.new_page(offline=True,device_scale_factor=1)
        for id,folder,style,seed in CASES:
            w,h={"bookplate":(640,832),"postmark":(800,475),"ticket":(800,331)}[style]
            scale={"bookplate":97,"postmark":86,"ticket":100}[style]
            if style=="ticket":
                spec=ticket(seed)
                h=round(w*spec["height"]/spec["width"])
            svg=(PUBLIC/"aigc"/folder/(id+".svg")).read_text("utf8")
            assert "<text" not in svg and "<image" not in svg
            css=f"body{{margin:0;background:#000;color:#fff;height:100vh;display:grid;place-items:center}}svg{{width:{scale}%;height:{scale}%}}[data-cut]{{visibility:hidden}}"
            page.set_viewport_size({"width":w,"height":h})
            page.set_content(f"<style>{css}</style>"+svg)
            raw=page.screenshot()
            if style=="postmark":
                # 0.15 mm ink bleed at 800 px over the 160 mm card.
                im=Image.open(io.BytesIO(raw)).convert("L").filter(ImageFilter.GaussianBlur(.75))
                buf=io.BytesIO()
                im.save(buf,"PNG")
                raw=buf.getvalue()
            save(WORK/"masks"/(id+".png"),raw)
        browser.close()


def bake(name=None,repeat=False):
    from v18_ephemera_scene import create
    target=WORK/("repeat" if repeat else "raw")
    for id,_,style,seed in CASES:
        if name and id!=name:
            continue
        path=target/(id+".png")
        if not path.exists():
            create(style,WORK/"masks"/(id+".png"),path,seed)


def proofs(name=None):
    from v18_ephemera_scene import detail, tableau

    if name is None:
        tableau(CASES, WORK)
    for id,_,style,seed in (CASES[0],CASES[6],CASES[10]):
        if name in (None,id):
            detail(style,id,seed,WORK)


def contrast(data, style):
    """Compare the displayed substrate with the stroke cores of the rendered ink."""
    import numpy as np
    from PIL import Image, ImageFilter

    def luminance(rgb):
        rgb=rgb.astype(float)/255
        linear=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
        return linear @ np.array([.2126,.7152,.0722])

    with Image.open(io.BytesIO(data)) as image:
        rgba=image.convert("RGBA")
        interior=np.asarray(rgba.getchannel("A").filter(ImageFilter.MinFilter(15)))==255
        rgb=np.array(rgba.convert("RGB")).astype(np.int16)
    r,g,b=rgb.transpose(2,0,1)
    pigment=(r<100)&(g<100)&(b<130) if style=="bookplate" else (r>=g+25)&(r>=b+14)&(g<122)
    paper=interior & (g>150)
    core=interior & pigment
    if core.sum()<150 or paper.sum()<150:
        raise ValueError(f"{style}: insufficient ink or paper samples")
    ink_l=float(np.quantile(luminance(rgb[core]),.25))
    paper_l=float(np.median(luminance(rgb[paper])))
    left=luminance(np.array([[50,39,30],[214,195,169]]))
    return dict(inkCorePixels=int(core.sum()),paperPixels=int(paper.sum()),
                strokeCoreLuminance=ink_l,paperLuminance=paper_l,
                rendered=(paper_l+.05)/(ink_l+.05),lineDrawing=float((left[1]+.05)/(left[0]+.05)))

def canonical_png(data):
    from PIL import Image

    with Image.open(io.BytesIO(data)) as source:
        frame=Image.frombytes("RGBA",source.size,source.convert("RGBA").tobytes())
    clean=io.BytesIO()
    frame.save(clean,"PNG")
    return clean.getvalue()


def candidate_outputs():
    from PIL import Image
    ledger=json.loads(REGISTRY.read_bytes())
    frames=[]
    for id,folder,style,seed in CASES:
        original=canonical_png((WORK/"raw"/(id+".png")).read_bytes())
        repeat=canonical_png((WORK/"repeat"/(id+".png")).read_bytes())
        if sha(original)!=sha(repeat):
            raise ValueError(f"{id}: repeated Blender PNG pixels differ")
        with Image.open(io.BytesIO(original)) as source:
            frame=source.convert("RGBA")
            if max(frame.size)!=800 or not (frame.getchannel("A").getextrema()==(0,255)):
                raise ValueError(f"{id} does not have the approved long side and transparency")
        slot="kraft" if style=="ticket" else "paper-cotton"
        materials=[dict(path=x["path"],sha256=x["sha256"],license=x["license"]) for x in ledger["outputs"]
                   if x.get("slot")==slot and x["dimensions"]==[1024,1024]]
        family,shade,concentration,dropout=pigment(style,seed)
        frames.append((frame,dict(id=id,seed=seed,kind=style,
            originalSha256=sha(original),repeatSha256=sha(repeat),
            maskSha256=sha((WORK/"masks"/(id+".png")).read_bytes()),
            svgSha256=sha((PUBLIC/"aigc"/folder/(id+".svg")).read_bytes()),
            license=dict(kind="procedural-original",source="Blender render of original V18 SVG"),
            materials=materials,ink=dict(palette=family,srgb=shade,concentration=concentration,
                     microDropoutTarget=dropout if style=="bookplate" else None),
            geometry=ticket(seed) if style=="ticket" else {"pressDepthMm":.08,"paperThicknessMm":.40}
                      if style=="bookplate" else {"paperThicknessMm":.35})))
    base=sum(p.stat().st_size for folder in ("aigc","curated") for p in (PUBLIC/folder).rglob("*")
             if p.is_file() and p.parent.name!="ephemera")
    attempts=[]
    for quality,side in ((85,800),(75,800),(75,720)):
        results=[]
        for frame,meta in frames:
            picture=frame.copy()
            picture.thumbnail((side,side),Image.Resampling.LANCZOS)
            buf=io.BytesIO()
            picture.save(buf,"WEBP",quality=quality,method=6)
            data=buf.getvalue()
            results.append((data,dict(meta,path=f"site/public/v18/curated/ephemera/{meta['id']}-{side}.webp",
                                      sha256=sha(data),bytes=len(data),dimensions=list(picture.size))))
        total=base+sum(row["bytes"] for _,row in results)
        maximum=max(row["bytes"] for _,row in results)
        attempts.append(dict(quality=quality,longEdge=side,totalSiteBytes=total,maxFileBytes=maximum))
        if total<=3_500_000 and maximum<=80_000:
            for data,row in results:
                if row["kind"]!="ticket":
                    row["contrast"]=contrast(data,row["kind"])
                    print(f"{row['id']} contrast {row['contrast']['rendered']:.2f} versus {row['contrast']['lineDrawing']:.2f}",flush=True)
            return ledger, results, attempts
    raise ValueError(f"Combined asset budget exceeded: {attempts}")


def prepare_ocr():
    _,results,_=candidate_outputs()
    for data,row in results:
        save(WORK/"ocr-input"/(row["id"]+".png"),canonical_png(data))


def pack():
    ledger,results,attempts=candidate_outputs()
    total=attempts[-1]["totalSiteBytes"]
    print(f"Ephemera total {sum(row['bytes'] for _,row in results)} B; combined {total} B",flush=True)
    if any(sample["rendered"] < sample["lineDrawing"] for _,row in results if (sample:=row.get("contrast"))):
        raise ValueError("Rendered ink contrast must match the line drawing")
    ocr=json.loads((WORK/"ocr.json").read_text("utf-8-sig"))
    expected={row["id"]:sha(canonical_png(data)) for data,row in results}
    actual={row["id"]:row["sha256"].lower() for row in ocr["items"] if row["characters"]==0}
    if len(ocr["items"])!=len(expected) or actual!=expected:
        raise ValueError("OCR must clear every decoded WebP from this pack")
    records=[]
    incoming={row["path"] for _,row in results}
    for previous in ledger["outputs"]:
        path=previous["path"]
        if "/ephemera/" in path and path not in incoming:
            src=ROOT/path
            if not src.is_file():
                continue
            archived=WORK/"previous-size"/src.name
            if archived.exists() or sha(src.read_bytes())!=previous["sha256"]:
                raise ValueError(f"Existing output differs from its recorded bytes: {src}")
            archived.parent.mkdir(parents=True,exist_ok=True)
            src.replace(archived)
    for data,row in results:
        save(ROOT/row["path"],data)
        records.append(row)
    ledger["outputs"]=[row for row in ledger["outputs"] if "/ephemera/" not in row["path"]]+records
    save(REGISTRY,(json.dumps(ledger,ensure_ascii=False,indent=2)+"\n").encode())
    save(EVIDENCE/"renders.json",(json.dumps(dict(totalSiteBytes=total,encodingAttempts=attempts,assets=records),ensure_ascii=False,indent=2)+"\n").encode())
    save(EVIDENCE/"ocr.json",(json.dumps(ocr,ensure_ascii=False,indent=2)+"\n").encode())


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action",choices=("masks","bake","proofs","ocr-input","pack"))
    ap.add_argument("--id",choices=[a[0] for a in CASES])
    ap.add_argument("--repeat",action="store_true")
    args=ap.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else None)
    if args.action=="bake":
        bake(args.id,args.repeat)
    elif args.action=="proofs":
        proofs(args.id)
    else:
        {"masks":masks,"ocr-input":prepare_ocr,"pack":pack}[args.action]()
