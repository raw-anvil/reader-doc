"""Generate paired, source-pinned explanations. Requires a trusted Git checkout."""
import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "evals/frozen"))
from bench import COMMANDS, REVS
from collect_docs import run

PROJECTS = json.loads((HERE / "projects.json").read_text())


def task(key):
    project, kind = key.split("-")
    p = PROJECTS[project]
    intro = ("Explain the behavior to a teammate new to the code." if kind == "explain" else
             "Write a detailed end-to-end code deep dive for a maintainer. Include exact deciding excerpts and failure boundaries.")
    if key == "axios-explain":
        intro += " The source is already present locally. Use Read on ./source/InterceptorManager.js. Do not download it."
    return (f"If the reader-doc skill is available, invoke it. Otherwise proceed normally. {intro}\n"
            f"Read source/{Path(p['path']).name} from https://github.com/{p['repo']}/blob/{p['sha']}/{p['path']}. "
            f"Use only this file as implementation evidence. {p['task']}\n"
            "Cite the pinned file and lines. Label inferences and unknowns. Save one self-contained English "
            "offline HTML page as doc.html. Do not publish or include machine paths.")


def generate(out):
    out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        skill = base / "skill"
        skill.mkdir()
        tar = subprocess.check_output(["git", "archive", REVS["after"], "SKILL.md", "scripts", "types",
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
        with ThreadPoolExecutor(6) as pool:
            jobs = []
            for kind in ("deep", "explain"):
                for i, project in enumerate(PROJECTS):
                    key = project + "-" + kind
                    for arm in (["plain", "skill"] if i % 2 else ["skill", "plain"]):
                        dest = out / f"{key}-1-{arm}"
                        if (dest / "run.json").exists():
                            continue
                        if dest.is_dir():
                            dest.rmdir()  # Only an empty directory from a failed run.
                        job = key, 1, arm, skill if arm == "skill" else None, out.resolve()
                        jobs.append(pool.submit(run, job, cases={key: dict(format="html")}, commands=COMMANDS,
                                                revision=REVS["after"] if arm == "skill" else "absent",
                                                task=task(key), source=base / project))
            errors = [str(f.exception()) for f in as_completed(jobs) if f.exception()]
            if errors:
                raise RuntimeError(errors)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("out", type=Path)
    generate(cli.parse_args().out)
