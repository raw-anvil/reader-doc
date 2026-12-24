"""Narrow, deterministic spot checks in addition to the model review."""
from html import unescape
import re

from collect_docs import CASES


def check(key, doc):
    raw = doc.read_text()
    text = unescape(re.sub(r"<[^>]*>", "", raw)) if doc.suffix == ".html" else raw
    folded = re.sub(r"\s+", " ", text.lower())
    if key == "deep":
        code = CASES[key]["prompt"].split("```python\n")[1].split("\n```")[0]
        return code in text
    if key == "howto":
        commands = ["whoami", "issue api.internal --days 90", "push api.internal --env stag",
                    "show api.internal --env stag", "push api.internal --env prod",
                    "show api.internal --env prod", "rollback api.internal --env prod"]
        for command in commands:
            _, found, text = text.partition("certctl " + command)
            if not found:
                return False
        return True
    if key == "study":
        raw = raw.split("<main>")[-1]
        return len(re.findall(r"<details\b[^>]*>\s*<summary", raw, re.I)) >= 5
    needles = {
        "explain": ["1042", "09:40", "09:50", "10:00", "slack"],
        "decision": ["48", "30", "7%", "120", "2.4", "10"],
        "adr": ["95%", "60%", "110", "90"],
        "reference": ["7c1e0aa", "config/jobs.yaml", "timeout_sec", "600", "stock-alert", "inventory"],
        "message": ["10:00", "10:30", "11:00", "grade-calc", "member-sync"],
    }
    return all(value in folded for value in needles[key])
