"""Print the same metrics for both arms, keeping every sample."""
import json
import sys
from pathlib import Path
from statistics import mean

folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "results"
runs = json.loads((folder / "runs.json").read_text())
audit = {a["output"]: a for a in json.loads((folder / "audits.json").read_text())}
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
