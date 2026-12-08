"""Gate 19 C1-C9: every check's counter-example must fail and its good example must pass.
Pure checks always run. The browser ones (C1, C3, C4, C8; real WebKit/Chromium on loopback fixtures) run only with
V18_BROWSER_TESTS=1, the same code path as `python tools/v18_gate19_checks.py selftest`."""
import os
import unittest

from tools import v18_gate19_checks as g

BROWSER = os.environ.get("V18_BROWSER_TESTS") == "1"


def uncaught(name):
    return g.judge_selftest(g.SELFTESTS[name]())


class PureChecks(unittest.TestCase):
    def test_c2_strict_scoring(self):
        self.assertEqual(uncaught("c2"), [])

    def test_c5_output_paths(self):
        self.assertEqual(uncaught("c5"), [])

    def test_c6_placeholders_and_exit_codes(self):
        self.assertEqual(uncaught("c6"), [])

    def test_c7_blank_one_page_checklist(self):
        self.assertEqual(uncaught("c7"), [])

    def test_c9_preview_receipt_hash(self):
        self.assertEqual(uncaught("c9"), [])

    def test_c4_rounds_are_classified_and_kept_apart(self):
        first = {"a": "miss", "b": None, "c": "miss"}
        got = g.classify_rounds(first, {"a": None, "c": "miss"})
        self.assertEqual([f["cell"] for f in got["flaky"]], ["a"])
        self.assertEqual([h["cell"] for h in got["hard"]], ["c"])
        self.assertEqual(got["firstRound"], first, "the rerun must not overwrite the first round")
        self.assertTrue(g.classify_rounds({"a": "miss"}, {"a": None})["ledgerOnly"])


@unittest.skipUnless(BROWSER, "set V18_BROWSER_TESTS=1 for the real-browser fixtures")
class BrowserChecks(unittest.TestCase):
    def test_c1_touch_and_rotation(self):
        self.assertEqual(uncaught("c1"), [])

    def test_c3_hud_idle_and_dispose(self):
        self.assertEqual(uncaught("c3"), [])

    def test_c4_webkit_first_round_and_rerun(self):
        self.assertEqual(uncaught("c4"), [])

    def test_c8_back_and_retry_endpoints(self):
        self.assertEqual(uncaught("c8"), [])


if __name__ == "__main__":
    unittest.main()
