"""Paid paired runs. Run from the repository root with trusted revisions only."""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "evals/paired"))
from collect import FLAGS, MODEL, digest

CASES = {c["id"]: c for c in json.loads((ROOT / "evals/evals.json").read_text())["evals"]
         if c["id"] != "report"}
COMMAND = "python3 .claude/skills/reader-doc/scripts/page.py body.html doc.html"
TOOLS = "Skill,Read,Write,Edit,Glob,Grep"


def prompt(case):
    return case["prompt"] + (f'\n\nUse the reader-doc skill. Save the final document as doc.{case["format"]}. '
                             'Complete without follow-up questions. Do not publish.')


def run(job, *, cases=CASES, commands=(COMMAND,), revision=None, task=None, source=None):
    key, n, arm, root, out = job
    case = cases[key]
    name = f"{key}-{n}-{arm}"
    dest = out / name
    dest.mkdir()
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        skill = work / ".claude/skills/reader-doc"
        if source:
            shutil.copytree(source, work / "source")
        if root:
            skill.mkdir(parents=True)
        for part in ("SKILL.md", "scripts", "templates", "types", "diagrams.md", "media.md", "sync.md") if root else ():
            src = root / part
            if src.is_dir():
                shutil.copytree(src, skill / part, ignore=shutil.ignore_patterns("__pycache__"))
            else:
                shutil.copyfile(src, skill / part)
        if root and (root / "verification.md").exists():
            shutil.copyfile(root / "verification.md", skill / "verification.md")
        task = task or prompt(case)
        proc = subprocess.run(["claude", "-p", task, *FLAGS, "--tools", TOOLS + ",Bash",
                               "--allowedTools", TOOLS, *(f"Bash({cmd})" for cmd in commands)],
                              cwd=work, capture_output=True, text=True, timeout=900)
        events = [json.loads(line) for line in proc.stdout.splitlines() if line.startswith("{")]
        result = next(e for e in events if e["type"] == "result")
        if result["is_error"] or list(result["modelUsage"]) != [MODEL]:
            raise RuntimeError(name + " " + str(result.get("result"))[:170])
        calls = [b for e in events if e["type"] == "assistant" for b in e["message"]["content"]
                 if b["type"] == "tool_use"]
        skills = [b["input"]["skill"] for b in calls if b["name"] == "Skill"]
        if skills != (["reader-doc"] if root else []):
            raise RuntimeError(name + " skill invocation " + repr(skills))
        doc = "doc." + case["format"]
        if not (work / doc).is_file():
            raise RuntimeError(f"{name} did not produce {doc}: {str(result.get('result'))[:200]}")
        shutil.copyfile(work / doc, dest / doc)
        if (work / "body.html").exists():
            shutil.copyfile(work / "body.html", dest / "body.html")
        if (work / "incident.json").is_file():
            shutil.copyfile(work / "incident.json", dest / "incident.json")
        metrics = dict(name=name, skills=skills, model=MODEL, usage=result["modelUsage"][MODEL],
                       usd=result["total_cost_usd"], duration_ms=result["duration_ms"],
                       output_sha256=digest(dest / doc), denials=len(result["permission_denials"]),
                       reads=[Path(b["input"]["file_path"]).name for b in calls if b["name"] == "Read"])
        if revision:
            import hashlib
            metrics.update(revision=revision, prompt_sha256=hashlib.sha256(task.encode()).hexdigest())
        (dest / "run.json").write_text(json.dumps(metrics, indent=2) + "\n")
        print(name, metrics["usd"], metrics["reads"], flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("before", type=Path)
    cli.add_argument("after", type=Path)
    cli.add_argument("out", type=Path)
    cli.add_argument("--arms", nargs="+", default=["before", "after"])
    cli.add_argument("--only", nargs="+", default=list(CASES))
    args = cli.parse_args()
    args.out.mkdir(exist_ok=True)
    jobs = [(c, n, arm, getattr(args, arm).resolve(), args.out.resolve()) for n in (1, 2)
            for c in args.only for arm in (args.arms if n == 1 else args.arms[::-1])]
    with ThreadPoolExecutor(4) as pool:
        futures = [pool.submit(run, job) for job in jobs]
        for f in futures:
            f.result()
