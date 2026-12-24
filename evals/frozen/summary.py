"""Offline validation and reporting for the fixed comparison."""
import hashlib
import json
import re
import sys
from collections import Counter
from html import unescape
from pathlib import Path
from statistics import mean

from bench import CASES, HERE, REVS
from check import replay
from collect_docs import MODEL, digest, prompt
from triggers import QUERIES

TOKENS = ("inputTokens", "outputTokens", "cacheCreationInputTokens", "cacheReadInputTokens")


def read(path):
    return json.loads(path.read_text())


def measure(root, key, arm):
    case = CASES[key]
    folder = root / f"{key}-1-{arm}"
    doc = folder / ("doc." + case["format"])
    run, audit = read(folder / "run.json"), read(folder / "audit.json")
    sha = digest(doc)
    plain = arm == "plain"
    task = prompt(case)
    if plain:
        task = task.replace("Use the reader-doc skill. ", "")
    expected = hashlib.sha256(task.encode()).hexdigest()
    if (run["name"] != folder.name or run["revision"] != ("absent" if plain else REVS[arm]) or run["prompt_sha256"] != expected
            or run["skills"] != ([] if plain else ["reader-doc"]) or run["model"] != MODEL or audit["model"] != MODEL
            or sha != run["output_sha256"] or sha != audit["output_sha256"]
            or len(audit["checks"]) != 5 or run["usd"] != run["usage"]["costUSD"]):
        raise ValueError(folder)
    text = doc.read_text()
    layout = {}
    if doc.suffix == ".html":
        layout = read(folder / "layout.json")
        if layout["output_sha256"] != sha or layout["replay"] != replay(folder):
            raise ValueError(folder)
        text = unescape(re.sub(r"<(script|style|head)\b.*?</\1>|<!--.*?-->|<[^>]+>", "", text,
                               flags=re.S | re.I))
    missing = [s for s in case["anchors"] if s.lower() not in text.lower()]
    if case["type"] == "deep":
        code = "def " + case["prompt"].split("\ndef ", 1)[1].split("\nTime is")[0].split("\nkm is")[0]
        if code not in text:
            missing.append("exact code")
    return dict(key=key, kind=case["type"], arm=arm, usd=run["usd"], full=run["usd"]+audit["usd"],
                tokens=sum(run["usage"][t] for t in TOKENS), output=run["usage"]["outputTokens"],
                seconds=run["duration_ms"]/1000, denials=run["denials"], passed=audit["checks"].count(""),
                extra=bool(audit["extra"]), missing=missing, layout=layout)


def load(root):
    if len(CASES) != 18 or sorted(Counter(c["type"] for c in CASES.values()).values()) != [2]*9:
        raise ValueError("Expected two distinct prompts per type")
    if len(list(root.glob("*/run.json"))) != 36:
        raise ValueError("Incomplete or unexpected runs")
    return [measure(root, key, arm) for key in CASES for arm in REVS]


def compare(rows):
    groups = [[r for r in rows if r["arm"] == arm] for arm in REVS]
    for field in ("usd", "full", "tokens", "output", "seconds"):
        a, b = [mean(r[field] for r in g) for g in groups]
        print(field, round(a, 6), round(b, 6), f"{1-b/a:.1%}",
              "lower in", sum(x[field] > y[field] for x,y in zip(*groups)))
    for field in ("passed", "extra", "denials"):
        print(field, [sum(r[field] for r in g) for g in groups])
    for field in ("first", "errors", "warnings", "replay"):
        print(field, [sum(bool(r["layout"].get(field)) for r in g) for g in groups])
    print("Missing literals", [(r["key"],r["arm"],r["missing"]) for r in rows if r["missing"]])
    print("| Type | Before USD | After USD | Cost saved | Checks before | Checks after |")
    print("|---|---:|---:|---:|---:|---:|")
    for kind in dict.fromkeys(r["kind"] for r in rows):
        by_type = [[r for r in g if r["kind"] == kind] for g in groups]
        a, b = [mean(r["usd"] for r in g) for g in by_type]
        x, y = [sum(r["passed"] for r in g) for g in by_type]
        print(f"| {kind} | {a:.4f} | {b:.4f} | {1-b/a:.1%} | {x}/10 | {y}/10 |")


def selections(path):
    data = read(path)
    trials = data["trials"]
    if data["revision"] != REVS["after"] or data["model"] != MODEL or data["queries"] != QUERIES:
        raise ValueError("Wrong selection test")
    keys = {(i, n) for i in range(len(QUERIES)) for n in range(1, 4)}
    for t in trials:
        keys.remove((t["index"], t["repeat"]))
    if keys:
        raise ValueError("Missing selection trials")
    for i, q in enumerate(QUERIES):
        hits = sum("reader-doc" in t["skills"] for t in trials if t["index"] == i)
        print(i, q["should_trigger"], hits)
    for expected in (True, False):
        sample = [t for t in trials if QUERIES[t["index"]]["should_trigger"] == expected]
        print(expected, sum("reader-doc" in t["skills"] for t in sample), len(sample))


if __name__ == "__main__":
    compare(load(Path(sys.argv[1]) if len(sys.argv)>1 else HERE / "results"))
    if len(sys.argv) == 1:
        selections(HERE / "selection.json")
