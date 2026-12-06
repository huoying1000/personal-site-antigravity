"""Extract the 18.3a public text whitelist from the verified V17 distribution."""
import argparse
import gzip
from hashlib import file_digest,sha256
from html.parser import HTMLParser
import json,re
from pathlib import Path
from unicodedata import normalize
from zipfile import ZipFile

HAN=re.compile(r'[\u3400-\u4dbf\u4e00-\u9fff\U00020000-\U0002fa1f]')
LITERAL=re.compile(r""""(?:[^"\\\r\n]|\\[\s\S])*"|'(?:[^'\\\r\n]|\\[\s\S])*'|`(?:[^`\\]|\\[\s\S])*`""")
ESCAPE=re.compile(r'\\(?:u\{([a-fA-F0-9]+)\}|u([a-fA-F0-9]{4})|x([a-fA-F0-9]{2})|([\s\S]))')
BASIC={'n':'\n','r':'\r','t':'\t','f':'\f','b':'\b','v':'\v','0':'\0','\n':'','\r':''}

def clean(s):
    return ' '.join(normalize('NFC',s).split())

def decode_js(s):
    def replace(m):
        cp=next((g for g in m.groups()[:3] if g),None)
        if cp:return chr(int(cp,16))
        return BASIC.get(m[4],m[4])
    v=ESCAPE.sub(replace,s)
    return v.encode('utf-16','surrogatepass').decode('utf-16','replace')

def strings(value):
    if isinstance(value,str):
        yield value
    elif isinstance(value,dict):
        for v in value.values():yield from strings(v)
    elif isinstance(value,list):
        for v in value:yield from strings(v)

class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.text=[]
        self.skip=None
    def handle_starttag(self,tag,attrs):
        if tag in ('script','style'):self.skip=tag
    def handle_endtag(self,tag):
        if self.skip==tag:self.skip=None
    def handle_data(self,data):
        if not self.skip:self.text.append(data)


ZIP_SHA = "ab528078fe0e01af131e08635d151fbffbe4d64dd48e2dd8c1546f15493edc4e"

def build(archive):
    with archive.open("rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != ZIP_SHA:
            raise ValueError("Frozen V17 archive SHA-256 mismatch")
    corpus = set()
    with ZipFile(archive) as frozen:
        for name in frozen.namelist():
            suffix = Path(name).suffix
            if not name.startswith("site/dist/") or suffix not in {".html", ".js", ".json"}:
                continue
            data = frozen.read(name).decode("utf-8-sig")
            if suffix == ".json":
                values = strings(json.loads(data))
            elif suffix == ".js":
                values = (decode_js(match[0][1:-1]) for match in LITERAL.finditer(data))
            else:
                parser = VisibleText()
                parser.feed(data)
                parser.close()
                values = parser.text
            for raw in values:
                value = clean(raw)
                if value and (suffix == ".json" or len(HAN.findall(value)) >= 2):
                    corpus.add(value)
    header = f"# V17 ZIP SHA-256 {ZIP_SHA} lines={len(corpus)}"
    encoded = ("\n".join([header, *sorted(corpus)]) + "\n").encode("utf8")
    compressed = gzip.compress(encoded, compresslevel=9, mtime=0)
    if len(compressed) > 1_500_000:
        raise ValueError(f"Public corpus exceeds 1.5 MB: {len(compressed)} B")
    return compressed, len(corpus)


def main():
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=root / "版本快照/立体沉浸_V17.zip")
    parser.add_argument("--output", type=Path, default=root / "tools/v17-public-corpus.txt.gz")
    args = parser.parse_args()
    compressed, lines = build(args.archive)
    if args.output.exists():
        if args.output.read_bytes() != compressed:
            raise ValueError("Existing public corpus differs from the frozen archive and extractor")
    else:
        with args.output.open("xb") as stream:
            stream.write(compressed)
    print(json.dumps({"lines": lines, "bytes": len(compressed), "sha256": sha256(compressed).hexdigest(),
                      "frozenZipSha256": ZIP_SHA}))


if __name__ == "__main__":
    main()
