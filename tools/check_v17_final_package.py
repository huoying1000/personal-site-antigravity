"""Verify the Gate E build, protected Git blobs, credits, and captured frames."""
import argparse
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import subprocess
from urllib.parse import urlsplit

from PIL import Image
from v17_visual_audit import percentiles, relative_box

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "交付/V17_终审总检"
EVIDENCE = ROOT / "交付/V17_视觉验收"
FINAL = ROOT / "回退预览/17.3/final"
BASE = "432aeebc997ca79be9657d24426c98e9cf1fec5e"


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.urls.append(dict(attrs)["href"])


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def members(folder):
    return {p.relative_to(folder).as_posix(): sha(p.read_bytes())
            for p in sorted(folder.rglob("*")) if p.is_file()}


def read(path):
    return json.loads(path.read_text("utf8"))


def write(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False)+"\n", encoding="utf8")


def protected():
    names = ["site/src/"+n+".json" for n in ("content", "content-pieces", "public-content", "scene/a31-public-ties")]
    roots = names + ["site/public/people/"]
    assert git("diff", "--no-ext-diff", BASE, "--", *roots) == b""
    blobs = {}
    for line in git("ls-tree", "-r", "-z", BASE, "--", *roots).split(b"\0"):
        if line:
            meta, path = line.decode().split("\t", 1)
            blobs[path] = meta.split()[-1]
    actual = set(names) | {"site/public/people/"+n for n in members(ROOT/"site/public/people")}
    assert set(blobs) == actual and len(actual) == 160
    with subprocess.Popen(["git", "cat-file", "--batch"], cwd=ROOT, stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE) as proc:
        samples = {}
        for path, oid in blobs.items():
            proc.stdin.write((oid+"\n").encode())
            proc.stdin.flush()
            _, kind, size = proc.stdout.readline().split()
            assert kind == b"blob"
            frozen = proc.stdout.read(int(size))
            assert proc.stdout.read(1) == b"\n" and frozen == (ROOT/path).read_bytes(), path
            samples[path] = sha(frozen)
        proc.stdin.close()
    return samples


def licenses():
    pub = ROOT / "site/public"
    prohibited = {".py", ".blend", ".zip", ".mp4", ".mov", ".md", ".tmp", ".bak", ".log", ".psd"}
    residue = [p.relative_to(ROOT).as_posix() for d in (pub, ROOT/"site/dist")
               for p in d.rglob("*") if p.is_file() and p.suffix.lower() in prohibited]
    assert not residue, residue
    for name in ("audio-credits.html", "third-party-notices.txt"):
        assert (pub/name).read_bytes() == (ROOT/"site/dist"/name).read_bytes()
    links, old = Links(), Links()
    links.feed((pub/"audio-credits.html").read_text("utf8"))
    old.feed(git("show", BASE+":site/public/audio-credits.html").decode())
    assert links.urls == old.urls and len(links.urls) == 9
    hosts = [urlsplit(u).hostname for u in links.urls]
    assert hosts.count("freesound.org") == 6 and hosts.count("creativecommons.org") == 1
    notices = (pub/"third-party-notices.txt").read_text("utf8")
    original = git("show", BASE+":site/public/third-party-notices.txt").decode().replace("\r\n","\n")
    assert original.strip() in notices and "meshoptimizer / MIT License" in notices
    return dict(residue=residue, blockedSuffixes=sorted(prohibited), audioCreditsLinks=links.urls,
                attributionExternalUrls=8, localReturnLinks=1, baselineNoticesPreserved=True,
                noticeSha256=sha((pub/"third-party-notices.txt").read_bytes()))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", default="17.3", choices=("17.3","17.3-r1"))
    stage = parser.parse_args().stage
    final = FINAL if stage == "17.3" else ROOT/"回退预览/17.3-r1/final"
    previous = read(EVIDENCE/"17.2-members.json")
    candidate = members(final/"dist")
    assert candidate == members(ROOT/"site/dist")
    fingerprint = sha(json.dumps(candidate, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode())
    identical = fingerprint == previous["sha256"]
    if stage == "17.3":
        assert identical
    audit = read(final/"audit/v17_audit_report.json")
    assert audit["stage"] == stage
    assert audit["verdict"] == "PASS" and audit["strictGateScenes"] == ["home","map","reader","room"]
    assert len(audit["routes"]) == 18 and all(r["status"] == "PASS" for r in audit["routes"].values())
    assert not any(audit[k] for k in ("errors", "warnings", "pageErrors", "externalRequestLog"))
    assert audit["V07"]["pass"] and audit["V07"]["buildWarnings"] == 0
    proofs = read(DEST/"frames.json")["frames"]
    assert len(proofs) == 9 and len(list(DEST.glob("[0-9][0-9]_*.jpg"))) == 8
    for records in proofs.values():
        assert set(records) == {"V15","V16","V17"}
        for r in records.values():
            p = ROOT/r["file"]
            assert sha(p.read_bytes()) == r["sha256"]
            with Image.open(p) as im:
                assert im.size == tuple(n*r["dpr"] for n in r["viewport"])
    with Image.open(ROOT/proofs["04_reader_night"]["V17"]["file"]) as im:
        paper_box = (.43,.22,.80,.71)
        wood_box = (.005,.27,.10,.74)
        paper = percentiles(im.crop(relative_box(im,*paper_box)))["p95"]
        wood = percentiles(im.crop(relative_box(im,*wood_box)))["p10"]
        assert paper/max(wood,8) >= 4.5
    snapshot_evidence = []
    for p in sorted((ROOT/"版本快照").glob("*.json")):
        receipt = read(p)
        if receipt["version"].startswith("V17_"):
            snapshot_evidence.append({k:receipt[k] for k in ("version","sha256","fileCount")})
    write(DEST/"stage_snapshots.json",snapshot_evidence)
    write(DEST/(stage+"-routes.json"),audit)
    if stage == "17.3-r1":
        layout = read(DEST/"17.3-r1-layout.json")
        assert layout["keyboard"] == "PASS" and .90 <= layout["diameterRatio"] <= .92
        assert len(layout["clocks"]) == 8
        write(DEST/"17.3-r1-members.json",dict(sha256=fingerprint,count=len(candidate),members=candidate))
    report = dict(stage=stage, candidateManifestSha256=fingerprint, productionFiles=len(candidate),
                  byteIdenticalToStage="17.2" if identical else None, protectedBase=BASE, protectedFileSha256=protected(),
                  peopleFiles=156, changedBytes=0, **licenses(), verdict="PASS", routes=18,
                  errors=0, warnings=0, externalRequests=0, buildWarnings=0,
                  maxJsBytes=audit["V07"]["maxJsBytes"], comparisonGroups=8, originalFrames=27,
                  v15Source="v15-baseline Git source rebuilt with Vite 8.3.5",
                  v16Dist="回退预览/V16基线", v17Dist=(final/"dist").relative_to(ROOT).as_posix(),
                  readerNightExposure=dict(frame=proofs["04_reader_night"]["V17"]["file"],
                      paperBox=paper_box,woodBox=wood_box,paperP95=paper,woodP10=wood,ratio=paper/max(wood,8)),
                  stressEvidence="交付/V17_视觉验收/17_2_stress_fault_a11y_report.json",
                  unmeasured=["iOS/macOS Safari 帧率与触摸惯性","物理扬声器听感","VoiceOver/NVDA 真实播报",
                              "低端移动 GPU 热量与降频","物理打印机输出","驱动级显存字节"])
    if stage == "17.3-r1":
        report["previousStageStressEvidence"] = report.pop("stressEvidence")
        report["layoutAudit"] = "17.3-r1-layout.json"
        old = previous["members"]
        changed = sorted(k for k in old.keys() | candidate.keys() if old.get(k) != candidate.get(k))
        assert all(k == "index.html" or k.endswith((".css",".js")) for k in changed)
        report["productionFilesChangedSince17.2"] = changed
    write(DEST/"v17_final_compliance_audit.json",report)
    print(report["verdict"],fingerprint,report["readerNightExposure"])


if __name__ == "__main__":
    main()
