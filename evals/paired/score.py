"""Score original reports without model calls. Never execute untrusted HTML."""
import json
import sys
import tempfile
from pathlib import Path

from collect import HERE, ROOT, digest

sys.path.insert(0, str(ROOT / "scripts"))
from review import inspect


def score(folder):
    for path in sorted(folder.glob("*.html")):
        record = json.loads(path.with_suffix(".json").read_text())
        case = HERE / "cases" / record["case"]
        assert record["output_sha256"] == digest(path)
        assert record["prompt_sha256"] == digest(case.with_suffix(".txt"))
        with tempfile.TemporaryDirectory() as tmp:
            record["checks"] = inspect(path, json.loads(case.with_suffix(".json").read_text()), Path(tmp))
        print(path.name, record["checks"], flush=True)
        yield record


if __name__ == "__main__":
    results = list(score(Path(sys.argv[1])))
    with Path(sys.argv[2]).open("x") as file:
        json.dump(results, file, indent=2)
        file.write("\n")
