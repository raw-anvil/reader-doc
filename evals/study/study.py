"""Build local reader trials or score exported responses. Standard library only."""
import argparse
import hashlib
import json
import random
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAIRED = HERE.parent / "paired"
PROTOCOL = "handoff-v1"
# Correct answer first, shuffled when building the participant copy.
QUESTIONS = {
    "login": [
        ("How long after failures began did the alert fire?", ["12 min", "7 min", "26 min", "45 min"]),
        ("What does 38% measure?", ["Peak login failure rate", "Share of users affected", "Average failure rate", "Payment failure rate"]),
        ("What do we know about the cause?", ["An expired certificate was confirmed", "Certificate expiry is only suspected", "A payment outage was confirmed", "The cause is unknown"]),
        ("Which update can support send?", ["Login recovered and payments were unaffected", "Payments are still down", "Login recovered at 09:58", "38% of users lost access"]),
    ],
    "export": [
        ("How long after failures began did the alert fire?", ["6 min", "9 min", "21 min", "30 min"]),
        ("What does 8% measure?", ["Share of failed export attempts", "Share of customers affected", "Peak database utilization", "Checkout failure rate"]),
        ("What do we know about the cause?", ["Pool exhaustion is unconfirmed", "Pool exhaustion was confirmed", "The rollback caused the incident", "Checkout caused the incident"]),
        ("Which update can support send?", ["Exports recovered and checkout was unaffected", "Checkout is still down", "Exports recovered at 14:31", "72 customers lost access"]),
    ],
}


def instrument_version():
    """Prevent silently pooling trials after questions or stimulus files change."""
    records = json.loads((PAIRED / "results/runs.json").read_text())
    stimuli = sorted((r["output"], r["output_sha256"]) for r in records)
    content = json.dumps([PROTOCOL, QUESTIONS, stimuli], sort_keys=True)
    return PROTOCOL + "-" + hashlib.sha256(content.encode()).hexdigest()[:16]


VERSION = instrument_version()


def design(slot):
    if type(slot) is not int or not 1 <= slot <= 12:
        raise ValueError("Invalid schedule slot")
    repeat, variant = divmod(slot - 1, 4)
    cases = ["login", "export"]
    if variant & 1:
        cases.reverse()
    return [(case, repeat + 1, bool(variant & 2) ^ bool(i)) for i, case in enumerate(cases)]


def trial(case, repeat, enabled):
    name = f"{case}-{repeat}-{'with' if enabled else 'without'}.html"
    raw = (PAIRED / "results/reports" / name).read_bytes()
    records = json.loads((PAIRED / "results/runs.json").read_text())
    record, = [r for r in records if r["output"] == name]
    if hashlib.sha256(raw).hexdigest() != record["output_sha256"]:
        raise ValueError("Report differs from recorded run")
    options = []
    for index, (question, answers) in enumerate(QUESTIONS[case]):
        choices = answers.copy()
        random.Random(f"{VERSION}-{case}-{repeat}-{index}").shuffle(choices)
        options.append([question, choices])
    return {"page": raw.decode(), "questions": options}


def build(folder):
    folder.mkdir()
    template = (HERE / "session.html").read_text()
    for slot in range(1, 13):
        data = dict(version=VERSION, slot=slot, tasks=[trial(*t) for t in design(slot)])
        payload = json.dumps(data).replace("<", r"\u003c")
        (folder / f"session-{slot:02}.html").write_text(template.replace("/*DATA*/", payload))


def score(data):
    if data["version"] != VERSION or len(data["answers"]) != 2:
        raise ValueError("Unexpected study version or incomplete session")
    rows = {}
    for item, (case, repeat, enabled) in zip(data["answers"], design(data["slot"])):
        elapsed = item["ms"]
        picks = item["choices"]
        if type(elapsed) is not int or elapsed <= 0 or len(picks) != 4:
            raise ValueError("Invalid time or answer count")
        if type(item["interrupted"]) is not bool:
            raise ValueError("Missing interruption flag")
        correct = []
        for choice, (_, options) in zip(picks, QUESTIONS[case]):
            if choice not in options:
                raise ValueError("Unknown response")
            correct.append(choice == options[0])
        rows[enabled] = (sum(correct), elapsed / 1000, item["interrupted"], correct[-1])
    return rows


def summarize(folder):
    files = sorted(folder.glob("reader-*.json"))
    if not files:
        raise ValueError("No reader exports")
    seen = set()
    pairs = []
    slots = []
    for path in files:
        data = json.loads(path.read_text())
        key = data["session"]
        if not isinstance(key, str) or not key or key in seen:
            raise ValueError("Missing or duplicate session ID")
        seen.add(key)
        pairs.append(score(data))
        slots.append(data["slot"])
    print("Sessions:", len(pairs), "Slot counts:", [slots.count(i) for i in range(1, 13)])
    if len({slots.count(i) for i in range(1, 13)}) > 1:
        print("Incomplete balance. Interpret as a pilot.")
    clean = [p for p in pairs if not any(row[2] for row in p.values())]
    for enabled in (False, True):
        print("Skill" if enabled else "Baseline",
              "correct", sum(p[enabled][0] for p in pairs), "/", len(pairs) * 4,
              "support decisions", sum(p[enabled][3] for p in pairs), "/", len(pairs))
    print("Uninterrupted pairs:", len(clean))
    for label, group in [("All uninterrupted", clean),
                         ("Both perfect", [p for p in clean if p[0][0] == p[1][0] == 4])]:
        if group:
            delta = statistics.median(p[True][1] - p[False][1] for p in group)
            print(f"{label} (n={len(group)}), median paired seconds, skill minus baseline: {delta:+.2f}")
        else:
            print(label, "no eligible pairs")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=["build", "summarize"])
    cli.add_argument("folder", type=Path)
    args = cli.parse_args()
    (build if args.action == "build" else summarize)(args.folder)
