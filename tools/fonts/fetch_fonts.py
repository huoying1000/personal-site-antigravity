"""Download and verify the locked official font binaries for pack:sync."""
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import tempfile
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
LOCK = Path(__file__).with_name("fonts.lock.json")
SOURCES = Path(os.environ.get("V18_SOURCES", ROOT.parent / "v18-sources")) / "fonts"
CACHE = ROOT.parent / "website-cache/tmp/font-cache"


def digest(data):
    return sha256(data).hexdigest()


def valid(data, face):
    return len(data) == face["bytes"] and digest(data) == face["sha256"]


def download(face):
    url = face["url"]
    parts = urlsplit(url)
    if parts.scheme != "https" or parts.hostname not in {"github.com", "raw.githubusercontent.com"}:
        raise ValueError("Font source URL must point to the locked official GitHub repository")
    with urlopen(Request(url, headers={"User-Agent": "LitiShouji-V18"}), timeout=60) as response:
        data = response.read()
    if member := face.get("member"):
        with ZipFile(BytesIO(data)) as archive:
            data = archive.read(member)
    return data


def write_atomic(target, contents):
    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as temporary:
        temporary.write(contents)
        scratch = Path(temporary.name)
    try:
        os.replace(scratch, target)
    finally:
        scratch.unlink(missing_ok=True)


def prepare_web(face, data):
    """Use the site's family name for the modified OFL font with IBM's reserved name."""
    from fontTools.ttLib import TTFont

    with TTFont(BytesIO(data), recalcTimestamp=False) as font:
        if axes := face.get("staticAxes"):
            from fontTools.varLib.instancer import instantiateVariableFont
            instantiateVariableFont(font, axes, inplace=True)
        if face.get("webName"):
            rename_font(font, face["webName"], face.get("webStyle", "Regular"))
        output = BytesIO()
        font.save(output)
    CACHE.mkdir(parents=True, exist_ok=True)
    write_atomic(CACHE / f"{face['face']}-{face['sha256']}-web.otf", output.getvalue())


def rename_font(font, family, style):
    full = family + " " + style
    postscript = family.replace(" ", "") + "-" + style
    table = font["name"]
    labels = {1: family, 2: style, 3: postscript, 4: full, 6: postscript,
              16: family, 17: style, 18: full, 20: postscript, 21: family, 22: style, 25: postscript}
    for record in table.names:
        if record.nameID in labels:
            record.string = labels[record.nameID]
    if "CFF " in font:
        cff = font["CFF "].cff
        cff.fontNames[:] = [postscript] * len(cff.fontNames)
        for top in cff.topDictIndex:
            top.FullName = full
            top.FamilyName = family
            if hasattr(top, "FontName"):
                top.FontName = postscript


def main():
    SOURCES.mkdir(parents=True, exist_ok=True)
    for face in json.loads(LOCK.read_text("utf8"))["faces"]:
        path = SOURCES / face["filename"]
        data = path.read_bytes() if path.is_file() else b""
        for _ in range(2):
            if valid(data, face):
                break
            data = download(face)
        if not valid(data, face):
            raise ValueError(f"Font receipt mismatch: {face['face']}")
        if not path.exists() or path.read_bytes() != data:
            path.parent.mkdir(parents=True, exist_ok=True)
            write_atomic(path, data)
        if face.get("webName") or face.get("staticAxes"):
            prepare_web(face, data)
        print(face["face"], len(data), face["sha256"], flush=True)


if __name__ == "__main__":
    main()
