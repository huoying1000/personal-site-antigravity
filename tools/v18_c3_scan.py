"""C3 static scan: first-screen styles must have no exact-width media rules, no hard-coded -42/-109/-125/-134 px offsets,
and no Chinese aria-label selectors. Usage: python tools/v18_c3_scan.py [--out metrics/c3-scan.json]"""
import argparse, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCOPE = ["site/src/realms/first-screen.css"]
RULES = {
    "exact-width-media": re.compile(r"@media[^{]*\(\s*(?:min-|max-)?width\s*:\s*\d+(?:\.\d+)?px\s*\)(?![^{]*\band\b)"),
    "exact-width-media-range": re.compile(r"@media[^{]*\(\s*width\s*(?::|=)\s*\d"),
    "hardcoded-offset": re.compile(r"(?<![\d.])-(?:42|109|125|134)px"),
    "aria-label-selector": re.compile(r"\[aria-label[^\]]*\]"),
    "cjk-in-selector": re.compile(r"[^\{\};]*[\u4e00-\u9fff][^\{]*\{"),
}


def scan(paths):
    hits, files = [], []
    for rel in paths:
        text = (ROOT / rel).read_text(encoding="utf8")
        files.append({"file": rel, "lines": text.count("\n") + 1})
        for name, rx in RULES.items():
            for m in rx.finditer(text):
                line = text.count("\n", 0, m.start()) + 1
                if name == "exact-width-media":
                    # only a lone (width: Npx) / (min-width: Npx) alone is exact; max-/min- pairs are ranges.
                    if re.search(r"\(\s*(?:min-|max-)width", m.group(0)):
                        continue
                hits.append({"rule": name, "file": rel, "line": line, "text": m.group(0).strip()[:120]})
    return {"scope": files, "rules": list(RULES), "hits": hits, "total": len(hits)}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path)
    ap.add_argument("--file", action="append")
    a = ap.parse_args()
    res = scan(a.file or SCOPE)
    if a.out:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf8")
    print(json.dumps({"total": res["total"], "hits": res["hits"]}, ensure_ascii=False))
    sys.exit(1 if res["total"] else 0)
