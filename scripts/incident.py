"""Render a four-event, same-day incident handoff using only the standard library."""
import argparse
from html import escape
import json
from pathlib import Path
import re
from string import Template

PAGE = Path(__file__).resolve().parents[1] / "templates/incident.html"


def text(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Expected non-empty text")
    return escape(value.strip())


def render(data):
    fields = ("title", "summary", "cause", "unknowns", "followup")
    if set(data) != {*fields, "metrics", "events"}:
        raise ValueError("Expected title, summary, cause, unknowns, followup, metrics and events")
    values = {key: text(data[key]) for key in fields}
    metrics = data["metrics"]
    if not isinstance(metrics, list) or not 1 <= len(metrics) <= 3:
        raise ValueError("Expected 1–3 metrics")
    values["metrics"] = "".join(f"<p>{text(line)}</p>" for line in metrics)
    events = data["events"]
    if not isinstance(events, list) or len(events) != 4:
        raise ValueError("Expected four [HH:MM, label] pairs")
    minutes, marks, descriptions = [], [], []
    for i, event in enumerate(events):
        if not isinstance(event, list) or len(event) != 2:
            raise ValueError("Expected [HH:MM, label]")
        clock, label = event
        if not re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", clock):
            raise ValueError("Use 24-hour HH:MM")
        caption = text(label)
        if len(label) > 24:
            raise ValueError("Use event labels up to 24 characters")
        x = 110 + i * 220
        # Wide capitals can overflow a 220-unit slot even below the character cap.
        weight = sum(16 if c in "MW@%" or not c.isascii() else
                     12 if c.isupper() else 5 if c in " il." else 9 for c in label)
        if weight > 206:
            mid = len(label) // 2
            split = next((i for i in sorted(range(1, len(label)), key=lambda i: abs(i-mid))
                          if label[i] == " " and max(i, len(label)-i-1) <= 12), mid)
            caption = (f'<tspan x="{x}" y="106">{escape(label[:split])}</tspan>'
                       f'<tspan x="{x}" y="124">{escape(label[split:])}</tspan>')
        minute = int(clock[:2]) * 60 + int(clock[3:])
        if i:
            gap = minute - minutes[-1]
            if gap < 0:
                raise ValueError("Expected same-day events in time order")
            marks.append(f'<text class="gap" x="{x-110}" y="57">+{gap} min</text>')
        minutes.append(minute)
        descriptions.append(f"{clock} {text(label)}")
        marks.append(f'<circle cx="{x}" cy="78" r="8"/><text x="{x}" y="31">{clock}</text>'
                     f'<text class="label" x="{x}" y="115">{caption}</text>')
    values.update(duration=minutes[-1] - minutes[0], marks="".join(marks),
                  description=", ".join(descriptions))
    return Template(PAGE.read_text()).substitute(values)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    page = render(json.loads(args.input.read_text()))
    with args.output.open("x", encoding="utf-8") as file:
        file.write(page)
