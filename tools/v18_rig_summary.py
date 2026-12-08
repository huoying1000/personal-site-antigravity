"""Fold the 19.4a raw results (metrics/*.json) into one compact table: metrics/summary.json + metrics/summary.md.
Read-only over the raw files. Usage: python tools/v18_rig_summary.py"""
import collections, json, sys
from pathlib import Path

M = Path(__file__).resolve().parents[1] / "交付/V18_视觉验收/19.4a/metrics"


def load(name):
    path = M / name
    return json.loads(path.read_text("utf8")) if path.is_file() else None


def overlap(a, b):
    return a and b and not (a["x"] + a["width"] <= b["x"] or b["x"] + b["width"] <= a["x"] or a["y"] + a["height"] <= b["y"] or b["y"] + b["height"] <= a["y"])


def matrix(name):
    data = load(name)
    if not data:
        return None
    rows = data["rows"]
    out = {"runs": len(rows), "runFailures": [], "c1Below4.5": [], "c1Min": {}, "c2": [], "c3State": [], "axeSeriousCritical": [], "axeModerateMinor": collections.Counter(), "axeRuns": 0}
    worst = collections.defaultdict(lambda: 99.0)
    for r in rows:
        tag = f'{r["w"]}x{r["h"]}@{r["dprReq"]} {r["periodReq"]} {r["state"]}'
        if not r["ok"]:
            out["runFailures"].append({"run": tag, "error": r["error"][:160]})
            continue
        for item in r["items"]:
            c = item.get("contrast")
            if not c:
                continue
            key = f'{r["w"]} {r["state"]}'
            worst[key] = min(worst[key], c["ratio"])
            if c["ratio"] < 4.5:
                out["c1Below4.5"].append({"run": tag, "item": item["name"], "ratio": round(c["ratio"], 3)})
        c2 = r.get("c2") or {}
        bad = []
        if c2.get("minTarget") is not None and (c2["minTarget"] < 44 or c2["minTargetH"] < 44):
            bad.append(f'target {c2["minTarget"]:.1f}x{c2["minTargetH"]:.1f}')
        if r.get("overflow"):
            bad.append("overflowX")
        if overlap(r.get("sub"), r.get("nav")):
            bad.append("subtitle/nav overlap")
        if bad:
            out["c2"].append({"run": tag, "problems": bad})
        p, cv = r.get("poster") or {}, r.get("canvas") or {}
        if r["state"] == "poster":
            ok = bool(p.get("decoded") and not p.get("revealed") and p.get("complete") and r["periodReq"] in p.get("src", ""))
        else:
            ok = bool(cv.get("first") and p.get("revealed") and float(p.get("opacity", 1)) == 0 and float(cv.get("opacity", 0)) == 1)
        if not ok:
            out["c3State"].append({"run": tag, "poster": p, "canvas": cv})
        axe = r.get("axe")
        if axe:
            out["axeRuns"] += 1
            for v in axe["v"]:
                (out["axeSeriousCritical"].append({"run": tag, **v}) if v["impact"] in ("critical", "serious") else out["axeModerateMinor"].update([f'{v["impact"]}:{v["id"]}']))
    out["c1Min"] = {k: round(v, 3) for k, v in sorted(worst.items())}
    out["axeModerateMinor"] = dict(out["axeModerateMinor"])
    return out


def dwell_span(dwell):
    samples = [x["t"] for x in dwell.get("samples", []) if "t" in x]
    return samples[-1] - samples[0] if len(samples) > 1 else None


def main():
    s = {"matrix": {n: matrix(f"first-screen-{n}.json") for n in ("base", "boundary", "extra", "webkit")}}
    fault = load("fault-injection.json")
    s["fault"] = fault and fault["summary"]
    s["stress"] = {}
    for engine, tag in [(e, t) for e in ("chromium", "webkit") for t in ("run1", "run2", "rerun1", "rerun2-dwell", "rerun3-r25")]:
        d = load(f"stress-{engine}-{tag}.json")
        if not d:
            continue
        s["stress"][f"{engine}-{tag}"] = d and {**d["summary"], "renderer": d.get("renderer"), "dwellOk": (d.get("dwell") or {}).get("ok"),
                                     "dwellMinutes": (d.get("dwell") or {}).get("minutes") if (d.get("dwell") or {}).get("ok") is not None else None,
                                     "dwellSpanSec": dwell_span(d.get("dwell") or {}), "dwellStates": sorted({x.get("state") for x in (d.get("dwell") or {}).get("samples", []) if "state" in x}),
                                     "failedDetail": [{"round": r["round"], "failed": [k for k, v in r["checks"].items() if v is False], "error": r.get("error")} for r in d["rounds"] if not r["pass"]]}
    b = load("b780.json")
    s["b780"] = b and {"verdict": b["verdict"], "cause": b["cause"], "liteSpecific": b["liteSpecific"]}
    c4 = load("c4-focus.json")
    s["c4"] = c4 and {"rows": len(c4["rows"]), "passed": sum(1 for r in c4["rows"] if r["pass"]), "failed": [{k: r.get(k) for k in ("period", "viewport", "reduced", "posterGoneMs", "canvasFullMs", "overlapFrames", "afterBack", "error")} for r in c4["rows"] if not r["pass"]]}
    c3 = load("c3-scan.json")
    s["c3Scan"] = c3 and {"total": c3["total"], "scope": c3["scope"]}
    (M / "summary.json").write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf8")
    lines = ["# 19.4a 机测精简结果表", ""]
    for name, m in s["matrix"].items():
        if m:
            lines.append(f"- 首屏矩阵 {name}：{m['runs']} 次取样，运行失败 {len(m['runFailures'])}，C1 <4.5 共 {len(m['c1Below4.5'])}，C2 问题 {len(m['c2'])}，C3 状态不符 {len(m['c3State'])}，axe critical/serious {len(m['axeSeriousCritical'])}（{m['axeRuns']} 次 3D 取样）")
    if s["fault"]:
        f = s["fault"]
        lines.append(f"- 故障注入（{f.get('stage')}，triggerSeen 严格布尔）：{f.get('display', '旧汇总，未重判')}；逐类 {json.dumps(f.get('classStatus', f['classes']), ensure_ascii=False)}")
        first = load("fault-injection-run1.json")
        if first:
            lines.append(f"- 故障注入首跑（上一构建，过程证据）：{first['summary'].get('display')}")
    for engine, d in s["stress"].items():
        if d:
            soak = f"，驻留 {d['dwellMinutes']} 分钟（样本跨度 {d['dwellSpanSec']} s，状态 {d['dwellStates']}）通过 {d['dwellOk']}" if d.get("dwellMinutes") else f"，停留通过 {d['dwellOk']}"
            lines.append(f"- 压测 {engine}：{d['passed']}/{d['rounds']} 轮，失败轮 {d['failedRounds']}{soak}，渲染器 {d['renderer']}")
    if s["b780"]:
        lines.append(f"- B 780 lite：{s['b780']['verdict']}（根因：{s['b780']['cause']}；lite 独有：{s['b780']['liteSpecific']}）")
    if s["c4"]:
        lines.append(f"- C4 转场与焦点：{s['c4']['passed']}/{s['c4']['rows']}")
    if s["c3Scan"]:
        lines.append(f"- C3 静态扫描命中：{s['c3Scan']['total']}")
    (M / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf8")
    print("\n".join(lines))


main()
