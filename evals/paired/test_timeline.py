"""Contrast the frozen pattern checks with optional time-to-event checks."""
import itertools
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
from facts import check, load_rules
from timeline import check_timeline


class TimelineTest(unittest.TestCase):
    def test_all_clock_swaps(self):
        pages = sorted((HERE / "results/reports").glob("*.html"))
        self.assertEqual(len(pages), 12)
        swaps = 0
        for page in pages:
            case = HERE / "cases" / page.name.split("-")[0]
            basic = load_rules(case.with_suffix(".json"))
            strict = load_rules(case.with_suffix(".json"), case.with_suffix(".timeline.json"))
            original = page.read_text()
            self.assertTrue(all(r["passed"] for r in check(original, strict)), page)
            times = [event["time"] for event in strict["timeline"].values()]
            for a, b in itertools.combinations(times, 2):
                with self.subTest(page=page.name, a=a, b=b):
                    altered = original.replace(a, "__swap__").replace(b, a).replace("__swap__", b)
                    self.assertTrue(all(r["passed"] for r in check(altered, basic)))
                    failures = [r for r in check(altered, strict) if not r["passed"]]
                    self.assertEqual(len(failures), 2)
                    self.assertEqual({r["conflicts"][0] for r in failures}, {a, b})
                    swaps += 1
        self.assertEqual(swaps, 72)

    def test_independent_bindings(self):
        rules = {"alert": {"time": "09:32", "label": "alert"}}
        row = "<tr><td>09:32</td><td><b>Alert</b> fired</td><td>00:12</td></tr>"
        svg = '<svg><text x="8">Alert</text><text x="8">09:32</text></svg>'
        def result(markup):
            return next(check_timeline(markup, rules))
        self.assertTrue(result(row + svg)["passed"])
        compact = "<table><tr><td>09:32<td>Alert<tr><td>10:05<td>Recovery</table>"
        self.assertTrue(result(compact)["passed"])
        self.assertEqual(result(compact.replace("Recovery", "Alert"))["conflicts"], ["10:05"])
        self.assertEqual(result(row + svg.replace("09:32", "09:31"))["conflicts"], ["09:31"])
        for bad in [svg.replace('x="8"', 'x="9"', 1), "<template>" + row + "</template>",
                    "<tr><td>09:32</td></tr><tr><td>Alert</td></tr>", "09:32 Alert"]:
            self.assertEqual(result(bad)["missing"], ["09:32"])
        with self.assertRaises(ValueError):
            result_invalid = {"alert": {"time": "25:32", "label": "alert"}}
            list(check_timeline(row, result_invalid))


if __name__ == "__main__":
    unittest.main()
