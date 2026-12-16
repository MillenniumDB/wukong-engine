"""E7: attribute recall of the schema-free NBA graphs under three criteria over the 955 non-empty gold values.

  level 3 (paper):  the value appears in any written form in the text of the matched nodes or their edges
  level 2 (strict): the value appears in the gold's own form: dates as YYYY/M/D, Frontcourt/Backcourt, plain digits
                    (counts in digit form next to what they count); strings as before
  level 1 (typed field): the graph stores the value in a field of the node; 0 by construction for LightRAG/GraphRAG

Reuses the paper's loaders, gold reader and matcher (paper/uda-nba/e1_analysis.py) on the shared graphs.
    python -I e7_strict_recall.py <repo paper/uda-nba dir> [<share root with lightrag-full/, graphrag-full/, data/>]
  Without the share root it reads the repo's runs/ and data/, which also hold KGGen's graph (kggen-full).
"""
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, sys.argv[1])
import e1_analysis as e1  # noqa: E402

if len(sys.argv) > 2:  # a share root; without it, the repo's own runs/ and data/ (where kggen-full also lives)
    share = Path(sys.argv[2])
    e1.RUNS, e1.GOLD, e1.DOCS = share, share / 'data/ground_truth', share / 'data/docs'


def strict_in_text(gold, text, field):
    g = str(gold).strip()
    if field == 'position':
        return re.search(rf'\b{re.escape(g)}\b', text, re.I) is not None
    if field in e1.COUNT_CONTEXT:  # digit form only, next to what it counts
        n = int(e1.num(g))
        num_re = rf'(?<![\w.,]){n}(?![\w]|[.,]\d)'
        ctx = e1.COUNT_CONTEXT[field]
        return re.search(rf'{num_re}.{{0,60}}(?:{ctx})|(?:{ctx}).{{0,60}}{num_re}', text, re.I | re.S) is not None
    if re.fullmatch(r'\d{4}/\d{1,2}/\d{1,2}', g):  # the gold's date form, verbatim
        return g in text
    n = e1.num(g)
    if n is not None:  # the plain number, as the gold writes it
        s = str(int(n)) if n == int(n) else str(n)
        return re.search(rf'(?<![\d.,]){re.escape(s)}(?![\d]|[.,]\d)', text) is not None
    return e1.norm(g) in e1.norm(text)


gold = e1.load_gold()
SYSTEMS = [('LightRAG', e1.load_lightrag), ('GraphRAG', e1.load_graphrag)]
if (e1.RUNS / 'kggen-full/graph/edges.jsonl').exists():  # KGGen: untyped triples, the edge text is 'subject predicate object'
    SYSTEMS.append(('KGGen', lambda: e1.load_triples('kggen-full')))
for system, loader in SYSTEMS:
    nodes, edges, _ = loader()
    m = e1.Matcher(system, nodes)
    adj = defaultdict(list)
    for x in edges:
        adj[x['src']].append(x)
        adj[x['dst']].append(x)
    per = defaultdict(lambda: [0, 0, 0])  # field -> [gold, lenient, strict]
    for ent in gold:
        exact, var = m.match(ent)
        ids = exact | var
        text = ' '.join([nodes[i]['text'] for i in ids] + [x['text'] for i in ids for x in adj[i]])
        for k, v in ent['attrs'].items():
            if e1.empty(v):
                continue
            per[k][0] += 1
            per[k][1] += e1.value_in_text(v, text, field=k)
            per[k][2] += strict_in_text(v, text, k)
    tot = [sum(r[i] for r in per.values()) for i in range(3)]
    print(f'\n== {system}: {len(nodes)} nodes, {len(edges)} edges; typed fields per node: 0 (level 1 = 0 by construction)')
    print(f'{"field":22s} {"gold":>5s} {"any form":>9s} {"gold form":>10s}')
    for k, (g, l, s) in sorted(per.items(), key=lambda kv: -kv[1][0]):
        print(f'{k:22s} {g:5d} {l:9d} {s:10d}')
    print(f'{"TOTAL":22s} {tot[0]:5d} {tot[1]:9d} {tot[2]:10d}   recall any {tot[1]/tot[0]:.2f}  gold form {tot[2]/tot[0]:.2f}')
