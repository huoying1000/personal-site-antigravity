"""Fixtures for document lint, machine thresholds, and deterministic boards."""
import json
import os
import re
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools import v18_board as board
from tools import v18_doc_lint as doc
from tools import v18_gate_check as gate


class DocumentLintTests(unittest.TestCase):
    def setUp(self):
        self.directory = TemporaryDirectory(dir=os.environ.get("TEMP"))
        self.addCleanup(self.directory.cleanup)
        root = Path(self.directory.name)
        (root / "site").mkdir()
        (root / "site/current.js").touch()
        self.exists = lambda path: (root / path).is_file()
        self.clauses = doc.sections(
            "## 第 5 章 · 磁盘\n### 5.1 环境\n上限 50 MB。\n"
            "### 5.3 预算\n上限 60 MB。\n| INV-01 | 严格核对 160 份文件 | 守卫 |\n"
        )

    def issues(self, content, **flags):
        return doc.lint(content, "fixture.md", self.clauses, self.exists, **flags)[0]

    def test_existing_path_and_inline_override(self):
        self.assertFalse(self.issues("`site/current.js`（现有）"))
        self.assertFalse(self.issues("`site/display.js`（现有 `site/current.js`）"))
        issue, = self.issues("`site/current.js`（现有 `site/missing.js`）")
        self.assertEqual((issue.code, issue.content), (1, "site/missing.js"))
        self.assertTrue(doc.lint("`site/current.js`（新建）", "fixture", self.clauses, self.exists)[1])

    def test_known_and_unknown_clauses(self):
        self.assertFalse(self.issues("据 §5、§5.1、INV-01。"))
        self.assertIn("G1", doc.sections("### 2.1 闸门 G1 · 首屏\n上限 12 MB"))
        self.assertFalse(self.issues("函数（现有 `galleryTime()`），状态（现有 `resetClock`）。"))
        issue, = self.issues("据 §5.2。")
        self.assertEqual((issue.code, issue.content), (2, "§5.2"))

    def test_measurements_bound_to_mentioned_sections(self):
        self.assertFalse(self.issues("§5.1 第 2 条 ≤50MB，§5.3 ≤60 MB。"))
        issue, = self.issues("据 §5.1，最多 60 MB。")
        self.assertEqual((issue.code, issue.content), (3, "60 MB"))
        self.assertFalse(self.issues("据 §5.1，原样例 60 MB（卷级）。"))
        self.assertFalse(self.issues("据 §5.1，制定 62 MB。", is_constitution=True))

    def test_placeholder_ignores_inline_only(self):
        self.assertFalse(self.issues("规则引用：`【待美术】`。"))
        issue, = self.issues("待填写【待美术】。")
        self.assertEqual(issue.code, 4)

    def test_threshold_owns_its_unit_and_clause(self):
        item = dict(key="disk", value=50, unit="MB", clause="§5.1")
        self.assertFalse(doc.lint_thresholds({"items":[item]}, "fixture.json", self.clauses))
        item["value"] = 60
        issue, = doc.lint_thresholds({"items":[item]}, "fixture.json", self.clauses)
        self.assertEqual(issue.code, 3)


class GateTests(unittest.TestCase):
    def test_every_operator_with_pass_and_fail(self):
        samples = [("eq", 1, 2), ("le", 1, 2), ("ge", 2, 0), ("lt", 0, 1), ("gt", 2, 1)]
        for op, passed, failed in samples:
            with self.subTest(op=op):
                item = dict(key="disk.bytes", op=op, value=1, clause="§5.1", fromStage="18.1a")
                self.assertEqual(gate.evaluate("18.1b", {"disk":{"bytes":passed}}, [item])[0][-1], "PASS")
                self.assertEqual(gate.evaluate("18.1b", {"disk":{"bytes":failed}}, [item])[0][-1], "FAIL")

    def test_stage_order_missing_measurements_and_units(self):
        item = dict(key="bytes", op="le", value=1, unit="MB", clause="§5.3", fromStage="18.2b")
        self.assertEqual(gate.evaluate("18.2a-r1", {}, [item])[0][-1], "N/A")
        self.assertEqual(gate.evaluate("18.2b", {}, [item])[0][-1], "FAIL（未测）")
        self.assertEqual(gate.evaluate("18.2b", {"bytes":None}, [item])[0][-1], "FAIL（未测）")
        self.assertEqual(gate.evaluate("18.10", {"bytes":1_000_000}, [item])[0][-1], "PASS")
        self.assertEqual(gate.evaluate("18.10", {"bytes":True}, [item])[0][-1], "FAIL（类型）")

    def test_c_drive_threshold_checks_absolute_change(self):
        item = dict(key="delta", op="le", value=50, unit="MB", clause="§5.1", fromStage="18.1a", absolute=True)
        self.assertEqual(gate.evaluate("18.1b", {"delta":-53_000_000}, [item])[0][-1], "FAIL")


class BoardTests(unittest.TestCase):
    def test_deterministic_and_check_detects_stale_board(self):
        with TemporaryDirectory(dir=os.environ.get("TEMP")) as directory:
            root = Path(directory)
            checkpoint, output = root / "checkpoint.json", root / "board.md"
            state = dict(volume="卷一", stage="18.1b", stageStatus="paused_model_switch",
                         branch="codex/v18-realms", codexModel="gpt-6.2-sol", codexEffort="medium",
                         lastCommit=None, relayCard="第一行\n第二行", gates={"passed":[],"pending":[]},
                         redlines={}, blockers=[], materials={}, schedule=dict(sessionsPerWeek=None,
                         sessionsUsed=1, minutesUsed=4, estimateWeeks=None))
            checkpoint.write_text(json.dumps({"v18":state}, ensure_ascii=False), encoding="utf8")
            args = ["--checkpoint", str(checkpoint), "--output", str(output)]
            self.assertEqual(board.main(args), 0)
            first = output.read_bytes()
            self.assertIn("```text\n第一行\n第二行\n```".encode(), first)
            self.assertEqual(board.main(args), 0)
            self.assertEqual(first, output.read_bytes())
            self.assertEqual(board.main([*args, "--check"]), 0)
            output.write_text("过期", encoding="utf8")
            self.assertEqual(board.main([*args, "--check"]), 1)
            self.assertEqual(output.read_text("utf8"), "过期")


class ConstitutionSchemaTests(unittest.TestCase):
    def test_exported_schemas_match_approved_constitution(self):
        root = Path(__file__).resolve().parents[2]
        ref = "origin/antigravity/redesign:交付/V18_总控与双AI自动化协作总宪法_A1.md"
        constitution = subprocess.check_output(["git", "show", ref], cwd=root).decode("utf8")
        approved = {}
        for block in re.findall(r"^```json\s*\n(.*?)^```", constitution, re.MULTILINE | re.DOTALL):
            if '"$id": "urn:liti-shouji:v18:' in block:
                shape = json.loads(block)
                approved[shape["$id"].rsplit(":", 1)[1]] = shape
        self.assertEqual(len(approved), 10)
        files = {p.name.removesuffix(".schema.json"): p for p in (root / "tools/pack-schemas").glob("*.schema.json")}
        missing = set(approved) - files.keys()
        self.assertIn(missing, (set(), {"postbox-config", "pack-manifest"}))
        self.assertFalse(files.keys() - approved.keys())
        for name, path in files.items():
            with self.subTest(schema=name):
                raw = path.read_bytes()
                self.assertNotIn(b"\r", raw)
                self.assertTrue(raw.endswith(b"\n") and not raw.endswith(b"\n\n"))
                value = json.loads(raw.decode("utf8"))
                self.assertEqual(value["$schema"], "https://json-schema.org/draft/2020-12/schema")
                self.assertEqual(value, approved[name])


if __name__ == "__main__":
    unittest.main()
