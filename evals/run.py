#!/usr/bin/env python3
"""Compare two skill revisions. See evals/README.md."""
from __future__ import annotations

import argparse
import json
import os
import random
import re
import shutil
import statistics
import subprocess
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
REPO = Path(subprocess.check_output(["git", "-C", str(SKILL), "rev-parse", "--show-toplevel"], text=True).strip())
NAME = "reader-doc"
CHECK = SKILL / "scripts" / "check.mjs"
CRITERIA = ["first", "picture", "read", "correct", "intact"]

ISOLATE = ["--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence"]


def put_skill(ref: str, dest: Path) -> None:
    """Copy runtime files only."""
    if ref == "WORK":
        shutil.copytree(SKILL, dest, ignore=shutil.ignore_patterns(".git", ".claude", ".codex", ".agents", "evals", "__pycache__"))
    else:
        rel = SKILL.relative_to(REPO)
        dest.mkdir(parents=True)
        tar = subprocess.run(["git", "-C", str(REPO), "archive", ref, str(rel)], check=True, capture_output=True).stdout
        subprocess.run(["tar", "x", "-C", str(dest), f"--strip-components={len(rel.parts)}"], input=tar, check=True)
    for name in ("evals", ".claude", ".codex", ".agents"):
        shutil.rmtree(dest / name, ignore_errors=True)
    (dest / "CHANGELOG.md").unlink(missing_ok=True)


def claude(prompt: str, cwd: Path, extra: list[str], timeout: int) -> tuple[list[dict], float]:
    t0 = time.time()
    cmd = ["claude", "-p", prompt, *ISOLATE, "--output-format", "stream-json", "--verbose", *extra]
    try:
        p = subprocess.run(cmd, cwd=cwd, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=timeout)
        raw = p.stdout
    except subprocess.TimeoutExpired as e:
        raw = (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
    events = []
    for line in raw.splitlines():
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            pass
    return events, time.time() - t0


def tool_uses(events: list[dict]) -> list[dict]:
    return [c for e in events if e.get("type") == "assistant" for c in e["message"]["content"] if c.get("type") == "tool_use"]


def final(events: list[dict]) -> dict:
    return next((e for e in reversed(events) if e.get("type") == "result"), {})


def cmd_triggers(a: argparse.Namespace) -> None:
    cases = json.loads((HERE / "triggers.json").read_text())
    root = Path(tempfile.mkdtemp(prefix="skill-trigger-"))
    skills = root / ".claude" / "skills"
    skills.mkdir(parents=True)

    # Only include sibling skills when explicitly requested.
    if a.peers:
        for d in Path(a.peers).iterdir():
            if d.name != NAME and (d / "SKILL.md").is_file():
                (skills / d.name).mkdir()
                shutil.copy(d / "SKILL.md", skills / d.name)
    put_skill(a.ref, skills / NAME)

    def one(job: tuple[int, int]) -> dict:
        i, n = job
        events, _ = claude(cases[i]["query"], root, ["--model", a.model, "--max-turns", "2", "--tools", "Skill,Read"], 180)
        used = [u["input"].get("skill", "") for u in tool_uses(events) if u["name"] == "Skill"]
        return {"i": i, "run": n, "fired": NAME in used, "used": used, "ran": bool(final(events))}

    with ThreadPoolExecutor(a.jobs) as ex:
        rows = list(ex.map(one, [(i, n) for i in range(len(cases)) for n in range(a.runs)]))
    res = []
    for i, c in enumerate(cases):
        mine = [r for r in rows if r["i"] == i and r["ran"]]
        fired = sum(r["fired"] for r in mine)
        res.append({**c, "fired": fired, "runs": len(mine), "pass": bool(mine) and (fired * 2 > len(mine)) == c["should_trigger"], "used": sorted({u for r in mine for u in r["used"]})})
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "triggers.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    for r in res:
        print("O" if r["pass"] else "X", f"{r['fired']}/{r['runs']}", "trigger" if r["should_trigger"] else "skip", r["query"][:44].replace("\n", " "), r["used"])
    print(f"{sum(r['pass'] for r in res)}/{len(res)}")
    shutil.rmtree(root)


def cmd_make(a: argparse.Namespace) -> None:
    cases = [c for c in json.loads((HERE / a.cases).read_text())["evals"] if not a.only or c["id"] in a.only]
    out = Path(a.out).resolve()
    if out == SKILL or SKILL in out.parents:
        raise ValueError("Keep output outside the skill directory")

    def one(job: tuple[dict, int]) -> str:
        c, n = job
        dest = out / f"{c['id']}-{n}"
        if dest.exists():
            raise FileExistsError(f"Choose a fresh output directory: {dest}")
        dest.mkdir(parents=True)
        root = Path(tempfile.mkdtemp(prefix="skill-make-"))
        put_skill(a.ref, root / ".claude" / "skills" / NAME)
        (root / "out").mkdir()
        if c.get("source"):
            shutil.copy(HERE / c["source"], root / "source.md")
        ask = f"{c['prompt']}\n\nUse the {NAME} skill. Save only out/doc.{c['format']}. Complete the task without follow-up questions. Do not publish."
        tools = "Skill,Read,Write,Edit,Bash,Glob,Grep"
        events, sec = claude(ask, root, ["--model", a.model, "--tools", tools, "--allowedTools", tools], 1500)
        doc = root / "out" / f"doc.{c['format']}"
        r = final(events)
        info = {"id": c["id"], "ref": a.ref, "ok": doc.is_file(), "seconds": round(sec), "cost": r.get("total_cost_usd"), "turns": r.get("num_turns")}
        if doc.is_file():
            shutil.copy(doc, dest)
            info["words"] = len(re.sub(r"<(style|script|svg)\b.*?</\1>|<[^>]+>", " ", doc.read_text(), flags=re.S).split())
            if c["format"] == "html":
                p = subprocess.run(["node", str(CHECK), str(dest / "doc.html"), "--out", str(dest / "shots"), "--json"], capture_output=True, text=True)
                info["check"] = json.loads(p.stdout) if p.returncode < 2 else {"error": p.stderr}
        (dest / "info.json").write_text(json.dumps(info, ensure_ascii=False, indent=1))
        (dest / "log.jsonl").write_text("\n".join(json.dumps(e, ensure_ascii=False) for e in events))
        shutil.rmtree(root, ignore_errors=True)
        line = f"{c['id']}-{n}: {'created' if info['ok'] else 'failed'} {info['seconds']}s ✗{info.get('check', {}).get('fails', '-')}"
        print(line, flush=True)
        return line

    with ThreadPoolExecutor(a.jobs) as ex:
        list(ex.map(one, [(c, n) for n in range(1, a.runs + 1) for c in cases]))


def cmd_judge(a: argparse.Namespace) -> None:
    cases = {c["id"]: c for c in json.loads((HERE / a.cases).read_text())["evals"]}
    rubric = (HERE / "judge.md").read_text()
    old, new = Path(a.old).resolve(), Path(a.new).resolve()
    jobs = []
    for d in sorted(old.iterdir()):
        if (new / d.name).is_dir() and d.name.rsplit("-", 1)[0] in cases:
            flip = random.random() < 0.5

            jobs += [(d.name, flip), (d.name, not flip)]

    def one(job: tuple[str, bool]) -> dict | None:
        name, flip = job
        case = cases[name.rsplit("-", 1)[0]]
        root = Path(tempfile.mkdtemp(prefix="judge-"))
        sides = {"A": new, "B": old} if flip else {"A": old, "B": new}
        for side, src in sides.items():
            (root / side).mkdir()
            if case["format"] == "html":
                for p in sorted((src / name / "shots").glob("doc-*.png")):
                    tag = p.stem[4:]

                    if tag.startswith("light") or tag.endswith("first") or int(tag.rsplit("-", 1)[1]) <= 3:
                        shutil.copy(p, root / side / f"{tag}.png")
            elif (src / name / f"doc.{case['format']}").is_file():
                shutil.copy(src / name / f"doc.{case['format']}", root / side)
        files = "\n".join(str(p.relative_to(root)) for p in sorted(root.rglob("*")) if p.is_file())
        facts = "\n".join("- " + e for e in case["expectations"])
        ask = f"{rubric}\n\n## Request\n{case.get('ask') or case['prompt']}\n\n## Facts to check\n{facts}\n\n## Files (Read all files. Give a missing side 1 on every criterion.)\n{files}"
        verdict = None
        for _ in range(2):
            events, _sec = claude(ask, root, ["--model", a.model, "--tools", "Read", "--allowedTools", "Read"], 600)
            m = re.search(r"\{.*\}", final(events).get("result") or "", re.S)
            try:
                verdict = json.loads(m.group(0)) if m else None
            except json.JSONDecodeError:
                verdict = None
            if verdict:
                break
        shutil.rmtree(root, ignore_errors=True)
        if not verdict:
            print(name, "Judging failed", flush=True)
            return None
        o, w = ("B", "A") if flip else ("A", "B")
        win = {o: "old", w: "new"}.get(verdict["winner"], "tie")
        print(name, win, verdict["why"][:80], flush=True)
        return {"name": name, "flip": flip, "old": verdict[o], "new": verdict[w], "winner": win, "why": verdict["why"], "why_sides": {"old": o, "new": w}}

    with ThreadPoolExecutor(a.jobs) as ex:
        rows = [r for r in ex.map(one, jobs) if r]
    Path(a.out).write_text(json.dumps({"old": str(old), "new": str(new), "asked": len(jobs), "rows": rows}, ensure_ascii=False, indent=1))
    show(Path(a.out))


def show(path: Path) -> None:
    d = json.loads(path.read_text())
    rows = d["rows"]
    if not rows:
        raise SystemExit("No completed comparisons")
    ids = sorted({r["name"].rsplit("-", 1)[0] for r in rows})
    print(f"\nJudging {len(rows)}/{d['asked']} completed. Mean old → new (out of 5)")
    print("| Type | " + " | ".join(CRITERIA) + " | Total(25) | Wins old:tie:new |\n|" + "---|" * (len(CRITERIA) + 3))
    for i in [*ids, "All"]:
        rs = [r for r in rows if i == "All" or r["name"].rsplit("-", 1)[0] == i]
        mean = lambda s, k: statistics.mean(r[s][k] for r in rs)  # noqa: E731
        cells = [f"{mean('old', k):.1f} → {mean('new', k):.1f}" for k in CRITERIA]
        tot = [sum(mean(s, k) for k in CRITERIA) for s in ("old", "new")]
        w = [sum(r["winner"] == x for r in rs) for x in ("old", "tie", "new")]
        print(f"| {i} | " + " | ".join(cells) + f" | {tot[0]:.1f} → {tot[1]:.1f} | {w[0]}:{w[1]}:{w[2]} |")


def main() -> None:
    os.environ.pop("CLAUDECODE", None)
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("triggers", "make", "judge"):
        s = sub.add_parser(name)
        s.add_argument("--out", required=True)
        s.add_argument("--model", default="sonnet")
        s.add_argument("--jobs", type=int, default=4)
        if name == "triggers":
            s.add_argument("--peers")
        if name == "judge":
            s.add_argument("old")
            s.add_argument("new")
        else:
            s.add_argument("--ref", default="WORK")
            s.add_argument("--runs", type=int, default=2)
        if name != "triggers":
            s.add_argument("--cases", default="evals.json")
        if name == "make":
            s.add_argument("--only", nargs="*")
    sub.add_parser("show").add_argument("file")
    a = p.parse_args()
    {"triggers": cmd_triggers, "make": cmd_make, "judge": cmd_judge, "show": lambda x: show(Path(x.file))}[a.cmd](a)


if __name__ == "__main__":
    main()
