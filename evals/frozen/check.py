"""Audit saved documents. Only inspect trusted pages in Chrome."""
import argparse
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from bench import CASES, ROOT
from collect_docs import digest
from inspect_docs import audit
from incident import render as incident
from archive_page import render as page


def replay(folder):
    body = folder / "body.html"
    data = folder / "incident.json"
    try:
        if data.exists():
            return incident(json.loads(data.read_text())).encode() == (folder / "doc.html").read_bytes()
        return body.exists() and page(body.read_text()).encode() == (folder / "doc.html").read_bytes()
    except (ValueError, TypeError):
        return False


def inspect(folder, shots):
    doc = folder / "doc.html"
    p = subprocess.run(["node", ROOT / "scripts/check.mjs", doc, "--out", shots / folder.name, "--json"],
                       capture_output=True, text=True, timeout=150)
    if p.returncode not in (0, 1):
        raise ValueError(p.stderr)
    views = json.loads(p.stdout)["views"]
    return dict(output_sha256=digest(doc), replay=replay(folder), first=views[0]["info"]["firstPic"],
                errors={v["view"]: v["bad"] for v in views if v["bad"]},
                warnings={v["view"]: v["warn"] for v in views if v["warn"]})


def review(folder):
    case = CASES[folder.name.split("-")[0]]
    doc = folder / ("doc." + case["format"])
    record = audit(doc, case)
    with (folder / "audit.json").open("x") as out:
        json.dump(record, out, indent=2, ensure_ascii=False)
        out.write("\n")
    print(folder.name, record["checks"], record["extra"], flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("--shots", type=Path)
    cli.add_argument("--audit", action="store_true")
    args = cli.parse_args()
    folders = sorted(p.parent for p in args.folder.glob("*/run.json"))
    with ThreadPoolExecutor(4) as pool:
        calls = [pool.submit(review, f) for f in folders if args.audit and not (f / "audit.json").exists()]
        if args.shots:
            for f in folders:
                dest = f / "layout.json"
                if (f / "doc.html").exists() and not dest.exists():
                    row = inspect(f, args.shots)
                    dest.write_text(json.dumps(row, indent=2, ensure_ascii=False) + "\n")
                    print(f.name, row["errors"], flush=True)
        for c in calls:
            c.result()
