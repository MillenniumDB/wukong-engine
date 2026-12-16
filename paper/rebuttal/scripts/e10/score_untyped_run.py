"""Table 3 (schema-free columns), Appendix-B coverage and the three-level attribute recall for a schema-free graph
exported in the paper's common format:
  <runs>/<run>/graph/nodes.jsonl  one JSON per line: id, name, type (optional), attrs (optional), text (optional:
                                  descriptions or properties as text), docs (optional: article keys 'player/12')
  <runs>/<run>/graph/edges.jsonl  src, dst, label, props (optional), text (optional)
  <runs>/<run>/usage.jsonl, meta.json (as the paper's baselines write them)
Usage: python -I score_untyped_run.py <paper/uda-nba dir> <runs dir> <run name> <system label>
Writes <runs>/e1/<label>_{entities,facts}.csv, <runs>/<run>.quality.csv and <runs>/<run>.strict.txt.
Reuses e1_analysis.py and nba_quality.py unchanged; the strict check is the one of e7_strict_recall.py."""
import json, re, sys
from collections import defaultdict
from pathlib import Path
import pandas as pd

sys.path.insert(0, sys.argv[1])
import e1_analysis as A  # noqa: E402
runs = Path(sys.argv[2]).resolve()
A.RUNS, A.GOLD, A.DOCS = runs, runs.parent / 'data/ground_truth/Player', runs.parent / 'data/docs'
import nba_quality as Q  # noqa: E402
run, label = sys.argv[3], sys.argv[4]


def load(run):
    d = runs / run / 'graph'
    nodes, edges = {}, []
    for line in (d / 'nodes.jsonl').open():
        r = json.loads(line)
        nodes[r['id']] = dict(name=r['name'], type=r.get('type', ''), attrs=r.get('attrs', {}) or {},
                              text=r.get('text', '') or '', docs=set(r.get('docs', []) or []))
    for line in (d / 'edges.jsonl').open():
        r = json.loads(line)
        if r['src'] in nodes and r['dst'] in nodes:
            text = r.get('text') or f"{nodes[r['src']]['name']} {r['label']} {nodes[r['dst']]['name']}"
            edges.append(dict(src=r['src'], dst=r['dst'], label=r['label'], text=text, props=r.get('props', {}) or {}))
    return nodes, edges


def strict_in_text(gold, text, field):
    g = str(gold).strip()
    if field == 'position':
        return re.search(rf'\b{re.escape(g)}\b', text, re.I) is not None
    if field in A.COUNT_CONTEXT:
        n = int(A.num(g))
        num_re = rf'(?<![\w.,]){n}(?![\w]|[.,]\d)'
        ctx = A.COUNT_CONTEXT[field]
        return re.search(rf'{num_re}.{{0,60}}(?:{ctx})|(?:{ctx}).{{0,60}}{num_re}', text, re.I | re.S) is not None
    if re.fullmatch(r'\d{4}/\d{1,2}/\d{1,2}', g):
        return g in text
    n = A.num(g)
    if n is not None:
        s = str(int(n)) if n == int(n) else str(n)
        return re.search(rf'(?<![\d.,]){re.escape(s)}(?![\d]|[.,]\d)', text) is not None
    return A.norm(g) in A.norm(text)


nodes, edges = load(run)
gold = A.load_gold()
ent, facts = A.coverage(label, nodes, edges, gold)
(runs / 'e1').mkdir(exist_ok=True)
ent.to_csv(runs / 'e1' / f'{label}_entities.csv', index=False)
facts.to_csv(runs / 'e1' / f'{label}_facts.csv', index=False)

docs = {i: n['docs'] for i, n in nodes.items()}
row = {'system': label, 'run': run, 'nodes': len(nodes), 'edges': len(edges), **Q.gold_untyped(label),
       **Q.relations(label, nodes, edges, gold, typed=False, field_team=False),
       **Q.hallucination(nodes, Q.with_own_articles(label, nodes, docs, gold), typed=False)}
try:
    row.update({f'usage_{k}': v for k, v in A.common_usage(run).items()})
except FileNotFoundError:
    pass
pd.DataFrame([row]).to_csv(runs / f'{run}.quality.csv', index=False)
for k, v in row.items():
    print(f'{k:32s} {v}')

# three-level attribute recall (level 1, typed field, is 0 by construction for a schema-free graph)
m = A.Matcher(label, nodes)
adj = defaultdict(list)
for x in edges:
    adj[x['src']].append(x); adj[x['dst']].append(x)
per = defaultdict(lambda: [0, 0, 0])
for e in gold:
    exact, var = m.match(e)
    ids = exact | var
    text = ' '.join([nodes[i]['text'] for i in ids] + [x['text'] for i in ids for x in adj[i]])
    for k, v in e['attrs'].items():
        if A.empty(v):
            continue
        per[k][0] += 1
        per[k][1] += A.value_in_text(v, text, field=k)
        per[k][2] += strict_in_text(v, text, k)
tot = [sum(r[i] for r in per.values()) for i in range(3)]
lines = [f'== {label} ({run}): {len(nodes)} nodes, {len(edges)} edges; typed fields: 0 by construction',
         f'{"field":22s} {"gold":>5s} {"any form":>9s} {"gold form":>10s}']
lines += [f'{k:22s} {g:5d} {l:9d} {s:10d}' for k, (g, l, s) in sorted(per.items(), key=lambda kv: -kv[1][0])]
lines.append(f'{"TOTAL":22s} {tot[0]:5d} {tot[1]:9d} {tot[2]:10d}   recall any {tot[1]/tot[0]:.2f}  gold form {tot[2]/tot[0]:.2f}')
(runs / f'{run}.strict.txt').write_text('\n'.join(lines) + '\n')
print('\n'.join(lines))
