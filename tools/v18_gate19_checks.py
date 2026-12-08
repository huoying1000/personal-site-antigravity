"""Gate 19 permanent checks C1-C9 (one entry point; each check has a real-run command and a counter-example selftest).

  python tools/v18_gate19_checks.py run c1 --url URL --out DIR          C1 real touch + rotation (WebKit, Chromium; default, read)
  python tools/v18_gate19_checks.py run c2 --stage 19.4b --record FILE  C2 strict fault-injection scoring of a recorded run
  python tools/v18_gate19_checks.py run c3 --url URL --out DIR          C3 idle rAF/s -> 0 after 1 s, HUD cleaned on host dispose
  python tools/v18_gate19_checks.py run c4 --url URL --out DIR          C4 WebKit tap stability, first round and rerun kept apart
  python tools/v18_gate19_checks.py run c5 --scan [DIR] [--live OUT]    C5 no capture script writes into a sealed stage folder
  python tools/v18_gate19_checks.py run c6 FILE...                      C6 placeholder scan (receipts / JSON), exit 1 on a hit
  python tools/v18_gate19_checks.py run c7 --source MD --out FILE.html  C7 one-page blank iPhone checklist for the author
  python tools/v18_gate19_checks.py run c7 --verify FILE.html --source MD
  python tools/v18_gate19_checks.py run c8 --url URL --out DIR          C8 Back-to-room / retry 3D reach a real endpoint
  python tools/v18_gate19_checks.py run c9 --receipt MD --dist DIR --url URL   C9 receipt hash == dist == what the preview serves
  python tools/v18_gate19_checks.py selftest [c1 c2 ...] [--out DIR]    counter-examples: bad must FAIL, good must PASS

Exit code 0 = PASS, 1 = FAIL (or a selftest whose bad fixture was not caught), 2 = usage / unreadable input.
Browser selftests run on tiny local fixture pages (served from loopback) and say so in their `boundary` field:
a fixture is not a historical build and not a real device. Results go only to the explicit --out folder (C5)."""
import argparse, asyncio, copy, hashlib, html, json, re, subprocess, sys, tempfile, threading, urllib.error, urllib.request
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v18_rig as rig
import v18_fault_inject as fault
import v18_read_touch as rt

ROOT = rig.ROOT
TOOLS = Path(__file__).resolve().parent


def write_report(out, name, doc):
    folder = rig.out_root(out)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / name
    path.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return path


# ---------------------------------------------------------------- fixture server -------------------------------------
@contextmanager
def serve(files):
    """Loopback server for fixtures. files: path -> str | bytes | callable(hit_number) -> str | bytes."""
    hits = {}

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            path = self.path.split("?")[0].split("#")[0]
            body = files.get(path)
            if body is None:
                self.send_response(404)
                self.end_headers()
                return
            hits[path] = hits.get(path, 0) + 1
            if callable(body):
                body = body(hits[path])
            body = body.encode("utf-8") if isinstance(body, str) else body
            self.send_response(200)
            kind = "text/html; charset=utf-8" if path.endswith((".html", "/")) else "text/javascript" if path.endswith(".js") else "application/octet-stream"
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}", hits
    finally:
        server.shutdown()
        server.server_close()


def run_async(coro):
    return asyncio.run(coro)


# ---------------------------------------------------------------- C6 placeholders ------------------------------------
BRACKET_COMMIT = re.compile(r"[〔\[<{]\s*COMMIT\s*[〕\]>}]")
BRACKET_SLOT = re.compile(r"〔[A-Za-z_ ]{2,24}〕")
PENDING = re.compile(r"(?<![\w.\-])(?P<q>[\"'`]?)(?:pending|待填|待补|TBD)(?P=q)(?![\w.\-])", re.I)
JSON_KEY = re.compile(r'"(?:[^"\\]|\\.)*"\s*:')


def scan_text(text, is_json=False):
    """Findings as (line, col, rule, text). A bare `pending` counts only in value position (after | = : , [ or at a
    cell/line start, and not itself followed by a colon), so field names such as `"pending": [...]`, pendingCleanupBytes or
    gates.pending are never placeholders."""
    found = []
    for number, raw in enumerate(text.splitlines(), 1):
        line = JSON_KEY.sub(lambda m: '"":' + " " * (len(m.group(0)) - 3), raw) if is_json else raw
        for m in BRACKET_COMMIT.finditer(line):
            found.append((number, m.start() + 1, "commit-placeholder", m.group(0)))
        for m in BRACKET_SLOT.finditer(line):
            if not BRACKET_COMMIT.fullmatch(m.group(0)):
                found.append((number, m.start() + 1, "bracket-slot", m.group(0)))
        for m in PENDING.finditer(line):
            before, after = line[:m.start()].rstrip(), line[m.end():].lstrip()
            if after.startswith((":", "：")):
                continue  # a key, not a value
            if before and before[-1] not in "|=:：,[(（":
                continue  # prose
            found.append((number, m.start() + 1, "pending-value", m.group(0)))
    return sorted(set(found))


def scan_file(path):
    path = Path(path)
    text = path.read_text("utf-8-sig")
    return [{"file": str(path), "line": n, "col": c, "rule": r, "text": t} for n, c, r, t in scan_text(text, path.suffix == ".json")]


def run_c6(files):
    hits, unreadable = [], []
    for f in files:
        try:
            hits += scan_file(f)
        except (OSError, UnicodeDecodeError) as error:
            unreadable.append({"file": str(f), "error": str(error)})
    for h in hits:
        print(f"{h['file']}:{h['line']}:{h['col']}: {h['rule']}: {h['text']}")
    for u in unreadable:
        print(f"{u['file']}: unreadable: {u['error']}", file=sys.stderr)
    return {"check": "c6", "files": len(files), "hits": hits, "unreadable": unreadable,
            "verdict": "PASS" if not hits and not unreadable else "FAIL"}, 2 if unreadable and not hits else (1 if hits else 0)


def selftest_c6():
    must_hit = {"〔COMMIT〕 in prose": ("提交：〔COMMIT〕\n", False),
                "table pending cell": ("| 提交 | pending |\n", False),
                "assign pending": ("commit = pending\n", False),
                "json commit slot": ('{"commit": "〔COMMIT〕"}\n', True),
                "json value pending": ('{\n "status": "pending"\n}\n', True),
                "json array pending": ('{"x": ["pending"]}\n', True)}
    must_pass = {"json key pending": ('{"pending": ["a", "b"]}\n', True),
                 "json camel field": ('{"pendingCleanupBytes": 5}\n', True),
                 "dotted field": ("见 gates.pending 与 disk.pendingCleanup。\n", False),
                 "key colon": ("pending: 3 项\n", False),
                 "prose": ("the pending review stays open\n", False),
                 "chinese prose with field": ("字段 `pending` 表示待审闸门。\n", False)}
    rows = []
    for name, (text, js) in must_hit.items():
        rows.append({"case": name, "expect": "hit", "got": "hit" if scan_text(text, js) else "clean"})
    for name, (text, js) in must_pass.items():
        rows.append({"case": name, "expect": "clean", "got": "hit" if scan_text(text, js) else "clean"})
    # exit codes and locator through the real entry point
    with tempfile.TemporaryDirectory() as tmp:
        bad, good, missing = Path(tmp, "bad.md"), Path(tmp, "good.json"), Path(tmp, "nope.md")
        bad.write_text("a\n| 提交 | 〔COMMIT〕 |\n", "utf-8")
        good.write_text('{"pending": ["x"], "commit": "0123abc"}\n', "utf-8")
        r_bad, c_bad = run_c6([bad])
        _, c_good = run_c6([good])
        _, c_missing = run_c6([missing])
    rows.append({"case": "exit code on hit", "expect": 1, "got": c_bad})
    rows.append({"case": "locator line:col", "expect": [2, 8], "got": [r_bad["hits"][0]["line"], r_bad["hits"][0]["col"]]})
    rows.append({"case": "exit code clean", "expect": 0, "got": c_good})
    rows.append({"case": "exit code unreadable", "expect": 2, "got": c_missing})
    return rows


# ---------------------------------------------------------------- C9 preview receipt ---------------------------------
HASH_LABEL = re.compile(r"构建\s*(?:SHA-?256|哈希|hash)[^0-9A-Za-z〔\[<`]{0,40}[`\"]?([^\s`\"，。|）)]+)", re.I)
HEX64 = re.compile(r"[0-9a-f]{64}")


def dist_digest(dist):
    """SHA-256 over sorted 'sha256  relative/path' lines, one per file (the set-hash form of v18_evidence_manifest)."""
    dist = Path(dist)
    rows = sorted((p.relative_to(dist).as_posix(), hashlib.sha256(p.read_bytes()).hexdigest()) for p in dist.rglob("*") if p.is_file())
    return hashlib.sha256("".join(f"{h}  {p}\n" for p, h in rows).encode()).hexdigest(), len(rows)


def fetch(url, timeout=10):
    with urllib.request.urlopen(url, timeout=timeout) as response:
        return response.read()


def served_sample(url, dist):
    """Fetch index.html and every local script/stylesheet it references from the live preview; compare byte-for-byte with dist."""
    dist, url = Path(dist), url.rstrip("/") + "/"
    rows = []
    try:
        index = fetch(url)
    except (urllib.error.URLError, OSError) as error:
        return [{"path": "index.html", "ok": False, "why": f"preview unreachable: {error}"}]
    refs = ["index.html"] + [m for m in re.findall(rb'(?:src|href)="(\.?/?[^"#?:]+\.(?:js|css))"', index) for m in [m.decode().lstrip("./")]]
    for ref in dict.fromkeys(refs):
        local = dist / ref
        try:
            got = index if ref == "index.html" else fetch(url + ref)
        except (urllib.error.URLError, OSError) as error:
            rows.append({"path": ref, "ok": False, "why": f"fetch failed: {error}"})
            continue
        want = local.read_bytes() if local.is_file() else None
        rows.append({"path": ref, "ok": want is not None and got == want, "servedSha256": hashlib.sha256(got).hexdigest(),
                     "distSha256": hashlib.sha256(want).hexdigest() if want is not None else None})
    return rows


def check_receipt(receipt, dist, url):
    text = Path(receipt).read_text("utf-8-sig")
    result = {"check": "c9", "receipt": str(receipt), "problems": []}
    hits = scan_text(text)
    if hits:
        result["problems"].append(f"receipt still holds placeholders: {hits[:3]}")
    found = HASH_LABEL.findall(text)
    if not found:
        result["problems"].append("receipt carries no build hash (no '构建 SHA-256 …' value)")
        claimed = None
    else:
        claimed = found[0].strip().lower()
        if not HEX64.fullmatch(claimed):
            result["problems"].append(f"build hash is not a 64-hex value: {found[0]!r}")
            claimed = None
    digest, count = dist_digest(dist)
    result.update(claimedBuildSha256=claimed, distBuildSha256=digest, distFiles=count, scheme="sha256 over sorted 'sha256  path' lines")
    if claimed and claimed != digest:
        result["problems"].append("receipt hash != hash of the dist it points at")
    sample = served_sample(url, dist)
    result["served"] = sample
    if not any(r["path"].endswith(".js") for r in sample):
        result["problems"].append("preview sample has no script: cannot confirm which build is served")
    for row in sample:
        if not row["ok"]:
            result["problems"].append(f"preview serves a different file than dist: {row['path']} ({row.get('why', 'bytes differ')})")
    result["verdict"] = "FAIL" if result["problems"] else "PASS"
    return result


def make_dist(folder, tag):
    folder = Path(folder)
    (folder / "assets").mkdir(parents=True, exist_ok=True)
    (folder / "assets/app.js").write_text(f"console.log('{tag}')", "utf-8")
    (folder / "index.html").write_text('<!doctype html><script type="module" src="./assets/app.js"></script>', "utf-8")
    return folder


def selftest_c9():
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        new, old = make_dist(Path(tmp, "new"), "build-new"), make_dist(Path(tmp, "old"), "build-old")
        digest, _ = dist_digest(new)

        def receipt(body):
            path = Path(tmp, "r.md")
            path.write_text(body, "utf-8")
            return path
        files = lambda d: {"/": (d / "index.html").read_bytes(), "/index.html": (d / "index.html").read_bytes(),
                           "/assets/app.js": (d / "assets/app.js").read_bytes()}
        with serve(files(new)) as (fresh, _), serve(files(old)) as (stale, _):
            cases = [("hash matches dist and served", f"构建 SHA-256 为 `{digest}`。", fresh, "PASS"),
                     ("missing hash", "生产预览：已重启。", fresh, "FAIL"),
                     ("placeholder 〔COMMIT〕", "构建 SHA-256 为 `〔COMMIT〕`。", fresh, "FAIL"),
                     ("placeholder pending", "构建 SHA-256：pending", fresh, "FAIL"),
                     ("hash != dist", f"构建 SHA-256 为 `{'0' * 64}`。", fresh, "FAIL"),
                     ("preview still serves old build", f"构建 SHA-256 为 `{digest}`。", stale, "FAIL")]
            for name, body, url, expect in cases:
                got = check_receipt(receipt(body), new, url)
                rows.append({"case": name, "expect": expect, "got": got["verdict"], "problems": got["problems"][:2]})
    return rows


# ---------------------------------------------------------------- C2 strict fault scoring ---------------------------
def strict_score(doc, stage):
    """Re-judge every raw row from its own evidence (stored status / triggered fields are ignored) and add coverage rules.
    PASS needs: all 6 fault keys x both viewports present once; each row triggerSeen is True with agreeing evidence and a
    held fallback; formal-page rows for any stage but 19.4a; N/A only for classes NOT_APPLICABLE_BY_STAGE lists for this stage."""
    problems, rows = [], copy.deepcopy(doc.get("rows") or [])
    want = {(k, tuple(v[:3])) for k in fault.FAULTS for v in fault.VIEWPORTS}
    seen = [(r.get("fault"), tuple(r.get("viewport") or ())) for r in rows]
    for missing in sorted(want - set(seen), key=str):
        problems.append(f"row missing: {missing}")
    for dup in {s for s in seen if seen.count(s) > 1}:
        problems.append(f"row duplicated: {dup}")
    stored = {(r.get("fault"), tuple(r.get("viewport") or ())): r.get("status") for r in rows}
    for row in rows:
        fault.judge_row(row)
        key = (row.get("fault"), tuple(row.get("viewport") or ()))
        if stored.get(key) not in (None, row["status"]):
            problems.append(f"{key}: stored status {stored[key]!r} != recomputed {row['status']!r}")
        cls = next(c for c, members in fault.CLASSES.items() if row.get("fault") in members) if row.get("fault") in fault.FAULTS else None
        if row["status"] != "PASS" and not (row["status"] == "未触发" and cls in fault.NOT_APPLICABLE_BY_STAGE.get(stage, {})):
            problems.append(f"{key}: {row['status']} ({row.get('triggerEvidence')})")
        if stage != "19.4a" and not row.get("formalPage"):
            problems.append(f"{key}: not run on the formal page (formalPage missing) for stage {stage}")
    summary = fault.summarize(rows, stage)
    allowed = fault.NOT_APPLICABLE_BY_STAGE.get(stage, {})
    for cls in summary["classStatus"]:
        if summary["classStatus"][cls] == "N/A" and cls not in allowed:
            problems.append(f"{cls}: N/A not listed for stage {stage}")
        if summary["classStatus"][cls] in ("未触发", "未测"):
            problems.append(f"{cls}: {summary['classStatus'][cls]}")
    return {"check": "c2", "stage": stage, "problems": sorted(set(problems)), "summary": summary,
            "verdict": "PASS" if not problems and summary["verdict"] == "PASS" else "FAIL"}


def _fault_rows(stage, **override):
    sys.path.insert(0, str(TOOLS / "tests"))
    base = dict(readableOk=True, operableOk=True, returnableOk=True, minTarget=44, triggerSeen=True, formalPage=True)
    evidence = {"no-webgl": dict(steps={"hostState": "READ_ONLY", "webglBlocked": True}),
                "context-lost": dict(steps={"hostState": "READ_ONLY", "trigger": "loseContext() called"}),
                "glb-404": dict(steps={"hostState": "READ_ONLY"}, requests404=["desk.glb"]),
                "texture-404": dict(steps={"hostState": "READ_ONLY"}, requests404=["plate-dusk-wide.webp"]),
                "audio-404": dict(steps={"legacyAudio": {"after": {"sound": ["重试声音"]}, "toggle": {"title": fault.COPY["audio"]["unavailable"], "ariaDisabled": "true"}}}, requests404=["loop.mp3"]),
                "manifest-404": dict(steps={"hostState": "READ_ONLY"}, requests404=["manifest.v1.json"])}
    rows = []
    for key, extra in evidence.items():
        for vp in fault.VIEWPORTS:
            row = {"fault": key, "viewport": list(vp[:3]), **base, **copy.deepcopy(extra)}
            row.update(override.get(key, {}))
            rows.append(row)
    return {"rows": rows}


def selftest_c2():
    doc = lambda **o: _fault_rows("19.4b", **o)
    cases = [("all six triggered, fallback held", doc(), "19.4b", "PASS"),
             ("manifest-404 not triggered (19.4b)", doc(**{"manifest-404": {"triggerSeen": False, "requests404": []}}), "19.4b", "FAIL"),
             ("fallback page present but trigger never seen", doc(**{"glb-404": {"requests404": []}}), "19.4b", "FAIL"),
             ("no-webgl: fallback shown, injection unproven", doc(**{"no-webgl": {"steps": {"hostState": "READ_ONLY"}}}), "19.4b", "FAIL"),
             ("triggerSeen is the string 'true'", doc(**{"audio-404": {"triggerSeen": "true"}}), "19.4b", "FAIL")]
    rows = []
    for name, d, stage, expect in cases:
        got = strict_score(d, stage)
        rows.append({"case": name, "expect": expect, "got": got["verdict"], "problems": got["problems"][:2]})
    tampered = doc(**{"glb-404": {"requests404": []}})
    for r in tampered["rows"]:
        r["status"] = "PASS"  # a record claiming PASS must still be re-judged
    rows.append({"case": "stored status PASS but evidence empty", "expect": "FAIL", "got": strict_score(tampered, "19.4b")["verdict"]})
    # N/A only for listed stage + class: 19.4a may excuse manifest-404, 19.4b / 19.5 may not
    na = doc(**{"manifest-404": {"triggerSeen": False, "requests404": []}})
    for r in na["rows"]:
        r.pop("formalPage", None)
    rows.append({"case": "19.4a manifest-404 N/A (listed)", "expect": "PASS", "got": strict_score(na, "19.4a")["verdict"]})
    rows.append({"case": "same record judged as 19.5 (not listed)", "expect": "FAIL", "got": strict_score(na, "19.5")["verdict"]})
    short = doc()
    short["rows"] = [r for r in short["rows"] if r["viewport"][0] != 390]
    rows.append({"case": "one viewport missing", "expect": "FAIL", "got": strict_score(short, "19.4b")["verdict"]})
    return rows


# ---------------------------------------------------------------- C7 one-page iPhone checklist ---------------------------
ITEM = re.compile(r"^\|\s*(\d+)\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|\s*(.*?)\s*\|\s*$")
FILLED = re.compile(r"[☑☒✔✓✅]|(?<![A-Za-z])(?:PASS|OK|通过|已过)(?![A-Za-z])", re.I)


def parse_checklist(source):
    text = Path(source).read_text("utf-8-sig")
    title = next((l.lstrip("# ").strip() for l in text.splitlines() if l.startswith("#")), "iPhone 真机核对")
    device = next((l for l in text.splitlines() if l.startswith("设备")), "")
    items = [m.groups() for m in map(ITEM.match, text.splitlines()) if m]
    if not items:
        raise ValueError("no checklist rows found in source")
    prefilled = [i[0] for i in items if i[3] and FILLED.search(i[3])]
    if prefilled:
        raise ValueError(f"source already carries results for items {prefilled}; the tool never fills a result")
    return {"title": title, "device": device, "items": [{"n": int(n), "look": a, "standard": b} for n, a, b, _ in items]}


def render_checklist(spec, commit, build):
    rows = "".join(f'<tr><td class="n">{i["n"]}</td><td>{html.escape(i["look"])}</td><td>{html.escape(i["standard"])}</td>'
                   f'<td class="r">□ 通过　□ 不通过<br><span class="note">备注：</span></td></tr>' for i in spec["items"])
    return f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>{html.escape(spec['title'])}（作者本人填写）</title>
<style>@page{{size:A4;margin:10mm}}body{{font:12px/1.5 "Microsoft YaHei",sans-serif;color:#222;margin:0}}h1{{font-size:16px;margin:0 0 4px}}
p{{margin:2px 0}}table{{border-collapse:collapse;width:100%;margin-top:6px}}td,th{{border:1px solid #888;padding:4px 6px;vertical-align:top}}
td.n{{width:20px;text-align:center}}td.r{{width:120px;white-space:nowrap}}.note{{color:#666}}.sig{{margin-top:8px}}</style>
<h1>{html.escape(spec['title'])}</h1>
<p>{html.escape(spec['device'])}</p>
<p>被测构建 SHA-256：<b data-build>{html.escape(build)}</b>　提交：<b data-commit>{html.escape(commit)}</b></p>
<p><b>合并前须由作者本人在真 iPhone 上逐项执行并亲手勾选；生成器与工人不会、也不得代填「通过」。</b></p>
<table><tr><th>#</th><th>看什么</th><th>通过标准</th><th>结果（作者填）</th></tr>{rows}</table>
<p class="sig">作者：__________　日期：__________　机型 / iOS：__________　有任何一条不过：截图 + 写编号，发给协调者。</p></html>
"""


def verify_checklist(html_text, source):
    spec = parse_checklist(source)
    problems = []
    body = re.sub(r"<style.*?</style>", "", html_text, flags=re.S)
    for item in spec["items"]:
        if html.escape(item["look"]) not in body or html.escape(item["standard"]) not in body:
            problems.append(f"item {item['n']} missing from the page")
    cells = re.findall(r'<td class="r">(.*?)</td>', body, flags=re.S)
    if len(cells) != len(spec["items"]):
        problems.append(f"{len(cells)} result cells for {len(spec['items'])} items")
    for n, cell in enumerate(cells, 1):
        plain = re.sub(r"<[^>]+>", "", cell)
        if re.sub(r"□ 通过\s*□ 不通过\s*备注：", "", plain).strip():
            problems.append(f"result cell {n} is not blank")
    if "☑" in body or "✔" in body or "✅" in body:
        problems.append("a tick mark is present")
    if "作者本人" not in body:
        problems.append("author-executes line missing")
    for tag in ("data-build", "data-commit"):
        m = re.search(rf"<b {tag}>(.*?)</b>", body)
        if not m or not m.group(1).strip() or scan_text(m.group(1)):
            problems.append(f"{tag} is empty or a placeholder")
    return problems


def pdf_pages(html_path):
    from playwright.sync_api import sync_playwright
    rig.env()
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(Path(html_path).resolve().as_uri())
        data = page.pdf(prefer_css_page_size=True)
        browser.close()
    return len(re.findall(rb"/Type\s*/Page\b", data))


def run_c7(source, out, commit, build, check_pages=True):
    spec = parse_checklist(source)
    folder = rig.out_root(Path(out).parent)
    folder.mkdir(parents=True, exist_ok=True)
    target = Path(out)
    if target.exists():
        raise SystemExit(f"{target} already exists; pass a new file name (history is kept)")
    target.write_text(render_checklist(spec, commit, build), "utf-8")
    problems = verify_checklist(target.read_text("utf-8"), source)
    pages = pdf_pages(target) if check_pages else None
    if pages is not None and pages != 1:
        problems.append(f"prints on {pages} pages, expected 1")
    return {"check": "c7", "file": str(target), "items": len(spec["items"]), "pages": pages, "problems": problems,
            "verdict": "FAIL" if problems else "PASS"}


def selftest_c7():
    src_text = "# T 真机核对\n\n设备：任一 iPhone\n\n| # | 看什么 | 通过标准 | 结果 |\n|---|---|---|---|\n| 1 | 打开 | 白底 | |\n| 2 | 横屏 | 对开 | |\n"
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp, "src.md")
        src.write_text(src_text, "utf-8")
        spec = parse_checklist(src)
        page = render_checklist(spec, "abc1234", "f" * 64)
        rows.append({"case": "generated page verifies and is blank", "expect": [], "got": verify_checklist(page, src)})
        for name, bad in (("pre-ticked result", page.replace("□ 通过", "☑ 通过", 1)),
                          ("a result written in", page.replace("备注：</span>", "备注：</span>通过", 1)),
                          ("placeholder commit", page.replace("abc1234", "〔COMMIT〕")),
                          ("item dropped", page.replace("对开", "x"))):
            rows.append({"case": name, "expect": "problems", "got": "problems" if verify_checklist(bad, src) else []})
        filled = Path(tmp, "filled.md")
        filled.write_text(src_text.replace("| 白底 | |", "| 白底 | 通过 |"), "utf-8")
        try:
            parse_checklist(filled)
            rows.append({"case": "source with a filled result is refused", "expect": "ValueError", "got": "accepted"})
        except ValueError:
            rows.append({"case": "source with a filled result is refused", "expect": "ValueError", "got": "ValueError"})
        rows.append({"case": "prints on exactly one page", "expect": 1, "got": pdf_pages(_write(Path(tmp, "p.html"), page))})
    return rows


def _write(path, text):
    path.write_text(text, "utf-8")
    return path


# ---------------------------------------------------------------- C5 output paths ------------------------------------
WRITE_BINDINGS = [re.compile(r"^\s*(?:OUT|RIG)\w*\s*=.*(?:交付/V18_视觉验收|EVIDENCE\s*/)"),
                  re.compile(r"default\s*=\s*(?:OUT|RIG)"), re.compile(r"\.out\s*or\s*.*交付/V18_视觉验收"), re.compile(r"\.out\s*or\s+OUT")]
CAPTURE = ("v18_hud_shots.py", "v18_c4_focus.py", "v18_b780_probe.py", "v18_first_screen_matrix.py", "v18_stress.py",
           "v18_fault_inject.py", "v18_collect_19_4a.py", "v18_perf_gate.py", "v18_read_touch.py")


def scan_capture_scripts(folder):
    """A capture script must not bind its output root (OUT / RIG, a --out default) to a stage folder under 交付/V18_视觉验收.
    Reading a sealed stage's results is fine and not flagged."""
    hits = []
    for name in CAPTURE:
        path = Path(folder) / name
        if not path.is_file():
            hits.append({"file": name, "line": 0, "why": "capture script missing from scan folder"})
            continue
        for n, line in enumerate(path.read_text("utf-8").splitlines(), 1):
            code = line.split("  #")[0]
            if any(rx.search(code) for rx in WRITE_BINDINGS):
                hits.append({"file": name, "line": n, "why": "output root bound to a stage folder", "text": line.strip()[:110]})
    return hits


def live_c5(out):
    """Run a real capture script (the HUD one writes both a report and screenshots) into a fresh --out and prove where the
    files landed, that missing/sealed destinations are refused, and that no tracked evidence file changed."""
    target = Path(out)
    before = subprocess.run(["git", "status", "--porcelain", "--", "交付"], cwd=ROOT, capture_output=True, text=True).stdout
    script = TOOLS / "v18_hud_shots.py"
    refused_missing = subprocess.run([sys.executable, str(script)], capture_output=True, text=True, cwd=ROOT).returncode != 0
    sealed = rig.EVIDENCE / "19.4b" / "c5-probe"
    refused_sealed = subprocess.run([sys.executable, str(script), "--out", str(sealed)], capture_output=True, text=True, cwd=ROOT).returncode != 0
    run = subprocess.run([sys.executable, str(script), "--out", str(target)], capture_output=True, text=True, cwd=ROOT, encoding="utf-8", errors="replace")
    report = target / "metrics/hud.json"
    shots = sorted((target / "screenshots/hud").glob("*.webp")) if (target / "screenshots/hud").is_dir() else []
    after = subprocess.run(["git", "status", "--porcelain", "--", "交付"], cwd=ROOT, capture_output=True, text=True).stdout
    return {"refusedWithoutOut": refused_missing, "refusedSealedStage": refused_sealed and not sealed.exists(), "scriptExit": run.returncode,
            "reportWritten": str(report) if report.is_file() else None, "screenshotsWritten": [s.name for s in shots],
            "historyUntouched": before == after and not sealed.exists()}


def run_c5(scan_dir, live):
    hits = scan_capture_scripts(scan_dir)
    result = {"check": "c5", "scanned": list(CAPTURE), "scanFolder": str(scan_dir), "hits": hits}
    ok = not hits
    if live:
        result["live"] = l = live_c5(live)
        ok = ok and l["refusedWithoutOut"] and l["refusedSealedStage"] and l["reportWritten"] and l["screenshotsWritten"] and l["historyUntouched"]
    result["verdict"] = "PASS" if ok else "FAIL"
    return result


def before_scripts(rev, tmp):
    """The capture scripts as they stood at `rev`, for the before/after column."""
    for name in CAPTURE:
        blob = subprocess.run(["git", "show", f"{rev}:tools/{name}"], cwd=ROOT, capture_output=True)
        if blob.returncode == 0:
            (Path(tmp) / name).write_bytes(blob.stdout)


def selftest_c5():
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        before_scripts("b0a69eccb8c906e94a156fc8484997d565f8f761", tmp)
        old = scan_capture_scripts(tmp)
        rows.append({"case": "scripts as of b0a69ec (bad)", "expect": "hits", "got": "hits" if old else "clean", "hitCount": len(old), "files": sorted({h["file"] for h in old})})
    new = scan_capture_scripts(TOOLS)
    rows.append({"case": "scripts now (good)", "expect": "clean", "got": "clean" if not new else "hits", "hits": new[:3]})
    for label, probe in (("sealed 19.4b folder", rig.EVIDENCE / "19.4b" / "x"), ("sealed 19.4a folder", rig.EVIDENCE / "19.4a" / "metrics")):
        try:
            rig.out_root(probe)
            rows.append({"case": f"out_root refuses {label}", "expect": "SystemExit", "got": "accepted"})
        except SystemExit:
            rows.append({"case": f"out_root refuses {label}", "expect": "SystemExit", "got": "SystemExit"})
    try:
        rig.out_root(None)
        rows.append({"case": "out_root refuses no --out", "expect": "SystemExit", "got": "accepted"})
    except SystemExit:
        rows.append({"case": "out_root refuses no --out", "expect": "SystemExit", "got": "SystemExit"})
    ok_path = rig.out_root(Path(tempfile.gettempdir()) / "c5-ok")
    rows.append({"case": "out_root accepts a fresh folder", "expect": "accepted", "got": "accepted" if ok_path else "refused"})
    return rows


# ---------------------------------------------------------------- C3 HUD ---------------------------------------------
async def probe_hud(browser, url, path):
    """On any page with a `[data-v18-hud]` overlay: after >1 s of idleness the rAF/s reading is 0, and a final pagehide
    (host dispose) removes the element and leaves no live 500 ms timer. Reuses v18_hud_shots' timer counter."""
    import v18_hud_shots as hud
    ctx = await browser.new_context(viewport={"width": 1440, "height": 900}, service_workers="block")
    page = await ctx.new_page()
    await page.add_init_script(hud.TIMERS)
    await page.goto(f"{url}{path}", wait_until="load")
    await page.wait_for_selector("[data-v18-hud]", state="attached", timeout=20000)
    await page.wait_for_timeout(2500)  # settle: whatever the page was drawing is over
    first = await page.evaluate("document.querySelector('[data-v18-hud]').textContent")
    await page.wait_for_timeout(1700)  # idle for more than 1 s (+ one 500 ms HUD tick)
    idle = await page.evaluate("document.querySelector('[data-v18-hud]')?.textContent")
    before = await page.evaluate(hud.LIVE_TIMERS)
    await page.evaluate(hud.PAGEHIDE)
    await page.wait_for_timeout(1200)
    row = {"idleText": idle, "textAfterSettle": first, "rafZeroWhenIdle": bool(re.search(r"rAF/s\s+0(?!\.?\d)", idle or "")),
           "liveTimersBefore": before, "liveTimersAfter": await page.evaluate(hud.LIVE_TIMERS),
           "elementAfterDispose": await page.evaluate("!!document.querySelector('[data-v18-hud]')")}
    row["disposed"] = before >= 1 and row["liveTimersAfter"] == 0 and row["elementAfterDispose"] is False
    await ctx.close()
    return row


def judge_c3(rows):
    problems = []
    if not rows:
        problems.append("no rows measured")
    for r in rows:
        tag = r.get("tag", "?")
        if r.get("rafZeroWhenIdle") is not True:
            problems.append(f"{tag}: rAF/s did not read 0 after >1 s idle ({r.get('idleText')!r})")
        if r.get("disposed") is not True:
            problems.append(f"{tag}: HUD not cleaned on dispose (timers {r.get('liveTimersBefore')}->{r.get('liveTimersAfter')}, element {r.get('elementAfterDispose')})")
    return problems


async def _c3_run(url, path, engines=("chromium",)):
    from playwright.async_api import async_playwright
    rig.env()
    rows = []
    async with async_playwright() as p:
        browser = await rig.launch(p)
        rows.append({"tag": "hud", **await probe_hud(browser, url, path)})
        await browser.close()
    return rows


HUD_FIXTURE = """<!doctype html><meta charset=utf-8><body><script>
const bad = location.search.includes('bad');
const el = document.createElement('div'); el.setAttribute('data-v18-hud', ''); document.body.append(el);
let frames = 0, last = performance.now(), live = true;
function loop() {{ frames++; if (live || bad) requestAnimationFrame(loop); }}  // good: stops drawing; bad: spins forever
requestAnimationFrame(loop); setTimeout(() => {{ live = false; }}, 800);
const tick = setInterval(() => {{ const now = performance.now(); const fps = bad ? 60 : Math.round(frames * 1000 / (now - last)); el.textContent = 'rAF/s ' + fps; frames = 0; last = now; }}, 500);
addEventListener('pagehide', () => {{ if (!bad) {{ clearInterval(tick); el.remove(); }} }});
</script>"""


def selftest_c3():
    rows = []
    with serve({"/": HUD_FIXTURE.format()}) as (base, _):
        for name, query, expect in (("fixture HUD: idles to 0 and disposes", "?good", "PASS"), ("fixture HUD: spins and leaks (bad)", "?bad", "FAIL")):
            got = run_async(_c3_run(base + "/", query))
            rows.append({"case": name, "expect": expect, "got": "FAIL" if judge_c3(got) else "PASS", "problems": judge_c3(got)[:2]})
    return rows


# ---------------------------------------------------------------- C1 / C4 / C8 browser fixtures ----------------------
TOUCH_PAGE = """<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width">
<style>body{margin:0}.v18-magazine{height:100vh;overflow:auto}a{display:inline-block;min-width:60px;min-height:48px}
.v18-spread{display:contents}%s%s</style>
<div class=v18-magazine><a id=go href="#/study" data-read-route=study>书房</a><a id=dead href="#/dead">死链</a>
<div class=v18-spread><div class=v18-page-left>L</div><div class=v18-page-right>R</div></div></div>%s
<script>addEventListener('click', e => { const a = e.target.closest('a'); if (!a) return;
  if (a.id === 'dead') { e.preventDefault(); return; } setTimeout(() => a.focus(), 0); });</script>"""
ROTATE_GOOD = "@media (orientation:landscape){.v18-spread{display:grid;grid-template-columns:1fr 1fr}}"
COVER = "<div style='position:fixed;inset:0;background:#0000'></div>"


def touch_fixture(rotate=True, cover=False, hits=None):
    return TOUCH_PAGE % (ROTATE_GOOD if rotate else "", "", COVER if cover else "")


async def _c1_selftest_case(base, kind):
    from playwright.async_api import async_playwright
    out = {}
    async with async_playwright() as p:
        for engine in ("webkit", "chromium"):
            browser = await getattr(p, engine).launch()
            context = await rt.phone_context(p, browser, 390, 844)
            page = await context.new_page()
            page.set_default_timeout(4000)
            try:
                await page.goto(f"{base}/?v18=1&debug=1#/magazine")
                if kind == "rotate":
                    await rt.check_rotation(page, base, "", 390, 844)
                elif kind == "tap":
                    await rt.tap_route(page, page.locator("#go"), f"{base}/?v18=1&debug=1#/study", focus="#go")
                elif kind == "dead-route":
                    await rt.tap_route(page, page.locator("#dead"), f"{base}/?v18=1&debug=1#/study")
                out[engine] = "PASS"
            except Exception as error:
                out[engine] = "FAIL: " + str(error).splitlines()[0][:100]
            await context.close()
            await browser.close()
    return out


def selftest_c1():
    rows = []
    cases = [("tap hits target, route and focus right (good)", dict(), "tap", "PASS"),
             ("target obscured by an overlay (bad)", dict(cover=True), "tap", "FAIL"),
             ("tap leaves the route unchanged (bad)", dict(), "dead-route", "FAIL"),
             ("rotation flips contents -> grid (good)", dict(), "rotate", "PASS"),
             ("rotation leaves the phone layout (bad)", dict(rotate=False), "rotate", "FAIL")]
    for name, opts, kind, expect in cases:
        with serve({"/": touch_fixture(**opts)}) as (base, _):
            got = run_async(_c1_selftest_case(base, kind))
        agree = all((v == "PASS") == (expect == "PASS") for v in got.values())
        rows.append({"case": name, "expect": expect, "got": got, "ok": agree})
    return rows


def judge_matrix(rows, checks=rt.CHECKS):
    problems, engines, grades = [], {r["engine"] for r in rows}, {r["grade"] for r in rows}
    for e in ("webkit", "chromium"):
        if e not in engines:
            problems.append(f"engine {e} missing")
    for g in ("default", "read"):
        if g not in grades:
            problems.append(f"grade {g} missing")
    if len({tuple(r["viewport"]) for r in rows}) < len(rt.SIZES):
        problems.append("a phone viewport is missing")
    for r in rows:
        for k in checks:
            if r.get(k) != "PASS":
                problems.append(f"{r['engine']}/{r['grade']}/{r['viewport']}: {k}: {str(r.get(k))[:100]}")
    return problems


# C8 / C4 fixtures: a tiny single-page "site" with the selectors read_touch expects --------------------------------------
SITE_PAGE = """<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><title>fx</title>
<style>body{margin:0}.v18-magazine{height:100vh;overflow:auto}button{min-height:48px;min-width:80px}.realm-page{height:100vh}
.realm-menu{padding:10px}.realm-stage{height:60vh;position:relative}.realm-poster{position:absolute;inset:0;opacity:1;background:#cba}#v18-fault-title{font-size:20px}</style>
<div id=app></div>
<script>
const RETRY = %(retry)s, BACK = %(back)s;  // 'page' = a full page load, 'hash' = only the hash changes (the old defect)
const app = document.getElementById('app');
function route() {
  const grade = new URLSearchParams(location.search).get('grade');
  if (location.hash === '#/study') {
    if (window.__frozen) return;               // defect: hash changed, nothing re-rendered
    if (RETRY === 'fail-visible' && grade === 'lite') { app.innerHTML = '<div class=realm-page data-realm=study data-interface=READ_2D><h1 id=v18-fault-title>3D 暂时打不开，已为你保留纸本</h1></div>'; return; }
    app.innerHTML = '<div class=realm-page data-realm=study data-interface=READ_2D><div class=realm-menu><h1>书房</h1><nav><button data-focus-key=study>书房</button><button data-focus-key=conservatory>花房</button></nav></div><div class=realm-stage><div class=realm-poster data-decoded></div></div></div>';
  } else {
    app.innerHTML = '<div class=v18-magazine><h1 id=v18-mag-title tabindex=-1>随意走走</h1><button id=back>返回房间</button><button id=retry>重试 3D</button></div>';
    document.getElementById('v18-mag-title').focus();
    document.getElementById('back').onclick = () => {
      if (BACK === 'hash') { window.__frozen = true; location.hash = '#/study'; }
      else if (history.state?.v18Origin) history.back(); else { location.href = location.pathname + location.search + '#/study'; location.reload(); }
    };
    document.getElementById('retry').onclick = () => { if (RETRY === 'hash') { window.__frozen = true; location.hash = '#/study'; }
      else location.href = location.pathname + '?v18=1&debug=1&grade=lite#/study'; };
  }
}
addEventListener('hashchange', route); route();
</script>"""


def site_fixture(back="page", retry="fail-visible"):
    return SITE_PAGE % {"back": json.dumps(back), "retry": json.dumps(retry)}


async def _c8_cases(base, engine, grade_suffix, timeout):
    from playwright.async_api import async_playwright
    res = {}
    async with async_playwright() as p:
        browser = await getattr(p, engine).launch()
        for name in ("back", "retry"):
            context = await rt.phone_context(p, browser, 390, 844)
            page = await context.new_page()
            page.set_default_timeout(timeout)
            try:
                if name == "back":
                    await rt.check_cold_return(page, base, grade_suffix, None)
                    res[name] = "PASS"
                else:
                    res[name] = "PASS: " + str(await rt.check_retry(page, base, grade_suffix, None, timeout=timeout))
            except Exception as error:
                res[name] = "FAIL: " + str(error).splitlines()[0][:110]
            await context.close()
        await browser.close()
    return res


def selftest_c8():
    rows = []
    cases = [("Back + Retry reach a real endpoint (good, fixture)", dict(), {"back": "PASS", "retry": "PASS"}),
             ("Back changes only the hash (bad, the old defect shape)", dict(back="hash"), {"back": "FAIL", "retry": "PASS"}),
             ("Retry changes only the hash, silent (bad)", dict(retry="hash"), {"back": "PASS", "retry": "FAIL"})]
    for name, opts, expect in cases:
        with serve({"/": site_fixture(**opts)}) as (base, _):
            got = run_async(_c8_cases(base, "chromium", "", 5000))
        ok = all(got[k].startswith(expect[k]) for k in expect)
        rows.append({"case": name, "expect": expect, "got": got, "ok": ok})
    return rows


# C4: first round and rerun are separate records -------------------------------------------------------------------
def classify_rounds(first, rerun):
    """first / rerun: {cell: error-or-None}. A cell failing first and passing on rerun is `flaky` (ledger only, no rework
    this round); failing both is `hard`. The first-round record is never overwritten by the rerun."""
    flaky, hard = [], []
    for cell, error in first.items():
        if error is None:
            continue
        again = (rerun or {}).get(cell, "not rerun")
        (flaky if again is None else hard).append({"cell": cell, "first": error, "rerun": again})
    return {"firstRound": dict(first), "rerun": dict(rerun or {}), "flaky": flaky, "hard": hard,
            "verdict": "FAIL" if hard else "PASS", "ledgerOnly": bool(flaky) and not hard}


async def c4_round(url, engine, sizes, grades, fn):
    from playwright.async_api import async_playwright
    out = {}
    async with async_playwright() as p:
        browser = await getattr(p, engine).launch()
        for suffix in grades:
            for w, h in sizes:
                cell = f"{engine}/{'read' if suffix else 'default'}/{w}x{h}"
                context = await rt.phone_context(p, browser, w, h)
                page = await context.new_page()
                page.set_default_timeout(5000)
                try:
                    await fn(page, url, suffix)
                    out[cell] = None
                except Exception as error:
                    out[cell] = str(error).splitlines()[0][:140]
                await context.close()
        await browser.close()
    return out


def c4_run(url, engine="webkit", sizes=rt.SIZES, grades=("", "&grade=read"), fn=None):
    fn = fn or rt.check_navigation
    first = run_async(c4_round(url, engine, sizes, grades, fn))
    failed = {c for c, e in first.items() if e}
    rerun = {}
    if failed:  # rerun only what failed, in fresh contexts; recorded apart
        again = run_async(c4_round(url, engine, [tuple(map(int, c.split("/")[2].split("x"))) for c in failed], grades, fn))
        rerun = {c: e for c, e in again.items() if c in failed}
    return {"check": "c4", "engine": engine, "url": url, **classify_rounds(first, rerun)}


async def _tap_once(page, url, suffix):
    await page.goto(f"{url}/?v18=1&debug=1{suffix}#/magazine")
    await rt.touch(page, page.locator("#go"))


def selftest_c4():
    rows = []
    unit = [("pass first time", {"a": None}, {}, "PASS", [], []),
            ("fails first, passes rerun (flaky, kept apart)", {"a": "obscured"}, {"a": None}, "PASS", ["a"], []),
            ("fails first and rerun (hard)", {"a": "obscured"}, {"a": "obscured"}, "FAIL", [], ["a"]),
            ("failed but never rerun", {"a": "obscured"}, {}, "FAIL", [], ["a"])]
    for name, first, rerun, verdict, flaky, hard in unit:
        got = classify_rounds(first, rerun)
        rows.append({"case": "unit: " + name, "expect": [verdict, flaky, hard], "got": [got["verdict"], [f["cell"] for f in got["flaky"]], [h["cell"] for h in got["hard"]]],
                     "firstRoundKept": got["firstRound"] == first})
    # live, WebKit: page that covers the target on its first load only (simulated first-tap miss) vs always (hard)
    cover_first = lambda n: touch_fixture(cover=(n == 1))
    for name, files, expect in (("live WebKit fixture: first-load miss then ok", {"/": cover_first}, "flaky"),
                                ("live WebKit fixture: obscured on every load", {"/": touch_fixture(cover=True)}, "hard"),
                                ("live WebKit fixture: always fine", {"/": touch_fixture()}, "clean")):
        with serve(files) as (base, hits):
            r = c4_run(base, "webkit", sizes=[(390, 844)], grades=("",), fn=_tap_once)
        kind = "hard" if r["hard"] else "flaky" if r["flaky"] else "clean"
        rows.append({"case": name, "expect": expect, "got": kind, "firstRound": r["firstRound"], "rerun": r["rerun"]})
    return rows


# ---------------------------------------------------------------- run commands ---------------------------------------
def run_c1(url, out):
    rows = run_async(rt.run_matrix(url, ("webkit", "chromium"), on_row=lambda s, **k: None))
    problems = judge_matrix(rows)
    doc = {"check": "c1", "url": url, "rows": rows, "problems": problems, "verdict": "FAIL" if problems else "PASS",
           "covers": "real touch tap on four room entries (hit, route, focus, Back) + three iPhone viewports rotated w/h"}
    write_report(out, "c1-touch-rotation.json", doc)
    return doc


def run_c3(url, out, path="?v18=1&debug=hud&grade=lite#/study"):
    rows = run_async(_c3_run(url + "/" if not url.endswith("/") else url, path))
    problems = judge_c3(rows)
    doc = {"check": "c3", "rows": rows, "problems": problems, "verdict": "FAIL" if problems else "PASS"}
    write_report(out, "c3-hud.json", doc)
    return doc


def run_c4(url, out):
    doc = c4_run(url)
    write_report(out, "c4-webkit-stability.json", doc)
    return doc


def run_c8(url, out):
    rows = []
    for engine in ("webkit", "chromium"):
        for grade in ("", "&grade=read"):
            got = run_async(_c8_cases(url, engine, grade, 6500))
            rows.append({"engine": engine, "grade": "read" if grade else "default", **got})
    # 20.1-pre: placeholder buttons (C12) and 返回内容索引 (C13) reach their real destinations, on the candidate itself
    rows += run_async(_c8_20_1pre(url))
    # degraded page: WebGL refused, cold magazine still has a visible Back and Retry that end somewhere real
    rows += run_async(_c8_degraded(url))
    problems = [f"{r['engine']}/{r['grade']}: {k}: {r[k]}" for r in rows for k in ("back", "retry", "placeholder", "contentBack") if k in r and not str(r.get(k, "")).startswith("PASS")]
    doc = {"check": "c8", "url": url, "rows": rows, "problems": problems, "verdict": "FAIL" if problems else "PASS"}
    write_report(out, "c8-return-endpoints.json", doc)
    return doc


async def _c8_20_1pre(url):
    from playwright.async_api import async_playwright
    rows = []
    async with async_playwright() as p:
        for engine in ("webkit", "chromium"):
            browser = await getattr(p, engine).launch()
            for grade in ("", "&grade=read"):
                row = {"engine": engine, "grade": "read" if grade else "default"}
                for key, fn in (("placeholder", rt.check_placeholder_exits), ("contentBack", rt.check_content_back)):
                    context = await rt.phone_context(p, browser, 390, 844)
                    page = await context.new_page()
                    page.set_default_timeout(6500)
                    try:
                        await fn(page, url, grade)
                        row[key] = "PASS"
                    except Exception as error:
                        row[key] = "FAIL: " + str(error).splitlines()[0][:140]
                    await context.close()
                rows.append(row)
            await browser.close()
    return rows


async def _c8_degraded(url):
    from playwright.async_api import async_playwright
    rows = []
    async with async_playwright() as p:
        browser = await rig.launch(p)
        for name in ("back", "retry"):
            context = await rt.phone_context(p, browser, 390, 844)
            page = await context.new_page()
            page.set_default_timeout(6500)
            await page.add_init_script(fault.NO_WEBGL)
            row = {"engine": "chromium", "grade": "no-webgl"}
            try:
                if name == "back":
                    await rt.check_cold_return(page, url, "", None)
                    row["back"] = "PASS"
                else:
                    row["retry"] = "PASS: " + str(await rt.check_retry(page, url, "", None, timeout=20000))
            except Exception as error:
                row[name] = "FAIL: " + str(error).splitlines()[0][:110]
            rows.append(row)
            await context.close()
        await browser.close()
    merged = {"engine": "chromium", "grade": "no-webgl", "back": rows[0].get("back"), "retry": rows[1].get("retry")}
    return [merged]


SELFTESTS = {"c1": selftest_c1, "c2": selftest_c2, "c3": selftest_c3, "c4": selftest_c4, "c5": selftest_c5,
             "c6": selftest_c6, "c7": selftest_c7, "c8": selftest_c8, "c9": selftest_c9}
CHECK_TIERS = {
    "快检": ("c6", "c9", "c5"),
    "中检": ("c1", "c8", "c2", "c3", "c11"),
    "全检": ("c4", "c7"),
}
CHECKS = tuple(check for group in CHECK_TIERS.values() for check in group)
TIER_HELP = "\n".join(f"{tier}  {', '.join(group).upper()}" for tier, group in CHECK_TIERS.items())
BOUNDARY = {"c1": "loopback fixture pages, real WebKit + Chromium touch; not a historical build, not a real iPhone",
            "c2": "synthetic rows built from the real row schema; plus recorded real runs scored by `run c2`",
            "c3": "loopback fixture HUD (good/bad); the real app is covered by `run c3` and v18_hud_shots.py",
            "c4": "loopback fixture simulating a first-load tap miss in real WebKit; not a real flaky Safari sample",
            "c5": "scripts at b0a69ec vs now (static) + real path refusal; live write test via `run c5 --live`",
            "c6": "text/JSON fixtures", "c7": "generated page re-parsed and printed to PDF in Chromium (page count)",
            "c8": "loopback fixture site mimicking the real selectors; not the historical 0808028 build",
            "c9": "temporary dist folders and loopback servers"}


def judge_selftest(rows):
    bad = []
    for r in rows:
        if "ok" in r:
            if not r["ok"]:
                bad.append(r["case"])
        elif r["expect"] != r["got"]:
            bad.append(r["case"])
        elif r.get("firstRoundKept") is False:
            bad.append(r["case"])
    return bad


def run_quick(args):
    files = list(dict.fromkeys([args.receipt, *args.files]))
    placeholders, c6_exit = run_c6(files)
    try:
        receipt = check_receipt(args.receipt, args.dist, args.url)
    except (OSError, UnicodeError) as error:
        receipt = {"verdict": "FAIL", "problems": [str(error)]}
    paths = run_c5(TOOLS, None)
    for check, result in zip(CHECK_TIERS["快检"], (placeholders, receipt, paths)):
        print(f"{check.upper()} {result['verdict']}")
        for detail in result.get("problems", []) + result.get("hits", []):
            print(" ", detail)
    if receipt["verdict"] != "PASS" or paths["verdict"] != "PASS":
        return 1
    return c6_exit


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # the Windows console defaults to GBK (P-9)
    ap = argparse.ArgumentParser(description=__doc__, epilog=TIER_HELP,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="mode", required=True)
    st = sub.add_parser("selftest")
    st.add_argument("which", nargs="*", choices=list(SELFTESTS))
    st.add_argument("--out", type=Path)
    rn = sub.add_parser("run", epilog=TIER_HELP, formatter_class=argparse.RawDescriptionHelpFormatter)
    rn.add_argument("check", choices=CHECKS)
    rn.add_argument("files", nargs="*")
    rn.add_argument("--url")
    rn.add_argument("--out", type=Path)
    rn.add_argument("--console-only", action="store_true", help="c11 only: print results, write nothing")
    rn.add_argument("--stage")
    rn.add_argument("--record", type=Path)
    rn.add_argument("--scan", nargs="?", const=str(TOOLS), default=None)
    rn.add_argument("--live", type=Path)
    rn.add_argument("--source", type=Path)
    rn.add_argument("--verify", type=Path)
    rn.add_argument("--commit", default="")
    rn.add_argument("--build", default="")
    rn.add_argument("--receipt", type=Path)
    rn.add_argument("--dist", type=Path)
    quick = sub.add_parser("quick", help="快检 C6、C9、C5，只输出到控制台", description=TIER_HELP,
                           formatter_class=argparse.RawDescriptionHelpFormatter)
    quick.add_argument("files", nargs="*", type=Path, help="其他需扫描占位符的回执或 JSON")
    quick.add_argument("--receipt", required=True, type=Path, help="含构建 SHA-256 的预览回执，也会扫描占位符")
    quick.add_argument("--dist", required=True, type=Path, help="该预览所用的生产构建目录")
    quick.add_argument("--url", required=True, help="该生产预览的地址")
    a = ap.parse_args(argv)

    if a.mode == "quick":
        return run_quick(a)

    if a.mode == "selftest":
        names = a.which or list(SELFTESTS)
        report, failed = {}, []
        for name in names:
            rows = SELFTESTS[name]()
            bad = judge_selftest(rows)
            report[name] = {"boundary": BOUNDARY[name], "rows": rows, "uncaught": bad, "verdict": "FAIL" if bad else "PASS"}
            print(f"{name}: {'PASS' if not bad else 'FAIL ' + str(bad)}  ({BOUNDARY[name]})")
            failed += bad
        if a.out:
            write_report(a.out, "gate19-selftest.json", report)
        return 1 if failed else 0

    c = a.check
    need = lambda *names: [ap.error(f"run {c} needs --{n}") for n in names if getattr(a, n) is None]
    if c == "c6":
        if not a.files:
            ap.error("run c6 needs FILE...")
        doc, code = run_c6(a.files)
        if a.out:
            write_report(a.out, "c6-placeholders.json", doc)
        return code
    if c == "c2":
        need("record", "stage")
        doc = strict_score(json.loads(a.record.read_text("utf-8")), a.stage)
        print(doc["verdict"], doc["summary"]["display"], *doc["problems"][:6], sep="\n  ")
        if a.out:
            write_report(a.out, "c2-strict.json", doc)
        return 0 if doc["verdict"] == "PASS" else 1
    if c == "c5":
        need("scan")
        doc = run_c5(a.scan, a.live)
        print(json.dumps(doc, ensure_ascii=False, indent=1)[:1500])
        if a.out:
            write_report(a.out, "c5-output-paths.json", doc)
        return 0 if doc["verdict"] == "PASS" else 1
    if c == "c7":
        need("source")
        if a.verify:
            problems = verify_checklist(a.verify.read_text("utf-8"), a.source)
            print("PASS" if not problems else problems)
            return 1 if problems else 0
        need("out")
        doc = run_c7(a.source, a.out, a.commit, a.build)
        print(json.dumps(doc, ensure_ascii=False))
        return 0 if doc["verdict"] == "PASS" else 1
    if c == "c9":
        need("receipt", "dist", "url")
        doc = check_receipt(a.receipt, a.dist, a.url)
        print(doc["verdict"], *doc["problems"], sep="\n  ")
        if a.out:
            write_report(a.out, "c9-preview-receipt.json", doc)
        return 0 if doc["verdict"] == "PASS" else 1
    if c == "c11":
        from v18_read_contrast import main as contrast_main

        need("url")
        return run_async(contrast_main(["--url", a.url] + (["--console-only"] if a.console_only else ["--out", str(a.out)])))
    need("url", "out")
    doc = {"c1": run_c1, "c3": run_c3, "c4": run_c4, "c8": run_c8}[c](a.url.rstrip("/"), a.out)
    print(doc["verdict"], *doc.get("problems", []), sep="\n  ")
    return 0 if doc["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
