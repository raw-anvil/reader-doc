"""Replay matched single-file explanatory runs. Collection is opt-in and paid."""
import argparse
import hashlib
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / 'disclosure'
sys.path.insert(0, str(BASE))
from generate import generate, REVISIONS, PROJECTS, task
from measure import read, digest, MODEL

NEW = 'fdee44830635e9dfb32eace07af25d456e494786'


DISPATCH = 'c8b8e87636f89b7dc8fd3140f0cde3b09226e6b1'


def name(project):
    return project + '-explain-1-after'


def verify(folder, revision, project):
    run = json.loads((folder / 'run.json').read_text())
    prompt = task(project + '-explain')
    if (run['model'] != MODEL or run['revision'] != revision or run['skills'] != ['reader-doc']
            or run['name'] != name(project) or run['output_sha256'] != digest(folder / 'doc.html')
            or run['prompt_sha256'] != hashlib.sha256(prompt.encode()).hexdigest()
            or Path(PROJECTS[project]['path']).name not in run['reads']):
        raise ValueError(folder)
    return run


def score(root, revision, project):
    folder = root / 'results' / name(project)
    run = verify(folder, revision, project)
    closed, full = [read(folder / 'doc.html', mode, False, root) for mode in ('closed','full')]
    return [closed['words'], full['words'], closed['correct'], full['correct'],
            run['usage']['outputTokens'], run['duration_ms']/1000, run['usd']]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--generate', action='store_true', help='Paid generation for missing cases')
    parser.add_argument('--collect', action='store_true', help='Paid readings for missing cases')
    args = parser.parse_args()
    for root, revision, projects in [(HERE, NEW, PROJECTS), (HERE / 'dispatch', DISPATCH, ['spring'])]:
        if args.generate:
            root.mkdir(exist_ok=True)
            generate(root / 'results', [name(p) for p in projects], dict(REVISIONS, after=revision))
        if args.collect:
            with ThreadPoolExecutor(4) as pool:
                jobs = []
                for project in projects:
                    folder = root / 'results' / name(project)
                    verify(folder, revision, project)
                    for mode in ('closed', 'full'):
                        jobs.append(pool.submit(read, folder / 'doc.html', mode, True, root))
                for job in jobs:
                    job.result()
    if not (args.generate or args.collect):
        for root, rev in [(BASE, REVISIONS['after']), (HERE, NEW), (HERE / 'dispatch', DISPATCH)]:
            projects = ['spring'] if rev == DISPATCH else PROJECTS
            rows = [score(root, rev, project) for project in projects]
            print(rev, 'closed words, full words, closed correct, full correct, output tokens, seconds, USD')
            for project, row in zip(projects, rows):
                print(project, *row)
            print('Total', *map(sum, zip(*rows)))
