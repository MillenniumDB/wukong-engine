"""Macro F1 of the typed-graph agents if only the first Cypher attempt counted (recount of the stored traces)."""
import json, sys, glob
from pathlib import Path
from collections import defaultdict
res = Path(sys.argv[1])
queries = json.load(open(res / 'queries.json'))
inc = {q['uid'] for q in queries if q.get('included', True)} if isinstance(queries, list) else {k for k, v in queries.items() if v.get('included', True)}
systems = ['wukong', 'ontogpt', 'neo4j', 'llamaindex']
for s in systems:
    full, one, n1, nq, byclass = [], [], 0, 0, defaultdict(list)
    for r in (1, 2, 3):
        name = f'{s}_s5_r{r}'
        scores = json.load(open(res / 'scores' / f'{name}.json'))
        for f in sorted(glob.glob(str(res / 'answers' / name / '*.json'))):
            a = json.load(open(f))
            uid = a['uid']
            if uid not in scores: continue
            sc = scores[uid]['macro_f1'] or 0.0
            t = a['trace']
            ok1 = bool(t) and t[0].get('error') is None and (t[0].get('rows') or 0) > 0
            full.append(sc); one.append(sc if ok1 else 0.0); n1 += ok1; nq += 1
            byclass[scores[uid]['type']].append((sc, sc if ok1 else 0.0))
    cls = ' '.join(f"{c}:{sum(a for a,_ in v)/len(v):.2f}->{sum(b for _,b in v)/len(v):.2f}" for c, v in sorted(byclass.items()))
    print(f'{s:11s} 4 attempts {sum(full)/len(full):.3f}  1 attempt {sum(one)/len(one):.3f}  first attempt had rows on {n1}/{nq} ({n1/nq:.0%})  | {cls}')
