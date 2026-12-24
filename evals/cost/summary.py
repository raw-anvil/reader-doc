"""Validate paired artifacts before reporting measures. No network or model calls."""
import json
import sys
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "evals/paired"))
sys.path.insert(0, str(ROOT / "scripts"))
from collect import digest
from archive.legacy import render


def load(folder):
    rows = json.loads((folder / "runs.json").read_text())
    reviews = json.loads((folder / "audits.json").read_text())
    audit = {a["output"]: a for a in reviews}
    keys = {(case, n, arm) for case in ("login", "export") for n in range(1, 4)
            for arm in ("before", "after")}
    if len(rows) != len(keys) or len(audit) != len(keys) or len(reviews) != len(keys):
        raise ValueError("Expected six pairs with matching audits")
    for r in rows:
        key = r["case"], r["repeat"], r["arm"]
        keys.remove(key)
        name = "{}-{}-{}.html".format(*key)
        if name != r["output"] or r["skills"] != ["reader-doc"] or r["model"] != "claude-sonnet-5-6":
            raise ValueError("Wrong arm, model or skill")
        page = folder / "pages" / name
        source = ROOT / "evals/paired/cases" / (r["case"] + ".txt")
        if digest(source) != r["prompt_sha256"] or digest(page) != r["output_sha256"]:
            raise ValueError("Prompt or page changed")
        a = audit[name]
        if a["output_sha256"] != digest(page) or a["model"] != r["model"]:
            raise ValueError("Unmatched audit")
        if set(a["findings"]) != {"numbers", "timeline", "cause", "unknowns", "actions"}:
            raise ValueError("Incomplete audit")
        if r["rendered"]:
            data = json.loads(page.with_suffix(".input.json").read_text())
            if render(data).encode() != page.read_bytes():
                raise ValueError("Rendered output changed")
        r["audit"] = a
    return rows


def metrics(rows):
    for arm in ["before", "after"]:
        group = [r for r in rows if r["arm"] == arm]
        print(arm, len(group))
        fields = ["inputTokens", "cacheCreationInputTokens", "cacheReadInputTokens", "outputTokens"]
        for field in fields:
            print(field, mean(r["usage"][field] for r in group))
        print("All tokens", mean(sum(r["usage"][field] for field in fields) for r in group))
        print("Generation USD", mean(r["usd"] for r in group))
        print("Generation + audit USD", mean(r["usd"] + r["audit"]["usd"] for r in group))
        print("Seconds", mean(r["duration_ms"] for r in group) / 1000)
        print("First-screen figures", sum(r["checks"]["first_figure"] for r in group))
        print("Layout failures", sum(bool(r["checks"]["errors"]) for r in group))
        print("Layout warnings", sum(bool(r["checks"]["warnings"]) for r in group))
        print("Claim misses", sum(len(r["checks"]["facts"]) for r in group))
        for key in ("timeline", "bindings"):
            print(key, sum(len(r[key]) for r in group))
        print("Audit flags", sum(bool(v) for r in group for v in r["audit"]["findings"].values()))
        print("Tool denials", sum(r["denials"] for r in group))


if __name__ == "__main__":
    metrics(load(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "results"))
