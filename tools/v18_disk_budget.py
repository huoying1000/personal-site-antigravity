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
HANDOFF = ROOT.parent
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


def current():
    archive = HANDOFF / "website-archives"
    sources = HANDOFF / "v18-sources"
    total = 0
    node = 0
    for folder in (ROOT, archive, sources):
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



def pending_cleanup(gate):
    """Count this volume's temporary stage artifacts without altering them."""
    stage = rf"{gate}\.\d+[a-z]?(?:-r\d+[a-z]?)?"
    files = []
    snapshots = ROOT / "版本快照"
    previews = ROOT / "回退预览"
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
                files.append((entry, entry.stat().st_size))
            elif entry.is_dir() and folder == previews:
                files.extend(iter_files(entry))
    total = sum(size for _, size in files)
    non_node = sum(size for path, size in files if "node_modules" not in path.relative_to(ROOT).parts)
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
        increment = size - b0["b0Bytes"]
        disk = dict(b0Bytes=b0["b0Bytes"], currentBytes=size, incrementBytes=increment,
                    incrementNoNodeModulesBytes=increment - (node - b0["b0NodeModulesBytes"]),
                    gitPackDeltaBytes=git - b0["b0GitPackBytes"], **c_measurements())
        result["disk"] = disk
        issues.update({key: {"actual": disk[key], "limit": limit}
                       for key, limit in DISK_LIMITS.items() if disk[key] > limit})
        if args.gate:
            cleanup, cleanup_no_node = pending_cleanup(args.gate)
            disk.update(pendingCleanupBytes=cleanup, pendingCleanupNoNodeModulesBytes=cleanup_no_node,
                        projectedIncrementBytes=disk["incrementBytes"] - cleanup,
                        projectedIncrementNoNodeModulesBytes=disk["incrementNoNodeModulesBytes"] - cleanup_no_node)
            issues.update({key: {"actual": disk[key], "limit": limit}
                           for key, limit in GATE_LIMITS.items() if disk[key] > limit})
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
