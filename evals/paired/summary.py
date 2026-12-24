"""Print the same metrics for both arms, keeping every sample."""
import json
import sys
from pathlib import Path
from statistics import mean


def validate(runs, reviews):
    by_file = {a["output"]: a for a in reviews}
    outputs = {r["output"] for r in runs}
    if (not runs or len(outputs) != len(runs) or len(by_file) != len(reviews)
            or set(by_file) != outputs or len({r["model"] for r in runs}) != 1):
        raise ValueError("Expected unique reports, matching audits and one generation model")
    pairs = {}
    for r in runs:
        audit = by_file[r["output"]]
        if audit["output_sha256"] != r["output_sha256"]:
            raise ValueError("Audit belongs to a different report")
        if type(r["enabled"]) is not bool or r["skills"] != (["reader-doc"] if r["enabled"] else []):
            raise ValueError("Skill invocation does not match the assigned condition")
        pair = pairs.setdefault((r["case"], r["repeat"]), {})
        if r["enabled"] in pair:
            raise ValueError("Duplicate condition")
        pair[r["enabled"]] = r["prompt_sha256"]
    if any(len(p) != 2 or p[True] != p[False] for p in pairs.values()):
        raise ValueError("Every pair needs both conditions with identical prompts")
    return by_file


def summarize(folder):
    runs = json.loads((folder / "runs.json").read_text())
    audit = validate(runs, json.loads((folder / "audits.json").read_text()))
    for enabled in [False, True]:
        group = [r for r in runs if r["enabled"] == enabled]
        reviews = [audit[r["output"]] for r in group]
        print("with" if enabled else "without", len(group))
        for key in ("duration_ms", "input_tokens", "cache_read", "cache_write", "output_tokens", "usd"):
            print(key, round(mean(r[key] for r in group), 5))
        print("first figures", sum(r["checks"]["first_figure"] for r in group))
        print("layout failures", sum(bool(r["checks"]["errors"]) for r in group))
        print("claim misses", sum(len(r["checks"]["facts"]) for r in group))
        print("check seconds", mean(r["checks"]["check_ms"] for r in group) / 1000)
        print("audit flags", sum(bool(v) for a in reviews for v in a["findings"].values()))
        print("audit USD", mean(a["usd"] for a in reviews))
        print("combined USD", mean(r["usd"] + a["usd"] for r, a in zip(group, reviews)))


if __name__ == "__main__":
    summarize(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "results")
