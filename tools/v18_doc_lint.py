"""Read-only lint of V18 plans against a pinned constitution and code ref."""
import argparse
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
CONSTITUTION = "origin/antigravity/redesign:交付/V18_总控与双AI自动化协作总宪法_A1.md"
CODE_REF = "origin/codex/v18-realms"
INLINE = re.compile(r"(?P<ticks>`+)(?P<content>[^`]+?)(?P=ticks)")
CLAUSE = re.compile(r"§\d+(?:\.\d+)?|(?<![\w-])(?:INV-0[1-8]|S-1\.[1-7]|U-\d+|G[1-5])(?![0-9A-Za-z])", re.ASCII)
HEADING = re.compile(r"^(#{1,6})\s+(?:(?:第\s*(\d+)\s*章)|§?(\d+(?:\.\d+)?))(?=[\s·（：:]|$)")
MEASURE = re.compile(r"(?<![\d.§])(-?\d+(?:\.\d+)?)\s*(MiB|kB|MB|GB|ms|px|fps|s|%|字|条|件|词|张|份)(?![A-Za-z0-9])")
PATH_MARK = re.compile(r"`([^`\n]+)`\s*[（(](现有|新建)(?:[：:]?\s*`([^`]+)`)?")
INNER_MARK = re.compile(r"[（(](现有|新建)[：:]?\s*`([^`]+)`")
LABELS = {1: "路径", 2: "条款", 3: "数值", 4: "占位"}


@dataclass(frozen=True)
class Issue:
    file: str
    line: int
    code: int
    content: str
    reason: str


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True)


def read_ref(ref):
    result = git("show", ref)
    if result.returncode:
        raise ValueError(f"无法读取 Git 对象 {ref}")
    return result.stdout.decode("utf-8-sig")


def sections(text):
    lines = text.splitlines()
    headings = []
    result = {}
    fenced = False
    for i, line in enumerate(lines):
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
            continue
        if fenced:
            continue
        found = HEADING.match(line)
        if found:
            headings.append((i, len(found[1]), "§" + (found[2] or found[3])))
        if line.lstrip().startswith("|"):
            first = line.split("|", 2)[1].strip().strip("*` ")
            key = CLAUSE.match(first)
            if key and not key[0].startswith("§"):
                result.setdefault(key[0], line.split("|", 2)[2])
    for index, (start, level, key) in enumerate(headings):
        end = next((idx for idx, depth, _ in headings[index + 1:] if depth <= level), len(lines))
        body = "\n".join(lines[start + 1:end])
        result[key] = body
        for gate in re.findall(r"闸门\s+(G[1-5])\b", lines[start]):
            result[gate] = body
    return result


def mentions(line):
    return set(CLAUSE.findall(line))


def measurements(line):
    ordinal_free = re.sub(r"第\s*\d+(?:\.\d+)?\s*[条步段档]", "", line)
    return {match.groups() for match in MEASURE.finditer(ordinal_free)}


def path_marks(line):
    pairs = [(mark, inside or outside) for outside, mark, inside in PATH_MARK.findall(line)]
    pairs.extend(INNER_MARK.findall(line))
    return dict.fromkeys((mark, path) for mark, path in pairs
                         if "/" in path or re.fullmatch(r"[\w.-]+\.[\w-]+", path))


def lint(text, filename, clauses, exists, *, is_constitution=False):
    issues, notes = [], []
    values = {key: measurements(body) for key, body in clauses.items()}
    for lineno, line in enumerate(text.splitlines(), 1):
        def issue(code, content, reason):
            issues.append(Issue(filename, lineno, code, content, reason))

        for mark, path in path_marks(line):
            if mark == "现有" and not exists(path):
                issue(1, path, "标为现有的路径在代码引用中不存在")
            elif mark == "新建" and exists(path):
                notes.append(f"{filename}:{lineno} [提醒] {path} 已存在")
        refs = mentions(line)
        for ref in sorted(refs - clauses.keys()):
            issue(2, ref, "宪法中没有对应标题或表格首列")
        if refs and "卷级" not in line and not is_constitution:
            supported = set().union(*(values[ref] for ref in refs if ref in values))
            for value, unit in sorted(measurements(line) - supported):
                issue(3, f"{value} {unit}", f"所引条款正文未找到该数值（{'、'.join(sorted(refs))}）")
        if "【待美术】" in INLINE.sub("", line):
            issue(4, "【待美术】", "仍有待填的美术占位")
    return issues, notes


def lint_thresholds(data, filename, clauses):
    issues = []
    for i, item in enumerate(data["items"], 1):
        clause = item["clause"]
        if clause.startswith("卷"):
            continue
        if clause not in clauses:
            issues.append(Issue(filename, i, 2, clause, "阈值引用的条款不存在"))
            continue
        # Unit-free expected output values are machine result tokens rather than measured quantities.
        unit = item.get("unit")
        if unit and (str(item["value"]), unit) not in measurements(clauses[clause]):
            issues.append(Issue(filename, i, 3, item["key"], f"{clause} 未找到 {item['value']} {unit}"))
    return issues


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("documents", nargs="*")
    parser.add_argument("--constitution-ref", default=CONSTITUTION)
    parser.add_argument("--code-ref", default=CODE_REF)
    parser.add_argument("--thresholds", type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    if not args.documents and not args.thresholds:
        parser.error("请提供文档或阈值表。")
    try:
        constitution = read_ref(args.constitution_ref)
        clauses = sections(constitution)
        cache = {}
        issues, notes = [], []

        def exists(path):
            if path not in cache:
                cache[path] = git("cat-file", "-e", f"{args.code_ref}:{path}").returncode == 0
            return cache[path]

        for name in args.documents:
            path = Path(name)
            doc = path.read_text("utf-8-sig") if path.is_file() else read_ref(name)
            found, warnings = lint(doc, name, clauses, exists, is_constitution=(doc.replace("\r\n", "\n") ==
                                                                            constitution.replace("\r\n", "\n")))
            issues.extend(found)
            notes.extend(warnings)
        if args.thresholds:
            data = json.loads(args.thresholds.read_text("utf8"))
            issues.extend(lint_thresholds(data, str(args.thresholds), clauses))
    except (OSError, ValueError, KeyError) as error:
        issues, notes = [Issue("输入", 0, 1, "读取失败", str(error))], []
    exit_code = min((i.code for i in issues), default=0)
    if args.json:
        print(json.dumps(dict(exit=exit_code, issues=[asdict(i) for i in issues], notes=notes), ensure_ascii=False))
    else:
        for i in issues:
            print(f"{i.file}:{i.line} [{LABELS[i.code]}] {i.content} — {i.reason}")
        for note in notes:
            print(note)
        if not issues:
            print("文档核对通过")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
