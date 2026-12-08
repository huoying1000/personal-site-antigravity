"""Evaluate machine evidence against the versioned V18 thresholds."""
import argparse
import json
import math
import operator
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "交付/V18_视觉验收"
THRESHOLDS = ROOT / "tools/v18_thresholds.json"
PHASE_18 = ("18.1a", "18.1b", "18.2a", "18.2b", "18.3a", "18.3b", "18.4")
PHASE_18_R1 = ("18.3b-r1", "18.4-r1a", "18.4-r1b")
PHASE_19 = ("19.0", "19.1a", "19.1b", "19.2", "19.3a", "19.3b", "19.4a", "19.4b")
PHASE_19_CALIBRATION = {"19.0", "19.1b", "19.2", "19.4a"}
OPS = {"eq": operator.eq, "le": operator.le, "ge": operator.ge, "lt": operator.lt, "gt": operator.gt}
SYMBOLS = {"eq": "=", "le": "≤", "ge": "≥", "lt": "<", "gt": ">"}
SCALES = {"kB": 1_000, "MB": 1_000_000, "GB": 1_000_000_000, "MiB": 1_048_576,
          "s": 1_000, "ms": 1, "px": 1, "fps": 1, "%": 1,
          "字": 1, "条": 1, "件": 1, "词": 1, "张": 1, "份": 1}


def order(stage):
    m = re.fullmatch(r"(\d+)\.(\d+)([a-z]?)(?:-r(\d+)([a-z]?))?", stage)
    if not m:
        raise ValueError(f"无效阶段号：{stage}")
    volume, number, part, revision, revision_part = m.groups()
    return int(volume), int(number), part, int(revision or 0), revision_part or ""


def lookup(document, key):
    value = document
    for segment in key.split("."):
        if not isinstance(value, dict) or segment not in value:
            return None
        value = value[segment]
    return value


def comparable(value, expected):
    if type(expected) in (int, float):
        return type(value) in (int, float) and math.isfinite(value)
    return type(expected) is type(value)


def evaluate(stage, metrics, items, mode="stage"):
    rows = []
    for item in items:
        key, op = item["key"], item["op"]
        unit = item.get("unit")
        target = item["value"]
        expected = target * SCALES[unit] if unit else target
        limit = f"{SYMBOLS[op]} {target}" + (f" {unit}" if unit else "")
        actual = lookup(metrics, key)
        if item.get("scope", "stage") != mode or order(stage) < order(item["fromStage"]) or (
                "throughStage" in item and order(stage) > order(item["throughStage"])):
            verdict = "N/A"
        elif actual is None:
            verdict = "FAIL（未测）"
        elif not comparable(actual, expected):
            verdict = "FAIL（类型）"
        else:
            value = abs(actual) if item.get("absolute") else actual
            verdict = "PASS" if OPS[op](value, expected) else "FAIL"
        rows.append((item["clause"], key, limit, actual, verdict))
    return rows


C_KEYS = ("disk.cDriveDeltaBytes", "disk.cTempHitBytes", "disk.envRedirectOk")
# Fault classes a stage may report N/A (author ruling 2026-12-07). Any other stage, 19.4b included, gets none.
FAULT_NA_ALLOWED = {"19.4a": {"manifest-404"}}


def apply_c_ruling(rows, metrics):
    """Per author ruling the three C-drive keys are judged by path evidence (disk.cDriveRuling) when they were not
    measured: PASS only if every listed project file / cache path resolved and none is on C:."""
    ruling = lookup(metrics, "disk.cDriveRuling")
    if not isinstance(ruling, dict):
        return rows
    out = []
    for clause, key, limit, actual, verdict in rows:
        if key in C_KEYS and verdict == "FAIL（未测）":
            items = ruling.get("items") or []
            if ruling.get("projectOffCDrive") is True and items:
                actual, verdict = f"路径核对 {len(items)} 项均不在 C 盘", "PASS（按裁定：项目文件和项目缓存不在 C 盘）"
            else:
                gaps = "、".join(ruling.get("onC") or []) or "、".join(ruling.get("missing") or []) or "无路径"
                actual, verdict = f"路径核对未闭合：{gaps}", "FAIL（按裁定缺项）"
        out.append((clause, key, limit, actual, verdict))
    return out


def render(stage, rows):
    lines = [f"## {stage}", "", "| 条款 | 指标 | 阈值 | 实测 | 结果 |", "|---|---|---|---|---|"]
    for clause, key, limit, value, result in rows:
        actual = "—" if value is None else str(value)
        values = [str(x).replace("|", r"\|").replace("\n", " ") for x in (clause, key, limit, actual, result)]
        lines.append("| " + " | ".join(values) + " |")
    return "\n".join(lines) + "\n"


def stages_for_gate(gate):
    if gate == "18":
        return tuple(sorted((*PHASE_18, *PHASE_18_R1), key=order))
    stages = {p.name for p in EVIDENCE.iterdir() if p.is_dir() and re.fullmatch(
        rf"{gate}\.\d+[a-z]?(?:-r\d+[a-z]?)?", p.name)}
    if gate != "19":
        return sorted(stages, key=order)
    # Every Phase 19 stage must have evidence. An explicit revision supersedes its original receipt.
    latest = {stage: stage for stage in PHASE_19}
    for stage in sorted(stages, key=order):
        latest[stage.split("-r", 1)[0]] = stage
    return sorted(latest.values(), key=order)


def calibration_rows(stage, metrics):
    phase = stage.split("-r", 1)[0]
    if phase not in PHASE_19_CALIBRATION:
        return []
    table = metrics.get("calibration")
    key = "calibration"
    if not isinstance(table, dict) or not table:
        return [("卷二 §0.3", key, "必填", None, "FAIL（未测）")]
    required = {"fcpMs", "posterMs", "domEntryMs", "firstFrameMs", "cls", "longTasks", "manifest"}
    if phase == "19.0" and not required <= table.keys():
        return [("卷二 §0.3", key, "完整", sorted(required - table.keys()), "FAIL（缺项）")]
    if phase == "19.4a":
        rig = {"g5", "faultInjection", "stress"}
        if not rig <= table.keys():
            return [("卷二 §19.4a", key, "完整", sorted(rig - table.keys()), "FAIL（缺项）")]
    rows = []
    for name, entry in table.items():
        actual = entry.get("verdict") if isinstance(entry, dict) else None
        bad_required = phase == "19.0" and name in {"posterMs", "longTasks", "manifest"}
        passed = actual == "PASS" and (not bad_required or entry.get("badVerdict") == "FAIL")
        if name == "faultInjection" and isinstance(entry, dict):
            leaked = set(entry.get("notApplicable") or {}) - FAULT_NA_ALLOWED.get(phase, set())
            if leaked:  # an N/A the stage does not allow (e.g. manifest-404 in 19.4b) cannot pass
                passed, actual = False, f"{actual}（不允许的 N/A：{'、'.join(sorted(leaked))}）"
        shown = f"{actual}（{entry['display']}）" if isinstance(entry, dict) and entry.get("display") else actual
        rows.append(("卷二 §0.3", f"{key}.{name}", "PASS", shown, "PASS" if passed else "FAIL"))
    return rows


G_SOURCES = (
    ("G1", "A1 §2.1", "19.0", ("fcpMs", "posterMs", "domEntryMs", "firstFrameMs", "cls", "longTasks", "manifest")),
    ("G2", "A1 §2.2", "19.1b", ()),
    ("G3/G4", "A1 §2.3-§2.4", "19.2", ()),
    ("G5", "A1 §2.6", "19.4a", ("g5",)),
    ("故障注入", "A1 §2.7", "19.4a", ("faultInjection",)),
    ("压测", "A1 §2.7", "19.4a", ("stress",)),
)


def dry_run_sources(items):
    """Read each Phase 19 stage's calibration table and say where every G1-G5 judgement comes from."""
    lines = ["## G1–G5 判定来源核对（dry run，只读）", "",
             "| 判定 | 条款 | 证据阶段 | 校准表 | 项 | 结果 |", "|---|---|---|---|---|---|"]
    keys = {item["key"].split(".")[0] for item in items}
    for gate, clause, stage, names in G_SOURCES:
        path = EVIDENCE / stage / "metrics.json"
        if not path.is_file():
            lines.append(f"| {gate} | {clause} | {stage} | 无 metrics.json | — | FAIL（未测） |")
            continue
        table = json.loads(path.read_text("utf8")).get("calibration")
        if not isinstance(table, dict) or not table:
            lines.append(f"| {gate} | {clause} | {stage} | 无 calibration | — | FAIL（未测） |")
            continue
        wanted = names or tuple(table)
        for name in wanted:
            entry = table.get(name)
            verdict = entry.get("verdict") if isinstance(entry, dict) else None
            note = f"（{entry['display']}）" if isinstance(entry, dict) and entry.get("display") else ("" if verdict else "（缺项）")
            lines.append(f"| {gate} | {clause} | {stage} | calibration | {name} | {verdict or 'FAIL（未测）'}{note} |")
    missing = [g for g in ("g1", "g2", "g3", "g4", "g5", "stress", "faultInjection") if g not in keys]
    lines += ["", f"阈值表 `tools/v18_thresholds.json` 无 G1–G5 判定键（现有键族：{', '.join(sorted(keys))}）；G1–G5 数值以各段 `calibration` 表与 A1 §2.1–§2.7 为准，缺口键：{', '.join(missing)}。"
              "历史未测项原样显示为 FAIL（未测），不记成通过。", ""]
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument("--stage")
    choice.add_argument("--gate", choices=[str(n) for n in range(18, 28)])
    parser.add_argument("--dry-run", action="store_true", help="只读：不写 Gate 机测文件，并附 G1–G5 判定来源核对")
    args = parser.parse_args(argv)
    try:
        items = json.loads(THRESHOLDS.read_text("utf8"))["items"]
        if not items:
            raise ValueError("阈值表为空")
        stages = (args.stage,) if args.stage else stages_for_gate(args.gate)
        if not stages:
            raise ValueError("该 Gate 尚无阶段验收文件")
        sections, failed = [], False
        for stage in stages:
            order(stage)
            path = EVIDENCE / stage / "metrics.json"
            if not path.is_file():
                rows = [("证据", "metrics.json", "必须存在", None, "FAIL（未测）")]
            else:
                metrics = json.loads(path.read_text("utf8"))
                if metrics.get("stage") != stage:
                    raise ValueError(f"{path} 中的阶段号与请求不符")
                rows = apply_c_ruling(evaluate(stage, metrics, items), metrics)
                rows.extend(calibration_rows(stage, metrics))
            failed |= any(row[-1].startswith("FAIL") for row in rows)
            sections.append(render(stage, rows))
        if args.gate:
            result_disk = subprocess.run(
                [sys.executable, str(ROOT / "tools/v18_disk_budget.py"), "report", "--gate", args.gate, "--json"],
                capture_output=True, text=True, encoding="utf8",
                env={**os.environ, "PYTHONIOENCODING": "utf-8"}, check=False,
            )
            budget = json.loads(result_disk.stdout)
            gate_items = [item for item in items if item.get("scope") == "gate"]
            rows = evaluate(max(stages, key=order), budget, gate_items, mode="gate")
            failed |= any(row[-1].startswith("FAIL") for row in rows)
            sections.append(render("Gate " + args.gate + " 预计磁盘增量", rows))
        if args.dry_run:
            sections.append(dry_run_sources(items))
        result = "# 机测核对\n\n" + "\n".join(sections)
        print(result, end="")
        if args.gate and not args.dry_run:
            path = EVIDENCE / f"Gate{args.gate}" / f"Gate{args.gate}_machine.md"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(result, encoding="utf8", newline="\n")
        return int(failed)
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(f"FAIL · {error}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
