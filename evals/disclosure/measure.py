"""Collect two independent readings per document, or verify them offline."""
import argparse
import hashlib
import json
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from statistics import mean

from generate import REVISIONS, PROJECTS, task
from collect_docs import MODEL, digest
from build import preview

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "reader"))
import reader


class Reading(HTMLParser):
    """Keep summary labels in the closed view. Ignore navigation and styling."""
    def __init__(self, full):
        super().__init__()
        self.full = full
        self.main = False
        self.stack = []
        self.parts = []
        self.folds = 0

    def handle_starttag(self, tag, attrs):
        if tag == "main":
            self.main = True
        if not self.main:
            return
        if tag == "details":
            closed = "open" not in dict(attrs)
            self.stack.append([closed, False])
            self.folds += closed
        elif tag == "summary" and self.stack:
            self.stack[-1][1] = True

    def handle_endtag(self, tag):
        if tag == "main":
            self.main = False
        if self.main and self.stack:
            if tag == "summary":
                self.stack[-1][1] = False
            if tag == "details":
                self.stack.pop()

    def handle_data(self, data):
        if self.main and (self.full or not any(closed and not label for closed, label in self.stack)):
            self.parts.append(data)


def passage(doc, mode):
    parser = Reading(mode == "full")
    parser.feed(preview(doc.read_text()))
    text = reader.normalize(" ".join(parser.parts))
    if parser.stack or not text:
        raise ValueError(doc)
    return text, parser.folds


def read(doc, mode, collect, archive=HERE):
    text, folds = passage(doc, mode)
    folder = archive / "answers" / mode
    path = folder / (doc.parent.name + ".json")
    content = "<main>" + escape(text) + "</main>"
    if collect and not path.exists():
        folder.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / doc.parent.name / "doc.html"
            copy.parent.mkdir()
            copy.write_text(content)
            reader.trial(copy, folder)
    record = json.loads(path.read_text())
    scores = reader.grade(record["answers"], reader.quiz(doc.parent.name.split("-")[0])[1], text)
    if (record["model"] != reader.MODEL or record["sha256"] != hashlib.sha256(content.encode()).hexdigest()
            or record["scores"] != scores):
        raise ValueError(path)
    return dict(words=len(text.split()), folds=folds, correct=scores[0], cited=scores[1])


def build():
    results = {}
    for project, info in PROJECTS.items():
        for kind in ("explain", "deep"):
            key = project + "-" + kind
            pair = results[key] = {}
            for arm, rev in REVISIONS.items():
                folder = HERE / "results" / f"{key}-1-{arm}"
                doc = folder / "doc.html"
                run = json.loads((folder / "run.json").read_text())
                if (run["revision"] != rev or run["model"] != MODEL or run["skills"] != ["reader-doc"]
                        or run["name"] != folder.name or run["output_sha256"] != digest(doc)
                        or run["prompt_sha256"] != hashlib.sha256(task(key).encode()).hexdigest()
                        or Path(info["path"]).name not in run["reads"]):
                    raise ValueError(folder)
                pair[arm] = dict(html=preview(doc.read_text()), usd=run["usd"],
                                 tokens=run["usage"]["outputTokens"], seconds=run["duration_ms"]/1000,
                                 closed=read(doc, "closed", False), full=read(doc, "full", False))
    for arm in REVISIONS:
        rows = [pair[arm] for pair in results.values()]
        print(arm, {key: round(mean(r[key] for r in rows), 3) for key in ("usd", "tokens", "seconds")})
        for mode in ("closed", "full"):
            print(mode, {k: sum(r[mode][k] for r in rows) for k in rows[0][mode]})
    return json.dumps(results, indent=1, ensure_ascii=False) + "\n"


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--collect", action="store_true", help="Paid reader calls for completed generations")
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    if args.collect:
        with ThreadPoolExecutor(4) as pool:
            jobs = [pool.submit(read, run.parent / "doc.html", mode, True)
                    for run in sorted((HERE / "results").glob("*/run.json"))
                    if Path(PROJECTS[run.parent.name.split("-")[0]]["path"]).name in json.loads(run.read_text())["reads"]
                    for mode in ("closed", "full")]
            for job in jobs:
                job.result()
    else:
        target = Path("docs/disclosure.json")
        content = build()
        if args.write:
            target.write_text(content)
        elif target.read_text() != content:
            raise ValueError("Rebuild disclosure previews with --write")
