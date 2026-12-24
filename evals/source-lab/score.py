"""Validate paired runs offline. --shots opens trusted HTML in Chrome."""
import argparse
import hashlib
import json
from pathlib import Path
from statistics import mean

from run import HERE, PROJECTS, REVS, task
from check import inspect
from collect_docs import MODEL, digest


def verify(root):
    rows = []
    for project, p in PROJECTS.items():
        for kind in ("explain", "deep"):
            key = f"{project}-{kind}"
            for arm in ("plain", "skill"):
                d = root / f"{key}-1-{arm}"
                run = json.loads((d / "run.json").read_text())
                view = json.loads((d / "layout.json").read_text())
                if (run["model"] != MODEL or run["name"] != d.name
                        or run["prompt_sha256"] != hashlib.sha256(task(key).encode()).hexdigest()
                        or run["output_sha256"] != digest(d / "doc.html")
                        or run["output_sha256"] != view["output_sha256"]
                        or Path(p["path"]).name not in run["reads"]
                        or run["skills"] != (["reader-doc"] if arm == "skill" else [])
                        or run["revision"] != (REVS["after"] if arm == "skill" else "absent")):
                    raise ValueError(d)
                rows.append(dict(arm=arm, key=key, usd=run["usd"], first=view["first"],
                                 source=Path(p["path"]).name in run["reads"],
                                 errors=bool(view["errors"]), warnings=bool(view["warnings"])))
    return rows


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--root", type=Path, default=HERE / "results")
    cli.add_argument("--shots", type=Path)
    args = cli.parse_args()
    if args.shots:
        for doc in sorted(args.root.glob("*/doc.html")):
            dest = doc.parent / "layout.json"
            if not dest.exists():
                row = inspect(doc.parent, args.shots)
                dest.write_text(json.dumps(row, indent=2) + "\n")
                print(doc.parent.name, row["errors"], flush=True)
    else:
        rows = verify(args.root)
        for arm in ("plain", "skill"):
            group = [r for r in rows if r["arm"] == arm]
            print(arm, mean(r["usd"] for r in group))
            for field in ("source", "first", "errors", "warnings"):
                print(field, [r["key"] for r in group if r[field]])
