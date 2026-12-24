"""Verify the dispatch follow-up from the root. Optional generation and reading are paid."""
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
from measure import digest, MODEL, read, passage

FIRST = '37749e623be037dc444dc35fa56c107583d47409'
NEW = '15234662b08a0c0617eefcc23211d8a475462748'
NAME = 'spring-deep-1-after'
CALLS = ['ResolvableType.forInstance', 'onApplicationEvent']


def check(root, revision, collect):
    folder = root / 'results' / NAME
    doc = folder / 'doc.html'
    run = json.loads((folder / 'run.json').read_text())
    if (run['model'] != MODEL or run['revision'] != revision or run['skills'] != ['reader-doc']
            or run['name'] != NAME or run['output_sha256'] != digest(doc)
            or run['prompt_sha256'] != hashlib.sha256(task('spring-deep').encode()).hexdigest()
            or Path(PROJECTS['spring']['path']).name not in run['reads']):
        raise ValueError(folder)
    with ThreadPoolExecutor(2) as pool:
        results = list(pool.map(lambda mode: read(doc, mode, collect, root), ('closed','full')))
    closed, _ = passage(doc, 'closed')
    missing = [call for call in CALLS if call not in closed]
    print(revision, results, 'Missing calls', missing, 'USD', run['usd'], 'Output tokens', run['usage']['outputTokens'])
    if root == HERE and missing:
        raise ValueError('Missing deciding calls in default view')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--generate', action='store_true')
    parser.add_argument('--collect', action='store_true')
    args = parser.parse_args()
    if args.generate:
        for root, rev in [(HERE / 'first', FIRST), (HERE, NEW)]:
            root.mkdir(exist_ok=True)
            generate(root / 'results', [NAME], dict(REVISIONS, after=rev))
    if not args.generate or args.collect:
        check(BASE, REVISIONS['after'], False)
        check(HERE / 'first', FIRST, args.collect)
        check(HERE, NEW, args.collect)
