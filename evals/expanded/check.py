"""Chrome tests for expanded checks. Pass --replay to render a reviewed Spring fragment."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
from page import render


def inspect(page, out, *flags):
    run = subprocess.run(['node', ROOT / 'scripts/check.mjs', page, '--json', '--out', out, *flags],
                         capture_output=True, text=True, timeout=150)
    assert run.returncode in (0, 1), run.stderr
    result = json.loads(run.stdout)
    assert run.returncode == int(bool(result['fails']))
    views = {v['view']: v for v in result['views']}
    assert list(views)[:3] == ['light', 'dark', 'phone']
    for key, view in views.items():
        assert all(Path(path).exists() and key in Path(path).name for path in view['shots'])
    return views


def fixture(tmp):
    page = tmp / 'fold.html'
    page.write_text(render('''<h1>Call path</h1>
    <details name="group"><summary>First</summary><div>privateCall()</div>
    <details><summary>Nested</summary><p>{{unfinished}}</p></details></details>
    <details name="group"><summary>Second</summary>
    <div style="width:90px;white-space:nowrap;overflow:hidden">Clipping inside a closed fold</div>
    <pre class="code">''' + 'x' * 300 + '''</pre></details>'''))
    views = inspect(page, tmp, '--expanded', '--require-visible', 'privateCall()')
    assert len(views) == 6
    for key, view in views.items():
        if key.endswith('-expanded'):
            assert view['info']['opened'] == 3
            assert len(view['bad']) == 2, view
            assert any('Unfilled placeholder' in issue for issue in view['bad'])
            assert any('Clipped text: Clipping' in issue for issue in view['bad'])
        else:
            assert view['bad'] == ['Missing from default text: privateCall()'], view
    # Simulate repeated preview and cancellation without a system print dialog.
    grouped = render('''<h1>Print preview</h1>
    <details name="group" open><summary>First</summary><p>One</p></details>
    <details name="group"><summary>Second</summary><p>Two</p></details>''')
    probe = '''<script>
    const folds = [...document.querySelectorAll('main details')];
    let restored = true;
    for (let i = 0; i < 2; i++) {
      window.dispatchEvent(new Event('beforeprint'));
      window.dispatchEvent(new Event('beforeprint'));
      const expanded = folds.every(d => d.open);
      window.dispatchEvent(new Event('afterprint'));
      if (!expanded || !folds[0].open || folds[1].open ||
          !folds.every(d => d.getAttribute('name') === 'group')) {
        restored = false;
      }
    }
    if (restored) document.querySelector('h1').textContent = 'State restored';
    </script>'''
    page.write_text(grouped.replace('</body>', probe + '</body>'))
    views = inspect(page, tmp, '--require-visible', 'State restored')
    assert all(not view['bad'] for view in views.values()), views
    page.write_text(render('<h1>No hidden evidence</h1>'))
    assert len(inspect(page, tmp, '--expanded')) == 3


def replay(tmp):
    folder = ROOT / 'evals/dispatch/results/spring-deep-1-after'
    page = tmp / 'updated.html'
    body = (folder / 'body.html').read_text()
    page.write_text(render(body))
    def main(path):
        return path.read_text().split('<main>', 1)[1].split('</main>', 1)[0]
    assert main(page) == main(folder / 'doc.html')
    for path in [folder / 'doc.html', page]:
        views = inspect(path, tmp, '--expanded', '--require-visible', 'onApplicationEvent',
                        '--require-visible', 'ResolvableType.forInstance')
        assert len(views) == 6
        for key, view in views.items():
            print(path.name, key, len(view['bad']), 'issues')
            if key.endswith('-expanded'):
                assert view['info']['opened'] == 5
            if path == page or not key.endswith('-expanded'):
                assert not view['bad'], view
            else:
                assert len(view['bad']) == 5 and all(issue.startswith('Clipped text:') for issue in view['bad'])


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as temp:
        fixture(Path(temp))
        if '--replay' in sys.argv:
            replay(Path(temp))
