"""Exercise the default text check on a local trusted fixture in Chrome."""
import json
from pathlib import Path
import subprocess
import tempfile

with tempfile.TemporaryDirectory() as tmp:
    page = Path(tmp) / 'test.html'
    page.write_text("""<!doctype html><meta charset="utf-8">
    <details><summary>Visible <b>callback()</b></summary>
    <p>secretResolver()</p></details>
    <div hidden>hiddenCall()</div>
    <details open><summary>Evidence</summary><p>openCall()</p></details>
    """)
    run = subprocess.run(['node', 'scripts/check.mjs', str(page), '--json',
                          '--require-visible', 'Visible   callback()',
                          '--require-visible', 'openCall()',
                          '--require-visible', 'secretResolver()',
                          '--require-visible', 'hiddenCall()'], text=True, capture_output=True)
    assert run.returncode == 1, run.stderr
    views = json.loads(run.stdout)['views']
    assert len(views) == 3
    for view in views:
        assert view['bad'] == ['Missing from default text: secretResolver()',
                               'Missing from default text: hiddenCall()'], view
