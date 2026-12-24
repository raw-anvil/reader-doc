"""Paid paired runs from the repository root. Use trusted commits only."""
import argparse
import hashlib
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "evals/source-lab"))
from run import task, PROJECTS, COMMANDS, run

REVISIONS = {'before': 'ce9cc1e1f16d7b12a094e0f052f94d9d7a7d9d42', 'after': '2a5bf29bd8e23100926bb96c80efa17911b4b518'}


def generate(out, only=None, revisions=REVISIONS):
    out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        for arm, revision in revisions.items():
            skill = base / arm
            skill.mkdir()
            tar = subprocess.check_output(["git", "archive", revision, "SKILL.md", "scripts", "types",
                                           "templates", "diagrams.md", "sync.md", "media.md", "verification.md"])
            subprocess.run(["tar", "x", "-C", skill], input=tar, check=True)
        for key, p in PROJECTS.items():
            src = base / key
            src.mkdir()
            url = f"https://raw.githubusercontent.com/{p['repo']}/{p['sha']}/{p['path']}"
            content = subprocess.check_output(["curl", "-fsSL", "--retry", "3", url])
            if hashlib.sha256(content).hexdigest() != p["sha256"]:
                raise ValueError("Upstream source mismatch")
            (src / Path(p["path"]).name).write_bytes(content)
        with ThreadPoolExecutor(8) as pool:
            jobs = []
            for kind in ("deep", "explain"):
                for i, project in enumerate(PROJECTS):
                    key = project + "-" + kind
                    for arm in (["before", "after"] if i % 2 else ["after", "before"]):
                        dest = out / f"{key}-1-{arm}"
                        if only and dest.name not in only:
                            continue
                        if (dest / "run.json").exists():
                            continue
                        if dest.is_dir():
                            dest.rmdir()  # Only an empty directory from a failed run.
                        job = key, 1, arm, base / arm, out.resolve()
                        jobs.append(pool.submit(run, job, cases={key: dict(format="html")}, commands=COMMANDS,
                                                revision=revisions[arm],
                                                task=task(key), source=base / project))
            errors = [str(f.exception()) for f in as_completed(jobs) if f.exception()]
            if errors:
                raise RuntimeError(errors)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("out", type=Path)
    cli.add_argument("--only", nargs="+")
    args = cli.parse_args()
    generate(args.out, args.only)
