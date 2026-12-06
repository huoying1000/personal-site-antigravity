"""Render the V18 progress board deterministically from the checkpoint."""
import argparse
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
CHECKPOINT = ROOT / "CONTINUE_HERE.json"
BOARD = ROOT / "交付/V18_进度看板.md"
STATUSES = {"in_progress": "进行中", "done": "已完成", "paused_model_switch": "待切换模型",
            "waiting_author": "待作者确认", "gate_stop": "待联合审定", "rework": "返工中"}
MATERIALS = {
    "lighttable": "看片台", "artifacts": "器物展柜", "ephemera": "灵感剪报",
    "now": "活字日历", "contentMap": "内容地图", "faq50": "常见问题",
    "textures": "材质贴图", "hdri": "环境光与造型", "audio": "环境声与音效",
}
STAGE_PATTERN = re.compile(r"\b(?:1[89]|2[0-7])\.\d+[a-z]?(?:-r\d+)?\b")


def text(value):
    if value is None:
        return "待测"
    if isinstance(value, bool):
        return "通过" if value else "未通过"
    return str(value).replace("|", r"\|").replace("\n", " ")


def recent(ref):
    if not ref:
        return []
    logs = subprocess.check_output(
        ["git", "log", "-10", "--format=%h%x09%s", ref], cwd=ROOT,
    ).decode("utf8")
    rows = []
    for line in logs.splitlines():
        sha, message = line.split("\t", 1)
        match = STAGE_PATTERN.search(message)
        rows.append((sha, match[0] if match else "—", message))
    return rows


def section_table(lines, title, headings, rows):
    lines.extend(["", f"## {title}", "", "| " + " | ".join(headings) + " |",
                  "|" + "|".join("---" for _ in headings) + "|"])
    lines.extend("| " + " | ".join(text(x) for x in row) + " |" for row in rows)


def render(state, history):
    status = STATUSES.get(state["stageStatus"], "状态待核对")
    lines = ["# V18 进度看板", "",
             f"{state['volume']} {state['stage']} · {status}，Codex 使用 {state['codexModel']} / {state['codexEffort']}。",
             "", f"分支 `{state['branch']}`。看板记录基准提交 `{state.get('lastCommit') or '待登记'}`。",
             "", "## 下一步", ""]
    card = state.get("relayCard")
    if isinstance(card, str) and card:
        lines.extend(["```text", card.rstrip("\n"), "```"])
    else:
        lines.append("接力卡待登记。")
    gates = state["gates"]
    section_table(lines, "Gate", ("状态", "阶段"), [
        ("已过", "、".join(map(str, gates["passed"])) or "暂无"),
        ("待审", "、".join(map(str, gates["pending"])) or "暂无"),
    ])
    known = {f"INV-0{i}": None for i in range(1, 9)}
    known.update({f"G{i}": None for i in range(1, 6)})
    known.update(state["redlines"])
    names = {"distMB": "生产目录（MB）", "v18IncrementGB": "V18 磁盘增量（GB）",
             "cDriveDeltaMB": "C 盘可用量减少（MB）"}
    section_table(lines, "红线现状", ("指标", "实测"), [(names.get(k, k), v) for k, v in known.items()])
    lines.extend(["", "## 卡点", ""])
    lines.extend(f"- {item}" for item in (state["blockers"] or ["暂无。"]))
    section_table(lines, "素材清单", ("栏目", "状态"), [(label, state["materials"].get(k, "未开始"))
                  for k, label in MATERIALS.items()])
    schedule = state["schedule"]
    section_table(lines, "时间表", ("项目", "记录"), [
        ("每周 Codex 会话", schedule["sessionsPerWeek"] if schedule["sessionsPerWeek"] is not None else "未设固定次数"),
        ("累计会话数", schedule["sessionsUsed"]), ("累计分钟数", schedule["minutesUsed"]),
        ("预计周数", schedule["estimateWeeks"] if schedule["estimateWeeks"] is not None else "待录入"),
    ])
    section_table(lines, "最近 10 次提交（截至记录基准）", ("SHA", "段号", "提交说明"),
                  history or [("—", "—", "暂无")])
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--checkpoint", type=Path, default=CHECKPOINT)
    parser.add_argument("--output", type=Path, default=BOARD)
    args = parser.parse_args(argv)
    try:
        state = json.loads(args.checkpoint.read_text("utf8"))["v18"]
        expected = render(state, recent(state.get("lastCommit"))).encode("utf8")
        if args.check:
            if not args.output.exists() or args.output.read_bytes() != expected:
                print("看板与断点不一致，请重新生成。")
                return 1
            print("看板逐字节一致。")
        else:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_bytes(expected)
        return 0
    except (OSError, KeyError, ValueError, subprocess.CalledProcessError) as error:
        print(f"看板生成失败：{error}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
