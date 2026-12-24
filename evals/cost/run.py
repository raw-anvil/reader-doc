"""Run both revisions with identical tools and prompts. Requires Claude Code."""
import argparse
import json
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "evals/paired"))
from collect import FLAGS, MODEL, digest

COMMAND = "python3 .claude/skills/reader-doc/scripts/incident.py incident.json report.html"
TOOLS = "Skill,Read,Write,Edit,Glob,Grep"


def run(job):
    case, run_id, arm, root, out = job
    prompt = ROOT / "evals/paired/cases" / (case + ".txt")
    name = f"{case}-{run_id}-{arm}"
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        skill = work / ".claude/skills/reader-doc"
        skill.mkdir(parents=True)
        for namepart in ("SKILL.md", "scripts", "templates", "types", "diagrams.md", "media.md", "sync.md"):
            src = root / namepart
            if src.is_dir():
                shutil.copytree(src, skill / namepart, ignore=shutil.ignore_patterns("__pycache__"))
            else:
                shutil.copyfile(src, skill / namepart)
        proc = subprocess.run(["claude", "-p", prompt.read_text(), *FLAGS,
                               "--tools", TOOLS + ",Bash", "--allowedTools", TOOLS, f"Bash({COMMAND})"],
                              cwd=work, capture_output=True, text=True, timeout=480)
        events = [json.loads(line) for line in proc.stdout.splitlines() if line.startswith("{")]
        result = next(e for e in events if e["type"] == "result")
        if result["is_error"] or list(result["modelUsage"]) != [MODEL]:
            raise RuntimeError(name + " failed or changed model")
        calls = [b for e in events if e["type"] == "assistant" for b in e["message"]["content"]
                 if b["type"] == "tool_use"]
        skills = [b["input"]["skill"] for b in calls if b["name"] == "Skill"]
        if skills != ["reader-doc"]:
            raise RuntimeError(name + " missing skill invocation")
        target = out / (name + ".html")
        shutil.copyfile(work / "report.html", target)
        rendered = False
        if (work / "incident.json").is_file():
            data = out / (name + ".input.json")
            shutil.copyfile(work / "incident.json", data)
            subprocess.run(["python3", str(root / "scripts/incident.py"), str(data), str(work / "check.html")], check=True)
            rendered = digest(target) == digest(work / "check.html")
        metrics = dict(case=case, repeat=run_id, arm=arm, output=target.name, skills=skills,
                       model=MODEL, usage=result["modelUsage"][MODEL], usd=result["total_cost_usd"],
                       duration_ms=result["duration_ms"], prompt_sha256=digest(prompt),
                       output_sha256=digest(target), rendered=rendered,
                       denials=len(result["permission_denials"]),
                       reads=[Path(b["input"]["file_path"]).name for b in calls if b["name"] == "Read"])
        (out / (name + ".json")).write_text(json.dumps(metrics, indent=2) + "\n")
        print(name, metrics["usd"], rendered, metrics["reads"], flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("before", type=Path)
    cli.add_argument("after", type=Path)
    cli.add_argument("out", type=Path)
    args = cli.parse_args()
    args.out.mkdir()
    arms = [("before", args.before.resolve()), ("after", args.after.resolve())]
    jobs = [(c, n, arm, root, args.out.resolve()) for n in (1, 2, 3)
            for c in ("login", "export") for arm, root in (arms if n % 2 else arms[::-1])]
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(run, jobs))
