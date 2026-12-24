"""Collect raw paired model outputs outside the checkout."""
import argparse
import hashlib
import json
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MODEL = "claude-sonnet-5-6"
FLAGS = ["--model", MODEL, "--setting-sources", "project", "--strict-mcp-config",
         "--no-session-persistence", "--output-format", "stream-json", "--verbose"]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def generate(prompt, cwd, tools):
    proc = subprocess.run(["claude", "-p", prompt, *FLAGS, "--tools", tools, "--allowedTools", tools],
                          cwd=cwd, capture_output=True, text=True, timeout=480, check=True)
    events = [json.loads(line) for line in proc.stdout.splitlines() if line.startswith("{")]
    result = next(e for e in events if e["type"] == "result")
    if result["is_error"] or list(result["modelUsage"]) != [MODEL]:
        raise ValueError("Failed run or unexpected model")
    usage = result["modelUsage"][MODEL]
    calls = [b for e in events if e["type"] == "assistant" for b in e["message"]["content"]
             if b["type"] == "tool_use"]
    return dict(model=MODEL, duration_ms=result["duration_ms"], usd=result["total_cost_usd"],
                input_tokens=usage["inputTokens"], output_tokens=usage["outputTokens"],
                cache_read=usage["cacheReadInputTokens"], cache_write=usage["cacheCreationInputTokens"],
                skills=[b["input"]["skill"] for b in calls if b["name"] == "Skill"],
                reads=[Path(b["input"]["file_path"]).name for b in calls if b["name"] == "Read"])


def collect(job):
    prompt, enabled, n, out = job
    name = f"{prompt.stem}-{n}-{'with' if enabled else 'without'}"
    with tempfile.TemporaryDirectory() as tmp:
        cwd = Path(tmp)
        if enabled:
            skill = cwd / ".claude/skills/reader-doc"
            skill.mkdir(parents=True)
            for item in ("SKILL.md", "types", "diagrams.md", "media.md", "sync.md", "templates", "scripts"):
                src = ROOT / item
                (shutil.copytree if src.is_dir() else shutil.copyfile)(src, skill / item)
        record = generate(prompt.read_text(), cwd, "Skill,Read,Write,Edit,Glob,Grep")
        target = out / (name + ".html")
        shutil.copyfile(cwd / "report.html", target)
        record.update(case=prompt.stem, enabled=enabled, repeat=n, prompt_sha256=digest(prompt),
                      output_sha256=digest(target), output=target.name)
        (out / (name + ".json")).write_text(json.dumps(record, indent=2) + "\n")
        print(name, record["skills"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--runs", type=int, default=3)
    args = parser.parse_args()
    args.out.mkdir()
    jobs = [(case, mode, n, args.out) for n in range(1, args.runs + 1)
            for case in sorted((HERE / "cases").glob("*.txt")) for mode in (False, True)]
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(collect, jobs))
