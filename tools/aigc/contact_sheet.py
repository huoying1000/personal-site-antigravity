"""Photograph the local edition catalog in Edge; HTML labels stay off the plates."""
import base64
import io
import json
import math
from pathlib import Path
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
from _common import EVIDENCE, MANIFEST, PUBLIC, ROOT, parser, save
from gen_paper_normals import MATERIALS, decoded

STYLE = """
*{box-sizing:border-box}body{margin:0;background:#eee8de;color:#30271f;padding:64px 82px;font:24px Georgia,'Microsoft YaHei',serif}
header,section>h2{border-bottom:2px solid #8d806d}header{display:flex;justify-content:space-between;align-items:baseline}
h1{font-size:62px;font-weight:400;margin:14px 0 24px}h2{font-size:36px;font-weight:400;margin:38px 0 20px;padding-bottom:10px}
small,figcaption,aside{font:18px Consolas,'Microsoft YaHei',monospace}figure{margin:0}
.plates{display:grid;grid-template-columns:repeat(12,1fr);gap:16px}.prints{display:grid;grid-template-columns:repeat(6,1fr);gap:20px}
.prints figure img{width:100%;display:block;border:2px solid #cfc5b4}.prints .pick img{border:5px double #965936}
.prints figcaption{padding:7px 0;font-size:15px}.normals{display:grid;grid-template-columns:repeat(8,1fr);gap:18px}
.normals img{width:100%}.tray{display:grid;grid-template-columns:repeat(12,1fr);align-items:center;gap:20px;padding:20px 24px}
.tray svg{width:100%;height:112px}.tray aside{grid-column:span 2}.block{margin:8px 0}
"""


def data_url(data, mime):
    return f"data:{mime};base64,"+base64.b64encode(data).decode("ascii")


def normal_sample(path, angle):
    with Image.open(path) as source:
        n = decoded(source)
    theta = math.radians(angle)
    light = np.array([.8*math.cos(theta), .6*math.cos(theta), math.sin(theta)])
    reflected = np.clip(.35+.65*(n@light), 0, 1)
    color = reflected[:,:,None]*np.array([232,222,204])
    tile = Image.fromarray(np.tile(color,(2,2,1)).astype("uint8"))
    buf = io.BytesIO()
    tile.resize((520,520),Image.Resampling.LANCZOS).save(buf,"PNG")
    return data_url(buf.getvalue(),"image/png")


def generate(root=ROOT):
    rows = json.loads((root/MANIFEST).read_bytes())
    html = [f"<meta charset=utf-8><style>{STYLE}</style><header><h1>版画与纸上器物</h1><aside>立体手记　/　卷一　·　样张 18.4</aside></header>"]
    for style,title in (("linocut","麻胶版"),("screenprint","丝网套色"),("constructivist","构成版")):
        html.append(f"<section><h2>{title}　<small>双框标记上站稿</small></h2><div class=prints>")
        for row in sorted(rows,key=lambda r:r["seed"]):
            if row["params"].get("style")!=style:
                continue
            url=data_url((root/row["outputs"][0]["path"]).read_bytes(),"image/webp")
            cls="pick" if row["params"]["selected"] else ""
            html.append(f'<figure class="{cls}"><img src="{url}"><figcaption>{row["id"]}</figcaption></figure>')
        html.append("</div></section>")
    html.append("<section><h2>纸与布　<small>2 × 2 平铺　/　掠射光角度</small></h2><div class=normals>")
    for name in MATERIALS:
        for angle in (15,45):
            url=normal_sample(root/PUBLIC/"normals"/(name+"-n.webp"),angle)
            html.append(f'<figure><img src="{url}"><figcaption>{name}　{angle}°</figcaption></figure>')
    html.append("</div></section><section><h2>藏书票、邮戳与票根　<small>三时段用墨</small></h2>")
    for period,bg,fg in (("morning","#e8e2d7","#382b24"),("dusk","#382b24","#efe8dc"),("late_night","#181313","#e4dacf")):
        html.append(f'<div class="tray block" style="background:{bg};color:{fg}">')
        for directory in ("exlibris","postmarks","stubs"):
            for path in sorted((root/PUBLIC/directory).glob("*.svg")):
                html.append(path.read_text("utf8"))
        html.append(f"<aside>{period}</aside></div>")
    with sync_playwright() as p:
        browser=p.chromium.launch(channel="msedge",args=["--disable-background-networking","--disable-crash-reporter"])
        page=browser.new_page(viewport={"width":2400,"height":1250},device_scale_factor=1,offline=True)
        page.set_content("".join(html), wait_until="load")
        page.evaluate("Promise.all(Array.from(document.images, i=>i.decode()))")
        assert page.locator("img").count()==44 and page.locator("svg").count()==66
        png=page.screenshot(full_page=True,animations="disabled",timeout=60000)
        browser.close()
    output=io.BytesIO()
    Image.open(io.BytesIO(png)).convert("RGB").save(output,"WEBP",quality=88,method=6)
    save(root/EVIDENCE/"contact-sheet.webp",output.getvalue())


def curated_preview(root):
    """Set the museum candidate library side by side in a local browser."""
    from html import escape

    evidence = root / "交付/V18_视觉验收/18.4-r1a"
    registry = json.loads((root/"tools/curate/registry.json").read_bytes())
    groups = {"study":"书房 · 文房清供", "flora":"花房 · 花鸟草木", "stars":"档案馆 · 星图", "objects":"长廊 · 器物"}
    style = """
*{box-sizing:border-box}
body{margin:0;padding:66px 84px;background:#eee8dc;color:#31281e;font:25px/1.42 Georgia,'Microsoft YaHei',serif}
header{border-bottom:2px solid #9d8d75;display:flex;align-items:baseline;justify-content:space-between}
h1{font-size:62px;font-weight:400;margin:0 0 17px}h2{font-size:37px;font-weight:400;margin:34px 0 15px}
.grid{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:26px}
figure{min-width:0;margin:0;break-inside:avoid}
.picture{height:253px;background:#e1d7c4;display:flex;align-items:center;justify-content:center}
.picture img{width:100%;height:100%;object-fit:contain}
.pick .picture{outline:4px solid #a66742;outline-offset:3px}
figcaption{padding:8px 2px 0;min-height:117px}
.id{font:17px/1.3 Consolas,monospace;color:#65503e}
.title{font-size:22px;margin:3px 0}
.credit{font-size:18px;color:#574634;line-height:1.27}
"""
    html = [f"<meta charset=utf-8><style>{style}</style><header><h1>馆藏版画候选库</h1><span>立体手记 · 48 幅入库</span></header>"]
    for key, label in groups.items():
        html.append(f"<section><h2>{label}</h2><div class=grid>")
        for row in (r for r in registry["prints"] if r["group"]==key):
            url = data_url((root/row["preview"]["path"]).read_bytes(),"image/webp")
            credit = " · ".join([row["artist"],row["date"]])
            highlight = 'pick' if row['id'] in registry.get('wallSelection', {}) else ''
            html.append(f'<figure class="{highlight}"><div class=picture><img src="{url}"></div><figcaption>'
                        f'<div class=id>{escape(row["id"])}</div><div class=title>{escape(row["title"])}</div>'
                        f'<div class=credit>{escape(credit)}</div></figcaption></figure>')
        html.append("</div></section>")
    for name, title in (("material-review.webp","材质 · 15° 与 45°"),
                        ("wall-review.webp","八幅挂墙 · 整幅预览")):
        path=evidence/name
        if path.is_file():
            url=data_url(path.read_bytes(),"image/webp")
            html.append(f'<section><h2>{title}</h2><img style="display:block;width:100%" src="{url}"></section>')
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge",args=["--disable-background-networking","--disable-crash-reporter"])
        page = browser.new_page(viewport={"width":2400,"height":900},device_scale_factor=1,offline=True)
        page.set_content("".join(html),wait_until="load")
        page.evaluate("Promise.all(Array.from(document.images, image => image.decode()))")
        assert page.locator("figure").count()==len(registry["prints"])
        assert page.evaluate("document.documentElement.scrollWidth") == 2400
        frame = page.screenshot(full_page=True,animations="disabled",timeout=60000)
        browser.close()
    buf=io.BytesIO()
    Image.open(io.BytesIO(frame)).convert("RGB").save(buf,"WEBP",quality=90,method=6)
    save(evidence/"contact-sheet.webp",buf.getvalue())


def material_rework(root):
    """Export the new 15° and 45° frames and close-ups for the two changed slots."""
    import os
    from hashlib import sha256
    from PIL import ImageDraw, ImageFont

    base=Path(os.environ.get("V18_BLENDER_TEMP",root.parent/"website-cache/tmp/blender"))
    renders=base/"r1b-rework-materials-final"
    target=root/"交付/V18_视觉验收/18.4-r1b"
    sheet=Image.new("RGB",(2200,1425),"#eae0cf")
    draw=ImageDraw.Draw(sheet)
    title=ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",56)
    label=ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",27)
    draw.text((46,27),"纸张复验 · 15° 与 45° 掠射光",font=title,fill="#382a20")
    frames=[]
    for column,(slot,caption) in enumerate((("paper-laid","Paper002 · 原色直纹纸"),("kraft","Paper004 · 棕色牛皮纸"))):
        for row,angle in enumerate((15,45)):
            x=45+column*1080
            y=127+row*640
            source=renders/f"{slot}-{angle}.png"
            draw.text((x,y),f"{caption}   {angle}°",font=label,fill="#4a3b2c")
            with Image.open(source) as frame:
                sheet.paste(frame.resize((650,460)),(x,y+48))
                crop=(258,151,440,327)
                sheet.paste(frame.crop(crop).resize((364,352),Image.Resampling.BICUBIC),(x+668,y+87))
                draw.text((x+668,y+462),"200% 纸面局部",font=label,fill="#4a3b2c")
            frames.append(dict(slot=slot,angle=angle,rawSha256=sha256(source.read_bytes()).hexdigest(),
                               crop=crop,zoom=2))
    sheet.save(target/"material-review.webp","WEBP",quality=92,method=6)
    ledger=json.loads((root/"tools/curate/registry.json").read_bytes())
    receipt={"slots":ledger["textureSelection"],"frames":frames,
             "maps":[r for r in ledger["outputs"] if r.get("slot") in {"paper-laid","kraft"}]}
    receipt["sheetSha256"]=sha256((target/"material-review.webp").read_bytes()).hexdigest()
    save(target/"material-review.json",(json.dumps(receipt,ensure_ascii=False,indent=2)+"\n").encode())


def ephemera_preview(root):
    """Show the Blender desk, matching drawings and 200% proof crops."""
    from hashlib import sha256
    from html import escape
    import os

    target=root/"交付/V18_视觉验收/18.4-r1b"
    work=Path(os.environ.get("V18_BLENDER_TEMP",root.parent/"website-cache/tmp/blender"))/"r1b-author-final"
    registry=json.loads((target/"renders.json").read_bytes())
    seeds={row["outputs"][0]["path"]:row["params"] for row in json.loads((root/MANIFEST).read_bytes())}
    def proof_image(source):
        with Image.open(source) as im:
            result=io.BytesIO()
            im.convert("RGB").save(result,"WEBP",quality=94,method=6)
        return data_url(result.getvalue(),"image/webp")

    markup = """
*{box-sizing:border-box}
body{margin:0;padding:57px 76px;background:#33251d;color:#f2e7d3;font:26px/1.35 Georgia,'Microsoft YaHei',serif}
header{border-bottom:1px solid #89745e;display:flex;justify-content:space-between;align-items:baseline}
h1{font-size:62px;font-weight:400;margin:0 0 16px}h2{font-size:38px;font-weight:400;margin:30px 0 18px}
.hero{width:100%;height:auto;display:block;margin-top:24px}
.grid,.details{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:24px}
figure{margin:0}.pair{background:#493326;display:grid;grid-template-columns:1fr 1fr;align-items:center;
  padding:14px;height:365px;gap:9px}
.pair svg,.pair img{width:100%;height:320px;object-fit:contain;display:block}.pair svg{height:300px;padding:20px;color:#32271e;background:#d6c3a9}
figcaption{font:20px Consolas,'Microsoft YaHei',monospace;padding:9px 0 3px}.details img{width:720px;height:450px;display:block}
"""
    desk=work/"desk.png"
    page_html=[f"<meta charset=utf-8><style>{markup}</style><header><h1>纸上器物 · 午后桌面</h1><span>窗光 35° · 胡桃木</span></header>",
               f'<img class="hero" src="{proof_image(desk)}">',"<h2>200% 纸面局部</h2><div class=details>"]
    reviews=[]
    for kind,title,x,y in (("bookplate","藏书票 · 压印、毛边及纸厚",548,322),
                           ("postmark","邮戳 · 断墨、墨缘及信封厚度",750,306),
                           ("ticket","票根 · 贯穿齿孔与纸边",550,326)):
        source=work/f"detail-{kind}.png"
        with Image.open(source) as im:
            crop=im.crop((x-180,y-112,x+180,y+113))
            detail_url=data_url(image_bytes(crop),"image/png")
        reviews.append(dict(kind=kind,sha256=sha256(source.read_bytes()).hexdigest(),
                            crop=[x-180,y-112,x+180,y+113],zoom=2))
        page_html.append(f'<figure><img src="{detail_url}"><figcaption>{title}</figcaption></figure>')
    page_html.append("</div><h2>14 件同源对照 · 左为线描，右为成品</h2>")
    titles={"bookplate":("藏书票","exlibris"),"postmark":("邮戳与信封","postmarks"),"ticket":("票根","stubs")}
    paired=[]
    for key,(label,folder) in titles.items():
        page_html.append(f"<section><h2>{label}</h2><div class=grid>")
        for row in [r for r in registry["assets"] if r["kind"]==key]:
            filename=f"site/public/v18/aigc/{folder}/{row['id']}.svg"
            svg=(root/filename).read_bytes()
            if sha256(svg).hexdigest()!=row["svgSha256"]:
                raise ValueError(f"Source SVG changed after baking: {row['id']}")
            actual=(root/row["path"]).read_bytes()
            if sha256(actual).hexdigest()!=row["sha256"]:
                raise ValueError(f"Render changed after acceptance: {row['id']}")
            params=seeds[filename]
            paired.append(dict(id=row["id"],svgSha256=row["svgSha256"],webpSha256=row["sha256"],design=params))
            note=params.get("emblem") or (str(params["waves"])+" 条注销线" if "waves" in params else
                  f'{params["width"]} × {params["height"]} mm · {params["edges"]} · {params["count"]} 缺口')
            url=data_url(actual,"image/webp")
            page_html.append(f'<figure data-pair="{row["id"]}"><div class=pair>{svg.decode("utf8")}<img src="{url}"></div>'
                             f'<figcaption>{escape(row["id"])} · {escape(note)}</figcaption></figure>')
        page_html.append("</div></section>")
    with sync_playwright() as p:
        browser=p.chromium.launch(channel="msedge",args=["--disable-background-networking","--disable-crash-reporter"])
        page=browser.new_page(viewport={"width":2360,"height":900},device_scale_factor=1,offline=True)
        page.set_content("".join(page_html),wait_until="load")
        page.evaluate("Promise.all(Array.from(document.images, image => image.decode()))")
        assert page.locator("[data-pair]").count()==14
        assert page.locator("[data-pair] .pair svg").count()==page.locator("[data-pair] .pair img").count()==14
        png=page.screenshot(full_page=True,animations="disabled")
        browser.close()
    result=io.BytesIO()
    Image.open(io.BytesIO(png)).convert("RGB").save(result,"WEBP",quality=88,method=6)
    save(target/"ephemera-sheet.webp",result.getvalue())
    proof=dict(pairs=paired,details=reviews,deskSha256=sha256(desk.read_bytes()).hexdigest(),
               sheetSha256=sha256(result.getvalue()).hexdigest())
    save(target/"pairing.json",(json.dumps(proof,ensure_ascii=False,indent=2)+"\n").encode())


def image_bytes(image):
    output=io.BytesIO()
    image.save(output,"PNG")
    return output.getvalue()


if __name__=="__main__":
    cli=parser()
    modes=cli.add_mutually_exclusive_group()
    modes.add_argument("--curated-preview",action="store_true")
    modes.add_argument("--ephemera-preview",action="store_true")
    modes.add_argument("--material-rework",action="store_true")
    args=cli.parse_args()
    if args.material_rework:
        material_rework(args.root)
    elif args.ephemera_preview:
        ephemera_preview(args.root)
    elif args.curated_preview:
        curated_preview(args.root)
    else:
        generate(args.root)
