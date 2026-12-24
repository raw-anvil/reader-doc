"""Offline regression tests. No model calls or network credentials needed."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from collect import HERE, ROOT, digest

sys.path.insert(0, str(ROOT / "scripts"))
import review
from facts import check

RESULTS = HERE / "results"


def rules(case):
    return json.loads((HERE / "cases" / (case + ".json")).read_text())


def failures(text, case="login"):
    return {c["claim"] for c in check(text, rules(case)) if not c["passed"]}


class TestChecks(unittest.TestCase):
    def test_source_mutations(self):
        good = (RESULTS / "repair/revision-1.html").read_text()
        self.assertFalse(failures(good))
        for old, new, label in [
            ("38%", "138%", "peak rate"), ("09:32", "09:31", "alert time"),
            ("Payments were unaffected", "Payments were affected", "payments unaffected"),
            ("38%", "<script>38%</script>", "peak rate"),
            ("38%", "38% of users", "peak rate"),
        ]:
            self.assertIn(label, failures(good.replace(old, new)))
        self.assertIn("pool hypothesis", failures("Pool exhaustion was confirmed. Hypothesis tested.", "export"))

    def test_paired_records(self):
        runs = json.loads((RESULTS / "runs.json").read_text())
        audits = {r["output"]: r for r in json.loads((RESULTS / "audits.json").read_text())}
        self.assertEqual(len(runs), 12)
        self.assertEqual(len(audits), 12)
        self.assertEqual({r["model"] for r in runs}, {"claude-sonnet-5-6"})
        self.assertEqual({(r["case"], r["repeat"], r["enabled"]) for r in runs},
                         {(c, i, b) for c in ["login", "export"] for i in range(1, 4) for b in (True, False)})
        for r in runs:
            page = RESULTS / "reports" / r["output"]
            self.assertEqual(digest(page), r["output_sha256"])
            self.assertEqual(digest(page), audits[page.name]["output_sha256"])
            self.assertEqual(digest(HERE / "cases" / (r["case"] + ".txt")), r["prompt_sha256"])
            self.assertEqual(r["skills"], ["reader-doc"] if r["enabled"] else [])
            self.assertEqual(set(r["checks"]["facts"]), failures(page.read_text(), r["case"]))

    def test_stop_on_pass_and_preserve_input(self):
        page = HERE / "broken.html"
        before = digest(page)
        fixed = (RESULTS / "repair/revision-1.html").read_text()
        with tempfile.TemporaryDirectory() as tmp, patch.object(review, "revise", return_value=(fixed, {})) as edit:
            out = Path(tmp) / "results"
            self.assertTrue(review.review(page, rules("login"), out, 2, "fixture"))
            edit.assert_called_once()
            history = json.loads((out / "review.json").read_text())
            self.assertEqual(len(history), 2)
            self.assertTrue(history[0]["errors"]["light"])
            self.assertFalse(history[1]["errors"])
            self.assertEqual(digest(page), before)

    def test_bound(self):
        page = HERE / "broken.html"
        failed = dict(facts=["peak rate"], errors={})
        with tempfile.TemporaryDirectory() as tmp, patch.object(review, "inspect", return_value=failed), \
                patch.object(review, "revise", return_value=(page.read_text(), {})) as edit:
            self.assertFalse(review.review(page, rules("login"), Path(tmp) / "out", 2, "fixture"))
            self.assertEqual(edit.call_count, 2)
            edit.reset_mock()
            self.assertFalse(review.review(page, rules("login"), Path(tmp) / "offline"))
            edit.assert_not_called()


if __name__ == "__main__":
    unittest.main()
