"""Photograph the local edition catalog in Edge; HTML labels stay off the plates."""
import base64
import io
import json
import math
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


def ephemera_preview(root):
    """Pair the original 18.4 line drawings with the actual Blender renders."""
    from html import escape
    import subprocess

    target=root/"交付/V18_视觉验收/18.4-r1b"
    registry=json.loads((target/"renders.json").read_bytes())
    style = """
*{box-sizing:border-box}
body{margin:0;padding:62px 80px;background:#eee6d7;color:#32271e;font:24px/1.35 Georgia,'Microsoft YaHei',serif}
header{border-bottom:2px solid #9c876c;display:flex;justify-content:space-between;align-items:baseline}
h1{font-size:62px;font-weight:400;margin:0 0 17px}h2{font-size:36px;font-weight:400;margin:38px 0 16px}
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:24px}
figure{margin:0}.pair{background:#d6c3a9;display:grid;grid-template-columns:1fr 1fr;align-items:center;
  padding:15px;height:286px;gap:14px}
.pair svg,.pair img{width:100%;height:245px;object-fit:contain;display:block}.pair svg{height:206px}
figcaption{font:19px Consolas,monospace;padding:9px 0 3px}
"""
    html=[f"<meta charset=utf-8><style>{style}</style><header><h1>纸上器物 · 线描与实物</h1><span>左 · 18.4 原版　右 · Blender 渲染</span></header>"]
    titles={"bookplate":("藏书票","exlibris"),"postmark":("邮戳与信封","postmarks"),"ticket":("票根","stubs")}
    for key,(label,folder) in titles.items():
        html.append(f"<section><h2>{label}</h2><div class=grid>")
        for row in [r for r in registry["assets"] if r["kind"]==key]:
            filename=f"site/public/v18/aigc/{folder}/{row['id']}.svg"
            original=subprocess.check_output(["git","show",f"f3353ca:{filename}"],cwd=root).decode("utf8")
            url=data_url((root/row["path"]).read_bytes(),"image/webp")
            html.append(f'<figure><div class=pair>{original}<img src="{url}"></div><figcaption>{escape(row["id"])}</figcaption></figure>')
        html.append("</div></section>")
    with sync_playwright() as p:
        browser=p.chromium.launch(channel="msedge",args=["--disable-background-networking","--disable-crash-reporter"])
        page=browser.new_page(viewport={"width":2400,"height":900},device_scale_factor=1,offline=True)
        page.set_content("".join(html),wait_until="load")
        page.evaluate("Promise.all(Array.from(document.images, image => image.decode()))")
        assert page.locator("svg").count()==page.locator("img").count()==14
        png=page.screenshot(full_page=True,animations="disabled")
        browser.close()
    result=io.BytesIO()
    Image.open(io.BytesIO(png)).convert("RGB").save(result,"WEBP",quality=90,method=6)
    save(target/"ephemera-sheet.webp",result.getvalue())


if __name__=="__main__":
    cli=parser()
    modes=cli.add_mutually_exclusive_group()
    modes.add_argument("--curated-preview",action="store_true")
    modes.add_argument("--ephemera-preview",action="store_true")
    args=cli.parse_args()
    (ephemera_preview if args.ephemera_preview else curated_preview if args.curated_preview else generate)(args.root)
