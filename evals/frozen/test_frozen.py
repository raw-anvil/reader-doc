"""Offline integrity and regression checks for the published experiment."""
import contextlib
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from summary import HERE, CASES, load, measure, selections


class FrozenTests(unittest.TestCase):
    def test_pairs(self):
        rows = load(HERE / "results")
        self.assertEqual(len({c["prompt"] for c in CASES.values()}), 18)
        self.assertEqual(len(rows), 36)
        for case in CASES.values():
            self.assertEqual(len(case["expectations"]), 5)
        self.assertEqual([r["key"] for r in rows if r["missing"]], [])
        for arm in ("before", "after"):
            group = [r for r in rows if r["arm"] == arm]
            self.assertEqual(sum(r["passed"] for r in group), 90)
            self.assertEqual(sum(bool(r["layout"]) for r in group), 10)

    def test_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            name = "locker-1-after"
            shutil.copytree(HERE / "results" / name, base / name)
            path = base / name / "run.json"
            original = json.loads(path.read_text())
            for field in ("prompt_sha256", "revision", "model", "output_sha256"):
                path.write_text(json.dumps({**original, field: "wrong"}))
                with self.assertRaises(ValueError):
                    measure(base, "locker", "after")

    def test_routing(self):
        with contextlib.redirect_stdout(io.StringIO()):
            selections(HERE / "selection.json")


if __name__ == "__main__":
    unittest.main()
