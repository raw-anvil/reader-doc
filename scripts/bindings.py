"""Reviewer-defined bindings for quantities, directed causes and certainty."""
import re
from decimal import Decimal
from html.parser import HTMLParser


class Blocks(HTMLParser):
    """Keep inline labels together without joining unrelated paragraphs or rows."""
    boundaries = set("p div section tr li h1 h2 h3 h4 h5 h6 article ul ol svg figure br hr".split())
    ignored = {"head", "script", "style", "template"}

    def __init__(self):
        super().__init__()
        self.skip = 0
        self.blocks = [[]]

    def handle_starttag(self, tag, attrs):
        if tag in self.ignored:
            self.skip += 1
        if not self.skip and tag in {"td", "th", "text"}:
            self.blocks[-1].append(" ")
        if not self.skip and tag in self.boundaries and self.blocks[-1]:
            self.blocks.append([])

    def handle_endtag(self, tag):
        if tag in self.ignored:
            self.skip = max(0, self.skip - 1)
        elif not self.skip and tag in self.boundaries and self.blocks[-1]:
            self.blocks.append([])

    def handle_data(self, text):
        if self.skip or not text:
            return
        parts = self.blocks[-1]
        # Preserve a number split by inline emphasis, including a sign or decimal.
        if (parts and parts[-1] and parts[-1][-1] in "0123456789.,+−-"
                and text[0] in "0123456789.,%"):
            parts[-1] += text
        else:
            parts.append(text)


NUMBER = r"(?<![\w.,+−-])(?P<value>[+−-]?(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.[0-9]+)?)(?![\w]|[.,][0-9])"


def number(value):
    text = str(value)
    if not re.fullmatch(NUMBER, text):
        raise ValueError(f"Expected a decimal number, got {text!r}")
    return Decimal(text.replace(",", "").replace("−", "-"))


def patterns(rule):
    kind = rule["kind"]
    if kind == "quantity":
        expected = number(rule["value"])
        for template in rule["patterns"]:
            if template.count("{value}") != 1:
                raise ValueError("Quantity templates need exactly one {value}")
            yield template.replace("{value}", NUMBER), expected
    elif kind == "cause":
        cause, effect = rule["cause"], rule["effect"]
        if not cause or not effect or cause == effect:
            raise ValueError("A cause and a distinct effect are required")
        for template in rule["patterns"]:
            if any(template.count(key) != 1 for key in ("{cause}", "{effect}")):
                raise ValueError("Causal templates need {cause} and {effect}")
            for left, right, valid in ((cause, effect, True), (effect, cause, False)):
                yield template.replace("{cause}", f"(?:{left})").replace("{effect}", f"(?:{right})"), valid
    elif kind == "certainty":
        if rule["expected"] not in ("confirmed", "tentative") or not rule["subject"]:
            raise ValueError("Specify a subject and expected certainty")
        for state in ("confirmed", "tentative"):
            if not rule[state]:
                raise ValueError("Both certainty states need patterns")
            for template in rule[state]:
                if template.count("{subject}") != 1:
                    raise ValueError("Certainty templates need {subject}")
                yield template.replace("{subject}", f"(?:{rule['subject']})"), state == rule["expected"]
    else:
        raise ValueError(f"Unknown binding kind: {kind}")


def check_bindings(html, rules):
    if not rules:
        raise ValueError("Supply at least one binding")
    parser = Blocks()
    parser.feed(html)
    parser.close()
    blocks = [" ".join(" ".join(parts).split()) for parts in parser.blocks if parts]
    for label, rule in rules.items():
        matches = set()
        conflicts = set()
        compiled = list(patterns(rule))
        if not compiled:
            raise ValueError(f"No patterns for {label}")
        for expression, expected in compiled:
            regex = re.compile(expression, re.I)
            for text in blocks:
                for match in regex.finditer(text):
                    valid = expected
                    if rule["kind"] == "quantity":
                        valid = number(match["value"]) == expected
                    (matches if valid else conflicts).add(match.group())
        for pattern in rule.get("forbid", []):
            for text in blocks:
                conflicts.update(m.group() for m in re.finditer(pattern, text, re.I))
        reference = {"quantity": rule.get("value"), "certainty": rule.get("expected"),
                     "cause": "source direction"}[rule["kind"]]
        claim = f"{label} ({reference})"
        yield dict(claim=claim, passed=bool(matches) and not conflicts, evidence=sorted(matches),
                   missing=[] if matches else [claim], conflicts=sorted(conflicts))
