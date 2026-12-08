"""List a stage's evidence folder as FINAL (goes to the main branch) or PROCESS (first runs, superseded receipts and
logs, stale shots; stays in the author's 交付 folder and on the candidate branch, never deleted). Every file gets its
path, bytes and SHA-256; each set gets a count, total bytes and a set hash (SHA-256 over sorted "sha256  path" lines).
Usage: python tools/v18_evidence_manifest.py --stage 19.4a [--extra-process DIR] [--out FILE.json]
Rules live in RULES[stage]: regexes on the stage-relative path, plus folders whose files older than a cutoff are
stale (a later run rewrote the rest of that folder). Nothing is moved or deleted."""
import argparse, hashlib, json, re
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "交付/V18_视觉验收"
RULES = {
    "19.4a": {
        "process": [
            r"-run1(?:-|\.)", r"-fixture-race", r"-A-v2", r"^metrics/fault-injection-run\d", r"^metrics/stress-webkit-rerun1\.json$",
            r"^收据-r\d\.md$", r"^metrics/gate19-dry-run(?:-r2)?\.md$", r"^metrics/guard-tests(?:-r2)?\.log$",
            r"^metrics/tools-tests-r2\.log$", r"^metrics/build\.log$", r"^metrics/fault-judge-selftest\.txt$",
            r"-r1-build(?:/|\.)",  # r3 re-ran C4 and the Edge routes on the r3 build; the r1-build results stay as process
            r"^evidence-manifest\.(?:json|md)$",
        ],
        # The r3 fault run rewrote this folder at 23:41; older files are the early audio attempts' leftovers.
        "staleBefore": {"screenshots/fault-injection": "2026-12-07T23:40:00"},
    },
    "19.4b": {
        # Final: summary tables, fault-injection result, one real shot per breakpoint / fault class and size, the sheet and the receipt.
        # Process (kept on the author's machine, not committed): operate/return/retry shots, the scrolled phone shot, step logs,
        # the cloud-made 截图/ set (previews, not evidence of this build) and every earlier rerun.
        "process": [
            r"^截图/", r"^screenshots/fault-injection/[^/]+/(?:operated|returned|retry)-", r"^screenshots/read-mode/magazine-390-scrolled\.png$",
            r"^metrics/pack-sync(?:-attempt1[^/]*)?\.log$", r"^metrics/build\.log$", r"^metrics/(?:test-[a-z]+|tools-tests|guard-protected)\.log$",
            r"^收据-r\d\.md$", r"^evidence-manifest\.(?:json|md)$",
        ],
    },
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def classify(rel, mtime, rules):
    if any(re.search(p, rel) for p in rules["process"]):
        return "process", "规则：" + next(p for p in rules["process"] if re.search(p, rel))
    for folder, cutoff in rules.get("staleBefore", {}).items():
        if rel.startswith(folder + "/") and mtime < datetime.fromisoformat(cutoff).timestamp():
            return "process", f"早于 {cutoff} 的旧截图（后续运行未重写）"
    return "final", ""


def summarize(entries):
    lines = "".join(f"{e['sha256']}  {e['path']}\n" for e in sorted(entries, key=lambda e: e["path"]))
    return {"count": len(entries), "bytes": sum(e["bytes"] for e in entries),
            "setSha256": hashlib.sha256(lines.encode("utf-8")).hexdigest()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True)
    ap.add_argument("--extra-process", type=Path, action="append", default=[],
                    help="process files outside the repo (e.g. a scratch folder); listed, never moved")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    folder, rules = EVIDENCE / a.stage, RULES[a.stage]
    entries = []
    for path in sorted(p for p in folder.rglob("*") if p.is_file()):
        rel = path.relative_to(folder).as_posix()
        kind, why = classify(rel, path.stat().st_mtime, rules)
        if rel.startswith("evidence-manifest."):
            continue
        entries.append({"path": f"交付/V18_视觉验收/{a.stage}/{rel}", "class": kind, "why": why,
                        "bytes": path.stat().st_size, "sha256": sha256(path)})
    outside = []
    for extra in a.extra_process:
        for path in sorted(p for p in extra.rglob("*") if p.is_file() and p.suffix.lower() in (".png", ".webp", ".jpg")):
            outside.append({"path": path.as_posix(), "class": "process", "why": "仓库外草稿截图",
                            "bytes": path.stat().st_size, "sha256": sha256(path)})
    final = [e for e in entries if e["class"] == "final"]
    process = [e for e in entries if e["class"] == "process"]
    shots = lambda es: [e for e in es if "/screenshots/" in e["path"]]
    doc = {"stage": a.stage, "generatedAt": datetime.now().astimezone().isoformat(timespec="seconds"),
           "rule": "FINAL 进主分支；PROCESS 留在作者电脑交付目录与候选分支，不删除、不改写历史",
           "summary": {"final": summarize(final), "process": summarize(process), "finalScreenshots": summarize(shots(final)),
                       "processScreenshots": summarize(shots(process)), "outsideRepoProcess": summarize(outside)},
           "final": final, "process": process, "outsideRepoProcess": outside}
    out = a.out or folder / "evidence-manifest.json"
    out.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(doc["summary"], ensure_ascii=False))


if __name__ == "__main__":
    main()
