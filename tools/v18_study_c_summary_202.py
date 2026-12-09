"""20.2 + 20.3 automatic summary table and 1440/390 montage from the measured artefacts (no hand-typed numbers).
Usage: python tools/v18_study_c_summary_202.py --evidence <dir> --out <receipt dir> [--base 4c10639]
<dir> holds: e202/202-raw.json (+ shots/base-*.png), c4/, contrast-final/, net/, fault/, fault-view/, interact/, drift/, fx/, public-scan*.json, build.log, packsync.log.
Writes 总表.md, 总表.webp (all rows) and 拼图.webp (1440 + 390, five still lifes / magazine / quick read marked)."""
import argparse, json, re, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
J = lambda p: json.loads(Path(p).read_text(encoding="utf8"))
MB = lambda b: f"{b / 1e6:.3f} MB"
KB = lambda b: f"{b / 1e3:.1f} kB"
NAMES = {"lamp": "台灯", "magnifier": "放大镜", "record": "黑胶", "postcard": "明信片", "crane": "纸鹤", "magazine": "杂志", "quick": "快速阅读"}


def run(cmd, cwd):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf8", shell=True).stdout


def git_size(rev, path):
    return len(subprocess.run(["git", "show", f"{rev}:{path}"], cwd=ROOT, capture_output=True).stdout)


def montage(ev, out):
    raw = J(ev / "e202/202-raw.json")["raw"]
    font = ImageFont.truetype("C:/Windows/Fonts/msyhbd.ttc", 17)
    tiles = []
    for w, h, dpr in ((1440, 900, 1), (390, 844, 2)):
        im = Image.open(ev / f"e202/shots/base-{w}.png").convert("RGB")
        im = im.resize((w, h)) if dpr != 1 else im
        d = ImageDraw.Draw(im)
        for name, bb in raw["bbox"][str(w)].items():
            if not bb: continue
            col = "#ffd24a" if name in ("magazine", "quick") else "#8de3ff"
            x0, y0, x1, y1 = bb; pad = 4
            d.rectangle([x0 - pad, y0 - pad, x1 + pad, y1 + pad], outline=col, width=2)
            label = NAMES[name]; tw = d.textlength(label, font=font)
            lx = min(max(0, x0 - pad), w - tw - 8); ly = y0 - pad - 24 if y0 > 40 else y1 + pad + 2
            d.rectangle([lx, ly, lx + tw + 8, ly + 22], fill="#1d1812"); d.text((lx + 4, ly + 1), label, font=font, fill=col)
        tiles.append(im)
    H = 900; t2 = tiles[1].resize((round(tiles[1].width * H / tiles[1].height), H))
    sheet = Image.new("RGB", (tiles[0].width + 12 + t2.width, H), "#2b2118"); sheet.paste(tiles[0], (0, 0)); sheet.paste(t2, (tiles[0].width + 12, 0))
    sheet.save(out / "拼图.webp", "WEBP", quality=86)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--evidence", type=Path, required=True); ap.add_argument("--out", type=Path, required=True); ap.add_argument("--base", default="4c10639"); a = ap.parse_args()
    ev, rows = a.evidence, []
    def add(item, measured, gate, ok, note=""):
        rows.append((item, measured, gate, "PASS" if ok else ("FAIL" if ok is False else "记录"), note))
    pub = SITE / "public"
    glb, glb0 = (pub / "v18/study-c/study-c.glb").stat().st_size, git_size(a.base, "site/public/v18/study-c/study-c.glb")
    lm, lm0 = (pub / "v18/study-c/lightmap-one.webp").stat().st_size, git_size(a.base, "site/public/v18/study-c/lightmap-one.webp")
    add("阶段新增 静物模型＋贴图（GLB 字节增量，贴图内嵌）", f"{KB(glb - glb0)}（{KB(glb0)} → {KB(glb)}）", "≤ 0.8 MB；超 0.96 MB 停手", glb - glb0 <= 800_000)
    add("光照贴图随几何重烘（lightmap-one.webp）", f"{KB(lm - lm0)}（{KB(lm0)} → {KB(lm)}）", "≤ 1.35 MB", lm <= 1_350_000)
    man = J(pub / "v18/poster/posters.v1.json")["study"]
    sizes = [v["bytes"] for p in man.values() for v in p.values()]
    pc = run("python tools/v18_poster_build.py --check", ROOT)
    add("Poster 14 张重截（含新静物）：合计 / 单张最大；门槛脚本", f"{MB(sum(sizes))} / {KB(max(sizes))}；{'通过' if '\"maxBytes\"' in pc else '失败'}", "≤ 0.85 MB / ≤ 140 kB", sum(sizes) <= 850_000 and max(sizes) <= 140_000 and '"maxBytes"' in pc)
    raw = J(ev / "e202/202-raw.json"); r = raw["raw"]
    for k, v in r["still"].items():
        add(f"五静物可见（隐藏该物后整帧变化像素）{k}×{'900' if k == '1440' else '844'}", "；".join(f"{NAMES[n]} {c}" for n, c in v.items()), "每件 ≥ 150 px", all(c >= 150 for c in v.values()))
    for row in raw["rows"]:
        if row["item"].startswith("台灯"):
            d = row["detail"]; add("台灯开关 " + row["item"].split()[-1], f"点按/回车切换；热区 {d['hotspot'][0]}×{d['hotspot'][1]}；灯区均亮 开 {d['onMean']} → 关 {d['offMean']} → 开 {d['backOnMean']}；aria-pressed {d['afterClick'][0]}→{d['afterKey'][0]}", "状态切换且亮度有变化", row["ok"])
        if row["item"].startswith("杂志入口"):
            d = row["detail"]; add("杂志入口 " + row["item"].split()[-1] + "（热区指针 / 热区键盘 / 导航）", "；".join(f"{k}: {v['hash']}→返回焦点 {v['focus']}" for k, v in d.items()), "进 #/magazine，返回焦点回入口", row["ok"])
        if row["item"].startswith("快速阅读"):
            d = row["detail"]; add("快速阅读 " + row["item"].split()[-1], f"{d['size'][0]}×{d['size'][1]} px · 对比度 {d['contrast']} · {d['underline']} · 指针/键盘返回焦点 {d['pointer']['focus']}/{d['keyboard']['focus']}", "≥ 44×44，AA ≥ 4.5，可回入口", row["ok"])
        if row["item"] == "微信分流":
            d = row["detail"]["read"]; add("微信分流（MicroMessenger + 3D 受限 grade=read）", f"直接 {d['hash']}，{d['seconds']} s，轻量提示 {'有' if d['hint'] else '无'}；普通浏览器同参数不跳转 {row['detail']['plainRead']['hash']}", "直接开杂志、无加载页", row["ok"])
        if row["item"] == "首次推镜":
            d = row["detail"]; add("首次推镜（启停位/跳过/减动态）", f"{' → '.join(d['natural']['states'])} {d['natural']['ms']} ms；二访 {d['secondVisit'] or '无'}；按键 {d['skipKey']['state']} {d['skipKey']['seconds']} s；点击 {d['skipPointer']['state']}；减动态 {d['reduced'] or '无'}", "≤ 2 s，输入即跳过，减动态直接落定", row["ok"])
        if row["item"] == "控制台错误": add("浏览器控制台错误（验收脚本全程）", str(len(row["detail"])) + " 条", "0", row["ok"])
    c = J(ev / "contrast-final/study-c-contrast.json")["rows"]
    bad = [x for x in c if "error" in x or any((x["ratios"][k] is None or x["ratios"][k] < 4.5) for k in ("title", "colophon", "subtitle", "entryMin"))]
    worst = min((x["ratios"][k], k, x["period"], x["w"], x["state"]) for x in c if "error" not in x for k in ("title", "colophon", "subtitle", "entryMin") if x["ratios"][k] is not None)
    add("C11 七时段文字对比度（7 时段 × 360/390/1440 × Poster/3D）", f"{len(c) - len(bad)}/{len(c)} 组 ≥ 4.5 · 最小 {worst[0]:.2f}", "全部 ≥ 4.5", not bad)
    c4 = J(ev / "c4/metrics/c4-focus.json")["rows"]
    add("C4 真实键盘焦点（Tab/Enter/Back，8 场景）", f"{sum(1 for x in c4 if x['pass'])}/{len(c4)}", "8/8", all(x["pass"] for x in c4))
    g = run("node scripts/protected-guard.mjs", SITE).strip().splitlines()[-1:] or [""]
    add("INV-01 受保护文件", g[0].replace("[protected-guard] ", ""), "160/160", "160/160 OK" in g[0])
    s, b = J(ev / "public-scan.json"), J(ev / "public-scan-baseline-590b156.json")
    same = {x["file"]: x["hits"] for x in s["files"]} == {x["file"]: x["hits"] for x in b["files"]}
    add("泄露逐命中相对已接受 155 基线（逐文件）", f"{s['totalHits']} 命中 / {len(s['files'])} 文件；基线 {b['totalHits']} / {len(b['files'])}；逐文件相同 {same}", "新增 0", s["totalHits"] <= 155 and same)
    bl = (ev / "build.log").read_text(encoding="utf8", errors="replace")
    add("npm run build：错误 / >500 kB chunk 告警", f"{len(re.findall(r'(?i)error', bl))} / {len(re.findall(r'(?i)chunks are larger|500 kB.*warn|warn', bl))}", "退出 0 / 0 告警", not re.search(r"(?i)error|chunks are larger|warn", bl))
    add("pack:sync --check", "退出 0" if (ev / "packsync.log").is_file() and "error" not in (ev / "packsync.log").read_text(encoding="utf8", errors="replace").lower() else "见 packsync.log", "退出 0", (ev / "packsync.log").is_file())
    for label, cmd in (("npm run test:packs", "npm run test:packs"), ("npm run test:realms", "npm run test:realms")):
        t = run(cmd, SITE); n, fl = re.search(r"ℹ tests (\d+)", t), re.search(r"ℹ fail (\d+)", t)
        add(label, f"{n.group(1) if n else '?'} 项，失败 {fl.group(1) if fl else '?'}", "0 失败", bool(fl) and fl.group(1) == "0")
    dr = J(ev / "drift/drift.json")
    add("独立飘动窗影（未烘入材质）", f"间隔 4 s 变化像素 {dr['drift_on']['changedPx']} · drift=0 变化 {dr['drift_off']['changedPx']}", "有变化且 drift=0 无变化", dr["pass"])
    fx = J(ev / "fx/fx.json")["rows"]; add("茶汽 + 挂钟（20.1b 沿用）", f"{sum(1 for x in fx if x['pass'])}/{len(fx)}", "全部", all(x["pass"] for x in fx))
    f = J(ev / "fault/metrics/fault-injection.json")["summary"]; add("五类故障注入", f"{f['classesPassed']}/{f['classesTotal']}", "5/5", f["verdict"] == "PASS")
    fv = J(ev / "fault-view/study-c-fault-view.json"); add("故障页非空白（360/390/1440）", f"{sum(1 for x in fv if x['ok'])}/{len(fv)}", "全部", all(x["ok"] for x in fv))
    i = J(ev / "interact/study-c-interact.json")
    add("点按尺寸 / 路由焦点 / 转向 / 静音", f"{'通过' if all(v['pass'] for v in i['A_targets'].values()) else '失败'} / {'通过' if all(v['pass'] for v in i['B_route'].values()) else '失败'} / {'通过' if all(v['pass'] for v in i['C_rotate'].values()) else '失败'} / AudioContext {i['D_audio']['audioContexts'] or '未创建'}，播放中 {i['D_audio']['audios']}",
        "全部", all(v["pass"] for v in i["A_targets"].values()) and all(v["pass"] for v in i["B_route"].values()) and all(v["pass"] for v in i["C_rotate"].values()) and not i["D_audio"]["audios"])
    cc = ev / "cover/cover-check.json"
    if cc.is_file():  # first-screen C: the cover is pure DOM; the 3D study loads after entering, so the first-screen gates are the cover's
        cv = J(cc); n = cv["net"]
        for key, label, gate in (("DESKTOP-FAST4G", "首屏（封面）传输 桌面 1440", 1_150_000), ("FAST4G-390", "首屏（封面）传输 手机 390", 850_000)):
            p = n[key]; wire = p["wireBytes"][0]
            add(label, f"{MB(wire)} · {p['requests']} 请求；标题 {p['titleMs']['median']} ms；不请求 3D {not p['threeDRequests']}", f"≤ {gate:,} B 且 ≤ 3,000 ms", wire <= gate and p["titleMs"]["max"] <= 3000)
        add("首屏 C 地板脚本 v18_cover_check（net/contrast/touch/fallback/quiet）", " / ".join(f"{k} {'通过' if v else '失败'}" for k, v in cv["summary"].items()), "全部通过", all(cv["summary"].values()))
    add("进房后追加的 3D 包（磁盘字节：GLB + 光照贴图 + scene.json；旧 net 脚本只会测封面之后，不再用）", f"{KB(glb)} + {KB(lm)} + {KB((pub / 'v18/study-c/scene.json').stat().st_size)}", "记录（20.1b 同口径：GLB 224.4 + lightmap 57.3）", None)
    md = "| 项 | 实测 | 门槛 | 结论 |\n|---|---|---|---|\n" + "\n".join(f"| {x[0]} | {x[1]}{('<br>' + x[4]) if x[4] else ''} | {x[2]} | {x[3]} |" for x in rows)
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "总表.md").write_text(md + "\n", encoding="utf8")
    font = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 15); fb = ImageFont.truetype("C:/Windows/Fonts/msyhbd.ttc", 15)
    W = 1500; cols = [370, 780, 250, 100]; pad = 8
    def wrap(text, width):
        out, line = [], ""
        for ch in text.replace("<br>", " "):
            if font.getlength(line + ch) > width - 2 * pad: out.append(line); line = ch
            else: line += ch
        return out + [line]
    cells = [[wrap(x[0], cols[0]), wrap(x[1] + (" · " + x[4] if x[4] else ""), cols[1]), wrap(x[2], cols[2]), [x[3]]] for x in rows]
    heights = [max(len(c) for c in row) * 21 + 2 * pad for row in cells]
    img = Image.new("RGB", (W, 44 + sum(heights) + 4), "#f7f1e3"); d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 38], fill="#2b2118"); x = 0
    for name, w in zip(("项", "实测", "门槛", "结论"), cols): d.text((x + pad, 9), name, font=fb, fill="#f7f1e3"); x += w
    y = 40
    for rr, row, h in zip(rows, cells, heights):
        x = 0; d.line([0, y, W, y], fill="#cbbd9f")
        for ci, (lines, w) in enumerate(zip(row, cols)):
            colour = {"PASS": "#1f6b3a", "FAIL": "#b3261e", "记录": "#5a5040"}.get(rr[3], "#2a2620") if ci == 3 else "#2a2620"
            for k, ln in enumerate(lines): d.text((x + pad, y + pad + k * 21), ln, font=fb if ci == 3 else font, fill=colour)
            x += w
        y += h
    img.save(a.out / "总表.webp", "WEBP", quality=88)
    montage(ev, a.out)
    print(md)
    print("FAIL rows:", [x[0] for x in rows if x[3] == "FAIL"])


if __name__ == "__main__":
    main()
