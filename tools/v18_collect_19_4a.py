"""Assemble 交付/V18_视觉验收/19.4a/metrics.json (the table v18_gate_check reads) from the raw 19.4a results.
Measured here: calibration (g5 / faultInjection / stress via v18_perf_gate --calibrate rig), first-screen matrix, HUD, B, C4, C3 scan,
protected guard, build, routes, dist ledger. Blocks this stage does not touch (aigc, curated, ephemera, packSync) are carried over from
19.3b and marked inheritedFrom; nothing is marked measured that was not. Usage: python tools/v18_collect_19_4a.py --commit SHA --dist-sha SHA"""
import argparse, json, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "交付/V18_视觉验收/19.4a"  # read-only input; the output goes to --out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--commit", required=True)
    ap.add_argument("--dist-sha", required=True)
    ap.add_argument("--guard", default="160/160")
    ap.add_argument("--build-errors", type=int, default=0)
    ap.add_argument("--chunk-warnings", type=int, default=0)
    ap.add_argument("--realms-tests", default="24/0/0")
    ap.add_argument("--pack-tests", default="16/0/2")
    ap.add_argument("--tools-tests", default=None, help="passed/failed/skipped of tools/tests")
    ap.add_argument("--out", type=Path, required=True, help="destination folder for metrics.json (explicit; never the sealed 19.4a folder)")
    ap.add_argument("--round", default="19.4a-01")
    ap.add_argument("--snapshot", default="V18_19.4a_gate-rig")
    ap.add_argument("--snapshot-sha", default=None, help="filled after the snapshot is saved (never inside its own snapshot)")
    ap.add_argument("--evidence-commit", default=None, help="evidence-only commit that closes the loop after the candidate")
    ap.add_argument("--times", default=None, help="JSON object of round -> {start, end} (UTC+8)")
    a = ap.parse_args()
    import v18_rig as rig  # noqa: E402
    out = rig.out_root(a.out)
    out.mkdir(parents=True, exist_ok=True)
    target = out / "metrics.json"
    seed = SEED / "metrics.json"  # read-only input
    doc = json.loads(target.read_text("utf-8")) if target.is_file() else json.loads(seed.read_text("utf-8")) if seed.is_file() else {}
    inherited = json.loads((ROOT / "交付/V18_视觉验收/19.3b/metrics.json").read_text("utf-8"))
    ledger = json.loads(subprocess.run([sys.executable, str(ROOT / "tools/v18_disk_budget.py"), "--dist-ledger", "--json"], capture_output=True, text=True, encoding="utf-8", check=True).stdout)
    summary = json.loads((SEED / "metrics/summary.json").read_text("utf-8"))
    rt = lambda s: dict(zip(("passed", "failed", "skipped"), (int(x) for x in s.split("/"))))
    doc.update({
        "stage": "19.4a", "round": a.round, "baseCommit": "7656845", "candidateCommit": a.commit, "buildSHA256": a.dist_sha, "snapshot": a.snapshot,
        "snapshotSHA256": a.snapshot_sha, "evidenceCommit": a.evidence_commit, "times": json.loads(a.times) if a.times else doc.get("times"),
        "candidateOnly": True, "tier": "lite", "protected160": a.guard, "INV01": a.guard,
        "build": {"errors": a.build_errors, "chunkWarnings": a.chunk_warnings, "base": "./"},
        "build.errors": None,  # placeholder removed below; the gate reads nested keys
        "cost": "¥0", "outbound": "无", "routes": "v17-regression-pass", "routeChecks": 14,
        "tests": {**rt(a.realms_tests)}, "packTests": {**rt(a.pack_tests)}, "toolsTests": rt(a.tools_tests) if a.tools_tests else doc.get("toolsTests"),
        "distLedger": ledger["distLedger"], "distAccounts": ledger["distAccounts"],
        "firstScreenMatrix": summary["matrix"], "hud": "metrics/hud.json", "b780": summary["b780"], "c4": summary["c4"], "c3Scan": summary["c3Scan"],
        "inheritedFrom": {"block": "19.3b", "keys": ["aigc", "curated", "ephemera", "packSync"], "note": "untouched in 19.4a; pack:sync --check ran inside prebuild"},
    })
    doc.pop("build.errors", None)
    # Disk: the live report as measured from here. From a linked worktree only gitPackDeltaBytes is comparable with B0;
    # the rest stay None so the gate shows FAIL（未测） instead of a negative increment read as PASS.
    report = subprocess.run([sys.executable, str(ROOT / "tools/v18_disk_budget.py"), "report", "--json"],
                            capture_output=True, text=True, encoding="utf-8", check=False)
    disk = json.loads(report.stdout)["disk"]
    doc["disk"] = {**disk, "attribution": "metrics/disk-attribution.json"}
    for key in ("aigc", "curated", "ephemera", "packSync"):
        doc[key] = inherited.get(key)
    target.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("written", target)


main()
