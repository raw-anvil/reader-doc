"""Package only reviewed HTML for sandboxed, script-free previews."""
import json
import re
import sys
from pathlib import Path

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "evals/source-lab"))
from score import verify
from run import PROJECTS, HERE, task

CSP = """<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src data:; base-uri 'none'; form-action 'none'">"""


def preview(page):
    html = re.sub(r"<script\b.*?</script>", "", page, flags=re.S | re.I)
    if re.search(r"<(?:script|iframe|object|embed|base|form)\b|\son\w+\s*=|http-equiv", html, re.I):
        raise ValueError("Review active content")
    # Keep internal navigation in the preview. Source links are offered by the parent page.
    html = re.sub(r'''\s+href=["'](?!#)[^"']+["']''', "", html, flags=re.I)
    html = re.sub("<head>", "<head>" + CSP, html, count=1, flags=re.I)
    if CSP not in html:
        raise ValueError("Missing head")
    # The original JS populates the sidebar. Hide the empty shell in a static preview.
    return html.replace("</head>", """<style>
    .toc .layout{display:block!important}.toc aside.side{display:none!important}
    @media(min-width:500px) and (max-width:800px){.fig svg{min-width:0!important}}
    </style></head>""", 1)


def build(root):
    verify(root)
    data = {}
    for key, p in PROJECTS.items():
        for kind in ("explain", "deep"):
            name = key + "-" + kind
            item = dict(file=Path(p["path"]).name, sha=p["sha"], prompt=task(name),
                        source=f"https://github.com/{p['repo']}/blob/{p['sha']}/{p['path']}")
            for arm in ("plain", "skill"):
                folder = root / f"{name}-1-{arm}"
                run = json.loads((folder / "run.json").read_text())
                item[arm] = dict(html=preview((folder / "doc.html").read_text()),
                                 usd=run["usd"], tokens=run["usage"]["outputTokens"])
            data[name] = item
    return json.dumps(data, ensure_ascii=False, indent=1) + "\n"


if __name__ == "__main__":
    out = ROOT / "docs/examples.json"
    content = build(HERE / "results")
    if "--check" in sys.argv:
        if out.read_text() != content:
            raise ValueError("Preview data changed")
    else:
        out.write_text(content)
