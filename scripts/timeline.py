"""Match explicit clock times to labels in table rows and simple SVG timelines."""
import re
from html.parser import HTMLParser

CLOCK = re.compile(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]")


class Timeline(HTMLParser):
    def __init__(self):
        super().__init__()
        self.skip = 0
        self.row = None
        self.svg = None
        self.field = None
        self.groups = []

    def handle_starttag(self, tag, attrs):
        if tag in {"head", "script", "style", "template"}:
            self.skip += 1
        if self.skip:
            return
        # HTML permits omitted table cell and row end tags.
        if tag == "tr" and self.row is not None:
            self.handle_endtag("tr")
        if tag in ("td", "th") and self.field and self.field[0] in ("td", "th"):
            self.handle_endtag(self.field[0])
        if tag == "tr":
            self.row = []
        elif tag == "svg":
            self.svg = {}
        elif tag in ("td", "th") and self.row is not None:
            self.field = (tag, self.row, [])
        elif tag == "text" and self.svg is not None:
            x = dict(attrs).get("x")
            if x:
                self.field = (tag, self.svg.setdefault(x, []), [])

    def handle_data(self, data):
        if self.field and not self.skip:
            self.field[2].append(data)

    def handle_endtag(self, tag):
        if tag in {"head", "script", "style", "template"}:
            self.skip = max(0, self.skip - 1)
            return
        if self.skip:
            return
        if tag in ("table", "tbody", "thead", "tfoot") and self.row is not None:
            self.handle_endtag("tr")
        if tag == "tr" and self.field and self.field[0] in ("td", "th"):
            self.handle_endtag(self.field[0])
        if self.field and self.field[0] == tag:
            _, group, parts = self.field
            group.append(" ".join("".join(parts).split()))
            self.field = None
        if tag == "tr" and self.row is not None:
            self.groups.append(self.row[:2])
            self.row = None
        elif tag == "svg" and self.svg is not None:
            self.groups.extend(self.svg.values())
            self.svg = None


def check_timeline(html, events):
    if not events:
        raise ValueError("Expected at least one timeline event")
    parser = Timeline()
    parser.feed(html)
    parser.close()
    for name, rule in events.items():
        expected = rule["time"]
        if not CLOCK.fullmatch(expected) or not rule["label"]:
            raise ValueError(f"Invalid event rule: {name}")
        label = re.compile(rule["label"], re.I)
        observed = set()
        for group in parser.groups:
            if any(label.match(value) for value in group):
                observed.update(value for value in group if CLOCK.fullmatch(value))
        yield dict(claim=f"{name} at {expected}", passed=observed == {expected},
                   missing=[] if expected in observed else [expected],
                   conflicts=sorted(observed - {expected}))
