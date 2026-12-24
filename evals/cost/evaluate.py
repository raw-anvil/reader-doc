"""Inspect trusted benchmark pages offline. Never run on unreviewed HTML."""
import argparse
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "paired"))
from score import HERE, digest, inspect
from facts import check, load_rules


def evaluate(page, shots):
    row = json.loads(page.with_suffix(".json").read_text())
    case = HERE / "cases" / row["case"]
    if digest(case.with_suffix(".txt")) != row["prompt_sha256"] or digest(page) != row["output_sha256"]:
        raise ValueError("Input or output changed")
    rules = load_rules(case.with_suffix(".json"))
    row["checks"] = inspect(page, rules, shots)
    for key in ("timeline", "bindings"):
        extra = {key: json.loads(case.with_suffix(f".{key}.json").read_text())}
        row[key] = [r for r in check(page.read_text(), extra) if not r["passed"]]
    print(page.stem, row["checks"], len(row["timeline"]), len(row["bindings"]), flush=True)
    return row


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("results", type=Path)
    cli.add_argument("--shots", type=Path)
    args = cli.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        rows = [evaluate(page, args.shots or Path(tmp)) for page in sorted(args.folder.glob("*.html"))]
        with args.results.open("x") as out:
            json.dump(rows, out, indent=2)
            out.write("\n")
