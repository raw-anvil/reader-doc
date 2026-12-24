"""Assemble a trusted HTML fragment and optional lane diagrams into an offline page."""
import argparse
from html.parser import HTMLParser
from html import escape, unescape
from pathlib import Path
import re
from textwrap import wrap

TEMPLATE = Path(__file__).resolve().parents[1] / "templates/page.html"


def lines_for(cell, width):
    # Reserve more room for wide capitals and full-width glyphs.
    lines = wrap(cell, width=width)
    result = []
    for line in lines:
        units = sum(16 if char in "MW@%" or not char.isascii() else
                    11 if char.isupper() else 5 if char in " il." else 9 for char in line)
        result.extend(wrap(line, width=max(1, width * 9 // 16)) if units > width * 9 else [line])
    return result


def lanes(match):
    caption = escape(unescape(match[1]))
    rows = []
    y = 4
    for line in match[2].strip().splitlines():
        if not line.strip():
            continue
        cells = [unescape(value.strip()) for value in line.split("|")]
        if not 2 <= len(cells) <= 4 or not all(cells):
            raise ValueError("Use a lane name and one to three nonempty cells per row")
        width = 644 // (len(cells) - 1)
        labels = [lines_for(c, width=(16 if i == 0 else (width - 30) // 9))
                  for i, c in enumerate(cells)]
        height = max(map(len, labels)) * 20 + 22
        for i, lines in enumerate(labels):
            x = 4 if not i else 184 + (i - 1) * width
            w = 166 if not i else width - 14
            color = "box a" if not i else "box"
            rows.append(f'<rect class="{color}" x="{x}" y="{y}" width="{w}" height="{height}" rx="7"/>')
            for j, value in enumerate(lines):
                top = y + height // 2 - (len(lines)-1)*10 + 5 + j*20
                style = "t" if not i else "m"
                left = x + (10 if not i else w//2)
                rows.append(f'<text class="{style}" x="{left}" y="{top}">{escape(value)}</text>')
        y += height + 10
    if not rows or not caption.strip():
        raise ValueError("A lane diagram needs a description and rows")
    return (f'<figure><div class="fig" tabindex="0"><svg viewBox="0 0 832 {y}" '
            f'role="img" aria-label="{caption}">{"".join(rows)}</svg></div>'
            f'<figcaption>{caption}</figcaption></figure>')


class Chapters(HTMLParser):
    """Match the template's .chapter[id] selector independently of attribute order."""
    found = False

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if values.get("id") and "chapter" in (values.get("class") or "").split():
            self.found = True


def render(body):
    # The fragment is authored HTML, not a sanitizer for untrusted input.
    heading = re.search(r"<h1>(.*?)</h1>", body, re.S)
    if not heading or re.search(r"<(?:html|main|body|script|head)\b", body, re.I):
        raise ValueError("Supply main content with one plain <h1> and no page wrapper or scripts")
    title = escape(unescape(re.sub("<[^>]+>", "", heading[1])).strip())
    if not title or body.count("<h1>") != 1:
        raise ValueError("Expected one nonempty h1")
    body = re.sub(r'<lanes title="([^"]+)">(.*?)</lanes>', lanes, body, flags=re.S)
    if "<lanes" in body:
        raise ValueError('Use <lanes title="description">rows</lanes>')
    prefix, rest = TEMPLATE.read_text().split("<main>", 1)
    _, suffix = rest.split("</main>", 1)
    prefix = prefix.replace("{{Title}}", title)
    chapters = Chapters()
    chapters.feed(body)
    if chapters.found:
        prefix = prefix.replace("<body>", '<body class="toc">')
    return prefix + "<main>\n" + body.strip() + "\n</main>" + suffix


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("fragment", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    page = render(args.fragment.read_text(encoding="utf-8"))
    with args.output.open("x", encoding="utf-8") as out:
        out.write(page)
