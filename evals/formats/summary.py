"""Verify the complete paired archive and report means without paid calls."""
import json
import sys
from pathlib import Path
from statistics import mean

from collect_docs import CASES, MODEL, digest
from inspect_docs import render
from archive_page import render as archived_render
from evidence import check

HERE = Path(__file__).resolve().parent
TOKEN_FIELDS = ("inputTokens", "outputTokens", "cacheCreationInputTokens", "cacheReadInputTokens")


def load(folder, followup=None):
    rows = []
    for key, case in CASES.items():
        for n in (1, 2):
            for arm in ("before", "after"):
                updated = followup is not None and key in ("deep", "study", "decision", "reference") and arm == "after"
                path = (followup if updated else folder) / f"{key}-{n}-{arm}"
                doc = path / ("doc." + case["format"])
                run = json.loads((path / "run.json").read_text())
                audit = json.loads((path / "audit.json").read_text())
                if run["name"] != path.name or run["skills"] != ["reader-doc"]:
                    raise ValueError(path.name)
                for entry in [run, audit]:
                    if entry["output_sha256"] != digest(doc) or entry["model"] != MODEL:
                        raise ValueError(f"Changed document or model in {path}")
                if len(audit["checks"]) != 5 or run["usd"] != run["usage"]["costUSD"]:
                    raise ValueError(f"Invalid measures in {path}")
                layout = {}
                if doc.suffix == ".html":
                    layout = json.loads((path / "layout.json").read_text())
                    body = path / "body.html"
                    replay = body.exists() and archived_render(body.read_text()).encode() == doc.read_bytes()
                    if layout["output_sha256"] != digest(doc) or replay != layout["replay"]:
                        raise ValueError(f"Invalid layout record in {path}")
                rows.append(dict(case=key, arm=arm, total=sum(run["usage"][k] for k in TOKEN_FIELDS),
                                 output=run["usage"]["outputTokens"], seconds=run["duration_ms"]/1000,
                                 usd=run["usd"], reviewed=run["usd"] + audit["usd"],
                                 passed=audit["checks"].count(""), extra=bool(audit["extra"]),
                                 spot=check(key, doc), denials=run["denials"], layout=layout))
    return rows


def show(rows):
    for case in [*CASES, "all"]:
        groups = [[r for r in rows if r["arm"] == arm and case in (r["case"], "all")]
                  for arm in ("before", "after")]
        print(case)
        for field in ("total", "output", "seconds", "usd", "reviewed"):
            a, b = [mean(r[field] for r in group) for group in groups]
            print(f"  {field} {a:.5f} -> {b:.5f} ({b/a-1:+.1%})")
        for key in ("passed", "extra", "spot", "denials"):
            print(key, [sum(r[key] for r in group) for group in groups])
        if case == "all":
            for key in ("first", "replay", "errors", "warnings"):
                print(key, [sum(bool(r["layout"].get(key)) for r in group) for group in groups])


if __name__ == "__main__":
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "results"
    followup = Path(sys.argv[2]) if len(sys.argv) > 2 else folder.parent / "followup"
    print("Original comparison")
    show(load(folder))
    if followup.is_dir():
        print("With four targeted revisions")
        show(load(folder, followup))
