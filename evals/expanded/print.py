"""Print a trusted fixture, optionally replaying the reviewed Spring fragment."""
from html import unescape
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
from page import render


def check(tmp, body):
    chrome = (os.getenv('CHROME_PATH') or shutil.which('google-chrome') or
              shutil.which('chromium') or '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
    html, pdf = tmp / 'page.html', tmp / 'page.pdf'
    html.write_text(render(body).replace('</head>',
                    '<style>@page { size: A4; margin: 12mm }</style></head>'))
    subprocess.run([chrome, '--headless=new', '--no-first-run', '--disable-extensions',
                    f'--user-data-dir={tmp / "profile"}', '--no-pdf-header-footer',
                    f'--print-to-pdf={pdf}', html.as_uri()], check=True, timeout=60)
    text = subprocess.check_output(['pdftotext', '-raw', pdf, '-'], text=True)
    excerpts = re.findall(r'<pre[^>]*>(.*?)</pre>', body, re.S)
    assert excerpts
    for index, excerpt in enumerate(excerpts):
        code = unescape(re.sub('<[^>]+>', '', excerpt))
        assert ''.join(code.split()) in ''.join(text.split()), f'Incomplete excerpt {index + 1}'
    print(f'{len(excerpts)} complete PDF excerpts')
    pdf.unlink()


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as folder:
        check(Path(folder), '<h1>Proof</h1>' + ''.join(
            f'<details name="group" {op}><summary>Example {i}</summary>'
            f'<pre class="code"><code>Check{i}{"X"*200}End{i}</code></pre></details>'
            for i, op in enumerate(['open', '', ''])))
        if '--replay' in sys.argv:
            check(Path(folder), (ROOT / 'evals/dispatch/results/spring-deep-1-after/body.html').read_text())
