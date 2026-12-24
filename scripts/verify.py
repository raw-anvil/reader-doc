"""Offline smoke tests for the distribution, installer and all seven figures."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
assert len(list(Path("types").glob("*.md"))) == 9
assert len(json.loads(Path("evals/evals.json").read_text())["evals"]) == 9
assert len(json.loads(Path("evals/triggers.json").read_text())) == 18
for doc in [*Path(".").glob("*.md"), *Path("types").glob("*.md"), *Path("evals").glob("*.md"), *Path("examples").rglob("*.md")]:
    for link in re.findall(r'\]\(([^)]+)\)', doc.read_text()):
        if "://" not in link:
            assert (doc.parent / link.split("#")[0]).exists(), link
for host in [".claude", ".codex"]:
    for asset in ("SKILL.md", "types", "scripts", "templates", "evals", "media.md", "diagrams.md", "sync.md", "verification.md"):
        assert (ROOT / host / "skills/reader-doc" / asset).samefile(ROOT / asset)

with tempfile.TemporaryDirectory() as tmp:
    home = Path(tmp)
    env = dict(os.environ, HOME=tmp)
    for target in ("claude", "codex", "both"):
        subprocess.run(["sh", "install.sh", target], env=env, check=True)
    for host in (".claude", ".codex", ".agents"):
        assert (home / host / "skills/reader-doc/SKILL.md").samefile(ROOT / "SKILL.md")
    existing = home / ".claude/skills/reader-doc"
    existing.unlink()
    existing.mkdir()
    assert subprocess.run(["sh", "install.sh"], env=env, capture_output=True).returncode == 1
    assert existing.is_dir() and not existing.is_symlink()

    figures = []
    for path in sorted(Path("templates/figures").glob("*.svg")):
        svg = path.read_text()
        assert ET.fromstring(svg).attrib["aria-label"]
        svg = svg.replace('id="ah"', f'id="{path.stem}"').replace('#ah)', f'#{path.stem})')
        figures.append(f'<section class="sec"><h2>{path.stem}</h2><figure class="wide"><div class="fig">{svg}</div></figure></section>')
    assert len(figures) == 7
    template = Path("templates/page.html").read_text().replace("{{Title}}", "Figure review")
    page = home / "figures.html"
    page.write_text(re.sub(r"<main>.*?</main>", "<main>" + "".join(figures) + "</main>", template, flags=re.S))
    subprocess.run(["node", "scripts/check.mjs", str(page), "--out", str(home / "shots")], check=True)

    records = json.loads(Path("examples/runs.json").read_text())["runs"]
    assert len(records) == 6 and len({r["model"] for r in records}) == 1
    for record in records:
        for key in ("prompt", "output"):
            data = (Path("examples") / record[key]).read_bytes()
            assert hashlib.sha256(data).hexdigest() == record[key + "_sha256"]
    for task in ("html", "slack", "slack-auto"):
        pair = [r for r in records if r["prompt"] == task + "-prompt.txt"]
        assert len(pair) == 2 and {r["reader_doc_available"] for r in pair} == {True, False}
        for r in pair:
            invoked = ["Skill", "reader-doc"] in r["tool_calls"]
            assert invoked == (r["reader_doc_available"] and task != "slack-auto")
    for example in (Path("examples/without.html"), Path("examples/report.html")):
        subprocess.run(["node", "scripts/check.mjs", str(example), "--out", str(home / "report")], check=True)

    # Retain the exact model outputs, even if future renderers change their layout.
    guide = Path("examples/p-limit")
    experiment = json.loads((guide / "runs.json").read_text())
    samples = experiment["runs"]
    assert len(samples) == 4 and len({item["model"] for item in samples}) == 1
    for task in ("explain", "deep"):
        pair = [item for item in samples if item["prompt"] == task + ".txt"]
        assert len(pair) == 2 and {r["reader_doc_available"] for r in pair} == {True, False}
        for item in pair:
            for field in ("prompt", "output"):
                payload = (guide / item[field]).read_bytes()
                assert hashlib.sha256(payload).hexdigest() == item[field + "_sha256"]
            assert (guide / item["output"]).with_suffix(".png").is_file()
            calls = item["tool_calls"]
            assert ["Read", "index.js"] in calls and ["Read", "test.js"] in calls
            assert (["Skill", "reader-doc"] in calls) == item["reader_doc_available"]
            if item["reader_doc_available"]:
                assert ["Read", task + ".md"] in calls
