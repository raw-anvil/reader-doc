"""Challenge source bindings without rewriting the benchmark files."""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
from bindings import check_bindings
from facts import check, load_rules


def cases():
    for page in sorted((HERE / "results/reports").glob("*.html")):
        case = HERE / "cases" / page.name.split("-")[0]
        rules = load_rules(case.with_suffix(".json"), case.with_suffix(".timeline.json"),
                           case.with_suffix(".bindings.json"))
        original = page.read_text()
        # Change only rendered text fragments in the supplied examples.
        if case.name == "export":
            swapped = original.replace("72 of 900", "900 of 72")
        else:
            swapped = original.replace("38%", "__RATE__").replace("0.2%", "38%").replace("__RATE__", "0.2%")
        extra = ([
            ("wrong population", "38% of customers were affected."),
            ("reversed cause", "Login failures caused certificate expiry."),
            ("reversed passive", "Certificate expiry was caused by login failures."),
            ("downgraded", "Certificate expiry is only a hypothesis."),
        ] if case.name == "login" else [
            ("wrong population", "8% of customers were affected."),
            ("upgraded", "Database pool exhaustion was confirmed."),
        ])
        yield page, rules, original, [("quantity swap", swapped)] + [
            (label, original.replace("</body>", f"<p>{sentence}</p></body>"))
            for label, sentence in extra
        ]


class BindingTest(unittest.TestCase):
    def test_real_pages_and_mutations(self):
        count = old_misses = 0
        for page, rules, original, mutations in cases():
            self.assertTrue(all(r["passed"] for r in check(original, rules)), page)
            baseline = {k: v for k, v in rules.items() if k != "bindings"}
            for label, altered in mutations:
                with self.subTest(page=page.name, mutation=label):
                    self.assertNotEqual(original, altered)
                    old_misses += all(r["passed"] for r in check(altered, baseline))
                    errors = [r for r in check_bindings(altered, rules["bindings"]) if not r["passed"]]
                    self.assertTrue(errors)
                    self.assertTrue(any(r["conflicts"] for r in errors))
                    if label != "quantity swap":
                        self.assertTrue(any(r["evidence"] and r["conflicts"] for r in errors))
                    count += 1
        self.assertEqual(count, 48)
        self.assertEqual(old_misses, 42)
        print(f"Detected {count} changes. Previous checks missed {old_misses}.")

    def test_same_words_different_meaning(self):
        original = (HERE / "latency/report.html").read_text()
        rules = load_rules(HERE / "latency/rules.json")
        self.assertTrue(all(r["passed"] for r in check(original, rules)))
        for first, second, expected in [
            ("12 ms", "80 ms", 2),
            ("measured", "estimated", 2),
            ("cache miss", "database read", 1),
        ]:
            changed = original.replace(first, "__TEMP__").replace(second, first).replace("__TEMP__", second)
            failures = [r for r in check(changed, rules) if not r["passed"]]
            self.assertEqual(len(failures), expected)
            self.assertTrue(all(r["conflicts"] for r in failures))

    def test_negation_and_passive_voice(self):
        pool = load_rules(HERE / "cases/export.bindings.json")["pool exhaustion"]
        result = next(check_bindings("Pool exhaustion is not confirmed.", {"cause": pool}))
        self.assertTrue(result["passed"])
        rule = load_rules(HERE / "latency/rules.json")["bindings"]["cache miss triggers database read"]
        self.assertTrue(next(check_bindings("A database read is triggered by a cache miss.", {"io": rule}))["passed"])

    def test_independent_domain(self):
        rules = {
            "cache time (ms)": dict(kind="quantity", value="1200",
                                    patterns=[r"cache time: {value} ms\b"]),
            "cache miss leads to read": dict(kind="cause", cause="cache miss", effect="database read",
                                             patterns=[r"{cause} triggers a {effect}"]),
            "latency forecast": dict(kind="certainty", expected="tentative", subject="latency",
                                     tentative=[r"{subject} is estimated"], confirmed=[r"{subject} is measured"]),
        }
        good = "<p>Cache time: <b>1,200.0</b> ms</p><p>A cache miss triggers a database read.</p><p>Latency is estimated.</p>"
        self.assertTrue(all(r["passed"] for r in check_bindings(good, rules)))
        for before, after in [("1,200.0", "-1200"), ("1,200.0", "12001"),
                              ("1,200.0", "1200.01"), (" ms", " s"),
                              ("estimated", "measured"),
                              ("cache miss triggers a database read", "database read triggers a cache miss")]:
            result = list(check_bindings(good.replace(before, after), rules))
            self.assertEqual(sum(not r["passed"] for r in result), 1)

    def test_inline_numbers(self):
        rule = {"peak": dict(kind="quantity", value="38", patterns=["{value}% peak"])}
        for fragment in ("1<b>38</b>", "0.<i>38</i>", "−<b>38</b>"):
            result = next(check_bindings(fragment + "% peak", rule))
            self.assertFalse(result["passed"])
            self.assertTrue(result["conflicts"])
        for fragment in ("3<b>8</b>", "1 <b>38</b>", "<tr><td>1</td><td>38"):
            self.assertTrue(next(check_bindings(fragment + "% peak", rule))["passed"])

    def test_boundaries(self):
        rule = {"count": dict(kind="quantity", value="72", patterns=["failed: {value}"])}
        for text in ("<p>failed:</p><p>72</p>", "<script>failed: 72</script>",
                     "<template>failed: 72</template>", "<p>failed: 72.5</p>"):
            self.assertFalse(next(check_bindings(text, rule))["passed"])
        with self.assertRaises(ValueError):
            list(check_bindings("failed: 72", {"bad": dict(kind="quantity", value="72", patterns=["failed"])}))


if __name__ == "__main__":
    unittest.main()
