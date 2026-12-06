"""Keep runnable local snapshots and restore them alongside the working site."""
import argparse
from contextlib import contextmanager
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import re
from zipfile import ZipFile, ZIP_DEFLATED

work = Path(__file__).resolve().parents[1]
storage = work / "版本快照"
blocked_dirs = {"node_modules", ".git", ".vite", ".vite-temp", "__pycache__"}


def file_hash(file):
    with file.open("rb") as data:
        return sha256(data.read()).hexdigest()


def safe_name(value):
    if (not re.fullmatch(r"[\w-][\w.-]{0,55}", value) or value.endswith(".")
        or value.split(".", 1)[0].upper() in {"AUX", "CON", "NUL", "PRN"}
        or re.fullmatch(r"(?:COM|LPT)[1-9](?:\..*)?", value, re.I)):
        raise ValueError("Use a short unique version name without spaces or separators.")
    return value


def snapshot_inputs(version):
    optional = ("site/content-packs", "site/scripts")
    for prefix in ("site/src", "site/public", "site/dist", "交付", *optional):
        root = work / prefix
        if root.is_symlink() or getattr(root, "is_junction", lambda: False)():
            raise ValueError("Snapshot root must be an ordinary folder: " + prefix)
        if prefix in optional and not root.exists():
            continue
        roots = sorted(root.glob("V18_*")) if prefix == "交付" and version.startswith("V18_") else [root]
        if any(item.is_symlink() or getattr(item, "is_junction", lambda: False)() for item in roots):
            raise ValueError("Snapshot input must be a regular file tree: " + prefix)
        members = (file for item in roots for file in (item.rglob("*") if item.is_dir() else [item]))
        for file in members:
            local = file.relative_to(work)
            if file.is_symlink() or getattr(file, "is_junction", lambda: False)():
                raise ValueError("Snapshot input must be a regular file tree: " + local.as_posix())
            if file.is_file() and not blocked_dirs.intersection(local.parts):
                yield file
    for file in (work / "site").iterdir():
        if file.is_file() and (file.name in {"index.html", "package.json", "package-lock.json"}
            or file.name.startswith("vite.config.")):
            yield file
    yield work/"CONTINUE_HERE.json"


def safe_member(name):
    path = PurePosixPath(name)
    if (path.is_absolute() or not path.parts or ".." in path.parts
        or "." in path.parts or any(":" in element or "\\" in element for element in path.parts)):
        raise ValueError("Archive contains an unsafe member name.")
    return path


@contextmanager
def checked_zip(archive, expected_sha, expected_files=None):
    with archive.open("rb") as body:
        actual = sha256(body.read()).hexdigest()
        if expected_sha != actual:
            raise ValueError("ZIP checksum differs from its version receipt.")
        body.seek(0)
        with ZipFile(body) as z:
            names = [safe_member(i.filename).as_posix() for i in z.infolist() if not i.is_dir()]
            if z.testzip() is not None or len(set(n.casefold() for n in names)) != len(names):
                raise ValueError("Archive has damaged or duplicate members.")
            if expected_files is not None:
                real = {n: sha256(z.read(n)).hexdigest() for n in names}
                if real != expected_files:
                    raise ValueError("ZIP members differ from the receipt.")
            yield z, names


def extract(z, names, destination):
    if destination.exists():
        raise FileExistsError("Restore uses a new folder: " + destination.name)
    destination.mkdir(parents=True)
    for name in names:
        output = destination.joinpath(*safe_member(name).parts)
        if not output.resolve().is_relative_to(destination.resolve()):
            raise ValueError("Restore path escaped the preview folder.")
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(z.read(name))


def save(version, note, base=None):
    if not (work / "site/dist/index.html").is_file():
        raise ValueError("Build the site before saving a runnable checkpoint.")
    storage.mkdir(exist_ok=True)
    receipt = storage / (version + ".json")
    archive = storage / (version + ".zip")
    if receipt.exists() or archive.exists():
        raise FileExistsError("Choose a fresh name for the next review snapshot.")
    parent = standalone_receipt(base) if base else None
    if parent:
        with checked_zip(storage/(base+".zip"), parent["sha256"], parent["files"]):
            pass
    files = {}
    stored = {}
    with ZipFile(archive, "x", compression=ZIP_DEFLATED, compresslevel=6) as z:
        for file in sorted(snapshot_inputs(version)):
            if not file.is_file() or file.is_symlink() or getattr(file, "is_junction", lambda: False)():
                raise ValueError("Snapshot input could not be read safely.")
            name = safe_member(file.relative_to(work).as_posix()).as_posix()
            raw = file.read_bytes()
            files[name] = sha256(raw).hexdigest()
            if not parent or parent["files"].get(name) != files[name]:
                z.writestr(name, raw)
                stored[name] = files[name]
    sha = file_hash(archive)
    with checked_zip(archive, sha, stored):
        pass
    record = {"version": version, "date": datetime.now().astimezone().isoformat(timespec="seconds"),
              "description": note, "archive": archive.name, "sha256": sha, "fileCount": len(files),
              "files": files, "builtEntry": "site/dist/index.html", "localOnly": True}
    if parent:
        record.update(base=base, baseSha256=parent["sha256"], storedFileCount=len(stored))
    receipt.write_text(json.dumps(record, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(f"{record['archive']}\n{record['sha256']}\n{record['fileCount']} files")


def standalone_receipt(version):
    record = json.loads((storage/(safe_name(version)+".json")).read_text(encoding="utf-8"))
    if record.get("base"):
        raise ValueError("A compact snapshot must reference a standalone snapshot.")
    return record


class SnapshotView:
    def __init__(self, own, inherited, stored):
        self.own = own
        self.inherited = inherited
        self.stored = stored

    def read(self, name):
        return (self.own if name in self.stored else self.inherited).read(name)


@contextmanager
def candidate(version):
    record = json.loads((storage/(version+".json")).read_text(encoding="utf-8"))
    archive = storage/(version+".zip")
    if not (base := record.get("base")):
        with checked_zip(archive, record["sha256"], record["files"]) as verified:
            yield verified
        return
    base = safe_name(base)
    parent = standalone_receipt(base)
    if parent["sha256"] != record["baseSha256"]:
        raise ValueError("Referenced snapshot checksum differs from its recorded base.")
    names = [safe_member(name).as_posix() for name in record["files"]]
    if len(set(name.casefold() for name in names)) != len(names):
        raise ValueError("Compact snapshot contains colliding names.")
    stored = {name: digest for name, digest in record["files"].items()
              if parent["files"].get(name) != digest}
    with checked_zip(storage/(base+".zip"), parent["sha256"], parent["files"]) as (inherited, _):
        with checked_zip(archive, record["sha256"], stored) as (own, _):
            yield SnapshotView(own, inherited, stored), names


def fresh_destination(version):
    recovery = storage / "回退预览"
    destination = recovery / version
    number = 2
    while destination.exists():
        destination = recovery / f"{version}-{number:02d}"
        number += 1
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    archive = commands.add_parser("save")
    archive.add_argument("version", type=safe_name)
    archive.add_argument("--note", default="")
    archive.add_argument("--base", type=safe_name, help="Reuse equal members from a verified standalone snapshot")
    commands.add_parser("restore").add_argument("version", type=safe_name)
    commands.add_parser("verify").add_argument("version", type=safe_name)
    args = parser.parse_args()
    if args.action=="save":
        save(args.version,args.note,args.base)
    else:
        with candidate(args.version) as (z,names):
            if args.action=="verify":
                print(f"{args.version}: {len(names)} verified files")
            else:
                destination = fresh_destination(args.version)
                extract(z,names,destination)
                print(destination/"site/dist")


if __name__=="__main__":
    main()
