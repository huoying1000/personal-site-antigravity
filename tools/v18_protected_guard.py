"""Independently verify the protected files against the V15 Git tag."""
import argparse
from datetime import date
from hashlib import sha1, sha256
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
TAG = "v15-baseline"
COMMIT = "432aeebc997ca79be9657d24426c98e9cf1fec5e"
PROTECTED = (
    "site/src/content.json",
    "site/src/content-pieces.json",
    "site/src/public-content.json",
    "site/src/scene/a31-public-ties.json",
    "site/public/people",
)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def baseline():
    if git("rev-parse", f"{TAG}^{{commit}}").decode().strip() != COMMIT:
        raise ValueError(f"{TAG} does not resolve to {COMMIT}")
    tree = git("-c", "core.quotepath=false", "ls-tree", "-r", "-z", TAG, "--", *PROTECTED)
    rows = []
    for entry in tree.split(b"\0"):
        if not entry:
            continue
        attrs, path = entry.split(b"\t", 1)
        _, kind, oid = attrs.split()
        if kind != b"blob":
            raise ValueError(f"Unexpected entry: {entry!r}")
        rows.append((path, oid))
    if len(rows) != 160:
        raise ValueError(f"CONSTITUTION-CONFLICT: INV-01 {len(rows)} 160")
    return sorted(rows)


def blob_digests(rows):
    ids = b"".join(oid + b"\n" for _, oid in rows)
    payload = git_batch(ids)
    position = 0
    for path, oid in rows:
        end = payload.index(b"\n", position)
        object_id, kind, size = payload[position:end].split()
        if kind != b"blob" or object_id != oid:
            raise ValueError(f"Unable to read baseline blob for {path.decode()}")
        start = end + 1
        position = start + int(size) + 1
        yield path, sha256(payload[start:position - 1]).hexdigest().encode()


def git_batch(ids):
    return subprocess.run(
        ["git", "cat-file", "--batch"], input=ids, cwd=ROOT, check=True, stdout=subprocess.PIPE,
    ).stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--generate", action="store_true", help="Write the two immutable manifests once.")
    args = parser.parse_args()
    rows = baseline()
    digests = dict(blob_digests(rows))
    blob_body = b"".join(oid + b" " + path + b"\n" for path, oid in rows)
    sha_body = b"".join(digest + b"  " + path + b"\n" for path, digest in digests.items())
    total = sha256(sha_body).hexdigest()
    sha_ledger = sha_body + f"# total {total}\n".encode()
    blobs = ROOT / "tools/protected-160.blobs"
    ledger = ROOT / "tools/protected-160.sha256"

    if args.generate:
        if blobs.exists() or ledger.exists():
            raise ValueError("Protected manifests already exist.")
        header = f"# {TAG} {COMMIT[:8]}… generated {date.today().isoformat()}\n".encode()
        with blobs.open("xb") as out:
            out.write(header + blob_body)
        with ledger.open("xb") as out:
            out.write(sha_ledger)

    first, _, body = blobs.read_bytes().partition(b"\n")
    if not first.startswith(f"# {TAG} {COMMIT[:8]}".encode()) or body != blob_body:
        raise ValueError("protected-160.blobs does not match the Git tree.")
    if ledger.read_bytes() != sha_ledger:
        raise ValueError("protected-160.sha256 or its total does not match baseline Git blobs.")

    errors = []
    people = ROOT / PROTECTED[-1]
    expected_people = {Path(path.decode()).name for path, _ in rows if path.startswith(b"site/public/people/")}
    for name in sorted({file.name for file in people.iterdir()} - expected_people):
        errors.append(f"{PROTECTED[-1]}/{name}: 额外文件")
    for path, oid in rows:
        relative = path.decode()
        source = ROOT / relative
        if source.is_symlink() or not source.is_file():
            errors.append(f"{relative}: 缺失或不是普通文件")
            continue
        data = source.read_bytes()
        actual = sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
        if actual.encode() != oid or sha256(data).hexdigest().encode() != digests[path]:
            errors.append(f"{relative}: 期望 {oid.decode()}，实际 {actual}")
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 3
    print(f"[v18-protected-guard] 160/160 OK {total}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"[v18-protected-guard] {exc}", file=sys.stderr)
        raise SystemExit(3) from exc
