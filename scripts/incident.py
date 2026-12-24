"""Render an English or Korean incident handoff using only the standard library."""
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
    lang = data.get("lang", "ko" if re.search("[가-힣]", str(data.get("title"))) else "en")
    if lang not in ("ko", "en"):
        raise ValueError("Use lang en or ko")
    ko = lang == "ko"
    fields = ("title", "summary", "cause", "unknowns", "followup")
    if set(data) - {"lang"} != {*fields, "metrics", "events"}:
        raise ValueError("Expected title, summary, cause, unknowns, followup, metrics and events")
    values = {key: text(data[key]) for key in fields}
    metrics = data["metrics"]
    if not isinstance(metrics, list) or not 1 <= len(metrics) <= 3:
        raise ValueError("Expected 1–3 metrics")
    values["metrics"] = "".join(f"<p>{text(line)}</p>" for line in metrics)
    events = data["events"]
    if not isinstance(events, list) or len(events) < 2:
        raise ValueError("Expected at least two [HH:MM, label] pairs")
    points = []
    for event in events:
        if not isinstance(event, list) or len(event) != 2:
            raise ValueError("Expected [HH:MM, label]")
        stamp, label = event
        match = re.fullmatch(r"(?:(?:[+])([1-9][0-9]{0,3}) )?([01][0-9]|2[0-3]):([0-5][0-9])", stamp)
        if not match:
            raise ValueError("Expected HH:MM or +N HH:MM")
        day, hour, minute = match.groups()
        elapsed = int(day or 0) * 1440 + int(hour) * 60 + int(minute)
        if points and elapsed < points[-1][0]:
            raise ValueError("Events out of order. Mark later days explicitly with +N HH:MM")
        if not points and day:
            raise ValueError("Start on day zero")
        points.append((elapsed, day, stamp[-5:], text(label)))

    start = points[0][0]
    span = points[-1][0] - start
    rows = []
    unit = "분" if ko else " min"
    for i, (minute, day, clock, label) in enumerate(points):
        x = 8 + 384 * (minute - start) / max(1, span)
        gap = f"+{minute - points[i-1][0]}{unit}" if i else "—"
        next_day = (f"+{day}일" if ko else f"+{day}d") if day else ""
        rows.append(f'<tr><th scope="row">{clock}</th><td>{label}</td><td>{next_day}</td>'
                    f'<td>{gap}</td><td class="plot"><svg viewBox="0 0 400 20" aria-hidden="true">'
                    f'<path d="M8 10H392"/><circle cx="{x:.3f}" cy="10" r="7"/></svg></td></tr>')
    values.update(lang=lang, rows="".join(rows), duration=f"{span}{unit}",
                  heading="장애 인수인계" if ko else "INCIDENT HANDOFF",
                  period="경과 시간" if ko else "Elapsed",
                  caption="점의 위치는 첫 이벤트부터의 경과 시간입니다. 간격은 직전 이벤트 기준입니다." if ko else
                          "Dots show elapsed time from the first event. Gaps are measured from the previous event.",
                  time="시각" if ko else "Time", event="이벤트" if ko else "Event",
                  day="일차" if ko else "Day", gap="간격" if ko else "Gap",
                  evidence="원인과 근거" if ko else "Cause and evidence",
                  pending="미확인 사항" if ko else "Still unknown", action="후속 조치" if ko else "Follow-up")
    return Template(PAGE.read_text()).substitute(values)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    page = render(json.loads(args.input.read_text()))
    with args.output.open("x", encoding="utf-8") as file:
        file.write(page)
