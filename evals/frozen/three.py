"""Add a no-install arm to the pinned paired experiment."""
from concurrent.futures import ThreadPoolExecutor
from statistics import mean
import argparse
from pathlib import Path

from summary import CASES, HERE, load, measure
from bench import COMMANDS
from collect_docs import prompt, run


def plain(key, dest):
    task = prompt(CASES[key]).replace("Use the reader-doc skill. ", "")
    run((key, 1, "plain", None, dest), cases=CASES, commands=COMMANDS,
        revision="absent", task=task)


def report(dest):
    rows = load(HERE / "results")
    rows.extend(measure(dest, key, "plain") for key in CASES)
    for arm in ("plain", "before", "after"):
        g = [r for r in rows if r["arm"] == arm]
        print(arm, {k: round(mean(r[k] for r in g), 6) for k in
                    ("usd", "full", "tokens", "output", "seconds")})
        print({k: sum(r[k] for r in g) for k in ("passed", "extra", "denials")})
        print({k: sum(bool(r["layout"].get(k)) for r in g) for k in ("first", "errors", "warnings")})
        print([(r["key"], r["missing"]) for r in g if r["missing"]])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--collect", type=Path, help="18 paid generations into a fresh directory")
    cli.add_argument("--report", type=Path, default=HERE / "plain")
    args = cli.parse_args()
    if args.collect:
        args.collect.mkdir()
        with ThreadPoolExecutor(6) as pool:
            list(pool.map(lambda key: plain(key, args.collect.resolve()), CASES))
    else:
        report(args.report)
