"""20.1a automatic summary table from the measured artefacts (no hand-typed numbers).
Usage: python tools/v18_study_c_summary.py --evidence <dir with net/ contrast-final/ fault/ fault-view/ interact/ public-scan*.json build.log> --out <receipt dir>
Writes 总表.md and 总表.webp. Decimal MB (1 MB = 1,000,000 B) throughout."""
import argparse, json, subprocess, re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
J = lambda p: json.loads(Path(p).read_text(encoding="utf8"))
MB = lambda b: f"{b / 1e6:.3f} MB"
KB = lambda b: f"{b / 1e3:.0f} KB"


def run(cmd, cwd):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf8", shell=True).stdout


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--evidence", type=Path, required=True); ap.add_argument("--out", type=Path, required=True); a = ap.parse_args()
    ev, rows = a.evidence, []
    def add(item, measured, gate, ok, note=""):
        rows.append((item, measured, gate, "PASS" if ok else ("FAIL" if ok is False else "记录"), note))

    # 1 sizes
    pub = SITE / "public"
    glb = (pub / "v18/study-c/study-c.glb").stat().st_size
    ext_files = [f"prints/print-rijks-rpp1953185-{s}.webp" for s in (1200, 600)] + [f"prints/print-rijks-rpp19133589-{s}.webp" for s in (1200, 600)] + \
        [f"textures/{n}-512.webp" for n in ("paper-cotton-color", "paper-cotton-normal", "paper-laid-color", "paper-laid-normal", "kraft-color", "linen-color", "linen-normal")]
    ext = sum((pub / "v18/curated" / f).stat().st_size for f in ext_files)
    add("GLB + 色图（含外链 curated 两档，磁盘字节）", f"{MB(glb + ext)}（GLB {KB(glb)} + 外链 {KB(ext)}）", "≤ 2,700,000 B", glb + ext <= 2_700_000)
    net = J(ev / "net/study-c-net.json")["profiles"]
    dist = SITE / "dist"
    def offline(res):  # on-disk bytes of the same request set (the offline package for that first screen)
        t = 0
        for e in res:
            p = dist / e["name"].split("?")[0].lstrip("/")
            t += p.stat().st_size if p.is_file() else 0
        return t
    for key, label, gate in (("DESKTOP-FAST4G", "首屏子包 桌面 1440", 1_150_000), ("FAST4G-390", "首屏子包 手机 390", 850_000), ("FAST4G-360", "首屏子包 手机 360", 850_000)):
        p = net[key]; wire = p["wireBytes"][0]
        add(label + "（首次网络请求，传输字节）", f"{MB(wire)} · {p['requests']} 个请求 · 离线包同集合 {MB(offline(p['resources']))}", f"≤ {gate:,} B", wire <= gate,
            "传输字节 = Resource Timing transferSize 合计（含响应头；loopback，vite preview 压缩文本）" if key == "DESKTOP-FAST4G" else "")
    # 3 timing
    for key, label in (("FAST4G-390", "Fast 4G 手机 390"), ("FAST4G-360", "Fast 4G 手机 360")):
        p = net[key]
        add(f"{label}：第一屏（Poster 已解码上屏 / DOM 入口可聚焦）", f"{p['posterMs']['median']} / {p['domEntryMs']['median']} ms（最慢 {p['posterMs']['max']} / {p['domEntryMs']['max']}）", "≤ 3,000 ms",
            p["posterMs"]["max"] <= 3000 and p["domEntryMs"]["max"] <= 3000, "9 Mbps · 170 ms · CPU 4× · 冷上下文 · 缓存关 · 5 次")
        add(f"{label}：实帧（3D 画布可见且 Poster 退场）", f"中位 {p['firstFrameMs']['median']} ms · 最慢 {p['firstFrameMs']['max']} ms · 逐次 {p['firstFrameMs']['samples']}", "旁证（门槛看第一屏）", None)
        add(f"{label}：LIVE_IDLE（旁证）", f"中位 {p['idleMs']['median']} ms · 最慢 {p['idleMs']['max']} ms · 逐次 {p['idleMs']['samples']}", "旁证", None)
    nm = net["NET-M"]
    add("项目 NET-M（10 Mbps·40 ms·4×）实帧 / LIVE_IDLE", f"{nm['firstFrameMs']['median']} / {nm['idleMs']['median']} ms", "项目 G1：实帧 ≤ 2,500 ms", nm["firstFrameMs"]["max"] <= 2500)
    # contrast
    c = J(ev / "contrast-final/study-c-contrast.json")["rows"]
    worst = {}
    for r in c:
        if "error" in r: continue
        for k in ("title", "colophon", "subtitle", "entryMin"):
            v = r["ratios"][k]; key = (r["w"], r["state"])
            if v is not None and (key not in worst or v < worst[key][0]): worst[key] = (v, k, r["period"])
    bad = sum(1 for r in c if "error" in r or any((r["ratios"][k] is None or r["ratios"][k] < 4.5) for k in ("title", "colophon", "subtitle", "entryMin")))
    mins = "；".join(f"{w}px {s}: {worst[(w, s)][0]:.2f}（{worst[(w, s)][1]}·{worst[(w, s)][2]}）" for w in (360, 390, 1440) for s in ("poster", "3d") if (w, s) in worst)
    add("文字对比度：标题/副标/刊头/入口，7 时段 × 360/390/1440 × Poster/3D（最差 5% 像素）", f"{len(c) - bad}/{len(c)} 组 ≥ 4.5 · 各档最小 {mins}", "≥ 4.5", bad == 0,
        "3D 画面光照固定午后：暗色时段 3D 行只测文字与衬底，不含时段光")
    # fault
    f = J(ev / "fault/metrics/fault-injection.json")["summary"]
    add("五类故障注入（1440+390，tools/v18_fault_inject.py）", f"{f['classesPassed']}/{f['classesTotal']}", "5/5", f["verdict"] == "PASS")
    fv = J(ev / "fault-view/study-c-fault-view.json")
    add("无 WebGL / GLB 404 / 上下文丢失：Poster + 文字 + 可点按钮非空白（360/390/1440）", f"{sum(1 for r in fv if r['ok'])}/{len(fv)}", "全部", all(r["ok"] for r in fv))
    # interaction
    i = J(ev / "interact/study-c-interact.json")
    add("点按尺寸（入口 4 + 画质 3，三档宽）", "；".join(f"{w}px 最小 {v['min']} px" for w, v in i["A_targets"].items()), "≥ 44 px", all(v["pass"] for v in i["A_targets"].values()))
    add("真实触摸（360/390）/ 鼠标（1440）进花房并返回，焦点落回入口", "；".join(f"{w}px {v['input']} → 焦点 {v['focusAfterBack']['text']}" for w, v in i["B_route"].items()), "路由+焦点", all(v["pass"] and v["focusAfterBack"]["key"] == "conservatory" for v in i["B_route"].values()))
    add("转向 390↔844×390、360↔780×360", "；".join(f"{w}px 竖屏帧返回 RMSE {v['rmse_portrait_vs_return']}，横屏帧不同 {v['landscape_differs']}" for w, v in i["C_rotate"].items()), "切 pose、可恢复", all(v["pass"] for v in i["C_rotate"].values()))
    add("首访静音", f"AudioContext {i['D_audio']['audioContexts'] or '未创建'} · 播放中 <audio> {i['D_audio']['audios']}", "无声", not i["D_audio"]["audios"] and all(s != "running" for s in i["D_audio"]["audioContexts"]))
    # protected + build + tests
    g = run("node scripts/protected-guard.mjs", SITE).strip().splitlines()[-1:] or [""]
    add("INV-01 受保护文件", g[0].replace("[protected-guard] ", ""), "160/160", "160/160 OK" in g[0])
    bl = (ev / "build.log").read_text(encoding="utf8", errors="replace")
    add("npm run build：错误 / chunk 告警", f"{len(re.findall(r'(?i)error', bl))} / {len(re.findall(r'(?i)chunks are larger|500 kB.*warn|warn', bl))}", "0 / 0", not re.search(r"(?i)error|chunks are larger|warn", bl))
    t = run("npm run test:realms", SITE)
    n, fl = re.search(r"ℹ tests (\d+)", t), re.search(r"ℹ fail (\d+)", t)
    add("npm run test:realms", f"{n.group(1) if n else '?'} 项，失败 {fl.group(1) if fl else '?'}", "0 失败", bool(fl) and fl.group(1) == "0")
    # scan
    s, b = J(ev / "public-scan.json"), J(ev / "public-scan-baseline-aab0e1b.json")
    same = {x["file"]: x["hits"] for x in s["files"]} == {x["file"]: x["hits"] for x in b["files"]}
    add("正式公开版泄露扫描（20.0 @9babcba 入口，本候选 dist + public/people）", f"{s['verdict']}：{s['totalHits']:,} 命中 / {len(s['files'])} 文件；基线 aab0e1b {b['verdict']} {b['totalHits']:,} / {len(b['files'])}，逐文件{'完全相同' if same else '有差异'}", "0 命中", s["totalHits"] == 0,
        "候选未接入 20.0，公开包仍含原始人物数据；本卡新增命中 0；不是公开可交付")
    md = "| 项 | 实测 | 门槛 | 结论 |\n|---|---|---|---|\n" + "\n".join(f"| {r[0]} | {r[1]}{('<br>' + r[4]) if r[4] else ''} | {r[2]} | {r[3]} |" for r in rows)
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "总表.md").write_text(md + "\n", encoding="utf8")
    # image
    font = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 15); fb = ImageFont.truetype("C:/Windows/Fonts/msyhbd.ttc", 15)
    W = 1500; cols = [370, 780, 220, 80]; pad = 8
    def wrap(text, width):
        out, line = [], ""
        for ch in text.replace("<br>", " "):
            if font.getlength(line + ch) > width - 2 * pad: out.append(line); line = ch
            else: line += ch
        return out + [line]
    cells = [[wrap(r[0], cols[0]), wrap(r[1] + (" · " + r[4] if r[4] else ""), cols[1]), wrap(r[2], cols[2]), [r[3]]] for r in rows]
    heights = [max(len(c) for c in row) * 21 + 2 * pad for row in cells]
    img = Image.new("RGB", (W, 44 + sum(heights) + 4), "#f7f1e3"); d = ImageDraw.Draw(img)
    x = 0
    d.rectangle([0, 0, W, 38], fill="#2b2118")
    for name, w in zip(("项", "实测", "门槛", "结论"), cols):
        d.text((x + pad, 9), name, font=fb, fill="#f7f1e3"); x += w
    y = 40
    for r, row, h in zip(rows, cells, heights):
        x = 0
        d.line([0, y, W, y], fill="#cbbd9f")
        for ci, (lines, w) in enumerate(zip(row, cols)):
            colour = {"PASS": "#1f6b3a", "FAIL": "#b3261e", "记录": "#5a5040"}.get(r[3], "#2a2620") if ci == 3 else "#2a2620"
            for k, ln in enumerate(lines): d.text((x + pad, y + pad + k * 21), ln, font=fb if ci == 3 else font, fill=colour)
            x += w
        y += h
    img.save(a.out / "总表.webp", "WEBP", quality=88)
    print(md)


if __name__ == "__main__":
    main()
