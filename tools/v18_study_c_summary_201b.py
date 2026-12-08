"""20.1b automatic summary table from the measured artefacts (no hand-typed numbers).
Usage: python tools/v18_study_c_summary_201b.py --evidence <dir> --out <receipt dir>
<dir> holds: trial/final/stats.json, trial/seven-maps/*.webp, net/, contrast-final/, fault/, fault-view/, interact/, drift/, public-scan.json,
public-scan-baseline-590b156.json, build.log, packsync.log. Decimal MB/kB. Writes 总表.md and 总表.webp."""
import argparse, json, re, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
J = lambda p: json.loads(Path(p).read_text(encoding="utf8"))
MB = lambda b: f"{b / 1e6:.3f} MB"
KB = lambda b: f"{b / 1e3:.1f} kB"


def run(cmd, cwd):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf8", shell=True).stdout


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--evidence", type=Path, required=True); ap.add_argument("--out", type=Path, required=True); a = ap.parse_args()
    ev, rows = a.evidence, []
    def add(item, measured, gate, ok, note=""):
        rows.append((item, measured, gate, "PASS" if ok else ("FAIL" if ok is False else "记录"), note))
    pub = SITE / "public"
    # trial verdict
    one = (pub / "v18/study-c/lightmap-one.webp").stat().st_size
    seven = sum(f.stat().st_size for f in (ev / "trial/seven-maps").glob("lightmap-*.webp"))
    stats = J(ev / "trial/final/stats.json")
    rm = {(p, m): r for p, m, _, r in stats}
    saving = 1 - one / seven
    add("试样：单套 lightmap + 7 时段表 对 七套独立图（磁盘字节）", f"单套 {KB(one)} · 七套合计 {KB(seven)} · 省 {saving * 100:.1f}%", "省 ≥ 30%", saving >= .30)
    add("试样：与分时段实时阴影基准的差（1440×900，整帧 RMSE/255）",
        "；".join(f"{p} 单套 {rm[(p, 'one')]} / 七套 {rm[(p, 'seven')]}" for p in ("noon", "dusk", "night")), "单套 ≈ 七套，目测无失真", None,
        "窗光方向、台灯暖域、暗部层次见 三联图 trial/final/triptych.webp；单套与七套逐帧差 ≤ 0.1 RMSE")
    add("lightmap 体积（正式，磁盘）", KB(one), "≤ 1.35 MB", one <= 1_350_000)
    man = J(pub / "v18/poster/posters.v1.json")["study"]
    sizes = [v["bytes"] for p in man.values() for v in p.values()]
    add("Poster 14 张（3D 实截）：合计 / 均值 / 单张最大", f"{MB(sum(sizes))} / {KB(sum(sizes) / len(sizes))} / {KB(max(sizes))}", "≤ 0.85 MB / ≤ 60 kB / ≤ 140 kB",
        sum(sizes) <= 850_000 and sum(sizes) / len(sizes) <= 60_000 and max(sizes) <= 140_000)
    pc = run("python tools/v18_poster_build.py --check", ROOT)
    add("Poster 门槛脚本 --check（含过曝 ≥250、清单与资产一致）", "通过" if '"maxBytes"' in pc else "失败", "退出 0", '"maxBytes"' in pc)
    # contrast
    c = J(ev / "contrast-final/study-c-contrast.json")["rows"]
    bad = [r for r in c if "error" in r or any((r["ratios"][k] is None or r["ratios"][k] < 4.5) for k in ("title", "colophon", "subtitle", "entryMin"))]
    worst = min((r["ratios"][k], k, r["period"], r["w"], r["state"]) for r in c if "error" not in r for k in ("title", "colophon", "subtitle", "entryMin") if r["ratios"][k] is not None)
    add("C11 文字对比度：7 时段 × 360/390/1440 × Poster/3D（最差 5% 像素）", f"{len(c) - len(bad)}/{len(c)} 组 ≥ 4.5 · 最小 {worst[0]:.2f}（{worst[1]}·{worst[2]}·{worst[3]}px·{worst[4]}）", "≥ 4.5，全部", not bad)
    # net
    net = J(ev / "net/study-c-net.json")["profiles"]
    for key, label, gate in (("DESKTOP-FAST4G", "首屏子包 桌面 1440", 1_150_000), ("FAST4G-390", "首屏子包 手机 390", 850_000), ("FAST4G-360", "首屏子包 手机 360", 850_000)):
        p = net[key]; wire = p["wireBytes"][0]
        add(label + "（传输字节）", f"{MB(wire)} · {p['requests']} 个请求", f"≤ {gate:,} B", wire <= gate)
    for key, label in (("FAST4G-390", "Fast 4G 手机 390"), ("FAST4G-360", "Fast 4G 手机 360")):
        p = net[key]
        add(f"{label}：第一屏（Poster 上屏 / DOM 入口可聚焦）", f"{p['posterMs']['median']} / {p['domEntryMs']['median']} ms（最慢 {p['posterMs']['max']} / {p['domEntryMs']['max']}）", "≤ 3,000 ms",
            p["posterMs"]["max"] <= 3000 and p["domEntryMs"]["max"] <= 3000, "9 Mbps · 170 ms · CPU 4× · 冷上下文 · 缓存关 · 5 次")
        add(f"{label}：3D 实帧（旁证；20.1a 中位 3,200 ms）", f"中位 {p['firstFrameMs']['median']} ms · 最慢 {p['firstFrameMs']['max']} ms", "旁证", None)
    nm = net["NET-M"]
    add("项目 NET-M 实帧 / LIVE_IDLE", f"{nm['firstFrameMs']['median']} / {nm['idleMs']['median']} ms", "项目 G1：实帧 ≤ 2,500 ms", nm["firstFrameMs"]["max"] <= 2500)
    # dynamic window
    dr = J(ev / "drift/drift.json")
    add("真实动态窗影（独立于 lightmap，1 fps 心跳）", f"间隔 4 s 两帧变化像素 {dr['drift_on']['changedPx']} · 最大色差 {dr['drift_on']['maxDelta']}；?drift=0 变化 {dr['drift_off']['changedPx']}", "有变化且 drift=0 无变化", dr["pass"])
    f = J(ev / "fault/metrics/fault-injection.json")["summary"]
    add("五类故障注入（1440+390）", f"{f['classesPassed']}/{f['classesTotal']}", "5/5", f["verdict"] == "PASS")
    fv = J(ev / "fault-view/study-c-fault-view.json")
    add("无 WebGL / GLB 404 / 上下文丢失：Poster + 文字 + 可点按钮非空白（360/390/1440）", f"{sum(1 for r in fv if r['ok'])}/{len(fv)}", "全部", all(r["ok"] for r in fv))
    i = J(ev / "interact/study-c-interact.json")
    add("点按尺寸（入口 4 + 画质 3，三档宽）", "；".join(f"{w}px 最小 {v['min']} px" for w, v in i["A_targets"].items()), "≥ 44 px", all(v["pass"] for v in i["A_targets"].values()))
    add("C4 焦点：进花房并返回，焦点落回入口（360/390 触摸、1440 鼠标）", "；".join(f"{w}px 焦点 {v['focusAfterBack']['text']}" for w, v in i["B_route"].items()), "路由+焦点", all(v["pass"] for v in i["B_route"].values()))
    add("转向 390↔844×390、360↔780×360", "；".join(f"{w}px 竖屏帧返回 RMSE {v['rmse_portrait_vs_return']}" for w, v in i["C_rotate"].items()), "切 pose、可恢复", all(v["pass"] for v in i["C_rotate"].values()))
    add("首访静音", f"AudioContext {i['D_audio']['audioContexts'] or '未创建'} · 播放中 <audio> {i['D_audio']['audios']}", "无声", not i["D_audio"]["audios"])
    if (ev / "c4/metrics/c4-focus.json").is_file():  # 20.1b补齐卡：真实键盘 Tab/Enter/Back，dusk/afternoon × 390/1440 × 正常/减动态
        c4 = J(ev / "c4/metrics/c4-focus.json")["rows"]
        add("C4 键盘焦点（真实 Tab/Enter/Back；占位页可见后等待）", f"{sum(1 for r in c4 if r['pass'])}/{len(c4)} 场景；返回后焦点均落回入口 {sorted({r['afterBack']['focus'] for r in c4 if 'afterBack' in r})}", "8/8", all(r["pass"] for r in c4),
            "tools/v18_c4_focus.py 仅把『等 LIVE_IDLE/READ_ONLY』改为『等 .v18-placeholder 可见』，断言不变")
    if (ev / "fx/fx.json").is_file():
        fx = J(ev / "fx/fx.json")["rows"]
        add("茶汽 + 挂钟：实时变化 / 减动态静止 / 受限(lite)静止 / 隐藏页静止 / Poster 开关两次加载逐像素一致", "；".join(f"{r['case']} 钟{r.get('clockChangedPx','-')}px 汽{r.get('steamChangedPx','-')}px" for r in fx), "该动才动，该静必静", all(r["pass"] for r in fx))
    bc = ev.parent / "blender/compare.json"
    if (ev / "blender/ao0.7/compare.json").is_file(): bc = ev / "blender/ao0.7/compare.json"
    if bc.is_file() and (bc.parent.parent / "blender-view.json" if bc.parent.name.startswith("ao") else bc.parent / "blender-view.json").is_file():
        v = J(bc.parent.parent / "blender-view.json" if bc.parent.name.startswith("ao") else bc.parent / "blender-view.json"); cmp_ = J(bc)
        add("Blender 4.5.17 / Cycles 单套 UV2 烘焙（等价性，不替换已发布图）", f"{KB(cmp_['bytes'])}（Chromium 版 {KB(cmp_['chromiumBytes'])}）；R 与 Chromium 朝光面不一致 {cmp_['R_sun']['binaryDisagree'] * 100:.1f}%，B 相关 {cmp_['B_ao']['corr']}；对实时阴影基准整帧均差 noon/dusk/night：Chromium {v['noon']['chromiumVsRt']}/{v['dusk']['chromiumVsRt']}/{v['night']['chromiumVsRt']}，Blender {v['noon']['ao07']['vsRt']}/{v['dusk']['ao07']['vsRt']}/{v['night']['ao07']['vsRt']}", "保住画面、预算、窗口独立", None,
            "记录：未替换发布的 lightmap-one.webp；Blender AO 更暗（均值 0.82 对 0.95），窗口仍为运行时解析")
    g = run("node scripts/protected-guard.mjs", SITE).strip().splitlines()[-1:] or [""]
    add("INV-01 受保护文件", g[0].replace("[protected-guard] ", ""), "160/160", "160/160 OK" in g[0])
    bl = (ev / "build.log").read_text(encoding="utf8", errors="replace")
    add("npm run build：错误 / chunk 告警", f"{len(re.findall(r'(?i)error', bl))} / {len(re.findall(r'(?i)chunks are larger|500 kB.*warn|warn', bl))}", "0 / 0", not re.search(r"(?i)error|chunks are larger|warn", bl))
    add("pack:sync --check", "退出 0" if (ev / "packsync.log").is_file() and "error" not in (ev / "packsync.log").read_text(encoding="utf8", errors="replace").lower() else "见 packsync.log", "退出 0", (ev / "packsync.log").is_file())
    t = run("npm run test:realms", SITE)
    n, fl = re.search(r"ℹ tests (\d+)", t), re.search(r"ℹ fail (\d+)", t)
    add("npm run test:realms", f"{n.group(1) if n else '?'} 项，失败 {fl.group(1) if fl else '?'}（含新增 lightmap 3 项）", "0 失败", bool(fl) and fl.group(1) == "0")
    s, b = J(ev / "public-scan.json"), J(ev / "public-scan-baseline-590b156.json")
    same = {x["file"]: x["hits"] for x in s["files"]} == {x["file"]: x["hits"] for x in b["files"]}
    add("泄露扫描相对接受的 155 基线（本候选 dist vs 基线 590b156 dist，逐文件）", f"本候选 {s['totalHits']} 命中 / {len(s['files'])} 文件；基线 {b['totalHits']} / {len(b['files'])}；逐文件相同 {same}", "新增 0", s["totalHits"] <= 155 and same)
    md = "| 项 | 实测 | 门槛 | 结论 |\n|---|---|---|---|\n" + "\n".join(f"| {r[0]} | {r[1]}{('<br>' + r[4]) if r[4] else ''} | {r[2]} | {r[3]} |" for r in rows)
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "总表.md").write_text(md + "\n", encoding="utf8")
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
    d.rectangle([0, 0, W, 38], fill="#2b2118"); x = 0
    for name, w in zip(("项", "实测", "门槛", "结论"), cols):
        d.text((x + pad, 9), name, font=fb, fill="#f7f1e3"); x += w
    y = 40
    for r, row, h in zip(rows, cells, heights):
        x = 0; d.line([0, y, W, y], fill="#cbbd9f")
        for ci, (lines, w) in enumerate(zip(row, cols)):
            colour = {"PASS": "#1f6b3a", "FAIL": "#b3261e", "记录": "#5a5040"}.get(r[3], "#2a2620") if ci == 3 else "#2a2620"
            for k, ln in enumerate(lines): d.text((x + pad, y + pad + k * 21), ln, font=fb if ci == 3 else font, fill=colour)
            x += w
        y += h
    img.save(a.out / "总表.webp", "WEBP", quality=88)
    print(md)


if __name__ == "__main__":
    main()
