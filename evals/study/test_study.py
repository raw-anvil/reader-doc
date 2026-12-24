import contextlib
import io
import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from study import instrument_version, QUESTIONS, VERSION, build, design, score, summarize


def fixture(slot):
    items = []
    for case, _, enabled in design(slot):
        items.append(dict(choices=[answers[0] for _, answers in QUESTIONS[case]],
                          ms=8000 if enabled else 10000, interrupted=False))
    return dict(version=VERSION, session=str(slot), slot=slot, answers=items)


class StudyTest(unittest.TestCase):
    def test_changed_question_invalidates_previous_exports(self):
        data = fixture(1)
        original = QUESTIONS["login"][0]
        try:
            QUESTIONS["login"][0] = ("Different question", original[1])
            data["version"] = instrument_version()
            with self.assertRaises(ValueError):
                score(data)
        finally:
            QUESTIONS["login"][0] = original

    def test_balance(self):
        counts = Counter()
        for slot in range(1, 13):
            first, second = design(slot)
            self.assertNotEqual(first[0], second[0])
            self.assertNotEqual(first[2], second[2])
            counts.update([(*first, 1), (*second, 2)])
        self.assertEqual(len(counts), 24)
        self.assertEqual(set(counts.values()), {1})

    def test_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp) / "sessions"
            build(directory)
            self.assertEqual(len(list(directory.glob("*.html"))), 12)
            for page in directory.glob("*.html"):
                payload = page.read_text().split("const study = ")[1].split(";\nconst response")[0]
                data = json.loads(payload)
                self.assertEqual(len(data["tasks"]), 2)
                for task in data["tasks"]:
                    self.assertEqual(len(task["questions"]), 4)
                    self.assertEqual(set(task), {"questions", "page"})

    def test_scores(self):
        for slot in range(1, 13):
            data = fixture(slot)
            rows = score(data)
            self.assertEqual(rows[True], (4, 8, False, True))
            self.assertEqual(rows[False], (4, 10, False, True))
            data["answers"][0]["choices"][0] = "unrecognized"
            with self.assertRaises(ValueError):
                score(data)

    def test_interruption_and_duplicates(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            data = fixture(1)
            data["answers"][0]["interrupted"] = True
            (folder / "reader-a.json").write_text(json.dumps(data))
            (folder / "reader-b.json").write_text(json.dumps(fixture(2)))
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                summarize(folder)
            self.assertIn("Uninterrupted pairs: 1", out.getvalue())
            self.assertIn("correct 8 / 8", out.getvalue())
            self.assertIn("-2.00", out.getvalue())
            (folder / "reader-c.json").write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                summarize(folder)


if __name__ == "__main__":
    unittest.main()
