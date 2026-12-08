"""Record the V18 disk baseline and enforce the decimal-byte budgets in A1 §5.3."""
import argparse
from datetime import datetime
import json
import os
import re
from pathlib import Path
import shutil
import stat
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def git_dirs(root=ROOT):
    """(git dir, common dir) of a checkout; they differ only in a linked worktree."""
    out = subprocess.check_output(["git", "rev-parse", "--git-dir", "--git-common-dir"], cwd=root, text=True).split()
    return Path(root, out[0]).resolve(), Path(root, out[1]).resolve()


def main_checkout(root=ROOT):
    """The checkout B0 was taken in. From a linked worktree that is the common dir's parent, not ROOT."""
    git_dir, common = git_dirs(root)
    return root if git_dir == common else common.parent


MAIN = main_checkout()
HANDOFF = MAIN.parent
CACHE = HANDOFF / "website-cache" / "tmp"
CHECKPOINT = ROOT / "CONTINUE_HERE.json"
DIST_LIMITS = dict(v17=23_000_000, packs=17_000_000, fonts=4_500_000, v18=8_000_000,
                   curated=3_500_000, lightmaps=4_000_000, posters=2_500_000,
                   magazine=1_000_000, total=63_500_000)
DISK_LIMITS = dict(incrementNoNodeModulesBytes=1_200_000_000, gitPackDeltaBytes=300_000_000)
GATE_LIMITS = dict(projectedIncrementBytes=1_500_000_000, projectedIncrementNoNodeModulesBytes=800_000_000)
VIDEO_SUFFIXES = {".mp4", ".webm", ".mov", ".m4v", ".ogv"}


def scan_path(path):
    return "\\\\?\\" + str(path) if os.name == "nt" and not str(path).startswith("\\\\?\\") else path


def iter_files(root):
    """Yield regular files without following reparse points or symlinks."""
    stack = [root]
    while stack:
        folder = stack.pop()
        with os.scandir(scan_path(folder)) as entries:
            for entry in entries:
                details = entry.stat(follow_symlinks=False)
                if stat.S_ISLNK(details.st_mode) or getattr(details, "st_file_attributes", 0) & 0x400:
                    continue
                path = folder / entry.name
                if stat.S_ISDIR(details.st_mode):
                    stack.append(path)
                elif stat.S_ISREG(details.st_mode):
                    yield path, details.st_size


def worktrees(root=ROOT):
    out = subprocess.check_output(["git", "worktree", "list", "--porcelain"], cwd=root, text=True, encoding="utf-8")
    return [Path(line[9:]).resolve() for line in out.splitlines() if line.startswith("worktree ")]


def measurement_roots(main, handoff, trees):
    """Same basis as B0 (main checkout + website-archives + v18-sources beside it), plus each linked worktree that
    lives outside those folders: disk the project added since B0. Nothing is counted twice."""
    base = [main, handoff / "website-archives", handoff / "v18-sources"]
    inside = lambda path: any(path == b or b in path.parents for b in base)
    extra = [t for t in dict.fromkeys(trees) if not inside(t)]
    return base, extra


def judge_increment(b0_bytes, current_bytes):
    """Increment vs B0, or None when it is negative: on one basis the project cannot shrink below B0 without a
    cleanup on record, so a negative value means the two numbers were not measured alike. Never read as PASS."""
    if b0_bytes is None or current_bytes is None:
        return None
    delta = current_bytes - b0_bytes
    return delta if delta >= 0 else None


def current():
    base, extra = measurement_roots(MAIN, HANDOFF, worktrees())
    total = 0
    node = 0
    for folder in (*base, *extra):
        if not folder.exists():
            continue
        for file, size in iter_files(folder):
            total += size
            if "node_modules" in file.relative_to(folder).parts:
                node += size
    stats = subprocess.check_output(["git", "count-objects", "-v"], cwd=ROOT, text=True)
    sizes = {key: int(value) for line in stats.splitlines()
             for key, _, value in [line.partition(":")] if key in {"size", "size-pack"}}
    return total, node, (sizes["size"] + sizes["size-pack"]) * 1024



def linked_worktree():
    git_dir, common = git_dirs()
    return git_dir != common


C_RULING = "作者裁定（2026-12-07）：C 盘三项改为「项目文件和项目缓存不在 C 盘」，逐条以可核对路径作证"


def c_drive_evidence(env=os.environ, root=ROOT):
    """Each project file / project cache location this run actually used, and whether it is on C:. An entry that
    cannot be resolved is a missing item (None), never assumed off C."""
    def where(label, value):
        path = str(Path(value).resolve()) if value else None
        return {"item": label, "path": path, "onC": None if path is None else path[:2].upper() == "C:"}
    git_dir, common = git_dirs(root)
    node_modules = root / "site" / "node_modules"
    items = [
        where("候选工作树（项目文件）", root),
        where("主仓库检出（只读）", main_checkout(root)),
        where("Git 对象库（共享）", common / "objects"),
        where("node_modules", node_modules.resolve() if node_modules.exists() else None),
        where("site/dist 构建产物", root / "site" / "dist" if (root / "site" / "dist").exists() else None),
        where("版本快照", root / "版本快照" if (root / "版本快照").exists() else None),
        where("TEMP", env.get("TEMP")), where("TMP", env.get("TMP")),
        where("npm 缓存（npm_config_cache）", env.get("npm_config_cache")),
        where("pip 缓存（PIP_CACHE_DIR）", env.get("PIP_CACHE_DIR")),
        where("Playwright 浏览器（PLAYWRIGHT_BROWSERS_PATH）", env.get("PLAYWRIGHT_BROWSERS_PATH")),
        where("Python 解释器环境（sys.prefix）", __import__("sys").prefix),
    ]
    try:  # the measurement rig overrides the browser path and temp dir for every Playwright run
        import v18_rig
        saved = dict(os.environ)
        v18_rig.env()
        items += [where("Playwright 浏览器（v18_rig.env 实际使用）", os.environ.get("PLAYWRIGHT_BROWSERS_PATH")),
                  where("Playwright 临时目录（v18_rig.env 实际使用）", os.environ.get("TEMP"))]
        os.environ.clear(); os.environ.update(saved)
    except ImportError:
        items.append(where("Playwright 浏览器（v18_rig.env）", None))
    missing = [i["item"] for i in items if i["onC"] is None]
    on_c = [i["item"] for i in items if i["onC"]]
    return {"rule": C_RULING, "items": items, "missing": missing, "onC": on_c,
            "projectOffCDrive": False if on_c else (None if missing else True)}


def pending_cleanup(gate, roots=None):
    """Count this volume's temporary stage artifacts without altering them. Same basis as current(): the main
    checkout and, from a linked worktree, the worktree too (each counted once)."""
    stage = rf"{gate}\.\d+[a-z]?(?:-r\d+[a-z]?)?"
    files = []
    for root in dict.fromkeys(roots or (MAIN, ROOT)):
        snapshots = root / "版本快照"
        previews = root / "回退预览"
        for folder, pattern in (
            (snapshots, rf"V18_{stage}_.+\.zip"),
            (previews, stage),
        ):
            if not folder.is_dir() or folder.is_symlink() or folder.is_junction():
                continue
            for entry in folder.iterdir():
                if not re.fullmatch(pattern, entry.name) or entry.is_symlink() or entry.is_junction():
                    continue
                if entry.is_file() and folder == snapshots:
                    files.append((root, entry, entry.stat().st_size))
                elif entry.is_dir() and folder == previews:
                    files.extend((root, path, size) for path, size in iter_files(entry))
    total = sum(size for _, _, size in files)
    non_node = sum(size for root, path, size in files if "node_modules" not in path.relative_to(root).parts)
    return total, non_node


def classify(path):
    parts = path.parts
    if parts[0] in {"packs", "fonts"}:
        return parts[0]
    if parts[0] == "v18":
        if len(parts) > 1 and parts[1] in {"curated", "magazine"}:
            return parts[1]
        if len(parts) >= 3 and parts[-1].startswith("lightmap_"):
            return "lightmaps"
        if (len(parts) >= 3 and parts[-1].startswith("poster_")) or parts[1:2] == ("poster",):
            return "posters"
        return "v18"
    return "v17"


def ledger():
    dist = ROOT / "site/dist"
    if not (dist / "index.html").is_file():
        raise ValueError("site/dist/index.html is missing. Build the site before measuring.")
    counts = dict.fromkeys(DIST_LIMITS, 0)
    counts.update(jsCssBytes=0, packsVideoBytes=0, maxPackVideoBytes=0,
                  posterCount=0, maxPosterBytes=0, posterMeanBytes=0, v18Aigc=0, v18Other=0)
    poster_image_bytes = 0
    for file, size in iter_files(dist):
        path = file.relative_to(dist)
        account = classify(path)
        suffix = file.suffix.lower()
        counts[account] += size
        counts["total"] += size
        if account == "v18":
            key = "v18Aigc" if path.parts[1:2] == ("aigc",) else "v18Other"
            counts[key] += size
        if suffix in {".js", ".css"}:
            counts["jsCssBytes"] += size
        if account == "packs" and suffix in VIDEO_SUFFIXES:
            counts["packsVideoBytes"] += size
            counts["maxPackVideoBytes"] = max(counts["maxPackVideoBytes"], size)
        if account == "posters" and suffix == ".webp":
            counts["posterCount"] += 1
            poster_image_bytes += size
            counts["maxPosterBytes"] = max(counts["maxPosterBytes"], size)
    if counts["posterCount"]:
        counts["posterMeanBytes"] = poster_image_bytes / counts["posterCount"]
    return counts


def c_measurements():
    keys = ("cDriveDeltaBytes", "cDriveFreeDeltaBytes", "cTempHitBytes", "envRedirectOk")
    session, receipt = (CACHE / name for name in ("v18_env_session.json", "v18_env_end.json"))
    if os.name == "nt" and session.is_file() and receipt.is_file():
        start = json.loads(session.read_text("utf-8-sig"))
        end = json.loads(receipt.read_text("utf-8-sig"))
        if start["startedAt"] == end["startedAt"]:
            return {key: end[key] for key in keys}
    return dict.fromkeys(keys)


def write_checkpoint(state):
    CACHE.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=CACHE, prefix="v18-checkpoint-", delete=False) as temporary:
        temporary.write((json.dumps(state, ensure_ascii=False, indent=2) + "\n").encode())
        name = temporary.name
    try:
        os.replace(name, CHECKPOINT)
    finally:
        Path(name).unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist-ledger", action="store_true")
    parser.add_argument("--json", action="store_true")
    sub = parser.add_subparsers(dest="command")
    init = sub.add_parser("init")
    init.add_argument("--force", action="store_true")
    report = sub.add_parser("report")
    report.add_argument("--json", action="store_true")
    report.add_argument("--gate", choices=[str(n) for n in range(18, 28)])
    sub.add_parser("ledger").add_argument("--json", action="store_true")
    args = parser.parse_args()
    if args.dist_ledger == bool(args.command):
        parser.error("Choose --dist-ledger or one subcommand.")

    if args.command == "init":
        state = json.loads(CHECKPOINT.read_text("utf8"))
        v18 = state["v18"]
        if v18["stage"] != "18.1a" or v18["stageStatus"] != "in_progress":
            parser.error("B0 can only be set while 18.1a is in progress.")
        if v18["disk"]["b0Bytes"] is not None and not args.force:
            parser.error("B0 already exists. Use --force only during 18.1a.")
        size, node, git = current()
        v18["disk"].update(b0Bytes=size, b0NodeModulesBytes=node, b0GitPackBytes=git,
                          b0At=datetime.now().astimezone().isoformat(timespec="seconds"))
        write_checkpoint(state)
        print(f"B0: {size:,} bytes")
        return 0

    dist = ledger()
    limits = {
        **DIST_LIMITS, "packsVideoBytes": 6_000_000, "maxPackVideoBytes": 6_000_000,
        "maxPosterBytes": 140_000, "posterMeanBytes": 60_000,
    }
    issues = {key: {"actual": dist[key], "limit": limit}
              for key, limit in limits.items() if dist[key] > limit}
    result = {
        "distLedger": dist,
        "distAccounts": {
            key: {"bytes": dist[key], "limitBytes": limit, "percent": 100 * dist[key] / limit}
            for key, limit in DIST_LIMITS.items()
        },
        "v18Split": {key: dist[value] for key, value in
                     (("curated", "curated"), ("aigc", "v18Aigc"), ("other", "v18Other"))},
    }
    if args.command == "report":
        b0 = json.loads(CHECKPOINT.read_text("utf8"))["v18"]["disk"]
        if b0["b0Bytes"] is None:
            parser.error("B0 is not initialized.")
        size, node, git = current()
        base, extra = measurement_roots(MAIN, HANDOFF, worktrees())
        increment = judge_increment(b0["b0Bytes"], size)
        no_node = judge_increment(b0["b0Bytes"] - b0["b0NodeModulesBytes"], size - node)
        disk = dict(b0Bytes=b0["b0Bytes"], currentBytes=size, incrementBytes=increment,
                    incrementNoNodeModulesBytes=no_node,
                    gitPackDeltaBytes=git - b0["b0GitPackBytes"], **c_measurements(),
                    basis={"b0Roots": "main checkout + website-archives + v18-sources (B0, 2026-12-06)",
                           "roots": [p.as_posix() for p in base], "linkedWorktrees": [p.as_posix() for p in extra]})
        if linked_worktree():
            # The C-drive receipt belongs to whichever session last ran v18_env.ps1, not to this worktree's stage.
            # Per author ruling the three C keys are replaced by path evidence (c_drive_evidence), never by that receipt.
            for key in ("cDriveDeltaBytes", "cDriveFreeDeltaBytes", "cTempHitBytes", "envRedirectOk"):
                disk[key] = None
            disk["cDriveRuling"] = c_drive_evidence()
        result["disk"] = disk
        issues.update({key: {"actual": disk[key], "limit": limit}
                       for key, limit in DISK_LIMITS.items() if disk[key] is not None and disk[key] > limit})
        if args.gate:
            cleanup, cleanup_no_node = pending_cleanup(args.gate)
            disk.update(pendingCleanupBytes=cleanup, pendingCleanupNoNodeModulesBytes=cleanup_no_node,
                        projectedIncrementBytes=None if disk["incrementBytes"] is None else disk["incrementBytes"] - cleanup,
                        projectedIncrementNoNodeModulesBytes=None if disk["incrementNoNodeModulesBytes"] is None
                        else disk["incrementNoNodeModulesBytes"] - cleanup_no_node)
            issues.update({key: {"actual": disk[key], "limit": limit}
                           for key, limit in GATE_LIMITS.items() if disk[key] is not None and disk[key] > limit})
        for key, limit in (("cDriveDeltaBytes", 50_000_000), ("cTempHitBytes", 1_000_000)):
            if disk[key] is not None and disk[key] > limit:
                issues[key] = {"actual": disk[key], "limit": limit}
        if disk["envRedirectOk"] is False:
            issues["envRedirectOk"] = {"actual": False, "expected": True}
    result.update(ok=not issues, breaches=issues)
    if args.json:
        print(json.dumps(result, ensure_ascii=False))
    else:
        for label, values in result.items():
            print(f"{label}: {values}")
    return int(bool(issues))


if __name__ == "__main__":
    raise SystemExit(main())
