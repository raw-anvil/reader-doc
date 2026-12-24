"""Generate one document per prompt and revision in isolated working directories."""
import argparse
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from cases import CASES

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "formats"))
from collect_docs import COMMAND, ROOT, run

REVS = {"before": "6917b525eca89cda0ae9ad3fffb8bfbc7fb0d532",
        "after": "d04e7689b8e8b9522888110facbe9226bc32d4fe"}
COMMANDS = (COMMAND, "python3 .claude/skills/reader-doc/scripts/incident.py incident.json doc.html")


def collect(out, keys):
    out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for arm, ref in REVS.items():
            folder = Path(tmp) / arm
            folder.mkdir()
            archive = subprocess.check_output(["git", "archive", ref, "SKILL.md", "scripts", "templates",
                                               "types", "sync.md", "media.md", "diagrams.md", *(["verification.md"] if arm == "after" else [])], cwd=ROOT)
            subprocess.run(["tar", "x", "-C", folder], input=archive, check=True)
        errors = []
        with ThreadPoolExecutor(8) as pool:
            jobs = {}
            for i, key in enumerate(keys):
                for arm in list(REVS)[::(-1 if i % 2 else 1)]:
                    job = key, 1, arm, Path(tmp) / arm, out
                    existing = out / f"{key}-1-{arm}" / "run.json"
                    if existing.exists():
                        import json
                        if json.loads(existing.read_text())["revision"] != REVS[arm]:
                            raise ValueError("Existing record uses a different revision")
                        continue
                    f = pool.submit(run, job, cases=CASES, commands=COMMANDS, revision=REVS[arm])
                    jobs[f] = (key, arm)
            for f in as_completed(jobs):
                if f.exception():
                    errors.append(jobs[f])
                    print(jobs[f], f.exception(), flush=True)
        if errors:
            raise RuntimeError(errors)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("out", type=Path)
    cli.add_argument("--only", nargs="+", choices=CASES, default=list(CASES))
    args = cli.parse_args()
    collect(args.out.resolve(), args.only)
