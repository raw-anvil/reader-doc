"""Exercise manual project installation in disposable homes and projects."""
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
HOSTS = {'.claude', '.codex', '.agents'}


def run(*args, expected=0):
    result = subprocess.run(['sh', ROOT / 'install.sh', *args], cwd=work, text=True,
                            capture_output=True, env=dict(os.environ, HOME=str(home)))
    assert result.returncode == expected, result
    assert not list(home.iterdir()), 'Project command touched personal installation'


with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp)
    home = work / 'temporary home'
    home.mkdir()
    for target, hosts in [('claude', {'.claude'}), ('codex', {'.codex', '.agents'}),
                          ('both', HOSTS), ('', HOSTS)]:
        folder = work / ('project ' + target if target else '-project')
        folder.mkdir()
        args = [target] if target else []
        run(*args, '--project', folder.name)
        run(*args, '--project', folder)
        assert {entry.name for entry in folder.iterdir()} == hosts
        for host in hosts:
            link = folder / host / 'skills/reader-doc'
            assert link.is_symlink() and link.samefile(ROOT)
            assert (link / 'SKILL.md').samefile(ROOT / 'SKILL.md')
            assert (link / 'scripts/page.py').samefile(ROOT / 'scripts/page.py')

    for args in [('both', '--project'), ('claude', '--project', ''),
                 ('codex', '--project', 'missing'), ('both', '--typo', 'project both'),
                 ('both', 'extra'), ('--project', '.', 'extra')]:
        run(*args, expected=2)
    assert not (work / 'missing').exists()

    for conflict in ['existing', 'dangling', 'parent', 'file']:
        project = work / conflict
        project.mkdir()
        parent = project / '.agents'
        if conflict == 'parent':
            parent.symlink_to(home)
        elif conflict == 'file':
            parent.write_text('keep')
        else:
            dest = parent / 'skills/reader-doc'
            dest.parent.mkdir(parents=True)
            if conflict == 'existing':
                dest.mkdir()
            else:
                dest.symlink_to(work / 'missing')
        run('both', '--project', project, expected=1)
        assert list(project.iterdir()) == [parent]
        if conflict == 'existing':
            assert dest.is_dir() and not dest.is_symlink()
        elif conflict == 'dangling':
            assert dest.is_symlink() and not dest.exists()
        elif conflict == 'file':
            assert parent.read_text() == 'keep'
        else:
            assert parent.is_symlink()
