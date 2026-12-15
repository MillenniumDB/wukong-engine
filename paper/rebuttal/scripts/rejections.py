"""Rejections by reason across the run records of a Text2KGBench results folder."""
import json, sys, glob
from collections import Counter
for folder in sys.argv[1:]:
    ret = Counter(); dis = Counter(); unset = Counter()
    for f in sorted(glob.glob(f'{folder}/runs/*.json')):
        v = json.load(open(f))['validation']
        for r in v['returned']: ret[(r['job_type'], r['context_level'])] += r['objects']
        for d in v['discarded']: dis[(d['job_type'], d['reason'])] += d['count']
        for u in v.get('unset', []): unset[(u.get('field'), u.get('reason'))] += u['count']
    print('==', folder)
    print(' returned:', dict(ret))
    print(' discarded:', dict(dis))
    print(' unset values:', sum(unset.values()))
