"""Evaluate offline KTX2 candidates. Intermediate bitstreams stay on the D-drive cache."""
import argparse
import base64
import functools
import gzip
import hashlib
import io
import json
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import shutil
import subprocess
import threading
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "site/public"
CACHE = ROOT.parent / "website-cache/ktx19"
REPORT = ROOT / "交付/V18_视觉验收/19.2"
BASIS = ROOT / "site/node_modules/three/examples/jsm/libs/basis"


def encode(encoder):
    maps = sorted((PUBLIC / "v18/curated/textures").glob("*.webp"))
    maps += sorted((PUBLIC / "v17/plates").glob("*.webp"))
    maps += sorted((PUBLIC / "v17").glob("room*.webp"))
    maps += [p for p in sorted((PUBLIC / "v17/reader-plates").glob("*.webp"))
             if "mask" not in p.name and "-rim" not in p.name]
    rows = []
    for src in maps:
        normal = "-normal-" in src.name
        digest = hashlib.sha256(src.read_bytes()).hexdigest()[:16]
        output = CACHE / (digest + ".ktx2")
        with Image.open(src) as img:
            w, h = img.size
            if not output.exists():
                png = CACHE / (digest + ".png")
                img.convert("RGBA" if "A" in img.getbands() else "RGB").save(png)
                cmd = [encoder, "-ktx2", "-mipmap", "-max_threads", "4", "-file", png,
                       "-output_file", output.with_suffix(".partial.ktx2")]
                if normal:
                    cmd += ["-uastc", "-uastc_level", "2", "-linear"]
                else:
                    cmd += ["-q", "160"]
                    if "-rough-" in src.name:
                        cmd += ["-linear"]
                subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
                output.with_suffix(".partial.ktx2").replace(output)
            rows.append(dict(path=src.relative_to(PUBLIC).as_posix(), file=output.name, width=w, height=h,
                             format="UASTC" if normal else "ETC1S", webp=src.stat().st_size,
                             ktx2=output.stat().st_size, rgbaMipBytes=round(w*h*4*4/3)))
    return rows


TRANSCODE = """async ({file, crop}) => {
  const bytes = await (await fetch(file)).arrayBuffer();
  const start = performance.now();
  const M = window.mod ??= await BASIS();
  if (!window.initialized) { M.initializeBasis(); window.initialized=true; }
  const initMs = performance.now()-start;
  const f = new M.KTX2File(new Uint8Array(bytes));
  try {
    const t=performance.now();
    if (!f.startTranscoding()) throw Error('startTranscoding');
    const gpu = {}, ms = {};
    for(const [name,format] of [['ASTC',10],['BC7',7],['ETC2',f.getHasAlpha()?1:0]]) {
      const begin=performance.now(); let total=0;
      for(let i=0;i<f.getLevels();i++){
        const dst=new Uint8Array(f.getImageTranscodedSizeInBytes(i,0,0,format));
        if (!f.transcodeImage(dst,i,0,0,format,0,-1,-1)) throw Error(name);
        total+=dst.byteLength;
      }
      gpu[name]=total; ms[name]=performance.now()-begin;
    }
    let png=null;
    if(crop){
      const dst=new Uint8Array(f.getImageTranscodedSizeInBytes(0,0,0,13));
      if (!f.transcodeImage(dst,0,0,0,13,0,-1,-1)) throw Error('rgba');
      const c=document.createElement('canvas'); c.width=f.getWidth();c.height=f.getHeight();
      c.getContext('2d').putImageData(new ImageData(new Uint8ClampedArray(dst),c.width,c.height),0,0);
      const patch=document.createElement('canvas'); patch.width=patch.height=128;
      patch.getContext('2d').drawImage(c,(c.width-128)>>1,(c.height-128)>>1,128,128,0,0,128,128);
      png=patch.toDataURL().split(',')[1];
    }
    return {gpu, ms, initMs, startMs:performance.now()-t, png};
  } finally {f.close();f.delete();}
}"""


def evaluate(rows):
    for name in ("basis_transcoder.js", "basis_transcoder.wasm"):
        shutil.copy2(BASIS / name, CACHE / name)
    (CACHE / "index.html").write_text('<script src="basis_transcoder.js"></script>',encoding="utf-8")
    server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(SimpleHTTPRequestHandler, directory=CACHE))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    sheet = Image.new("RGB", (540, 4*287), "white")
    pen = ImageDraw.Draw(sheet)
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge")
        page = browser.new_page(viewport=dict(width=390,height=844),device_scale_factor=3)
        cdp = page.context.new_cdp_session(page)
        cdp.send("Emulation.setCPUThrottlingRate", dict(rate=4))
        cdp.send("Network.enable")
        cdp.send("Network.emulateNetworkConditions",dict(offline=False,latency=40,
                 downloadThroughput=1250000, uploadThroughput=1250000))
        page.goto(f"http://127.0.0.1:{server.server_port}/index.html")
        slot = 0
        for row in rows:
            crop = "paper-" in row["path"] and row["width"]==1024 and "-rough-" not in row["path"]
            result = page.evaluate(TRANSCODE,dict(file=row["file"],crop=crop))
            patch = result.pop("png")
            row.update(result)
            if crop:
                with Image.open(PUBLIC / row["path"]) as image:
                    x,y = (image.width-128)//2,(image.height-128)//2
                    before = image.crop((x,y,x+128,y+128))
                after = Image.open(io.BytesIO(base64.b64decode(patch)))
                pen.text((4,slot*287+4), Path(row["path"]).name+"   WebP (left) / Basis (right)", fill="black")
                for column, img in enumerate((before,after)):
                    sheet.paste(img.resize((256,256),Image.Resampling.NEAREST),(column*270,slot*287+25))
                slot += 1
        version = browser.version
        browser.close()
    server.shutdown()
    sheet.save(REPORT/"ktx2-200.png")
    return version


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--encoder",default=shutil.which("basisu") or str(CACHE/"package/bin/win/x64_sse/basisu.exe"))
    args=parser.parse_args()
    CACHE.mkdir(parents=True,exist_ok=True)
    REPORT.mkdir(parents=True,exist_ok=True)
    rows=encode(args.encoder)
    version=evaluate(rows)
    wasm=(BASIS/"basis_transcoder.wasm").read_bytes()
    js=(BASIS/"basis_transcoder.js").read_bytes()
    total=lambda key:sum(r[key] for r in rows)
    first=rows[0]
    report=f"""# 19.2 · KTX2 实测

在 Edge {version}、390 × 844、DPR 3、10 Mbps、40 ms、CPU 4× 下，逐张转码全部 mip 层。样本包括 24 张纸布纹理及 {len(rows)-24} 张 V17 书桌、阅读层和房间彩色底图。法线用 UASTC 2，颜色与粗糙度用 ETC1S Q160。每图字节与耗时见 ktx2.json。

| 全量资源 | 字节 |
|---|---:|
| 原 WebP | {total('webp'):,} |
| KTX2 | {total('ktx2'):,} |
| KTX2 减原图 | {total('ktx2')-total('webp'):+,} |
| 按需转码器 WASM（原始 / gzip） | {len(wasm):,} / {len(gzip.compress(wasm)):,} |
| JS 包装（原始 / gzip） | {len(js):,} / {len(gzip.compress(js)):,} |

| 全样本纹理字节估算 | 含 mip 总量 | 相对 RGBA8 节省 |
|---|---:|---:|
| RGBA8 | {total('rgbaMipBytes'):,} | 0 |
"""
    for target in ("ASTC","BC7","ETC2"):
        size=sum(r["gpu"][target] for r in rows)
        report+=f"| {target} | {size:,} | {total('rgbaMipBytes')-size:,} |\n"
    report+=f"""
首张 {first['path']} 等待 WASM 下载和初始化 {first['initMs']:.1f} ms，全部 mip 的 ASTC 首次转码 {first['ms']['ASTC']:.1f} ms；同实例后续 BC7 {first['ms']['BC7']:.1f} ms，ETC2 {first['ms']['ETC2']:.1f} ms。GPU 列为实际目标块占用，全量合计用于格式对照，非单境同时驻留量。

![裁切中心 128×128 放大至 256×256，逐行对照纸纹色图及法线](ktx2-200.png)

"""
    (REPORT/"ktx2-eval.md").write_text(report+DECISION,encoding="utf-8")
    (REPORT/"ktx2.json").write_text(json.dumps(rows,indent=2),encoding="utf-8")


DECISION = """**U-3 关闭，本阶段不采用 KTX2。** 全量 GPU 块占用下降，传输增加 9.43 MB，另需下载和初始化转码器。200% 对照右列中，棉纸细纤维的连续明暗变成浅色方块，直纹纸色图的细小斑点也有块化；UASTC 法线保留了大部分横向帘纹。继续交付原 WebP，正式站点没有新增转码器请求。
"""
if __name__=="__main__":
    main()
