"""E1 pilot diagnostics: original s5 vs +guidance builds on the same 8 pilot docs (no gold)."""
import json, re, sys
from collections import Counter
from pathlib import Path
UDA = Path(__file__).resolve().parents[3] / 'uda-nba'
km = json.loads((UDA / 'workspace-x6-s5/knowledge_model.json').read_text())
def check(t, f, v):
    fd = (km['entity_types'].get(t) or {}).get('fields', {}).get(f) or {}
    if fd.get('options'): return v in fd['options']
    if fd.get('regex'): return re.fullmatch(fd['regex'].strip('^$'), str(v)) is not None
    return None
def stats(run):
    d = UDA / 'runs' / run
    N = [json.loads(l) for l in open(d / 'graph/nodes.jsonl')]
    E = [json.loads(l) for l in open(d / 'graph/edges.jsonl')]
    vals = [(n['type'], f, v) for n in N for f, v in n['attrs'].items() if f != km['entity_types'][n['type']]['primary_key']]
    ch = [check(*x) for x in vals]; ch = [c for c in ch if c is not None]
    ten = Counter(e['props'].get('tenure') for e in E if e['label'] == 'PlaysFor')
    tok = Counter()
    for l in open(d / 'usage.jsonl'):
        r = json.loads(l); tok['calls'] += 1; tok['in'] += r['input']; tok['out'] += r['output']
    return {'nodes': dict(Counter(n['type'] for n in N)), 'edges': dict(Counter(e['label'] for e in E)),
            'attr_values': len(vals), 'constrained_ok': f'{sum(ch)}/{len(ch)}', 'tenure': dict(ten), **tok}
for tool in ('neo4j-graphrag', 'llamaindex'):
    for run in (f'{tool}-s5-pilot', f'{tool}-guid-s5-pilot'):
        print(run, json.dumps(stats(run)))
