"""Paid selection test. No skill name or invocation request is added to the query."""
import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from bench import HERE, REVS, ROOT
from collect import FLAGS, MODEL

QUERIES = json.loads((HERE.parent / "triggers.json").read_text()) + [
    dict(query="Draft a Slack announcement for the team. Our library closes at 4 pm today. Return loans tomorrow.", should_trigger=True),
    dict(query="밤 11시 50분에 검색이 멈췄고 다음 날 0시 5분에 복구됐어. 팀에 공유할 장애 보고서로 정리해 줘.", should_trigger=True),
]


def probe(job):
    i, n, archive = job
    with tempfile.TemporaryDirectory() as tmp:
        skill = Path(tmp) / ".claude/skills/reader-doc"
        skill.mkdir(parents=True)
        subprocess.run(["tar", "x", "-C", skill], input=archive, check=True)
        p = subprocess.run(["claude", "-p", QUERIES[i]["query"], *FLAGS, "--max-turns", "2",
                            "--tools", "Skill,Read", "--allowedTools", "Skill,Read"],
                           cwd=tmp, capture_output=True, text=True, timeout=180)
    events = [json.loads(s) for s in p.stdout.splitlines() if s.startswith("{")]
    result = next(e for e in events if e["type"] == "result")
    if list(result["modelUsage"]) != [MODEL] or result["subtype"] not in ("success", "error_max_turns"):
        raise ValueError((i, n, result["subtype"]))
    skills = [b["input"]["skill"] for e in events if e["type"] == "assistant"
              for b in e["message"]["content"] if b["type"] == "tool_use" and b["name"] == "Skill"]
    return dict(index=i, repeat=n, skills=skills, stop=result["subtype"], usd=result["total_cost_usd"])


if __name__ == "__main__":
    dest = Path(sys.argv[1])
    dest.mkdir()
    archive = subprocess.check_output(["git", "archive", REVS["after"], "SKILL.md", "scripts",
                                       "templates", "types", "diagrams.md", "sync.md", "media.md",
                                       "verification.md"], cwd=ROOT)
    with ThreadPoolExecutor(4) as pool:
        futures = [pool.submit(probe, (i, n, archive)) for n in range(1, 4) for i in range(len(QUERIES))]
        for f in futures:
            row = f.result()
            print(row, flush=True)
            (dest / f'{row["index"]:02}-{row["repeat"]}.json').write_text(json.dumps(row))
    trials = [json.loads(p.read_text()) for p in sorted(dest.glob("??-?.json"))]
    output = dict(model=MODEL, revision=REVS["after"], queries=QUERIES, trials=trials)
    (dest / "selection.json").write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n")
