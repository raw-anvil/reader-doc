"""Check explicit source claims in HTML text. Patterns are trusted reviewer input."""
import argparse
import json
import re
from html.parser import HTMLParser
from pathlib import Path


class BodyText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "head", "template"}:
            self.skip += 1

    def handle_endtag(self, tag):
        if tag in {"script", "style", "head", "template"}:
            self.skip = max(0, self.skip - 1)

    def handle_data(self, text):
        if not self.skip:
            self.parts.append(text)


def check(html, rules):
    parser = BodyText()
    parser.feed(html)
    text = " ".join(" ".join(parser.parts).split())
    checks = []
    if not any(rules.get(key) for key in ("claims", "bindings", "timeline")):
        raise ValueError("Supply at least one source claim")
    for label, rule in rules.get("claims", {}).items():
        required = rule["require"]
        if not isinstance(required, list) or not required:
            raise ValueError(label)
        missing = [p for p in required if not re.search(p, text, re.I)]
        conflicts = [m.group() for p in rule.get("forbid", []) if (m := re.search(p, text, re.I))]
        checks.append(dict(claim=label, passed=not (missing or conflicts), missing=missing, conflicts=conflicts))
    if "timeline" in rules:
        from timeline import check_timeline
        checks.extend(check_timeline(html, rules["timeline"]))
    if "bindings" in rules:
        from bindings import check_bindings
        checks.extend(check_bindings(html, rules["bindings"]))
    return checks


def load_rules(path, timeline=None, bindings=None):
    rules = json.loads(path.read_text())
    if timeline is not None:
        rules["timeline"] = json.loads(timeline.read_text())
    if bindings is not None:
        rules["bindings"] = json.loads(bindings.read_text())
    return rules


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("html", type=Path)
    cli.add_argument("rules", type=Path)
    cli.add_argument("--timeline", type=Path, help="Optional event and HH:MM mapping")
    cli.add_argument("--bindings", type=Path, help="Optional source relationship rules")
    args = cli.parse_args()
    result = check(args.html.read_text(), load_rules(args.rules, args.timeline, args.bindings))
    print(json.dumps(result, indent=2))
    raise SystemExit(int(any(not row["passed"] for row in result)))
