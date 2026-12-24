"""Freeze the human quiz against the same pages served by the live comparisons."""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# One-based item numbers from the source-verified reader quiz.
ITEMS = {"react": [2, 4, 5, 8], "spring": [3, 5, 6, 9],
         "kafka": [1, 3, 6, 7], "fastapi": [2, 5, 6, 7], "axios": [3, 4, 6, 8]}


def build():
    text = (ROOT / "evals/reader/quiz.txt").read_text()
    bundle = (ROOT / "docs/examples.json").read_bytes()
    progressive = (ROOT / "docs/disclosure.json").read_bytes()
    pages = json.loads(bundle)
    updates = json.loads(progressive)
    items = {}
    for project, numbers in ITEMS.items():
        lines = text.split(f"[{project}]\n")[1].split("\n[")[0].strip().splitlines()
        items[project] = [lines[n - 1].split("|") for n in numbers]
        for kind in ("deep", "explain"):
            assert pages[f"{project}-{kind}"]["plain"]["html"]
            assert updates[f"{project}-{kind}"]["after"]["html"]
        assert all(len(q) == 4 and len(set(q)) == 4 for q in items[project])
    data = dict(items=items, pages=hashlib.sha256(bundle).hexdigest(),
                progressive=hashlib.sha256(progressive).hexdigest(), protocol=2)
    data["version"] = hashlib.sha256(json.dumps(data).encode()).hexdigest()[:16]
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


if __name__ == "__main__":
    path = ROOT / "docs/study-data.json"
    if "--check" in sys.argv:
        if path.read_text() != build():
            raise ValueError("Rebuild the study after changing questions or previews")
    else:
        path.write_text(build())
