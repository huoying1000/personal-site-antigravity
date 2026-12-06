"""Render the Gate 18 comparison from licensed local originals, without installing fonts."""
import argparse
from hashlib import sha256
from html import escape
from io import BytesIO
import json
from pathlib import Path
import os
import re
import subprocess

from fetch_fonts import download, write_atomic
from fontTools.ttLib import TTFont
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
SOURCES = Path(os.environ.get("V18_SOURCES", ROOT.parent / "v18-sources")) / "fonts"
R1 = SOURCES / "r1"
EVIDENCE = ROOT / "交付/V18_视觉验收/18.3b-r1"
URL = "http://127.0.0.1:4299/"
STYLES = """
:root{font-synthesis:none;background:#e9e0d0;color:#312820}
*{box-sizing:border-box}
body{margin:0;padding:62px 80px 68px;font:22px/1.45 'F2-300',sans-serif}
header{display:flex;justify-content:space-between;align-items:end;border-bottom:1px solid #9a8974;padding-bottom:20px;margin-bottom:25px}
header h1{font:600 57px/1.2 'F1-600',serif;margin:0}
header p{margin:0;color:#655545}
main{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:24px}
.name{display:flex;align-items:baseline;gap:16px;margin:0 0 7px;font:600 34px/1.27 'F1-600',serif}
.summary{margin:0 0 16px;font-size:20px;color:#635143}
.period{position:relative;padding:24px 36px 26px;color:var(--ink);background:var(--paper);margin-bottom:14px;
  display:grid;grid-template-rows:24px 169px 154px 108px 55px;row-gap:10px}
.afternoon{--paper:#f4ebdc;--ink:#31261d;--label:#665242;--rule:#bdab93;--spine:#ded0b6;--note:#e9dcc3;--pin:#94744d}
.night{--paper:#2b211c;--ink:#f2e6d3;--label:#d1bca4;--rule:#6b5545;--spine:#443328;--note:#3c2c22;--pin:#c09e6a}
.period h3,.role{font:300 17px/1.3 var(--interface), 'F1-400',serif;color:var(--label);margin:0}
.period h3{border-bottom:1px solid var(--rule)}
.hero{padding:5px 0 0;display:grid;grid-template-rows:64px auto;align-content:start}
.english{font:italic 400 25px/1.25 var(--english),serif;letter-spacing:.03em}
.alt{font-family:'instrument',serif}
.hero-title{font:var(--weight) 68px/1.13 var(--display),'F1-600',serif;margin:6px 0 3px;letter-spacing:.06em}
.credit{font:300 15px/1.35 'F2-300',sans-serif;color:var(--label);padding-left:12px}
.story{display:grid;grid-template-columns:1fr 55px;gap:23px}
.story h4{font:var(--weight) 28px/1.35 var(--display),'F1-600',serif;margin:8px 0 3px}
.story p{font:400 25px/1.62 'F1-400',serif;margin:0}
.spine{writing-mode:vertical-rl;text-orientation:mixed;display:flex;align-items:center;gap:6px;
  padding:9px 6px;background:var(--spine);width:55px;min-height:100px;border-inline-start:1px solid var(--rule)}
.spine b{font:var(--weight) 25px/1.18 var(--display),'F1-600',serif;letter-spacing:.12em}
.note{align-self:start;padding:10px 15px;background:var(--note);width:max-content;max-width:100%;
  transform:rotate(-.8deg);box-shadow:0 2px 2px #130d0a28;border-left:2px solid var(--pin)}
.note p{font:400 30px/1.3 'F3-400',serif;margin:3px 0 0}
.archive{border-top:1px solid var(--rule);padding-top:5px;display:grid;grid-template-columns:1fr auto;align-items:baseline}
.archive b{font:400 22px/1.4 'F5-400',monospace;letter-spacing:.08em}
footer{display:block;color:#655545;margin-top:9px;font-size:18px}
"""

def read(path):
    return json.loads(path.read_bytes())


def sources(fetch=False):
    if fetch:
        R1.mkdir(parents=True, exist_ok=True)
    selected = {}
    for row in json.loads(subprocess.check_output(["git", "show", "2b8e9fb:tools/fonts/fonts.lock.json"], cwd=ROOT))["faces"]:
        key = row["face"]
        path = SOURCES / row["filename"]
        license_path = R1 / ("baseline-" + sha256(row["licenseUrl"].encode()).hexdigest()[:12] + ".ofl.txt")
        selected[key] = (path, license_path, row)
    for key, row in read(EVIDENCE / "font-sources.json").items():
        selected[key] = (R1 / row["file"], R1 / row["licenseFile"], row)
    evidence = {}
    for key, (path, license_path, row) in selected.items():
        if fetch:
            for target, url, member, expected in (
                (path, row.get("source") or row.get("url"), row.get("archiveMember") or row.get("member"), row["sha256"]),
                (license_path, row["licenseUrl"], row.get("licenseMember"), row["licenseSha256"]),
            ):
                if not target.is_file() or sha256(target.read_bytes()).hexdigest() != expected:
                    raw = download({"url": url, "member": member})
                    if sha256(raw).hexdigest() != expected:
                        raise ValueError(f"Official source checksum differs: {target.name}")
                    write_atomic(target, raw)
        actual = sha256(path.read_bytes()).hexdigest()
        raw_license = license_path.read_bytes()
        assert actual == row["sha256"], key
        assert sha256(raw_license).hexdigest() == row["licenseSha256"], key
        assert re.search(rb"SIL OPEN FONT LICENSE\s+Version 1\.1", raw_license, re.I), key
        with TTFont(path, lazy=True) as font:
            version = font["name"].getDebugName(5)
            axes = {axis.axisTag: [axis.minValue, axis.defaultValue, axis.maxValue]
                    for axis in font["fvar"].axes} if "fvar" in font else {}
        evidence[key] = {k: v for k, v in row.items() if k not in {"licenseFile", "filename", "file"}}
        evidence[key].update(fontVersion=version, axes=axes, filename=path.name)
    return selected, evidence


def coverage(files):
    defs = read(ROOT / "tools/fonts/font-scopes.json")
    captions = read(ROOT / "site/content-packs/captions.en.json")
    content = read(ROOT / "site/src/content.json")
    pieces = read(ROOT / "site/src/content-pieces.json")
    public_stories = [row for row in read(ROOT / "site/src/public-content.json")["cards"] if row["kind"] == "story"]
    titles = [row["title"] for row in content["stories"] + pieces + public_stories]
    for rule in defs["firstScreen"]:
        titles.append(captions.get(rule.get("caption"), rule["text"]))
    # This is the explicit title + firstScreen gate, not the broader F1-600 interface scope.
    requested = {ord(ch) for title in titles for ch in title if not ch.isspace()}
    results = {}
    for key in ("zhuque", "smiley"):
        with TTFont(files[key][0], lazy=True) as font:
            cmap = font.getBestCmap()
            missing = sorted(requested - cmap.keys())
        results[key] = dict(requested=len(requested), missing=[f"U+{n:04X} {chr(n)}" for n in missing],
                            missingRatePercent=100*len(missing)/len(requested),
                            eligibleAsTitle=len(missing)/len(requested)<=.005)
    return results


def markup(story, caption, note, archive_id, coverage):
    def period(name, label, combo):
        english = f'<span class="english">{escape(caption)}</span>'
        if combo == "丙":
            english += f'<span class="credit">Fraunces</span><div><span class="english alt">{escape(caption)}</span><span class="credit">Instrument Serif</span></div>'
        return (f'<section class="period {name}"><h3>{label}</h3><div class="hero">'
                f'<div>{english}</div><h2 class="hero-title">立体手记</h2></div>'
                f'<div class="story"><div><div class="role">故事正文 · {story["id"]}</div>'
                f'<h4>{escape(story["title"])}</h4><p>{escape(story["body"])}</p></div>'
                '<div class="spine" aria-label="竖排书脊"><b>立体手记</b></div></div>'
                f'<div class="note"><div class="role">手写纸签</div><p>{escape(note)}</p></div>'
                f'<div class="archive"><span class="role">档案编号</span><b>{escape(archive_id)}</b></div></section>')

    combinations = (
        ("甲", "现行对照", "思源宋体 · 思源黑体 · EB Garamond", "F1-600", "F2-300", "F4-400i", 600),
        ("乙", "文气", "朱雀仿宋 · 思源黑体 · Cormorant Garamond", "zhuque", "F2-300", "cormorant", 400),
        ("丙", "现代", "得意黑 · 朱雀仿宋 · Fraunces / Instrument Serif", "smiley", "zhuque", "fraunces", 400),
    )
    columns = []
    for label, name, summary, display, interface, english, weight in combinations:
        variables = f"--display:'{display}';--interface:'{interface}';--english:'{english}';--weight:{weight}"
        columns.append(f'<article style="{variables}"><h2 class="name">{label}　{name}</h2>'
                       f'<p class="summary">{summary}</p>{period("afternoon", "午后 · 纸底", label)}'
                       f'{period("night", "夜间 · 暗底", label)}</article>')
    warning = "　｜　".join(f"{name}标题缺字 {coverage[key]['missingRatePercent']:.2f}%"
                           + ("（超 0.5%，仅供对照）" if not coverage[key]["eligibleAsTitle"] else "")
                           for key, name in (("zhuque","乙"),("smiley","丙")))
    return ('<header><h1>立体手记　字体比较</h1><p>三套组合 · 同文对照</p></header>'
            '<main>'+"".join(columns)+f'</main><footer>{warning}</footer>')


def render(files, evidence, output):
    data = read(ROOT / "site/src/public-content.json")
    story = next(card for card in data["cards"] if card["kind"] == "story")
    caption = read(ROOT / "site/content-packs/captions.en.json")["realm.study"]
    note = read(ROOT / "site/content-packs/empty-states.json")["shelf.bay.empty"]
    people = read(ROOT / "site/public/people/index.json")["people"]
    person = next(row for row in people if row["alias"] == "人物052")
    archive_id = person["alias"][-3:] + " / " + person["span"]
    coverage_result = coverage(files)
    styles = []
    used = ("F1-400","F1-600","F2-300","F3-400","F4-400i","F5-400","zhuque","smiley","cormorant","fraunces","instrument")
    for key in used:
        axis = evidence[key]["axes"].get("wght")
        weight = f"{axis[0]:g} {axis[2]:g}" if axis else {"F1-600":600,"F2-300":300}.get(key,400)
        style = "italic" if key in ("F4-400i","cormorant","fraunces","instrument") else "normal"
        styles.append(f"@font-face{{font-family:'{key}';src:url('/fonts/{key}');font-weight:{weight};font-style:{style};font-display:block}}")
    html = ('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><style>'
            +"".join(styles)+STYLES+'</style>'+markup(story,caption,note,archive_id,coverage_result))
    errors, external, loaded_files = [], [], set()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge",args=["--disable-background-networking","--disable-crash-reporter"])
        page = browser.new_page(viewport={"width":2400,"height":900},device_scale_factor=1)
        page.on("pageerror",lambda error: errors.append(str(error)))
        page.on("console",lambda message: errors.append(message.text) if message.type=="error" else None)

        def serve(route):
            url = route.request.url
            if url == URL:
                route.fulfill(content_type="text/html; charset=utf-8",body=html)
            elif url.startswith(URL+"fonts/") and (key := url.rsplit("/",1)[1]) in used:
                path = files[key][0]
                loaded_files.add(key)
                route.fulfill(content_type="font/ttf" if path.suffix==".ttf" else "font/otf",path=path)
            else:
                external.append(url)
                route.abort()

        page.route("**/*",serve)
        page.goto(URL,wait_until="load")
        state=page.evaluate("""async () => {
          await document.fonts.ready;
          const panels = [...document.querySelectorAll('.period')];
          return {fonts:[...document.fonts].filter(f=>f.status==='loaded').map(f=>f.family),
            width:document.documentElement.scrollWidth,
            periods:panels.length,
            vertical:panels.every(p=>getComputedStyle(p.querySelector('.spine')).writingMode==='vertical-rl'),
            synthesis:getComputedStyle(document.body).fontSynthesis,
            overflow:[...document.querySelectorAll('.period,.hero,.story,.note,.archive')].filter(p=>p.scrollWidth>p.clientWidth+1||p.scrollHeight>p.clientHeight+1).map(p=>[p.className,p.clientHeight,p.scrollHeight])};
        }""")
        assert set(state["fonts"])==loaded_files==set(used),state
        assert state["width"]==2400 and state["periods"]==6 and state["vertical"] and state["synthesis"]=="none" and not state["overflow"],state
        cdp=page.context.new_cdp_session(page)
        cdp.send("DOM.enable")
        cdp.send("CSS.enable")
        node=cdp.send("DOM.getDocument")["root"]["nodeId"]
        hits=cdp.send("DOM.querySelectorAll",{"nodeId":node,"selector":".hero-title,.english,.story p,.spine b,.note p,.archive b"})["nodeIds"]
        platform_fonts=[cdp.send("CSS.getPlatformFontsForNode",{"nodeId":target})["fonts"] for target in hits]
        assert all(fonts and all(font["isCustomFont"] for font in fonts) for fonts in platform_fonts),platform_fonts
        png=page.screenshot(full_page=True,animations="disabled")
        version=browser.version
        browser.close()
    assert not errors and not external,(errors,external)
    output.mkdir(parents=True,exist_ok=True)
    image=Image.open(BytesIO(png)).convert("RGB")
    path=output/"font-compare.webp"
    image.save(path,"WEBP",quality=92,method=6)
    return dict(story=story["id"],browser="Microsoft Edge "+version,dimensions=list(image.size),dpr=1,
                capture=state,platformFonts=platform_fonts,errors=errors,externalRequests=external,
                titleCoverage=coverage_result,fonts=evidence,sha256=sha256(path.read_bytes()).hexdigest())


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out",type=Path,default=EVIDENCE)
    cli.add_argument("--fetch", action="store_true", help="Fetch and verify official font files missing from the D: source cache")
    args=cli.parse_args()
    result=render(*sources(args.fetch),args.out)
    (args.out/"font-compare.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n","utf8",newline="\n")
    print(result["dimensions"],result["titleCoverage"],result["sha256"])
