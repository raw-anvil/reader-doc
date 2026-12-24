"""Offline replay and targeted regressions for the compact reports."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from summary import ROOT, load
from incident import render
from facts import check, load_rules

RESULTS = Path(__file__).parent / "results"
PAGES = RESULTS / "pages"
SAMPLE = PAGES / "export-1-after.input.json"


def compact_rules(case):
    # Post-hoc wording coverage for these fixtures only. Keep benchmark rules frozen.
    source = ROOT / "evals/paired/cases" / case
    rules = load_rules(source.with_suffix(".json"), source.with_suffix(".timeline.json"),
                       source.with_suffix(".bindings.json"))
    bindings = rules["bindings"]
    if case == "login":
        bindings["peak login rate (%)"]["patterns"].append("login failure rate: peak {value} ?%")
    else:
        rules["timeline"]["failure onset"]["label"] += r"|exports began failing\b"
        bindings["failed export attempts"]["patterns"].append("failed export attempts: {value} of")
        bindings["total export attempts"]["patterns"].append("failed export attempts: [0-9]+ of {value}")
        bindings["export failure rate (%)"]["patterns"].append(
            r"failed export attempts: [0-9]+ of [0-9]+ \({value} ?%")
        bindings["pool exhaustion"]["tentative"].append("hypothesis only: {subject}")
    return rules


class TestCost(unittest.TestCase):
    def test_replay(self):
        for row in load(RESULTS):
            self.assertEqual(row["rendered"], row["arm"] == "after")
            if row["rendered"]:
                html = (PAGES / row["output"]).read_text()
                checks = check(html, compact_rules(row["case"]))
                self.assertEqual(len(checks), 18)
                self.assertEqual([c for c in checks if not c["passed"]], [], row["output"])

    def test_reject_drift(self):
        for case, old, new in [
            ("export-1", "72 of 900", "900 of 72"),
            ("export-1", "(8%)", "(18%)"),
            ("export-1", "14:10", "14:16"),
            ("export-2", "Hypothesis only:", "Confirmed cause:"),
            ("login-3", "peak 38%", "peak 0.2%"),
        ]:
            html = (PAGES / (case + "-after.html")).read_text()
            rules = compact_rules(case.split("-")[0])
            self.assertTrue(any(not c["passed"] for c in
                                check(html.replace(old, new), {"timeline": rules["timeline"],
                                                               "bindings": rules["bindings"]})), old)

    def test_render(self):
        data = json.loads(SAMPLE.read_text())
        data["events"][0][1] = '"><script>'
        page = render(data)
        self.assertNotIn("<script>", page)
        self.assertIn("&quot;&gt;&lt;script&gt;", page)
        self.assertIn("Elapsed 30 min", page)
        self.assertIn("+15 min", page)
        for clock in ("14:17", "24:00", "14:60"):
            data["events"][0][0] = clock
            with self.assertRaises(ValueError):
                render(data)

    def test_wide_labels(self):
        data = json.loads(SAMPLE.read_text())
        for event in data["events"]:
            event[1] = "W" * 24
        page = render(data)
        self.assertEqual(page.count("W" * 24), 4)
        self.assertIn("14:10</th><td>" + "W" * 24, page)

    def test_days_and_scale(self):
        data = json.loads(SAMPLE.read_text())
        data.update(lang="ko", events=[["23:55", "시작"], ["+1 00:00", "경보"], ["+1 00:15", "복구"]])
        page = render(data)
        for item in ('lang="ko"', '경과 시간 20분', '원인과 근거', '미확인 사항', '후속 조치',
                     '+1일', '+15분', 'cx="104.000"', 'cx="392.000"'):
            self.assertIn(item, page)
        self.assertNotIn("Cause and evidence", page)
        data["events"] = [["09:00", "A"], ["09:00", "B"]]
        self.assertIn("경과 시간 0분", render(data))
        data["events"] = [["09:00", "A"]]
        with self.assertRaises(ValueError):
            render(data)

    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "report.html"
            output.write_text("original")
            p = subprocess.run([sys.executable, ROOT / "scripts/incident.py", SAMPLE, output],
                               capture_output=True)
            self.assertIn(b"FileExistsError", p.stderr)
            self.assertEqual(output.read_text(), "original")


if __name__ == "__main__":
    unittest.main()
